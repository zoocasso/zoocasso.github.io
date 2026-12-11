#!/usr/bin/env python3
"""Render the share preview images (og:image) for the three languages.

    python3 tools/og/make.py            # writes src/img/og-ko.jpg, og-en.jpg, og-ja.jpg
    python3 tools/og/make.py ko         # one language

tools/og/og.html holds the layout and the wording. This script fills in the font links pinned in build.py
and the color tokens from src/assets/site.css, so the images follow the site when either changes. Google
Chrome (headless) draws each card at 1200x630 and Pillow saves it as a JPEG. The fonts come from the
network, so the script reads back which fonts the page used and stops if IBM Plex or JetBrains Mono did
not load. build.py puts a hash of each JPEG in the og:image address, so a new image gets a new address
and chat apps fetch it again. Only the JPEGs are published; this folder is not copied into the site.

Needs: Google Chrome (or CHROME=/path/to/chrome), Pillow.
"""
import html.parser
import io
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402  (font pins only; importing does not build the site)

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
LANGS = ("ko", "en", "ja")
QUALITY = 88


def tokens():
    """The custom properties of the first :root block in site.css."""
    css = (ROOT / "src" / "assets" / "site.css").read_text(encoding="utf-8")
    root = re.search(r":root\s*\{(.*?)\n\}", css, re.S).group(1)
    root = re.sub(r"/\*.*?\*/", "", root, flags=re.S)
    return ":root {\n" + "".join(f"  --{k}: {v.strip()};\n" for k, v in re.findall(r"--([\w-]+):\s*([^;]+);", root)) + "}"


def page(lang):
    plex = build.PLEX["ja" if lang == "ja" else "ko"]
    links = "".join(f'<link rel="stylesheet" href="{plex.format(w=w)}">\n' for w in build.PLEX_WEIGHTS)
    links += f'<link rel="stylesheet" href="{build.MONO}">\n'
    src = (HERE / "og.html").read_text(encoding="utf-8")
    return src.replace("<!--FONTS-->", links).replace("/*TOKENS*/", tokens())


def chrome(url, *args):
    with tempfile.TemporaryDirectory() as prof:
        return subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                               "--force-device-scale-factor=1", "--window-size=1200,630",
                               "--virtual-time-budget=10000", f"--user-data-dir={prof}", *args, url],
                              capture_output=True, text=True, timeout=120)


class FontsAttr(html.parser.HTMLParser):
    fonts = None

    def handle_starttag(self, tag, attrs):
        if tag == "html":
            self.fonts = dict(attrs).get("data-fonts")


def render(lang, work):
    f = Path(work) / f"og-{lang}.html"
    f.write_text(page(lang), encoding="utf-8")
    url = f.as_uri() + f"?lang={lang}"
    # 1. which fonts drew the page
    p = FontsAttr()
    p.feed(chrome(url, "--dump-dom").stdout)
    loaded = (p.fonts or "").split(",")
    need = ["IBM Plex Sans JP 700" if lang == "ja" else "IBM Plex Sans KR 700", "JetBrains Mono Variable"]
    missing = [n for n in need if not any(x.startswith(n) for x in loaded)]
    if missing:
        sys.exit(f"og-{lang}: fonts not loaded: {', '.join(missing)} (loaded: {p.fonts})")
    # 2. the picture
    png = Path(work) / f"og-{lang}.png"
    chrome(url, f"--screenshot={png}")
    im = Image.open(png).convert("RGB")
    if im.size != (1200, 630):
        sys.exit(f"og-{lang}: got {im.size}, expected 1200x630")
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=QUALITY, optimize=True, progressive=True)
    out = ROOT / "src" / "img" / f"og-{lang}.jpg"
    out.write_bytes(buf.getvalue())
    print(f"{out.relative_to(ROOT)}  {len(buf.getvalue()) // 1024} KB  fonts ok")


def main():
    langs = sys.argv[1:] or LANGS
    for lang in langs:
        if lang not in LANGS:
            sys.exit(f"unknown language {lang}; use {', '.join(LANGS)}")
    with tempfile.TemporaryDirectory() as work:
        for lang in langs:
            render(lang, work)


if __name__ == "__main__":
    main()
