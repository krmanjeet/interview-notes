"""Turn .docx and .pdf notes into a flat list of content blocks.

Block shapes:
  {'t': 'h', 'lvl': 1..4, 'text': str}        heading (docx style or PDF heuristics)
  {'t': 'p', 'text': str, 'list': bool, 'bold': bool}
  {'t': 'code', 'text': str}
  {'t': 'table', 'rows': [[str, ...], ...]}
  {'t': 'img', 'src': str}                     path relative to site root
"""
import hashlib
import io
import os
import re
import subprocess
import zipfile
from xml.etree import ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
V = '{urn:schemas-microsoft-com:vml}'
MC = '{http://schemas.openxmlformats.org/markup-compatibility/2006}'
WPS = '{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}'

MONO_FONTS = ('consolas', 'courier', 'mono', 'menlo', 'lucida console', 'source code', 'fira code',
              'jetbrains', 'cascadia', 'monaco', 'inconsolata', 'roboto mono', 'sf mono')

CODE_START = re.compile(
    r'^\s*(public |private |protected |static |final |abstract |class |interface |enum |record |sealed |'
    r'import |package |@[A-Z]\w*|return\b|if\s*\(|for\s*\(|while\s*\(|try\s*\{|catch\s*\(|\}|\{|'
    r'System\.out|List<|Map<|Set<|Optional<|String |int |long |double |boolean |void |var |new |'
    r'SELECT |INSERT |UPDATE |DELETE |CREATE |ALTER |DROP |WITH |FROM |WHERE |GROUP BY|ORDER BY|JOIN |'
    r'git |docker |kubectl |aws |mvn |npm |curl |FROM |RUN |COPY |CMD |ENTRYPOINT |EXPOSE |'
    r'const |let |function |export |=>|<\w+[ >/]|</\w+>|spring\.|server\.|management\.|'
    r'#!|\$ |//|/\*|\*/|\* )')
CODE_CHARS = re.compile(r'[;{}]\s*$|\)\s*\{|\)\s*;|->|::|\w+\(.*\)\s*;?$|=\s*new |\w+\.\w+\(')


def code_score(line):
    s = line.strip()
    if not s:
        return 0
    sc = 0
    if CODE_START.match(s):
        sc += 2
    if CODE_CHARS.search(s):
        sc += 2
    if s.endswith(';') or s.endswith('{') or s == '}' or s.endswith('});'):
        sc += 2
    if re.match(r'(?i)^(select\b.*\bfrom\b|where\b.*[=<>]|group by\b|order by\b|insert into\b|update\b.*\bset\b|delete from\b|having\b.*[=<>(])', s):
        sc += 4
    words = re.findall(r'[A-Za-z]+', s)
    # prose has many lowercase words and sentence punctuation
    if len(words) > 8 and re.search(r'[a-z]+ [a-z]+ [a-z]+ [a-z]+', s) and not s.endswith((';', '{', '}')):
        sc -= 3
    if s.endswith('.') and not s.endswith('..') and len(words) > 4:
        sc -= 2
    return sc


def is_code_line(line):
    return code_score(line) >= 3


# ----------------------------------------------------------------------------- DOCX

