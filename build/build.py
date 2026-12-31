"""Build the Interview Notes website from the notes folder.

Usage:  python build.py ["C:/path/to/Final Notes"]
Writes index.html's data (data/*.js) and img/ next to this build folder.
"""
import hashlib
import html
import json
import os
import re
import shutil
import sys
from collections import Counter, defaultdict
from difflib import SequenceMatcher

import readers
from topics import TOPICS, classify, TOPIC_BY_SLUG

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTES = sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\Administrator\Desktop\Notes\Final Notes'
IMG = os.path.join(ROOT, 'img')
DATA = os.path.join(ROOT, 'data')

# (file, label, default topic, page range) - compilation PDFs contribute only the chapters
# that do not exist as separate files in the notes folder.
SOURCES = [
    ('Interview Prepartion(30-10-२०२६).docx', 'Interview Preparation (personal notes)', None, None),
    ('Springboot_microservice_hibernate_0502v1.docx', 'Spring Boot / Microservices / Hibernate (05-02)', None, None),
    ('Springboot_microservice_hibernate_0502v1.pdf', 'Spring Boot / Microservices / Hibernate (05-02 PDF)', None, None),
    ('Springboot_microservice_hibernate_2301v1.docx', 'Spring Boot / Microservices / Hibernate (23-01)', None, None),
    ('Springboot_microservice_hibernate_1801v1.docx', 'Spring Boot / Microservices / Hibernate (18-01)', None, None),
    ('Java_Backend_Interview_Questions_and_Answers.docx', 'Java Backend Interview Q&A', None, None),
    ('Java_Interview_Bible_8_Years_Experience.docx', 'Java Interview Bible (8 yrs)', None, None),
    ('Java_Interview_Differences_62_Questions.docx', 'Java Differences (62 questions)', None, None),
    ('Java_Multithreading_Interview_Handbook.docx', 'Java Multithreading Handbook', 'concurrency', None),
    ('Java_Spring_Advanced_Interview_QA_Expanded.docx', 'Java & Spring Advanced Q&A', None, None),
    ('Java_17_and_21_Interview_Notes.pdf', 'Java 17 & 21 Notes', 'modern-java', None),
    ('JAVA 8_23_Jan .docx', 'Java 8 Notes (23 Jan)', 'java8', None),
    ('PracticeQuestion_0302.pdf', 'Java 8 Practice Questions (03-02)', 'java8', None),
    ('__PracticeQuestion_2301.docx', 'Java 8 Practice Questions (23-01)', 'java8', None),
    ('Microservices_Interview_Preparation_Guide_Java_Spring_Boot.docx', 'Microservices Interview Guide', 'microservices', None),
    ('Database_Interview_Question_Bible.docx', 'Database Interview Bible', 'database', None),
    ('SQL_and_LeetCode_Interview_Workbook_100_Solved_Questions.docx', 'SQL & LeetCode Workbook', None, None),
    ('Hibernate_Handwritten_Interview_Notes.pdf', 'Hibernate Handwritten Notes', 'hibernate', None),
    ('AWS_and_Docker_Interview_Question_Bible.docx', 'AWS & Docker Bible', 'aws', None),
    ('AWS_Complete_Handwritten_Notes.pdf', 'AWS Handwritten Notes', 'aws', None),
    ('Git_Commands_Handwritten_Interview_Notes.pdf', 'Git Handwritten Notes', 'git', None),
    ('System_Design_Handwritten_Interview_Complete_Guide.pdf', 'System Design Handwritten Guide', 'system-design', None),
    ('OWASP_JWT_and_API_Security_Interview_Notes.pdf', 'OWASP, JWT & API Security', 'security', None),
    ('JWT_OAuth_and_Authentication_Flow_Diagrams(done).docx', 'JWT / OAuth Flow Diagrams', 'security', None),
    ('React_and_Frontend_Interview_Question_Bible.docx', 'React & Frontend Bible', 'frontend', None),
    ('Testing_2301.docx', 'Testing (JUnit & Mockito)', 'testing', None),
    ('scope_annotation.pdf', 'Spring Scope & Annotations', 'spring', None),
    ('LeetCode_Java_Part1_Easy.pdf', 'LeetCode Java - Easy', 'dsa', None),
    ('LeetCode_Java_Part2_Medium.pdf', 'LeetCode Java - Medium', 'dsa', None),
    ('LeetCode_Java_Part3_Hard.pdf', 'LeetCode Java - Hard', 'dsa', None),
    ('kakfa notes.docx', 'Kafka Notes', 'messaging', None),
    ('Senior_Java_Interview_105_QA.docx', 'Senior Java 105 Q&A', None, None),
    ('Java_SpringBoot_Complete_Interview_Prep_Master_Guide_2.pdf', 'Master Guide 2 - Git Advanced', 'git', (107, 109)),
    ('Java_SpringBoot_Complete_Interview_Prep_Master_Guide_2.pdf', 'Master Guide 2 - Java 8 & 17 Bible', None, (110, 135)),
    ('Java_SpringBoot_Complete_Interview_Prep_Master_Guide_2.pdf', 'Master Guide 2 - LeetCode Patterns', 'dsa', (709, 717)),
    ('Java_SpringBoot_Complete_Interview_Prep_Master_Guide_2.pdf', 'Master Guide 2 - Kubernetes', 'devops', (742, 747)),
    ('Java_SpringBoot_Complete_Interview_Prep_Master_Guide_2.pdf', 'Master Guide 2 - Framer Motion', 'frontend', (777, 9999)),
    ('Java_Full_Stack_Interview_Complete_Collection_3.pdf', 'Complete Collection 3 - Spring Security Scenarios', 'security', (1407, 1416)),
]

# The visual notes in the Images folder (title, topic) by file stem
VISUALS = {
    '0d919a9d-df42-4845-a905-951795fd2f88': ('How HashSet works internally', 'collections'),
    '1a84af1a-f603-4172-933e-aa65f36de25d': ('Microservice resilience - production patterns', 'microservices'),
    '1e44a6da-4340-4e2c-a3c1-ef971b7bff5d': ('Microservices security - Authentication & OAuth 2.0', 'security'),
    '30365a56-c904-4798-9036-824268d734af': ('Microservices security - JWT & mTLS', 'security'),
    '45ed2426-b0fb-424e-a15a-18a07a772378': ('Microservices - Orchestration vs Choreography', 'microservices'),
    '579b9606-e8be-4857-a3ea-db1aab1ffd49': ('Spring Security + OAuth 2.0 + JWT architecture', 'security'),
    '5a5c2577-3786-4718-ad44-1e52176e4934': ('SOLID principles', 'design-patterns'),
    '5e0142fa-087e-4231-afab-3db9f1de2f33': ('Dependency Injection - Spring', 'spring'),
    '6b0afc35-bacc-4e13-b299-ff1d2d4773a6': ('Fail-fast and Fail-safe Iterator', 'collections'),
    '7e679feb-18ca-467d-8db0-8e05a14d61da': ('Static vs Dynamic Class Loading in Java', 'jvm'),
    'a1ec8e70-5180-4bbb-862c-0371d70ca90e': ('Spring Bean Life Cycle - correct order', 'spring'),
    'bde1ff88-ab46-42e0-bc43-93667833a5cb': ('Resilience & Fault Tolerance in Microservices', 'microservices'),
    'c47efb49-99c7-4e26-aabd-25ac55ac4014': ('Java ClassLoader - Types & Interview Q&A', 'jvm'),
    'd415b425-2e59-44bb-a024-55642ae1289e': ('Saga Pattern - Microservices', 'microservices'),
    'fe4d22c4-e91c-44b1-974e-371402df765f': ('Java ClassLoader - Interview Notes', 'jvm'),
}

