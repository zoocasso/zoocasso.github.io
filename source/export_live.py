"""Export the v2 pages at /kr/, /en/ and /jp/ (user, 12/16: 「ja 말고 jp로, 영어는 en, 한국은 kr」).
The root / picks a language from the browser. Every older address (Korean pages at the root, /ja/…) forwards.

Writes export/ (folder/index.html at each address, root-absolute links, shared files under /assets/ and /img/),
small forwarding pages at old addresses that v2 has no page for, and routes.txt for the sitemap.
The sources stay as they are (relative links).
Not here, because the live repository already has them: /files/*.pdf, favicons, robots.txt.
Source folders: Korean pages at the v2 root, en/, jp/. A language is exported only once all its pages exist. Nothing is copied into the live repository."""
import os, re, shutil, html

ROOT = os.path.dirname(os.path.abspath(__file__))
import sys
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'export')   # e.g. python3 export_live.py ../site
BASE = 'https://zoocasso.github.io'
GOATCOUNTER = 'https://zoocasso.goatcounter.com/count'          # the live site's visit counter, so counts carry on
LANG = {   # source folder -> language facts
    '':    {'code': 'ko', 'prefix': '/kr', 'old': '',    'site': '이형주',        'locale': 'ko_KR', 'og': '/img/og-ko-v2.jpg',
            'moved_t': '이동했습니다', 'moved_h': '페이지가 이동했습니다', 'moved_a': '새 주소로 이동', 'role': '데이터 엔지니어'},
    'en/': {'code': 'en', 'prefix': '/en', 'old': '/en', 'site': 'Hyeongju Lee',  'locale': 'en_US', 'og': '/img/og-en-v2.jpg',
            'moved_t': 'Moved', 'moved_h': 'This page has moved', 'moved_a': 'Go to the new address', 'role': 'Data engineer'},
    'jp/': {'code': 'ja', 'prefix': '/jp', 'old': '/ja', 'site': 'イ・ヒョンジュ', 'locale': 'ja_JP', 'og': '/img/og-ja-v2.jpg',
            'moved_t': '移動しました', 'moved_h': 'このページは移動しました', 'moved_a': '新しいアドレスへ', 'role': 'データエンジニア'},
}
PAGES = ['index.html', 'work/hitachi.html', 'work/kisti.html', 'work/genomics.html', 'work/game-server.html',
         'research/lens-array.html', 'research/irim.html', 'research/rim.html', 'research/origin-point.html',
         'research/object-depth.html', 'research/enhancement.html', 'research/xr-headset.html']
def addr(page):   # 'work/kisti.html' -> '/work/kisti/', 'index.html' -> '/'
    return '/' if page == 'index.html' else '/' + page[:-5] + '/'

# v2 source page -> address. The four work pages keep the addresses already printed in PDFs and job-site posts;
# each language sits under its own prefix (/kr, /en, /jp).
LANGS = [d for d in LANG if all(os.path.exists(os.path.join(ROOT, d + p)) for p in PAGES)]
ROUTES = {d + p: LANG[d]['prefix'] + addr(p) for d in LANGS for p in PAGES}
ROUTES['404.html'] = '/404.html'
# old addresses with no v2 page of their own -> where they now lead (the same in every language)
OLD = {
    '/research/': '/research/lens-array/',               # the research page linked from the CV, posts and READMEs
    '/work/': '/#work',
    '/cv/': '/#history',
    '/work/wjmax/': '/work/game-server/',            # old name kept as a forwarding page on the live site since 11/30
}
MOVED = {}
for d in LANGS:
    old, new = LANG[d]['old'], LANG[d]['prefix']
    for o, n in OLD.items():                         # old pages with no v2 page of their own
        MOVED[old + o] = (new + n, d)
    if old != new:                                   # the same pages at their old prefix (Korean at the root, /ja/)
        for p in PAGES:
            if old or p != 'index.html':             # the root itself is the language chooser
                MOVED[old + addr(p)] = (new + addr(p), d)
# pages v2 had and merged since, at the old and the current prefix (12/21: the lab page became the lens-array page's four steps)
MERGED = {'/research/lab/': '/research/lens-array/'}
for d in LANGS:
    for pre in {LANG[d]['old'], LANG[d]['prefix']}:
        for o, n in MERGED.items():
            MOVED[pre + o] = (LANG[d]['prefix'] + n, d)
MOVED.pop('/', None)
ASSETS = {'v2.css': '/assets/v2.css', 'lb.js': '/assets/lb.js', 'llms.txt': '/llms.txt'}


