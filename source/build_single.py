"""Make self-contained copies of the v2 pages (CSS, JS and images inlined) in single/,
so a page still looks right when opened as a lone file (file pane, Finder, mail)."""
import base64, mimetypes, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'single')
PAGES = [L + p for L in ('', 'en/', 'jp/') if os.path.exists(os.path.join(ROOT, L + 'index.html'))
         for p in ['index.html'] + [d + '/' + f for d in ('research', 'work') if os.path.isdir(os.path.join(ROOT, L + d))
                                    for f in sorted(os.listdir(os.path.join(ROOT, L + d))) if f.endswith('.html')]]
FLAT = {p: p.replace('/', '-') for p in PAGES}

def data_uri(path):
    mime = mimetypes.guess_type(path)[0] or ('image/webp' if path.endswith('.webp') else 'application/octet-stream')
    return f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()

def build(page):
    base = os.path.dirname(os.path.join(ROOT, page))
    s = open(os.path.join(ROOT, page), encoding='utf-8').read()
    rel = lambda u: os.path.normpath(os.path.join(base, u))
    s = re.sub(r'<link rel="stylesheet" href="([^"]*v2\.css)">', lambda m: '<style>\n' + open(rel(m.group(1)), encoding='utf-8').read() + '</style>', s)
    s = re.sub(r'<script src="([^"]*lb\.js)"></script>', lambda m: '<script>\n' + open(rel(m.group(1)), encoding='utf-8').read() + '</script>', s)
    s = re.sub(r'((?:src|data-full)=")((?:\.\./)*img/[^"]+)"', lambda m: m.group(1) + data_uri(rel(m.group(2))) + '"', s)
    s = re.sub(r"img\.src = '((?:\.\./)*img/[^']+)'", lambda m: "img.src = '" + data_uri(rel(m.group(1))) + "'", s)
    # page links -> flat names in single/
    def link(m):
        href, frag = m.group(2), m.group(3) or ''
        target = os.path.relpath(rel(href), ROOT)
        return m.group(1) + FLAT.get(target, href) + frag + '"'
    s = re.sub(r'(href=")((?:\.\./)*[\w/-]+\.html)(#[\w-]+)?"', link, s)
    with open(os.path.join(OUT, FLAT[page]), 'w', encoding='utf-8') as f:
        f.write(s)
    return FLAT[page], len(s) // 1024

os.makedirs(OUT, exist_ok=True)
for p in PAGES:
    name, kb = build(p)
    print(f'{name:28s} {kb:6d} KB')
