# puts the KR · JP · EN switch into the header of every page (12/16); run again after adding pages
# each link goes to the same page in that language; a language whose page is missing is left out
import os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LANGS = (('', 'ko', 'KR', '한국어'), ('jp/', 'ja', 'JP', '日本語'), ('en/', 'en', 'EN', 'English'))
LABEL = {'': '언어', 'jp/': '言語', 'en/': 'Language'}

def pages(d):
    base = os.path.join(ROOT, d)
    out = ['index.html'] if os.path.exists(os.path.join(base, 'index.html')) else []
    for sub in ('work', 'research'):
        if os.path.isdir(os.path.join(base, sub)):
            out += [sub + '/' + f for f in sorted(os.listdir(os.path.join(base, sub))) if f.endswith('.html')]
    return out

def switch(d, page):
    here = os.path.dirname(os.path.join(ROOT, d, page))
    parts = []
    for d2, code, short, full in LANGS:
        if not os.path.exists(os.path.join(ROOT, d2, page)):
            continue
        if d2 == d:
            parts.append(f'<span aria-current="true" lang="{code}" title="{full}">{short}</span>')
        else:
            href = os.path.relpath(os.path.join(ROOT, d2, page), here)
            parts.append(f'<a href="{href}" hreflang="{code}" lang="{code}" title="{full}">{short}</a>')
    return f'<span class="langs" role="group" aria-label="{LABEL[d]}">' + ''.join(parts) + '</span>'

n = 0
for d, *_ in LANGS:
    for page in pages(d):
        f = os.path.join(ROOT, d, page)
        s = open(f, encoding='utf-8').read()
        s = re.sub(r'<span class="langs"[^>]*>.*?</span></span>|<span class="langs"[^>]*>(?:<span[^>]*>[^<]*</span>|<a [^>]*>[^<]*</a>)*</span>', '', s)
        s, k = re.subn(r'(<div class="bar[^"]*">.*?<nav>)', lambda m: m.group(1) + switch(d, page), s, count=1, flags=re.S)
        assert k == 1, f
        open(f, 'w', encoding='utf-8').write(s); n += 1
print('switch in', n, 'pages')