# ----------------------------------------------------------------------------- question detection

BOILER = re.compile(
    r'^(how to use.*|recommended.*|characteristics|.*interview questions?|.*(question bible|interview guide|handbook|workbook|notebook|master guide|interview notes)|scoring guide|interview answer framework|answer framework|the interview answer|guide map|contents|table of contents|'
    r'((rapid|quick|final) )?revision( notes?| sheet| checklist)?.*|official references|reference sources|description|example table|design method|problems \|.*|.*\.(java|xml|ya?ml|properties|sql|js|jsx|ts)|interview questions?( and model answers)?|core concepts|summary|references|sources|'
    r'further reading|study (route|plan|sequence)|four week|checklist|mock interview|scorecard|final review|appendix|index|'
    r'workbook map|sql practice schema|practice index|overview|topic overview|question index|introduction|preface|'
    r'chapter \d+$|part (one|two|three|four)$|interview notes|notes|explanation|answer|ans|solution|output|example|'
    r'practical example|programming example|code example|key points?|important|note|tip|trap|remember|'
    r'implementation and review checklist|practice exercises|company wised? interview question|company interview question)\s*:?$', re.I)

SUBHEAD = re.compile(
    r'(?i)^(practical example|programming example|code example|example|examples|explanation|output|solution|approach|'
    r'complexity|time complexity|diagram|flow|comparison|syntax|use cases?|advantages|disadvantages|pros|cons|key points?|'
    r'note|notes|how it works|why|when to use|step \d+|steps|implementation|code|sample|result|program|answer|ans|'
    r'interview answer|model answer|trade-?offs?|pitfalls?|common mistakes?|best practices?|java code|sql|query|'
    r'programming lab.*|.*comparison|.*example|description|example table|[\w\-]+\.(java|xml|ya?ml|properties|sql|js|jsx|ts|json))\s*:?$')

Q_PREFIX = re.compile(
    r'^\s*(?:'
    r'(?:NQ|Que|Ques|Question|Q)\s*\.?\s*\d{0,3}\s*[:.)\-]+\s*'
    r'|(?:Q|Question)\s*\d{1,3}\s+'
    r'|S\d{1,2}\.\s*'
    r')', re.I)
NUM_PREFIX = re.compile(r'^\s*(?:\d{1,3}(?:\s*\.\s*\d{1,3}){0,3}\s*[.:)]?\s*[:.\-]?\s+|\d{1,3}\s*[.:)]\s*)')
INTERROG = re.compile(
    r'^(what|why|how|when|where|which|who|explain|describe|define|difference|differentiate|distinguish|compare|'
    r'write|implement|create|design|can|could|does|do|is|are|should|would|tell|find|given|suppose|list|give|'
    r'discuss|elaborate|walk|show|demonstrate|convert|sort|count|remove|reverse|check|print|calculate|build|solve|'
    r'detect|prevent|handle|internal|in what|have you|did you|scenario)\b', re.I)
STRICT_INTERROG = re.compile(r'^(what|why|how|explain|describe|define|difference|differentiate|write|implement|compare|'
                             r'can you|could you|tell|given|suppose|scenario|find|design)\b', re.I)
TOC_LINE = re.compile(r'(\s{2,}|\t)\d{1,4}\s*$|\.{5,}')


def clean_q(text):
    t = text.strip().replace('\t', ' ')
    t = re.sub(r'\s+', ' ', t)
    t = Q_PREFIX.sub('', t, count=1)
    if not re.match(r'^\d{3,}', t):
        t = NUM_PREFIX.sub('', t, count=1)
    t = re.sub(r'^(?:Q\s*\d+\s*[:.)]?\s*)', '', t)
    t = re.sub(r'^[\-:.)\s]+', '', t)
    t = re.sub(r'\s+(\d{1,4})$', '', t) if TOC_LINE.search(text) else t
    t = re.sub(r"^[^\w@`(\[\"']+", '', t)
    t = re.sub(r'(?i)^(interview question|question|que|q)\s*[:.\-]\s*', '', t)
    t = re.sub(r'(?i)\s+ans(wer)?\s*[:.]*$', '', t)
    t = re.sub(r'(?i)^scenario\s*\d+\s*[:.\-]\s*', '', t)
    t = re.sub(r'[*_]{2,}$', '', t).strip()
    t = t.strip(' -:')
    if t.isupper() and len(t) > 12:
        t = t.capitalize()
    if t and t[0].islower():
        t = t[0].upper() + t[1:]
    return t


def question_of(b):
    """Return (title, is_question_like) when the block starts an entry, else None."""
    if b['t'] not in ('h', 'p'):
        return None
    raw = b['text'].strip()
    if len(raw) < 5 or len(raw) > 420:
        return None
    if TOC_LINE.search(raw) and b['t'] == 'p':
        return None
    if raw[:1] in '✅✔•●▪-–*>' or raw.startswith('//'):
        return None
    has_qp = bool(Q_PREFIX.match(raw)) and not re.match(r'(?i)^q(uery|ueue|ualifier|uick)', raw)
    numbered = bool(NUM_PREFIX.match(raw))
    core = clean_q(raw)
    if len(core) < 4:
        return None
    if readers.code_score(core) >= 3 or re.search(r';\s*//|\);\s*$|^\w+\(.*\);', core):
        return None
    qlike = core.rstrip().endswith('?') or bool(INTERROG.match(core)) or has_qp or bool(re.match(r'(?i)^lc ?\d+', core))
    if b['t'] == 'h':
        if BOILER.match(core) or BOILER.match(raw):
            return None
        if SUBHEAD.match(core) and not core.endswith('?'):
            return None
        if b.get('pdf') and TOC_LINE.search(raw):
            return None
        if re.match(r'(?i)^(chapter|part|section|module|unit)\s+\w+', core) or re.match(r'(?i)^chapter\b', raw):
            return None
        if not re.search(r'[A-Za-z]{2}', core):
            return None
        return core, qlike
    # paragraph
    if len(core) > 320:
        return None
    if re.match(r'(?i)^que?s?(tion)?\s*\d*\s*[:.]', raw) or re.match(r'(?i)^N?Q\s*\d*\s*[:.]', raw) or re.match(r'(?i)^Q\d+[\s.:]', raw):
        return core, True
    if core.endswith('?') and len(core) < 260 and (numbered or b.get('bold') or INTERROG.match(core)) and not b.get('list'):
        return core, True
    if numbered and STRICT_INTERROG.match(core) and len(core) < 260 and not b.get('list'):
        return core, True
    if b.get('bold') and (core.endswith('?') or STRICT_INTERROG.match(core)) and len(core) < 220:
        return core, True
    return None