def target(page, url):
    """A link or file reference in a source page, as it should read on the live site (None = leave it)."""
    if re.match(r'^(?:[a-z]+:|//|/|#)', url):
        m = re.match(r'^https://zoocasso\.github\.io(/files/.+\.pdf)$', url)
        return m.group(1) if m else None
    path, _, frag = url.partition('#')
    src = os.path.normpath(os.path.join(os.path.dirname(page), path)).replace(os.sep, '/')
    frag = '#' + frag if frag else ''
    if src in ROUTES:
        return ROUTES[src] + frag
    if src in ASSETS:
        return ASSETS[src]
    if src.startswith('img/'):
        return '/' + src
    raise SystemExit(f'{page}: no place for {url}')


def lang_of(page):
    return next((d for d in ('en/', 'jp/') if page.startswith(d)), '')


def head_tags(page, title, desc):
    route = ROUTES[page]
    L = LANG[lang_of(page)]
    if page == '404.html':                               # served at any missing address: names none of its own
        where = ''
    else:
        base = page[len(lang_of(page)):]
        alts = ''.join(f'<link rel="alternate" hreflang="{LANG[d]["code"]}" href="{BASE}{ROUTES[d + base]}">\n' for d in LANGS)
        alts += f'<link rel="alternate" hreflang="x-default" href="{BASE}/">\n' if len(LANGS) > 1 else ''   # the root picks a language
        where = (f'<link rel="canonical" href="{BASE}{route}">\n<meta property="og:url" content="{BASE}{route}">\n'
                 + (alts if len(LANGS) > 1 else ''))
    return (where +
            f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="{L["site"]}">\n'
            f'<meta property="og:title" content="{html.escape(title)}">\n'
            + (f'<meta property="og:description" content="{html.escape(desc)}">\n' if desc else '') +
            f'<meta property="og:image" content="{BASE}{L["og"] if os.path.exists(os.path.join(ROOT, L["og"].lstrip("/"))) else LANG[""]["og"]}">\n<meta property="og:image:width" content="1200">\n'
            f'<meta property="og:image:height" content="630">\n<meta property="og:locale" content="{L["locale"]}">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">\n<meta name="theme-color" content="#101215" media="(prefers-color-scheme: dark)">\n'
            f'<link rel="icon" href="/favicon.ico" sizes="32x32">\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
            f'<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
            f'<script data-goatcounter="{GOATCOUNTER}" async src="https://gc.zgo.at/count.js"></script>\n')  # each home page carries its own Person JSON-LD


def page_out(page):
    s = open(os.path.join(ROOT, page), encoding='utf-8').read()
    def attr(m):
        t = target(page, m.group(2))
        return m.group(1) + (t if t is not None else m.group(2)) + m.group(3)
    s = re.sub(r'((?:href|src|data-src|poster)=")([^"]+)(")', attr, s)
    # image paths written inside scripts ('../img/…' or "img/…")
    s = re.sub(r"""(['"])((?:\.\./)*img/[^'"]+)(['"])""", lambda m: m.group(1) + target(page, m.group(2)) + m.group(3), s)
    # PDFs are counted as on the live site (click names match: pdf-<file name>); every outside link already opens in a new tab in the sources
    s = re.sub(r'<a ((?:[^>]*? )?href="/files/([^"]+)\.pdf")', r'<a data-goatcounter-click="pdf-\2" \1', s)
    s = s.replace('<a href="mailto:', '<a data-goatcounter-click="email-copy" href="mailto:')   # a click copies the address (old site's event name)
    # GitHub: the profile and each repository are counted (github, github-<repo>)
    s = re.sub(r'<a ((?:[^>]*? )?href="https://github\.com/zoocasso(?:/([\w.-]+))?")',
               lambda m: f'<a data-goatcounter-click="github{"-" + m.group(2) if m.group(2) else ""}" {m.group(1)}', s)
    title = html.unescape(re.search(r'<title>(.*?)</title>', s).group(1))
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    s = s.replace('</title>\n', '</title>\n' + head_tags(page, title, html.unescape(m.group(1)) if m else ''), 1)
    route = ROUTES[page]
    dest = os.path.join(OUT, route.strip('/'), 'index.html') if route.endswith('/') else os.path.join(OUT, route.strip('/'))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='utf-8').write(s)
    return route