class DocxReader:
    def __init__(self, path, img_dir, img_prefix):
        self.path = path
        self.z = zipfile.ZipFile(path)
        self.img_dir = img_dir
        self.img_prefix = img_prefix
        self.rels = {}
        try:
            rx = ET.fromstring(self.z.read('word/_rels/document.xml.rels'))
            for r in rx:
                self.rels[r.get('Id')] = r.get('Target')
        except KeyError:
            pass
        self.style_name = {}
        self.style_mono = set()
        try:
            sx = ET.fromstring(self.z.read('word/styles.xml'))
            for s in sx.iter(W + 'style'):
                sid = s.get(W + 'styleId')
                n = s.find(W + 'name')
                name = (n.get(W + 'val') if n is not None else sid) or ''
                self.style_name[sid] = name
                f = s.find('.//' + W + 'rFonts')
                if f is not None:
                    fn = (f.get(W + 'ascii') or f.get(W + 'hAnsi') or '').lower()
                    if any(m in fn for m in MONO_FONTS):
                        self.style_mono.add(sid)
                if re.search(r'code|preformat|source|console|macro', name, re.I):
                    self.style_mono.add(sid)
        except KeyError:
            pass
        self.blocks = []
        self.seen_imgs = {}

    # images ------------------------------------------------------------
    def save_image(self, rid):
        target = self.rels.get(rid)
        if not target:
            return None
        name = 'word/' + target.lstrip('/') if not target.startswith('word/') else target
        name = os.path.normpath(name).replace('\\', '/')
        try:
            data = self.z.read(name)
        except KeyError:
            return None
        h = hashlib.md5(data).hexdigest()[:12]
        if h in self.seen_imgs:
            return self.seen_imgs[h]
        out = save_web_image(data, self.img_dir, h)
        self.seen_imgs[h] = out
        return out

    # paragraphs ---------------------------------------------------------
    def para_runs(self, p):
        """Yield (text, mono, bold) for runs of a paragraph, skipping text boxes."""
        def walk(el):
            for ch in el:
                tag = ch.tag
                if tag == W + 'r':
                    rpr = ch.find(W + 'rPr')
                    mono = False
                    bold = False
                    if rpr is not None:
                        f = rpr.find(W + 'rFonts')
                        if f is not None:
                            fn = (f.get(W + 'ascii') or f.get(W + 'hAnsi') or f.get(W + 'cs') or '').lower()
                            mono = any(m in fn for m in MONO_FONTS)
                        b = rpr.find(W + 'b')
                        bold = b is not None and b.get(W + 'val') not in ('0', 'false')
                    parts = []
                    for n in ch:
                        if n.tag == W + 't':
                            parts.append(n.text or '')
                        elif n.tag == W + 'tab':
                            parts.append('    ')
                        elif n.tag in (W + 'br', W + 'cr'):
                            parts.append('\n')
                    if parts:
                        yield ''.join(parts), mono, bold
                elif tag in (W + 'hyperlink', W + 'ins', W + 'smartTag', W + 'fldSimple', W + 'customXml', W + 'sdtContent', W + 'sdt'):
                    yield from walk(ch)
        yield from walk(p)

    def handle_p(self, p, in_box=False):
        # text boxes / shapes nested in the paragraph come first (they are usually code boxes)
        boxes = []
        for el in p.iter():
            if el.tag == MC + 'Fallback':
                continue
            if el.tag == W + 'txbxContent':
                boxes.append(el)
        # remove nested boxes that sit inside other boxes or inside Fallback
        fallback_boxes = set()
        for fb in p.iter(MC + 'Fallback'):
            for el in fb.iter(W + 'txbxContent'):
                fallback_boxes.add(el)
        boxes = [b for b in boxes if b not in fallback_boxes]
        top_boxes = []
        for b in boxes:
            if not any(b is not o and any(x is b for x in o.iter(W + 'txbxContent')) for o in boxes):
                top_boxes.append(b)

        ppr = p.find(W + 'pPr')
        sid = ''
        is_list = False
        shaded = False
        if ppr is not None:
            ps = ppr.find(W + 'pStyle')
            if ps is not None:
                sid = ps.get(W + 'val') or ''
            is_list = ppr.find(W + 'numPr') is not None
            shd = ppr.find(W + 'shd')
            if shd is not None and (shd.get(W + 'fill') or 'auto').lower() not in ('auto', 'ffffff', ''):
                shaded = True
        sname = self.style_name.get(sid, sid)
        runs = list(self.para_runs(p))
        text = ''.join(r[0] for r in runs)
        total = sum(len(r[0].strip()) for r in runs) or 1
        mono_chars = sum(len(r[0].strip()) for r in runs if r[1])
        bold_chars = sum(len(r[0].strip()) for r in runs if r[2])
        mono = sid in self.style_mono or mono_chars / total > 0.6
        bold_lead = bool(runs) and runs[0][2] if runs else False
        if not runs and False:
            pass
        lvl = 0
        m = re.match(r'(?i)heading\s*(\d)', sname or '')
        if m:
            lvl = int(m.group(1))
        elif re.match(r'(?i)^title$', sname or ''):
            lvl = 1
        if re.search(r'(?i)list', sname or ''):
            is_list = True

        # images
        for el in p.iter():
            rid = None
            if el.tag == A + 'blip':
                rid = el.get(R + 'embed')
            elif el.tag == V + 'imagedata':
                rid = el.get(R + 'id')
            if rid:
                # skip images inside Fallback to avoid duplicates
                src = self.save_image(rid)
                if src:
                    self.blocks.append({'t': 'img', 'src': src})

        if text.strip():
            if lvl and len(text) > 220:
                lvl = 0  # code or prose wrongly styled as heading
            self.blocks.append({'t': 'p', 'text': text, 'lvl': lvl, 'mono': mono or in_box,
                                'shaded': shaded, 'list': is_list, 'bold': bold_lead and bold_chars / total > 0.5,
                                'box': in_box})
        for b in top_boxes:
            start = len(self.blocks)
            for child in b:
                self.handle_el(child, in_box=True)
            for blk in self.blocks[start:]:
                blk['box'] = True

    def handle_tbl(self, tbl):
        rows = []
        for tr in tbl.findall(W + 'tr'):
            cells = []
            for tc in tr.findall(W + 'tc'):
                ps = []
                for p in tc.iter(W + 'p'):
                    t = ''.join(r[0] for r in self.para_runs(p))
                    ps.append(t)
                cells.append('\n'.join(ps).strip('\n'))
            rows.append(cells)
        if not rows:
            return
        # images inside tables
        for el in tbl.iter(A + 'blip'):
            src = self.save_image(el.get(R + 'embed'))
            if src:
                self.blocks.append({'t': 'img', 'src': src})
        ncols = max(len(r) for r in rows)
        flat = '\n'.join(c for r in rows for c in r)
        if ncols == 1 or (len(rows) == 1 and ncols <= 2):
            # single-cell tables are used as code boxes or callouts
            lines = [l for l in flat.split('\n') if l.strip()]
            code_lines = sum(1 for l in lines if is_code_line(l))
            mono = any(True for el in tbl.iter(W + 'rFonts')
                       if any(m in (el.get(W + 'ascii') or '').lower() for m in MONO_FONTS))
            if lines and (code_lines / len(lines) >= 0.35 or mono):
                self.blocks.append({'t': 'code', 'text': flat})
            else:
                for r in rows:
                    for c in r:
                        for l in c.split('\n'):
                            if l.strip():
                                self.blocks.append({'t': 'p', 'text': l, 'lvl': 0, 'mono': False, 'shaded': False,
                                                    'list': False, 'bold': False, 'box': False, 'callout': True})
            return
        self.blocks.append({'t': 'table', 'rows': rows})

    def handle_el(self, el, in_box=False):
        if el.tag == W + 'p':
            self.handle_p(el, in_box)
        elif el.tag == W + 'tbl':
            self.handle_tbl(el)
        elif el.tag in (W + 'sdt', W + 'sdtContent', W + 'customXml'):
            for ch in el:
                self.handle_el(ch, in_box)

    def read(self):
        root = ET.fromstring(self.z.read('word/document.xml'))
        body = root.find(W + 'body')
        for el in body:
            self.handle_el(el)
        return normalize_docx_blocks(self.blocks)


