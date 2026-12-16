"""Build one self-contained HTML file (everything inlined) for phones/tablets,
where a file:// page cannot load its sibling files.  Output: Interview-Notes-offline.html"""
import base64, io, os, re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()

def img_uri(name, cache={}):
    if name not in cache:
        im = Image.open(os.path.join(ROOT, 'img', name)).convert('RGB')
        im.thumbnail((900, 900))
        b = io.BytesIO(); im.save(b, 'JPEG', quality=58, optimize=True, progressive=True)
        cache[name] = 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
    return cache[name]

def inline_imgs(s):
    return re.sub(r'img/([\w-]+\.jpg)', lambda m: img_uri(m.group(1)), s)

def safe(js):  # never let data close the script tag early
    return js.replace('</script', '<\\/script').replace('<!--', '<\\!--')

html = rd('index.html')
html = html.replace('<link rel="stylesheet" href="assets/style.css">', '<style>' + rd('assets/style.css') + '</style>')
html = html.replace('<link rel="stylesheet" href="assets/pygments.css">', '<style>' + rd('assets/pygments.css') + '</style>')
pre = ['window.__NOTES_PRE={};window.NOTES_LOAD=function(s,m){window.__NOTES_PRE[s]=m;};']
for f in sorted(os.listdir(os.path.join(ROOT, 'data'))):
    if f.startswith('a-'):
        pre.append(inline_imgs(rd('data/' + f)))
html = html.replace('<script src="data/index.js"></script>',
                    '<script>' + safe(inline_imgs(rd('data/index.js'))) + '</script>\n<script>' + safe('\n'.join(pre)) + '</script>')
html = html.replace('<script src="assets/anim.js"></script>', '<script>' + safe(rd('assets/anim.js')) + '</script>')
html = html.replace('<script src="assets/app.js"></script>', '<script>' + safe(rd('assets/app.js')) + '</script>')
assert 'src="assets/' not in html and 'src="data/' not in html
out = os.path.join(ROOT, 'Interview-Notes-offline.html')
open(out, 'w', encoding='utf-8').write(html)
print('wrote', out, round(os.path.getsize(out) / 1e6, 1), 'MB')