def moved_page(new, d=''):
    L = LANG[d]
    keep_hash = '#' not in new                           # a new address with its own #part keeps that part
    js = f'location.replace("{new}"' + (' + location.hash' if keep_hash else '') + ')'
    canon = BASE + new.split('#')[0]
    return f'''<!doctype html>
<html lang="{L['code']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{L['moved_t']}</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{canon}">
<meta http-equiv="refresh" content="0; url={new}">
<script>{js}</script>
<style>body{{margin:0;padding:48px 16px;font:16px/1.6 system-ui,sans-serif;color:#0F0F0F;background:#FFFFFF}}@media (prefers-color-scheme:dark){{body{{color:#E8EAED;background:#101215}}}}h1{{font-size:20px;margin:0 0 8px}}</style>
</head>
<body>
<h1>{L['moved_h']}</h1>
<p><a href="{new}">{L['moved_a']}</a></p>
</body>
</html>
'''


if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
routes = [page_out(p) for p in ROUTES]
for old, (new, d) in MOVED.items():
    os.makedirs(os.path.join(OUT, old.strip('/')), exist_ok=True)
    open(os.path.join(OUT, old.strip('/'), 'index.html'), 'w', encoding='utf-8').write(moved_page(new, d))
# the root: sends each visitor to their browser's language (Korean, Japanese, else English); without scripts, Korean
CHOOSER = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>이형주 · Hyeongju Lee · イ・ヒョンジュ</title>
<meta name="robots" content="noindex">
{''.join(f'<link rel="alternate" hreflang="{LANG[d]["code"]}" href="{BASE}{LANG[d]["prefix"]}/">' + chr(10) for d in LANGS)}<script>
(function () {{
  var langs = navigator.languages || [navigator.language || ''], to = '/en/';
  for (var i = 0; i < langs.length; i++) {{
    var l = (langs[i] || '').toLowerCase();
    if (l.indexOf('ko') === 0) {{ to = '/kr/'; break; }}
    if (l.indexOf('ja') === 0) {{ to = '/jp/'; break; }}
    if (l.indexOf('en') === 0) {{ to = '/en/'; break; }}
  }}
  location.replace(to + location.hash);
}})();
</script>
<noscript><meta http-equiv="refresh" content="0; url=/kr/"></noscript>
<style>body{{margin:0;padding:48px 16px;font:16px/1.8 system-ui,sans-serif;color:#0F0F0F;background:#FFFFFF}}@media (prefers-color-scheme:dark){{body{{color:#E8EAED;background:#101215}}}}a{{color:#A4243B;margin-right:20px}}@media (prefers-color-scheme:dark){{a{{color:#E3788C}}}}</style>
</head>
<body>
<p><a href="/kr/" lang="ko">한국어</a><a href="/en/" lang="en">English</a><a href="/jp/" lang="ja">日本語</a></p>
</body>
</html>
"""
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(CHOOSER)
os.makedirs(os.path.join(OUT, 'assets'))
shutil.copyfile(os.path.join(ROOT, 'v2.css'), os.path.join(OUT, 'assets', 'v2.css'))
shutil.copyfile(os.path.join(ROOT, 'lb.js'), os.path.join(OUT, 'assets', 'lb.js'))
shutil.copytree(os.path.join(ROOT, 'img'), os.path.join(OUT, 'img'))
llms = open(os.path.join(ROOT, 'llms.txt'), encoding='utf-8').read()
llms = re.sub(r'\]\(([\w/-]+\.html)\)', lambda m: '](' + BASE + ROUTES[m.group(1)] + ')', llms)
open(os.path.join(OUT, 'llms.txt'), 'w', encoding='utf-8').write(llms)
open(os.path.join(OUT, 'routes.txt'), 'w').write('\n'.join(r for r in routes if r != '/404.html') + '\n')
# sitemap: every page once, with its other-language versions (forwarding pages and the 404 page are left out)
def alt_links(r):
    page = next(k for k, v in ROUTES.items() if v == r)
    base = page[len(lang_of(page)):]
    return (''.join(f'<xhtml:link rel="alternate" hreflang="{LANG[d]["code"]}" href="{BASE}{ROUTES[d + base]}"/>' for d in LANGS)
            + f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}/"/>') if len(LANGS) > 1 else ''
sm = ''.join(f'<url><loc>{BASE}{r}</loc>{alt_links(r)}</url>\n' for r in routes if r != '/404.html')
open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
    'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + sm + '</urlset>\n')
print(len(routes), 'pages,', len(MOVED), 'forwarding pages,', 'languages:', [LANG[d]['code'] for d in LANGS], '->', OUT)
import subprocess, sys
sys.exit(subprocess.call([sys.executable, os.path.join(ROOT, 'tools', 'check_export.py'), OUT]))