ANS_LINE = re.compile(r'(?i)^\s*(ans(wer)?|model answer|solution)\s*[:.\-]*\s*$')
ANS_PREFIX = re.compile(r'^\s*(?:(?:[Aa]ns(?:wer)?|A)\s*[:.\-]+\s*|Answer\s+(?=[A-Z]))')


def extract_entries(blocks, src_label, src_idx, default_topic):
    entries = []
    cur = None
    section = ''
    section_lvl = 9
    chapter = ''

    def close():
        nonlocal cur
        if cur is not None:
            entries.append(cur)
        cur = None

    for b in blocks:
        q = question_of(b)
        if q and not q[1] and cur is not None and cur['qlike'] and b['t'] == 'h' and b.get('lvl', 0) >= 2 \
                and len(q[0].split()) <= 8:
            # a plain sub-heading under a question belongs to that question's answer
            cur['blocks'].append({'t': 'sub', 'text': q[0]})
            continue
        if q and b.get('qline') and cur is not None and cur.get('pdf_l1'):
            cur['blocks'].append({'t': 'sub', 'text': q[0]})
            continue
        if q:
            title, qlike = q
            if b['t'] == 'h' and b.get('lvl', 0) and b.get('lvl', 0) <= section_lvl:
                section, section_lvl = '', 9
            if cur is not None and not body_len(cur['blocks']):
                # previous "entry" had no body: it was a section heading
                if not cur['qlike'] or cur['level'] == 1:
                    section, section_lvl = cur['q'], cur['level'] or 1
                cur = None
            close()
            cur = {'q': title, 'qlike': qlike, 'blocks': [], 'section': section, 'chapter': chapter,
                   'src': src_idx, 'level': b.get('lvl', 0) if b['t'] == 'h' else 3, 'default': default_topic,
                   'pdf_l1': bool(b.get('pdf') and b.get('lvl') == 1)}
            continue
        if b['t'] == 'h':
            txt = b['text'].strip()
            core = clean_q(txt)
            if cur is not None and (SUBHEAD.match(core) or (cur['level'] and b.get('lvl', 0) > cur['level'] and not BOILER.match(core))):
                cur['blocks'].append({'t': 'sub', 'text': core})
                continue
            close()
            if not BOILER.match(core) and not TOC_LINE.search(txt):
                section, section_lvl = core, b.get('lvl', 1) or 1
                if b.get('lvl', 0) <= 1:
                    chapter = core
            continue
        if cur is None:
            continue
        if b['t'] == 'label':
            cur['blocks'].append({'t': 'sub', 'text': b['text'].title()})
            continue
        if b['t'] == 'p':
            if ANS_LINE.match(b['text']):
                continue
            if TOC_LINE.search(b['text']) and len(b['text']) < 200:
                continue
        cur['blocks'].append(b)
    close()
    out = []
    for e in entries:
        bl = e['blocks']
        if bl and bl[0]['t'] == 'p':
            bl[0] = dict(bl[0], text=ANS_PREFIX.sub('', bl[0]['text']))
        if body_len(bl) < 25:
            continue
        out.append(e)
    return out


def body_len(blocks):
    n = 0
    for b in blocks:
        if b['t'] in ('p',):
            n += len(b['text'].strip())
        elif b['t'] == 'code':
            n += len(b['text']) + 40
        elif b['t'] == 'table':
            n += 60
        elif b['t'] == 'img':
            n += 60
    return n


# ----------------------------------------------------------------------------- dedupe

STOP = set('''a an the of in on to for and or is are was be by with as at it its this that these those what why how when which who
do does did you your can could would should will please explain describe define tell me about give example examples using use used java
write program code simple brief detail details between vs versus also there their them we i our concept concepts mean means meaning
purpose role work works working internally internal into from any some all difference differences different
implement implementation design create build solve leetcode problem question programmatically'''.split())


def norm_tokens(q):
    t = re.sub(r'(?i)^lc ?\d+\s*:?\s*', '', q.lower())
    t = re.sub(r'@(\w+)', r' at\1 ', t)
    t = re.sub(r'[^a-z0-9+#]+', ' ', t)
    toks = [w for w in t.split() if w not in STOP and len(w) > 1]
    # light stemming
    out = []
    for w in toks:
        for suf in ('ing', 'es', 's'):
            if len(w) > 4 and w.endswith(suf):
                w = w[:-len(suf)]
                break
        out.append(w)
    return out


def compatible(si, sj):
    """Two questions can merge only if at most one side has extra words (or the extras are spelling variants)."""
    a, b = si - sj, sj - si
    if a and b:
        if len(a) == 1 and len(b) == 1:
            x, y = next(iter(a)), next(iter(b))
            if x in ('un' + y, 'non' + y, 'in' + y, 'im' + y) or y in ('un' + x, 'non' + x, 'in' + x, 'im' + x):
                return False
            return SequenceMatcher(None, x, y).ratio() >= 0.8 or x.startswith(y) or y.startswith(x)
        return False
    return True


def is_diff(q):
    return bool(re.search(r'(?i)differen|\bvs\.?\b|versus|compare|comparison', q))


# questions that stay on their own although another one is close: they are on the site, and people may have marked them
KEEP_APART = {'Explain the difference between Docker container and Docker image.'}


def lc_number(q):
    m = re.match(r'(?i)lc ?(\d+)', q)
    return m and m.group(1)


def dedupe(entries):
    n = len(entries)
    toks = [norm_tokens(e['q']) for e in entries]
    keys = [' '.join(t) for t in toks]
    parent = list(range(n))
    number = [lc_number(e['q']) for e in entries]     # of the group whose root it is

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb and not (number[ra] and number[rb] and number[ra] != number[rb]):   # LC 21 is not LC 23
            parent[max(ra, rb)] = min(ra, rb)
            number[min(ra, rb)] = number[ra] or number[rb]

    df = Counter()
    for t in toks:
        df.update(set(t))
    inv = defaultdict(list)
    for i, t in enumerate(toks):
        # index by the two rarest tokens
        for w in sorted(dict.fromkeys(t), key=lambda w: df[w])[:2]:   # not set(t): its order changes on every run
            inv[w].append(i)
    exact = {}
    for i, k in enumerate(keys):
        if not k:
            continue
        kk = (k, is_diff(entries[i]['q']), entries[i]['topic'] == 'behavioral')
        if kk in exact:
            union(exact[kk], i)
        else:
            exact[kk] = i
    for w, ids in inv.items():
        if len(ids) > 400:
            continue
        for x in range(len(ids)):
            i = ids[x]
            si = set(toks[i])
            if not si:
                continue
            for y in range(x + 1, len(ids)):
                j = ids[y]
                if find(i) == find(j) or (entries[i]['q'] in KEEP_APART) != (entries[j]['q'] in KEEP_APART):
                    continue
                sj = set(toks[j])
                if not sj or is_diff(entries[i]['q']) != is_diff(entries[j]['q']):
                    continue
                if not compatible(si, sj):
                    continue
                a, b = si - sj, sj - si
                inter = len(si & sj) + (1 if a and b else 0)
                union_n = len(si | sj) - (1 if a and b else 0)
                if inter / union_n >= 0.75 and min(len(si), len(sj)) >= 2:
                    union(i, j)
    groups = defaultdict(list)
    for i in range(n):
        groups[find(i)].append(i)
    return list(groups.values())