def normalize_docx_blocks(raw):
    """Merge mono/box paragraphs into code blocks; classify the rest."""
    out = []
    buf = []

    def flush():
        if buf:
            txt = '\n'.join(buf).rstrip()
            if txt.strip():
                out.append({'t': 'code', 'text': txt})
            buf.clear()

    for i, b in enumerate(raw):
        if b['t'] != 'p':
            flush()
            out.append(b)
            continue
        text = b['text'].replace(' ', ' ').replace('​', '')
        lines = text.split('\n')
        is_code = False
        if b.get('mono') and not b.get('box'):
            is_code = True
        elif b.get('box'):
            # text boxes hold code in these notes; prose boxes are rare
            is_code = bool(buf) or any(code_score(l) >= 2 for l in lines) or not text.strip()
        elif not b['lvl']:
            if len(lines) > 1 and sum(is_code_line(l) for l in lines) / len(lines) >= 0.5:
                is_code = True
            elif is_code_line(text) and (buf or (i + 1 < len(raw) and raw[i + 1]['t'] == 'p' and is_code_line(raw[i + 1]['text']))):
                is_code = True
            elif buf and (not text.strip() or text.startswith((' ', '\t')) or text.strip() in ('}', '};', '});')):
                is_code = True
        if b['lvl'] and is_code_line(text) and len(text) > 60:
            is_code = True
        if is_code:
            buf.extend(lines)
            continue
        flush()
        if not text.strip():
            continue
        if b['lvl']:
            out.append({'t': 'h', 'lvl': b['lvl'], 'text': text.strip()})
        else:
            for l in lines:
                if l.strip():
                    out.append({'t': 'p', 'text': l.strip(), 'list': b['list'], 'bold': b['bold'],
                                'callout': b.get('callout', False)})
    flush()
    return out


