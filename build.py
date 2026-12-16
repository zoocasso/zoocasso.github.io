#!/usr/bin/env python3
"""Build the personal site into dist/. Standard library only.

    python build.py            build and check
    python build.py --serve    build, check, then serve dist/ on http://127.0.0.1:8000

site/ holds the finished site in Korean (/kr/), English (/en/) and Japanese (/jp/), exported as it is
from the design project; / picks the language from the browser. It already has its own sitemap.xml,
llms.txt and the forwarding pages at old addresses. Replace the folder as a whole on each export. src/ holds what is kept from this repository:
the public CV and portfolio PDFs (src/files/), the favicons and robots.txt.

The build copies both into dist/ and checks the result. It stops on any check failure.
"""
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE, SRC = ROOT / "site", ROOT / "src"
DIST = Path(os.environ.get("SITE_DIST", ROOT / "dist"))
BASE = "https://zoocasso.github.io"
KEPT = ("files", "favicon.svg", "favicon.ico", "apple-touch-icon.png", "robots.txt")
SKIP = {"routes.txt", ".DS_Store"}  # export bookkeeping, not published

# any Korean or Japanese mobile number, in any common spelling, and international prefixes; the
# check holds no real number, since this file is public
PHONE = re.compile(r"(?<!\d)01[016-9][-. ]?\d{3,4}[-. ]?\d{4}(?!\d)|(?<!\d)0[789]0[-. ]?\d{4}[-. ]?\d{4}(?!\d)|\+8[12][ -]?\d")
# wording rules live in a local file that is not committed; without it (the deploy runner) they are skipped
RULES_FILE = ROOT / "content-rules.local.json"


def load_rules():
    if not RULES_FILE.exists():
        print(f"WARNING: {RULES_FILE.name} not found, wording rules not checked")
        return {}
    rules = json.loads(RULES_FILE.read_text(encoding="utf-8"))
    return {k: re.compile("|".join(rules[k]), re.I) for k in ("visible_text", "anywhere")}


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    errors = []
    for f in sorted(SITE.rglob("*")):
        if f.is_file() and f.name not in SKIP:
            out = DIST / f.relative_to(SITE)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, out)
    for name in KEPT:
        src, out = SRC / name, DIST / name
        if not src.exists():
            errors.append(f"src/{name} is missing")
        elif out.exists():
            errors.append(f"src/{name} is also in site/; keep one")
        elif src.is_dir():
            shutil.copytree(src, out)
        else:
            shutil.copyfile(src, out)
    (DIST / ".nojekyll").write_text("")
    errors += check()
    if errors:
        print("\n".join("ERROR " + e for e in errors))
        sys.exit(1)
    pages = sum(1 for _ in DIST.rglob("*.html"))
    print(f"built {pages} pages into {DIST.name}/")


def visible_text(t):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", t))


def target_of(link):
    target = DIST / link.lstrip("/")
    return target / "index.html" if link.endswith("/") else target


def forwards(t):
    return 'http-equiv="refresh"' in t


def check():
    errors = []
    _IDS.clear()
    rules = load_rules()
    ref = re.compile(r'(?:href|src)="(/(?!/)[^"#?]*)')
    for f in DIST.rglob("*.html"):
        name = f.relative_to(DIST).as_posix()
        t = f.read_text(encoding="utf-8")
        text = visible_text(t)
        if PHONE.search(re.sub(r"<script.*?</script>", "", t, flags=re.S)):
            errors.append(f"{name}: looks like a phone number")
        # forwarding pages (and the language page at /) only send the reader on; the rest need one <h1>
        if not forwards(t) and t.count("<h1") != 1:
            errors.append(f"{name}: expected exactly one <h1>, found {t.count('<h1')}")
        for scope, where in (("visible_text", text), ("anywhere", t)):
            for hit in rules[scope].findall(where) if scope in rules else ():
                errors.append(f"{name}: content rule: {hit!r}")
        # Japanese pages use the Japanese group name
        if name.startswith("jp/") and re.search(r"日立(?!グループ)|Hitachi", text):
            errors.append(f"{name}: content rule: Hitachi must read 日立グループ on Japanese pages")
        if forwards(t) and 'name="robots" content="noindex"' not in t:
            errors.append(f"{name}: forwarding page without noindex")
        for img in re.findall(r"<img\b[^>]*>", t):
            if " alt=" not in img:
                errors.append(f"{name}: image without alt: {img[:80]}")
        for og in re.findall(r'property="og:image" content="' + re.escape(BASE) + r'(/[^"]+)"', t):
            if not (DIST / og.split("?")[0].lstrip("/")).exists():
                errors.append(f"{name}: missing share image {og}")
        for link in ref.findall(t):
            if not target_of(link).exists():
                errors.append(f"{name}: broken internal link {link}")
        # anchors must exist on the page they point at, on this page or another
        for frag in re.findall(r'href="#([^"]+)"', t):
            if frag not in ids_of(f):
                errors.append(f"{name}: anchor #{frag} has no target")
        for link, frag in re.findall(r'href="(/(?!/)[^"#?]*)#([^"]+)"', t):
            target = target_of(link)
            if target.exists() and frag not in ids_of(target):
                errors.append(f"{name}: anchor {link}#{frag} has no target")
    # the sitemap lists real pages only: no forwarding page, nothing missing
    sitemap = DIST / "sitemap.xml"
    if not sitemap.exists():
        errors.append("sitemap.xml is missing")
    else:
        for u in re.findall(r"<loc>([^<]+)</loc>", sitemap.read_text(encoding="utf-8")):
            path = u.removeprefix(BASE)
            target = target_of(path)
            if not u.startswith(BASE) or not target.exists():
                errors.append(f"sitemap.xml: {u} does not exist")
            elif forwards(target.read_text(encoding="utf-8")):
                errors.append(f"sitemap.xml: {u} is a forwarding page")
    # check the text of the CV and portfolio PDFs too when pypdf is installed
    # (it is locally; the deploy runner has no pypdf, so there the check is skipped, not failed)
    try:
        import pypdf
    except ImportError:
        print("note: pypdf not installed, PDF text not checked")
    else:
        for f in sorted(DIST.rglob("*.pdf")):
            name = f.relative_to(DIST).as_posix()
            text = "\n".join(page.extract_text() or "" for page in pypdf.PdfReader(f).pages)
            if PHONE.search(text):
                errors.append(f"{name}: looks like a phone number")
            for hit in rules["anywhere"].findall(text) if rules else ():
                errors.append(f"{name}: content rule: {hit!r}")
    return errors


_IDS = {}


def ids_of(f):
    if f not in _IDS:
        _IDS[f] = set(re.findall(r'\bid="([^"]+)"', f.read_text(encoding="utf-8")))
    return _IDS[f]


def serve():
    import functools
    import http.server
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(DIST))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler) as s:
        print("serving http://127.0.0.1:8000")
        s.serve_forever()


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        serve()