def answer_words(blocks):
    words = []
    for b in blocks:
        if b['t'] in ('p', 'code', 'sub'):
            words += re.findall(r'[a-z0-9]{3,}', b['text'].lower())
        elif b['t'] == 'table':
            for r in b['rows']:
                for c in r:
                    words += re.findall(r'[a-z0-9]{3,}', c.lower())
    return words


def quality(e):
    bl = e['blocks']
    s = min(body_len(bl), 6000)
    s += 600 * any(b['t'] == 'code' for b in bl)
    s += 300 * any(b['t'] == 'table' for b in bl)
    s += 200 * any(b['t'] == 'img' for b in bl)
    s += 150 * e['qlike']
    return s


# ----------------------------------------------------------------------------- rendering

FMT = HtmlFormatter(nowrap=True)


def guess_lang(code):
    c = code.strip()
    if re.search(r'(?im)^\s*(select|insert|update|delete|create table|with\s+\w+\s+as|alter table)\b', c) and not re.search(r';\s*\n\s*(public|private|class)\b', c):
        if not re.search(r'\b(public|class|void|import java)\b', c):
            return 'sql'
    if re.match(r'(?s)^\s*<(\?xml|dependency|project|beans|bean|plugin|configuration|web-app|groupId)', c):
        return 'xml'
    if re.search(r'(?m)^\s*(git|docker|kubectl|aws|mvn|npm|npx|curl|helm|cd|ls|sudo|yarn)\s', c) and not re.search(r'[{};]\s*$', c, re.M):
        return 'bash'
    if re.match(r'(?m)^(FROM|RUN|COPY|CMD|ENTRYPOINT|WORKDIR|EXPOSE|ARG|ENV)\s', c):
        return 'docker'
    if re.search(r'(?m)^\s*(apiVersion|kind|metadata|spec|services|version):', c):
        return 'yaml'
    if re.search(r'(?m)^\s*[\w.\-]+\s*=\s*.+$', c) and all(re.match(r'^\s*([\w.\-\[\]]+\s*[=:].*|#.*|)$', l) for l in c.split('\n')):
        return 'properties'
    if re.search(r'(?m)^\s*[\w\-]+:\s*$', c) and re.search(r'(?m)^\s{2,}[\w\-]+:', c) and not re.search(r'[;{}]', c):
        return 'yaml'
    if re.search(r'\b(const|let|function|=>|useState|useEffect|import React|export default|document\.|console\.log)\b', c) and not re.search(r'\b(public|private|System\.out)\b', c):
        return 'jsx' if re.search(r'<[A-Z]\w*|return \(|<div', c) else 'javascript'
    if re.match(r'(?s)^\s*[\[{]\s*"', c):
        return 'json'
    if re.search(r'\b(def |print\(|import \w+$|self\.)', c) and not re.search(r'[;{}]', c):
        return 'python'
    return 'java'


LEXERS = {}


def render_code(code, lang=None):
    code = re.sub(r'(?<![\w/*])\*\*(?=[A-Za-z(`])([^*\n]+?)(?<=\S)\*\*(?![\w/*])', r'\1', code)
    code = re.sub(r'^\s*`{3,}\w*\s*$', '', code, flags=re.M).strip('\n')
    lang = lang or guess_lang(code)
    try:
        lx = LEXERS.get(lang) or get_lexer_by_name(lang)
    except Exception:
        lang, lx = 'text', get_lexer_by_name('text')
    LEXERS[lang] = lx
    body = highlight(code.rstrip('\n'), lx, FMT)
    return f'<div class="code"><div class="code-bar"><span>{lang}</span><button class="copy" type="button">Copy</button></div><pre class="hl"><code>{body}</code></pre></div>'


def clean_md(text):
    """Drop markdown leftovers that should not be shown as characters."""
    t = text
    t = re.sub(r'^\s*#{1,6}\s+', '', t)                 # "### Heading"
    t = re.sub(r'^\s*>\s+', '', t)                      # "> quote"
    t = re.sub(r'^\s*`{3,}\w*\s*|\s*`{3,}\s*$', '', t)      # stray code fences
    t = re.sub(r'(?<![\w*])\*{3}(?=\S)(.+?)(?<=\S)\*{3}(?![\w*])', r'**\1**', t)
    return t