def save_web_image(data, img_dir, h):
    from PIL import Image
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
    except Exception:
        return None
    w, hgt = im.size
    if w < 120 or hgt < 60:
        return None
    if im.mode in ('P', 'LA', 'RGBA'):
        bg = Image.new('RGB', im.size, 'white')
        im2 = im.convert('RGBA')
        bg.paste(im2, mask=im2.split()[-1])
        im = bg
    else:
        im = im.convert('RGB')
    if w > 1100:
        im = im.resize((1100, int(hgt * 1100 / w)), Image.LANCZOS)
    fn = h + '.jpg'
    path = os.path.join(img_dir, fn)
    if not os.path.exists(path):
        im.save(path, 'JPEG', quality=82, optimize=True)
    return 'img/' + fn


# ----------------------------------------------------------------------------- PDF

HEADING_RE = re.compile(r'^(?:\d{1,2}(?:\.\d{1,2}){0,2}\.?|Q\s?\d{1,3}[.:)]|LC\s?\d+:|Chapter\s+\d+[:.]?|Part\s+\w+[:.]?|Problem\s+\d+[:.])\s+\S')


def pdf_text_pages(path, first=None, last=None):
    cmd = ['pdftotext', '-layout', '-enc', 'UTF-8']
    if first:
        cmd += ['-f', str(first)]
    if last:
        cmd += ['-l', str(last)]
    cmd += [path, '-']
    out = subprocess.run(cmd, capture_output=True).stdout.decode('utf-8', 'replace')
    return out.split('\f')


def norm_hf(line):
    return re.sub(r'\d+', '#', line.strip().lower())


def pdf_blocks(path, first=None, last=None, page_titles=False):
    pages = pdf_text_pages(path, first, last)
    pages = [p for p in pages if p.strip()]
    # header / footer lines that repeat across pages
    from collections import Counter
    cnt = Counter()
    for p in pages:
        ls = [l for l in p.split('\n') if l.strip()]
        for l in set(norm_hf(x) for x in ls[:3] + ls[-3:]):
            cnt[l] += 1
    thresh = max(3, len(pages) * 0.25)
    hf = {l for l, c in cnt.items() if c >= thresh and len(l) < 140}
    lines = []
    for p in pages:
        first_line = True
        for l in p.split('\n'):
            if l.strip() and norm_hf(l) in hf:
                continue
            if re.match(r'^\s*(page\s*)?\d{1,4}\s*(of\s*\d+)?\s*$', l, re.I):
                continue
            if re.search(r'\.{6,}\s*\d+\s*$', l) or re.search(r'(\. ){6,}', l):
                continue  # table of contents leader lines
            l = l.rstrip().replace('\u00a0', ' ')
            if page_titles and first_line and l.strip():
                first_line = False
                title = re.split(r'\s{4,}', l.strip())[0]
                title = re.sub(r'\s*\(\d+/\d+\)$', '', title)
                if len(title) < 90 and not title.endswith(('.', ',')):
                    lines.append('')
                    lines.append('\x01' + title)
                    lines.append('')
                    continue
            lines.append(l)
        lines.append('')
    return pdf_lines_to_blocks(lines)


def has_gap(line, n=3):
    s = line.strip()
    return bool(re.search(r'\S {%d,}\S' % n, s))


def indent(line):
    return len(line) - len(line.lstrip(' '))


