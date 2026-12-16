"""Checks the exported site before it goes live (12/16; carried over from the old site's build checks).
Run by export_live.py; exits non-zero on any problem."""
import os, re, sys, html, json
from urllib.parse import urlparse, unquote

OUT = sys.argv[1]
problems = []
def bad(f, msg): problems.append(f'{os.path.relpath(f, OUT)}: {msg}')

# words and patterns that must never appear on the public site live in a local file that is never published
# (tools/content-rules.local.json); without it the word check is skipped with a warning
RULES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content-rules.local.json')
BANNED = json.load(open(RULES, encoding='utf-8'))['banned'] if os.path.exists(RULES) else []
if not BANNED:
    print('WARNING: content-rules.local.json not found, banned words not checked')
pages = []
for d, _, fs in os.walk(OUT):
    for f in fs:
        if f.endswith('.html'):
            pages.append(os.path.join(d, f))
ids = {}
for f in pages:
    s = open(f, encoding='utf-8').read()
    ids[f] = set(re.findall(r'\sid="([^"]+)"', s))
for f in pages:
    s = open(f, encoding='utf-8').read()
    text = re.sub(r'<script\b.*?</script>', '', s, flags=re.S)
    for w in BANNED:
        m = re.search(w, text)
        if m:
            bad(f, f'banned "{m.group(0)}" near: {text[max(0, m.start()-40):m.end()+40]!r}')
    if 'http-equiv="refresh"' in s:
        continue                                              # forwarding pages carry no content
    lang = re.search(r'<html lang="(\w+)"', s).group(1)
    if len(re.findall(r'<h1\b', s)) != 1:
        bad(f, f'{len(re.findall(r"<h1\\b", s))} h1')
    for m in re.finditer(r'<img\b[^>]*>', s):
        if not re.search(r'\salt="', m.group(0)):
            bad(f, 'img without alt: ' + m.group(0)[:80])
    if lang == 'ja' and '日立' in text and '日立グループ' not in text:
        bad(f, 'ja page names 日立 without 日立グループ')
    if lang == 'ja' and re.search(r'Hitachi|히타치', re.sub(r'<[^>]+>', ' ', text)):
        bad(f, 'ja page text says Hitachi/히타치 (use 日立グループ)')
    if lang != 'ko' and re.search(r'[가-힣]', re.sub(r'<[^>]+>', ' ', re.sub(r'<span class="langs".*?</span></span>', '', text, flags=re.S))) \
            and '/404.html' not in f:
        m = re.search(r'[가-힣][^<]{0,30}', re.sub(r'<[^>]+>', ' ', text))
        bad(f, f'Korean text on a {lang} page: {m.group(0)!r}')
    # internal links and anchors
    for m in re.finditer(r'(?:href|src|data-src)="([^"]+)"', s):
        u = html.unescape(m.group(1))
        if re.match(r'^(?:[a-z]+:|//)', u):
            continue
        p = urlparse(u)
        if not p.path:
            target = f
        else:
            path = unquote(p.path)
            if path.startswith('/files/') or path in ('/favicon.ico', '/favicon.svg', '/apple-touch-icon.png'):
                continue                                      # kept in the live repository
            t = os.path.join(OUT, path.lstrip('/'))
            target = os.path.join(t, 'index.html') if path.endswith('/') else t
            if not os.path.exists(target):
                bad(f, f'missing {u}'); continue
        if p.fragment and target.endswith('.html') and p.fragment not in ids.get(target, set()):
            bad(f, f'no #{p.fragment} in {u or "this page"}')
for p in problems:
    print('CHECK', p)
print(f'checked {len(pages)} pages: {len(problems)} problems')
sys.exit(1 if problems else 0)