def inline(text):
    t = html.escape(clean_md(text), quote=False)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'(?<![\w/*])\*\*(?=\S)([^*]+?)(?<=\S)\*\*(?![\w/*])', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w/*])\*(?=[^\s*])([^*\n]+?)(?<=[^\s*])\*(?![\w/*])', r'<em>\1</em>', t)
    t = re.sub(r'(?<![/\w*])\*\*(?![/*])|(?<![/*])\*\*(?![\w/*"])', '', t)   # unpaired ** left over
    t = re.sub(r'^\*\s+', '', t)
    t = re.sub(r'^((?:Interview (?:answer|opener|line)|Model answer|Explain in interview|Key nuance|Watch out|Problem|Definition|Purpose|'
               r'Flow|Trade-off|Example|Decision|Why|Note|Important|Distinguish|Result|Context|Constraint|Verification|Tip|Answer|'
               r'Follow-up|Scenario|Root cause|Fix|Symptom|Pitfall|Production tip|Senior tip|Best practice)\s*:)', r'<strong>\1</strong>', t)
    return t


ARROWS = re.compile(r'\s*(?:→|->|⇒|=>|⟶|➜|➔)\s*')


def flow_html(text):
    parts = [p.strip() for p in ARROWS.split(text) if p.strip()]
    if not (3 <= len(parts) <= 9) or any(len(p) > 45 for p in parts):
        return None
    return '<div class="flow">' + '<span class="arr">→</span>'.join(f'<span class="node">{inline(p)}</span>' for p in parts) + '</div>'


def render_blocks(blocks):
    out = []
    lst = []
    seen_img = set()

    def flush_list():
        if lst:
            out.append('<ul>' + ''.join(f'<li>{x}</li>' for x in lst) + '</ul>')
            lst.clear()

    for b in blocks:
        t = b['t']
        if t == 'p':
            text = b['text'].strip()
            if re.fullmatch(r'`{3,}\w*|[-*_=]{3,}|#+', text):
                continue
            hm = re.match(r'^#{1,6}\s+(.+)$', text)
            if hm:
                flush_list()
                out.append(f'<h4>{inline(hm.group(1))}</h4>')
                continue
            m = re.match(r'^(?:[-•●▪◦]|\*(?!\*)|o\s)\s*(.+)$', text)
            if b.get('list') or m:
                lst.append(inline(m.group(1) if m else text))
                continue
            flush_list()
            f = flow_html(text) if len(ARROWS.findall(text)) >= 2 and len(text) < 260 else None
            if f:
                out.append(f)
            elif b.get('callout'):
                out.append(f'<p class="callout">{inline(text)}</p>')
            else:
                out.append(f'<p>{inline(text)}</p>')
        elif t == 'sub':
            flush_list()
            out.append(f'<h4>{inline(b["text"])}</h4>')
        elif t == 'code':
            flush_list()
            out.append(render_code(b['text'], b.get('lang')))
        elif t == 'table':
            flush_list()
            rows = b['rows']
            ncol = max(len(r) for r in rows)
            rows = [r + [''] * (ncol - len(r)) for r in rows]
            head, body = rows[0], rows[1:]
            h = '<div class="tbl"><table><thead><tr>' + ''.join(f'<th>{cell_html(c)}</th>' for c in head) + '</tr></thead><tbody>'
            h += ''.join('<tr>' + ''.join(f'<td>{cell_html(c)}</td>' for c in r) + '</tr>' for r in body)
            out.append(h + '</tbody></table></div>')
        elif t == 'img':
            flush_list()
            if b['src'] in seen_img:
                continue
            seen_img.add(b['src'])
            cap = b.get('cap')
            alt = html.escape(cap or 'Diagram from notes', quote=True)
            fc = f'<figcaption>{html.escape(cap)}</figcaption>' if cap else ''
            out.append(f'<figure><img loading="lazy" src="{b["src"]}" alt="{alt}">{fc}</figure>')
    flush_list()
    return '\n'.join(out)


def cell_html(c):
    lines = [l for l in c.split('\n') if l.strip()]
    if len(lines) > 2 and sum(readers.is_code_line(l) for l in lines) / len(lines) > 0.5:
        return f'<pre class="cell-code">{html.escape(c)}</pre>'
    return '<br>'.join(inline(l) for l in lines)


def plain(blocks, limit=600):
    parts = []
    n = 0
    for b in blocks:
        if b['t'] == 'p':
            parts.append(b['text'])
        elif b['t'] == 'table':
            parts.append(' '.join(' '.join(r) for r in b['rows'][:4]))
        elif b['t'] == 'sub':
            parts.append(b['text'])
        n = sum(len(p) for p in parts)
        if n > limit:
            break
    s = re.sub(r'\s+', ' ', ' '.join(parts)).strip()
    return s[:limit]


# ----------------------------------------------------------------------------- scenarios + animations

ANIM_RULES = [
    (r'(?i)^(how (does )?(a )?hashmap work|how hashmap works|internal work\w* of (a )?hashmap|hashmap internal|working of hashmap|explain hashmap internal)', 'hashmap'),
    (r'(?i)concurrent ?hash ?map.*(work|internal)|how .*concurrent ?hash ?map', 'concurrenthashmap'),
    (r'(?i)^(?!.*linked).*(hashset.*(work|internal)|internal.*hashset)', 'hashset'),
    (r'(?i)bean.{0,12}life ?cycle|life ?cycle of (a )?(spring )?bean', 'beanlifecycle'),
    (r'(?i)spring ?boot.*(life ?cycle|start ?up|startup|internally work|how .*work)|springapplication\.run|spring life ?cycle', 'springboot'),
    (r'(?i)^(?!.*struts).*(dispatcher ?servlet|spring mvc.*(flow|work|life ?cycle)|request (flow|life ?cycle))', 'springmvc'),
    (r'(?i)kafka.*(architecture|components?|how .*work|internal)|^what is (apache )?kafka\??$|explain kafka', 'kafka'),
    (r'(?i)jvm architecture|java architecture|architecture of (the )?jvm|how (does )?(the )?jvm work|explain (the )?jvm\b|classloader subsystem', 'jvm'),
    (r'(?i)circuit ?breaker', 'circuitbreaker'),
    (r'(?i)^what is jvm|jvm memory areas|memory areas .*jvm|jdk versus jre versus jvm', 'jvm'),
    (r'(?i)hashmap (handle|before and after|collision)|hashmap.*java 8 changes', 'hashmap'),
    (r'(?i)concurrent ?hash ?map (is )?thread safe|^what is concurrent ?hash ?map', 'concurrenthashmap'),
]


def anim_for(title):
    for rx, aid in ANIM_RULES:
        if re.search(rx, title):
            return aid
    return None


def md_to_blocks(md):
    blocks = []
    lines = md.strip('\n').split('\n')
    i = 0
    para = []

    def flush():
        if para:
            blocks.append({'t': 'p', 'text': ' '.join(para), 'list': False, 'bold': False})
            para.clear()

    while i < len(lines):
        l = lines[i]
        s = l.strip()
        if s.startswith('```'):
            flush()
            j = i + 1
            buf = []
            while j < len(lines) and not lines[j].strip().startswith('```'):
                buf.append(lines[j])
                j += 1
            blocks.append({'t': 'code', 'text': '\n'.join(buf), 'lang': s[3:].strip() or None})
            i = j + 1
            continue
        if not s:
            flush()
        elif s.startswith('### '):
            flush()
            blocks.append({'t': 'sub', 'text': s[4:]})
        elif s.startswith('|'):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-{2,}:?', c) for c in cells if c):
                    rows.append(cells)
                i += 1
            blocks.append({'t': 'table', 'rows': rows})
            continue
        elif re.fullmatch(r'!\[[^\]]*\]\([^)]+\)', s):
            flush()
            cap, src = re.fullmatch(r'!\[([^\]]*)\]\(([^)]+)\)', s).groups()
            src = BOOK_FIGS.get(src[5:], '') if src.startswith('book:') else src
            if src:
                blocks.append({'t': 'img', 'src': src, 'cap': cap})
        elif s.startswith('- '):
            flush()
            blocks.append({'t': 'p', 'text': s[2:], 'list': True, 'bold': False})
        elif re.match(r'^\d+\. ', s):
            flush()
            blocks.append({'t': 'p', 'text': s, 'list': False, 'bold': False})
        elif s.startswith('> '):
            flush()
            blocks.append({'t': 'p', 'text': s[2:], 'list': False, 'bold': False, 'callout': True})
        else:
            para.append(s)
        i += 1
    flush()
    return blocks


# Diagrams taken from the System Design Interview PDF in the notes folder: name -> (page, image xref)
BOOK_PDF = 'System Design Interview by Alex Xu.pdf'
BOOK_FIG_REFS = {
    'scale': (31, 250), 'ratelimiter': (65, 455), 'hashring': (77, 536), 'kvread': (106, 736),
    'snowflake': (115, 794), 'urlredirect': (129, 884), 'crawler': (136, 922), 'notify': (163, 1100),
    'feedpublish': (171, 1147), 'feedread': (174, 1167), 'chat': (186, 1243), 'trie': (210, 1398),
    'videoupload': (224, 1491), 'drive': (253, 1690),
}
BOOK_FIGS = {}


def extract_book_figs():
    path = os.path.join(NOTES, BOOK_PDF)
    try:
        import pymupdf
    except ImportError:
        print('pymupdf not installed (pip install pymupdf): system design diagrams skipped')
        return
    if not os.path.exists(path):
        print('missing', BOOK_PDF)
        return
    doc = pymupdf.open(path)
    for name, (page, xref) in BOOK_FIG_REFS.items():
        pix = pymupdf.Pixmap(doc, xref)
        if pix.n - pix.alpha > 3:
            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        src = readers.save_web_image(pix.tobytes('png'), IMG, 'sd-' + name)
        if src:
            BOOK_FIGS[name] = src
    print('system design diagrams:', len(BOOK_FIGS))


def add_scenarios(questions, answers):
    from scenarios import SCENARIOS, EXPLAINERS
    import more_kafka, more_micro, more_security, more_streams, more_sysdesign
    extra = more_kafka.ITEMS + more_micro.ITEMS + more_security.ITEMS + more_streams.ITEMS + more_sysdesign.ITEMS
    out = []
    for n, sc in enumerate(EXPLAINERS + SCENARIOS + extra):
        blocks = md_to_blocks(sc['md'])
        hid = 'sc' + hashlib.md5(sc['q'].encode()).hexdigest()[:8]
        body = render_blocks(blocks)
        q = {'id': hid, 'q': sc['q'], 't': sc['topic'], 'k': 'q', 's': ['Scenario pack (added)'], 'm': 1,
             'c': int(any(b['t'] == 'code' for b in blocks)), 'tb': int(any(b['t'] == 'table' for b in blocks)),
             'i': int('class="flow"' in body), 'x': re.sub(r'\*\*|`', '', plain(blocks, 360)).strip(), 'sec': 'Scenario'}
        if sc['q'].startswith('Scenario'):
            q['sc'] = 1
            q['i'] = int(q['i'] or any(b['t'] == 'img' for b in blocks))
        else:
            q['s'] = ['Added explainer']
        if sc.get('anim'):
            q['an'] = sc['anim']
        answers[sc['topic']][hid] = body
        out.append(q)
    # extra DSA problems go after the ones from the notes
    import more_dsa
    for it in more_dsa.ITEMS:
        blocks = md_to_blocks(it['md'])
        hid = 'ds' + hashlib.md5(it['q'].encode()).hexdigest()[:8]
        answers[it['topic']][hid] = render_blocks(blocks)
        questions.append({'id': hid, 'q': it['q'], 't': it['topic'], 'k': 'q', 's': ['DSA problem pack (added)'], 'm': 1,
                          'c': 1, 'tb': 0, 'i': 0, 'x': re.sub(r'\*\*|`', '', plain(blocks, 360)).strip(), 'sec': 'DSA problem pack'})
    # scenarios first inside each topic
    return out + questions


def add_documents(questions, answers):
    """Questions from the documents in more_notes.py: new ones go after the other questions and before the
    short notes; for a question that is already here, the fuller answer goes on top of the old one."""
    import more_notes
    new = []
    for it in more_notes.ITEMS:
        assert not any(q['q'] == it['q'] for q in questions), 'already in the notes: ' + it['q']
        blocks = md_to_blocks(it['md'])
        hid = 'dn' + hashlib.md5(it['q'].encode()).hexdigest()[:8]
        body = render_blocks(blocks)
        answers[it['topic']][hid] = body
        new.append({'id': hid, 'q': it['q'], 't': it['topic'], 'k': 'q', 's': [it['src']], 'm': 1,
                    'c': int(any(b['t'] == 'code' for b in blocks)), 'tb': int(any(b['t'] == 'table' for b in blocks)),
                    'i': int('class="flow"' in body), 'x': re.sub(r'\*\*|`', '', plain(blocks, 360)).strip(), 'sec': it['src']})
    skipped = 0
    for it in more_notes.UPDATES:
        q = next(q for q in questions if q['q'] == it['q'])
        if q.get('ex'):          # already has a clear explanation
            skipped += 1
            continue
        blocks = md_to_blocks(it['md'])
        old = answers[q['t']][q['id']]
        answers[q['t']][q['id']] = ('<div class="explain"><div class="explain-h">Clear explanation</div>' + render_blocks(blocks) + '</div>'
                                    '\n<div class="notes-h">From your notes</div>\n' + old)
        q['ex'] = 1
        q['c'] = int(q['c'] or any(b['t'] == 'code' for b in blocks))
        q['tb'] = int(q['tb'] or any(b['t'] == 'table' for b in blocks))
        q['x'] = re.sub(r'\*\*|`', '', plain(blocks, 360)).strip()
        q['s'] = q['s'] + [it['src']]
    print(f'documents: {len(new)} new questions, {len(more_notes.UPDATES) - skipped} fuller answers, {skipped} already explained')
    main_part = [q for q in questions if q['k'] == 'q']
    return main_part + new + [q for q in questions if q['k'] != 'q']


def read_pack(name):
    """The text packs: '@group' sets the group, '? title' starts an entry, '= title' names a question that is
    already on the site, and the rest is the answer in the notes' small markdown."""
    out, group, code = [], '', False
    for line in open(os.path.join(ROOT, 'build', name), encoding='utf-8').read().split('\n'):
        code ^= line.startswith('```')       # an annotation in an example, such as @Bean, is not a group
        if line.startswith('@') and ' ' not in line and not code:
            group = line[1:]
        elif line.startswith('? '):
            out.append({'group': group, 'q': line[2:].strip(), 'to': [], 'md': []})
        elif out and line.startswith('= '):
            out[-1]['to'].append(line[2:].strip())
        elif out:
            out[-1]['md'].append(line)
    for e in out:
        e['md'] = '\n'.join(e['md'])
    return out


def pack_question(prefix, title, topic, src, blocks):
    return {'id': prefix + hashlib.md5(title.encode()).hexdigest()[:8], 'q': title, 't': topic, 'k': 'q', 's': [src], 'm': 1,
            'c': int(any(b['t'] == 'code' for b in blocks)), 'tb': int(any(b['t'] == 'table' for b in blocks)), 'i': 0,
            'x': re.sub(r'\*\*|`', '', plain(blocks, 360)).strip(), 'sec': src}


EMPS = '''
### Data used in the examples
```java
record Emp(String name, String dept, String city, int age, double salary) {}

List<Emp> emps = List.of(
        new Emp("Asha",  "IT",    "Pune",  30, 900),
        new Emp("Ravi",  "IT",    "Delhi", 41, 700),
        new Emp("Meera", "HR",    "Pune",  35, 500),
        new Emp("Karan", "HR",    "Delhi", 28, 650),
        new Emp("Zoya",  "Sales", "Pune",  45, 800));
```
'''


EMPLOYEES = '''
### Data used in the examples
Each employee has an id, a name, a department and a salary. **Try it** adds this list and the Employee class for you.

| Department | Employees and salaries |
| IT | Asha 95000, Ravi 70000, Meera 95000, Karan 60000, Zoya 82000, Arjun 48000 |
| HR | Neha 50000, Vikram 62000, Priya 62000 |
| Sales | Rohan 78000, Sara 45000, Dev 66000 |
'''


def add_java_notes(questions, answers):
    """Java 11, 17 and 21 notes (jv holds the versions a question belongs to) and the stream operations."""
    taken = {q['q'] for q in questions}
    new = []
    for e in read_pack('java_versions.txt') + read_pack('stream_operations.txt'):
        assert e['q'] not in taken, 'already in the notes: ' + e['q']
        blocks = md_to_blocks(e['md'] + (EMPS if 'emps.' in e['md'] else ''))
        version = int(e['group']) if e['group'].isdigit() else 0
        q = pack_question('jn', e['q'], 'modern-java' if version else 'java8',
                          f'Java {version} interview notes' if version else 'Stream operations explained', blocks)
        if version:
            q['jv'] = [version]
        answers[q['t']][q['id']] = render_blocks(blocks)
        new.append(q)
    for q in questions:      # notes that were already here and name a version
        if q['t'] == 'modern-java':
            v = [n for n in (11, 17, 21) if re.search(rf'(Java|JDK|final in Java) ?{n}\b|/{n}\b', q['q'])]
            if v:
                q['jv'] = v
    print(f'java notes: {len(new)} added')
    return new + questions


def add_differences(questions, answers):
    """Comparison tables. A table goes on top of the questions it names, or becomes a new question.
    df marks the one question per comparison that the Differences page lists, and holds its short name."""
    new, named, hits = [], set(), 0
    for e in read_pack('differences_java.txt') + read_pack('differences_other.txt'):
        blocks = md_to_blocks(e['md'])
        tables = [b for b in blocks if b['t'] == 'table']
        assert tables and all(len({len(r) for r in b['rows']}) == 1 for b in tables), 'bad table: ' + e['q']
        body = render_blocks(blocks)
        found = []
        for t in e['to']:
            m = [q for q in questions if (q['q'].startswith(t[:-3]) if t.endswith('...') else q['q'] == t)]
            if not m:
                print('  no such question:', t)
            found += m
        if not found:
            assert not any(q['q'] == e['q'] for q in questions), 'already in the notes: ' + e['q']
            q = pack_question('df', e['q'], e['group'], 'Comparison tables', blocks)
            answers[q['t']][q['id']] = body
            q['df'] = e['q']
            new.append(q)
        for n, q in enumerate(found):
            assert q['id'] not in named, 'named twice: ' + q['q']
            named.add(q['id'])
            old = answers[q['t']][q['id']]
            mid = '' if old.startswith('<div class="explain">') else '\n<div class="notes-h">From your notes</div>\n'
            answers[q['t']][q['id']] = (f'<div class="explain compare"><div class="explain-h">{html.escape(e["q"])}</div>{body}</div>' + mid + old)
            q['tb'] = 1
            if n == 0:
                q['df'] = e['q']
            hits += 1
    print(f'differences: {len(new)} new questions, {hits} questions got a table')
    main_part = [q for q in questions if q['k'] == 'q']
    return main_part + new + [q for q in questions if q['k'] != 'q']


def add_practice(questions, answers, pack, prefix, topic, src):
    """A question bank with its own page: no holds the question's number and g its group or level (from 1)."""
    new, taken = [], {q['q'] for q in questions}
    for n, e in enumerate(read_pack(pack), 1):
        code = '\n'.join(re.findall(r'```java\n(.*?)```', e['md'], re.S))
        blocks = md_to_blocks(e['md'])
        q = pack_question(prefix, e['q'], topic, src, blocks)
        q['no'], q['g'] = n, int(e['group'])
        if e['q'].startswith('Scenario:'):
            q['sc'] = 1
        if topic != 'programming':
            assert e['q'] not in taken, 'already in the notes: ' + e['q']
        answers[topic][q['id']] = render_blocks(blocks + (md_to_blocks(EMPLOYEES) if 'employees.stream' in code else []))
        new.append(q)
    assert len({q['id'] for q in new}) == len(new)
    print(f'{topic}: {len(new)} added')
    return new + questions


def add_explanations(questions, answers):
    """Attach a clear, interview-ready explanation on top of matching questions
    (your own notes stay underneath). Entries that match nothing become new questions."""
    import explain_core, explain_kafka, explain_micro
    entries = explain_core.ENTRIES + explain_kafka.ENTRIES + explain_micro.ENTRIES
    norm = lambda x: re.sub(r'[^a-z0-9]+', ' ', x.lower()).strip()

    def same(a, b):
        if a == b:
            return True
        short, long_ = sorted((a, b), key=len)
        return len(short) >= 40 and long_.startswith(short)

    added, hits = [], 0
    for e in entries:
        keys = [norm(k) for k in [e['q']] + e.get('aka', [])]
        blocks = md_to_blocks(e['md'])
        body = render_blocks(blocks)
        box = '<div class="explain"><div class="explain-h">Clear explanation</div>' + body + '</div>'
        targets = [q for q in questions if not q.get('sc') and q['k'] == 'q' and any(same(norm(q['q']), k) for k in keys)]
        if not targets:
            hid = 'ex' + hashlib.md5(e['q'].encode()).hexdigest()[:8]
            targets = [{'id': hid, 'q': e['q'], 't': e['topic'], 'k': 'q', 's': ['Interview essentials (added)'], 'm': 1,
                        'c': 0, 'tb': 0, 'i': 0, 'x': '', 'sec': 'Interview essentials'}]
            answers[e['topic']][hid] = ''
            added.append(targets[0])
        for q in targets:
            if q.get('ex'):
                continue
            old = answers[q['t']].get(q['id'], '')
            answers[q['t']][q['id']] = box + ('\n<div class="notes-h">From your notes</div>\n' + old if old.strip() else '')
            q['ex'] = 1
            q['c'] = int(q['c'] or any(b['t'] == 'code' for b in blocks))
            q['tb'] = int(q['tb'] or any(b['t'] == 'table' for b in blocks))
            q['x'] = plain(blocks, 360)
            if e.get('anim'):
                q['an'] = e['anim']
            hits += 1
    print(f'explanations: {len(entries)} written, {hits} questions explained, {len(added)} added as new')
    return added + questions


def add_animations(questions, answers):
    used = Counter()
    for q in questions:
        aid = q.get('an') or anim_for(q['q'])
        if not aid:
            continue
        q['an'] = aid
        q['i'] = 1
        used[aid] += 1
        answers[q['t']][q['id']] = f'<div class="anim" data-anim="{aid}"></div>\n' + answers[q['t']][q['id']]
    print('animations attached:', dict(used))

# ----------------------------------------------------------------------------- main

def main():
    if os.path.isdir(IMG):
        shutil.rmtree(IMG)
    if os.path.isdir(DATA):
        shutil.rmtree(DATA)
    os.makedirs(IMG)
    for f in os.listdir(os.path.join(ROOT, 'build', 'pictures')):     # pictures named in the question packs
        shutil.copy(os.path.join(ROOT, 'build', 'pictures', f), IMG)
    os.makedirs(DATA)

    all_entries = []
    src_stats = []
    for idx, (fn, label, default, rng) in enumerate(SOURCES):
        path = os.path.join(NOTES, fn)
        if not os.path.exists(path):
            print('missing', fn)
            src_stats.append({'label': label, 'file': fn, 'found': 0})
            continue
        if fn.endswith('.docx'):
            blocks = readers.DocxReader(path, IMG, 'img/').read()
        else:
            blocks = readers.pdf_blocks(path, *(rng or (None, None)), page_titles='Handwritten' in fn)
        ents = extract_entries(blocks, label, idx, default)
        for e in ents:
            e['topic'] = classify(e['q'], e['section'], e['chapter'], default, plain(e['blocks'], 300))
        all_entries.extend(ents)
        src_stats.append({'label': label, 'file': fn, 'found': len(ents)})
        print(f'{len(ents):5d}  {label}')

    groups = dedupe(all_entries)
    print('entries', len(all_entries), 'unique', len(groups))
    if os.environ.get('NOTES_DEBUG'):
        with open(os.path.join(os.path.dirname(__file__), 'groups_debug.txt'), 'w', encoding='utf-8') as f:
            for g in sorted(groups, key=len, reverse=True):
                if len(g) > 1:
                    f.write(' || '.join(all_entries[i]['q'][:90] for i in g) + '\n')

    questions = []
    answers = defaultdict(dict)
    for g in groups:
        members = sorted((all_entries[i] for i in g), key=quality, reverse=True)
        primary = members[0]
        # topic by majority vote weighted by quality
        votes = Counter()
        for m in members:
            votes[m['topic']] += 1 + quality(m) / 2000
        topic = votes.most_common(1)[0][0]
        kept = [primary]
        kept_words = [set(answer_words(primary['blocks']))]
        for m in members[1:]:
            w = set(answer_words(m['blocks']))
            if not w:
                continue
            dup = False
            for kw in kept_words:
                inter = len(w & kw)
                if inter / max(1, len(w)) >= 0.7:
                    dup = True
                    break
            if not dup and len(kept) < 4:
                kept.append(m)
                kept_words.append(w)
        # choose the best title: a question-like one, prefer ending with '?'
        titles = sorted(members, key=lambda m: (m['q'].endswith('?'), m['qlike'], -abs(len(m['q']) - 90)), reverse=True)
        title = titles[0]['q']
        hid = hashlib.md5((topic + title).encode()).hexdigest()[:10]
        parts = [render_blocks(primary['blocks'])]
        for m in kept[1:]:
            parts.append(f'<details class="more"><summary>More from notes: {html.escape(SOURCES[m["src"]][1])}</summary>'
                         f'{render_blocks(m["blocks"])}</details>')
        body = '\n'.join(parts)
        allb = [b for m in kept for b in m['blocks']]
        srcs = sorted({SOURCES[m['src']][1] for m in members})
        questions.append({
            'id': hid, 'q': title, 't': topic, 'k': 'q' if any(m['qlike'] for m in members) else 'n',
            's': srcs, 'm': len(members),
            'c': int(any(b['t'] == 'code' for b in allb)), 'tb': int(any(b['t'] == 'table' for b in allb)),
            'i': int(any(b['t'] == 'img' for b in allb) or 'class="flow"' in body),
            'x': plain(primary['blocks'], 360), 'sec': primary['section'][:80],
            'o': (primary['src'], all_entries.index(primary) if False else 0),
        })
        answers[topic][hid] = body

    # order questions inside a topic: questions first, by source order then position
    order = {id(e): n for n, e in enumerate(all_entries)}
    qpos = {}
    for g in groups:
        members = [all_entries[i] for i in g]
        best = min(order[id(m)] for m in members)
        for q in questions:
            pass
    # simpler: keep stable order of group creation (by first index)
    first_idx = {}
    for g in groups:
        first_idx[tuple(sorted(g))] = min(g)
    for q, g in zip(questions, groups):
        q['o'] = min(g)
    questions.sort(key=lambda q: (q['k'] != 'q', q['o']))
    for q in questions:
        del q['o']
    extract_book_figs()
    questions = add_scenarios(questions, answers)
    questions = add_explanations(questions, answers)
    questions = add_documents(questions, answers)
    questions = add_java_notes(questions, answers)
    questions = add_differences(questions, answers)
    questions = add_practice(questions, answers, 'programming_practice.txt', 'pp', 'programming', 'Java 8 Stream API question bank')
    questions = add_practice(questions, answers, 'executor_framework.txt', 'xf', 'executors', 'Executor framework question bank')
    questions = add_practice(questions, answers, 'advanced_questions.txt', 'av', 'advanced', 'Advanced question bank')
    questions = add_practice(questions, answers, 'project_answers.txt', 'pa', 'project-answers', 'Project interview answers')
    questions = add_practice(questions, answers, 'hibernate_struts.txt', 'hs', 'hibernate-struts', 'Hibernate and Struts bank')
    add_animations(questions, answers)

    import more_notes
    src_stats += [{'label': label, 'file': '', 'found': n} for label, n in more_notes.SOURCES]
    raw = len(all_entries) + sum(n for _, n in more_notes.SOURCES)

    # visual notes
    vis = []
    vdir = os.path.join(NOTES, 'Images')
    seen = set()
    if os.path.isdir(vdir):
        for f in sorted(os.listdir(vdir)):
            stem = re.sub(r' \(\d\)$', '', os.path.splitext(f)[0])
            if not f.lower().endswith('.png') or stem in seen or stem not in VISUALS:
                continue
            seen.add(stem)
            data = open(os.path.join(vdir, f), 'rb').read()
            src = readers.save_web_image(data, IMG, 'v-' + stem[:8])
            title, topic = VISUALS[stem]
            vis.append({'src': src, 'title': title, 't': topic})

    for name, title in (('executor-workflow', 'Java ExecutorService workflow'), ('executor-pool-types', 'ExecutorService: the five thread pool types')):
        vis.append({'src': f'img/{name}.jpg', 'title': title, 't': 'executors'})

    # the site is public: the sample introduction keeps its text without the real name and employers
    def public(s):
        hits = 0
        for old, new in ((r'I am [A-Z]\w+ [A-Z]\w+, a Java', 'I am [your name], a Java'), (r'At [A-Z][\w ]+, my work', 'In my recent role, my work'),
                         (r'I worked with [A-Z][\w ]+ on enterprise', 'I worked on enterprise')):
            s, n = re.subn(old, new, s)
            hits += n
        return s, hits
    intro = next(q for q in questions if q['q'] == 'Introducing yourself for a senior Java or lead role')
    intro['x'] = public(intro['x'])[0]
    answers[intro['t']][intro['id']], hits = public(answers[intro['t']][intro['id']])
    assert hits == 3, 'the introduction has changed: check it for private names'

    topic_counts = Counter(q['t'] for q in questions)
    topics = [{'slug': t['slug'], 'name': t['name'], 'icon': t['icon'], 'n': topic_counts.get(t['slug'], 0), 'desc': t['desc']}
              for t in TOPICS if topic_counts.get(t['slug'], 0)]
    stats = {
        'raw': raw, 'unique': len(questions), 'merged': raw - len(questions),
        'code': sum(q['c'] for q in questions), 'tables': sum(q['tb'] for q in questions),
        'visual': sum(q['i'] for q in questions) + len(vis), 'sources': src_stats,
        'files': len({s[0] for s in SOURCES}) + len(more_notes.SOURCES),
        'scenarios': sum(1 for q in questions if q.get('sc')),
        'animated': sum(1 for q in questions if q.get('an')),
        'differences': sum(1 for q in questions if q.get('df')),
        'explained': sum(1 for q in questions if q.get('ex')),
    }
    with open(os.path.join(DATA, 'index.js'), 'w', encoding='utf-8') as f:
        f.write('window.NOTES_INDEX=')
        json.dump({'topics': topics, 'questions': questions, 'visuals': vis, 'stats': stats}, f, ensure_ascii=False, separators=(',', ':'))
        f.write(';')
    for slug, amap in answers.items():
        with open(os.path.join(DATA, f'a-{slug}.js'), 'w', encoding='utf-8') as f:
            f.write(f'window.NOTES_LOAD({json.dumps(slug)},')
            json.dump(amap, f, ensure_ascii=False, separators=(',', ':'))
            f.write(');')
    with open(os.path.join(ROOT, 'assets', 'pygments.css'), 'w', encoding='utf-8') as f:
        f.write(HtmlFormatter(style='github-dark').get_style_defs('.hl'))
    print('topics:', ', '.join(f"{t['slug']}={t['n']}" for t in topics))


if __name__ == '__main__':
    main()