def pdf_lines_to_blocks(lines):
    blocks = []
    i = 0
    n = len(lines)
    para = []

    def flush_para():
        if para:
            txt = ' '.join(x.strip() for x in para)
            txt = re.sub(r'\s+', ' ', txt).strip()
            if txt:
                blocks.append({'t': 'p', 'text': txt, 'list': False, 'bold': False})
            para.clear()

    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            flush_para()
            i += 1
            continue
        if s.startswith('\x01'):
            flush_para()
            blocks.append({'t': 'h', 'lvl': 1, 'text': s[1:], 'pdf': True})
            i += 1
            continue
        # code block: run of code-like lines (allow blank lines and low-score continuation lines)
        if is_code_line(line) or (indent(line) >= 2 and code_score(line) >= 2 and i + 1 < n and is_code_line(lines[i + 1])):
            j = i
            buf = []
            last_code = i
            while j < n:
                l = lines[j]
                if not l.strip():
                    # blank: continue only if the next non-blank is code
                    k = j + 1
                    while k < n and not lines[k].strip():
                        k += 1
                    if k < n and (is_code_line(lines[k]) or lines[k].strip() in ('}', '};', '});')) and k - j <= 2:
                        buf.append('')
                        j += 1
                        continue
                    break
                sc = code_score(l)
                cont = indent(l) > indent(lines[i]) + 1 and not HEADING_RE.match(l.strip()) and sc > -2
                if sc >= 2 or cont or l.strip() in ('}', '};', '});', ')', ');'):
                    buf.append(l.rstrip())
                    last_code = j
                    j += 1
                    continue
                break
            if len(buf) >= 2 or (buf and code_score(buf[0]) >= 4):
                flush_para()
                # dedent
                ind = min((indent(b) for b in buf if b.strip()), default=0)
                blocks.append({'t': 'code', 'text': '\n'.join(b[ind:] for b in buf).strip('\n')})
                i = j
                continue
        # table: lines with column gaps
        if has_gap(line) and not HEADING_RE.match(s):
            j = i
            rows = []
            blanks = 0
            while j < n:
                l = lines[j]
                if not l.strip():
                    blanks += 1
                    if blanks > 1:
                        break
                    j += 1
                    continue
                if has_gap(l) or (rows and indent(l) > 12 and not HEADING_RE.match(l.strip())):
                    blanks = 0
                    rows.append(l)
                    j += 1
                    continue
                break
            if len(rows) >= 2:
                tbl = layout_table(rows)
                if tbl:
                    flush_para()
                    blocks.append(tbl)
                    i = j
                    continue
        # heading
        if (HEADING_RE.match(s) and len(s) < 110 and not s.endswith(('.', ',', ';')) and indent(line) < 8) \
                or (s.endswith('?') and len(s) < 160 and indent(line) < 8 and not para
                    and not re.match(r'(?i)^(problem|example|input|output|note|interview|explain in interview|answer)\b', s)):
            flush_para()
            blocks.append({'t': 'h', 'lvl': 2 if re.match(r'^\d+\.\d', s) else (1 if re.match(r'^(\d+\.?|Chapter|Part)\s', s) else 2),
                           'text': s, 'pdf': True, 'qline': not HEADING_RE.match(s)})
            i += 1
            continue
        if re.match(r'^[A-Z0-9 /&+\-:()]{4,60}$', s) and len(s.split()) <= 7 and not re.match(r'^[A-Z]\d', s):
            flush_para()
            blocks.append({'t': 'label', 'text': s})
            i += 1
            continue
        # paragraph text; a new paragraph starts on a bullet-ish line
        if para and (indent(line) != indent(lines[i - 1]) and indent(line) >= 4 and s[:1].isupper() and para[-1].strip().endswith(('.', ':'))):
            flush_para()
        para.append(line)
        if s.endswith(('.', ':', '?')) and len(s) < 60:
            flush_para()
        i += 1
    flush_para()
    return blocks


def layout_table(rows):
    width = max(len(r) for r in rows)
    padded = [r.ljust(width) for r in rows]
    # gutter = columns that are space in every row (only rows that start a record count fully)
    space = [all(p[c] == ' ' for p in padded) for c in range(width)]
    # find runs of >=2 spaces as separators
    cols = []
    c = 0
    start = None
    while c < width:
        if not space[c]:
            if start is None:
                start = c
            c += 1
        else:
            k = c
            while k < width and space[k]:
                k += 1
            if start is not None and (k - c >= 2 or k == width):
                cols.append((start, c))
                start = None
            elif start is not None:
                pass
            c = k
    if start is not None:
        cols.append((start, width))
    if len(cols) < 2 or len(cols) > 7:
        return None
    table = []
    for p in padded:
        cells = [p[a:b].strip() for a, b in cols]
        if table and not cells[0] and any(cells[1:]):
            # continuation line of previous row
            prev = table[-1]
            for k, cval in enumerate(cells):
                if cval:
                    prev[k] = (prev[k] + ' ' + cval).strip()
        else:
            table.append(cells)
    if len(table) < 2:
        return None
    filled = sum(1 for r in table for x in r if x) / (len(table) * len(cols))
    if filled < 0.5:
        return None
    return {'t': 'table', 'rows': table}
