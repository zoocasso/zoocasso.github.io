# zoocasso.github.io

Personal site of Hyeongju Lee (이형주), data engineer and 3D imaging researcher, in Korean, English and Japanese.

**Open:** [한국어](https://zoocasso.github.io/kr/) · [English](https://zoocasso.github.io/en/) · [日本語](https://zoocasso.github.io/jp/)

<img src="docs/site-home.jpg" alt="English home page of the site: name, role, the list of work and research, and the structure diagram of the joint-research program" width="820">

## What is on the site

- **Work and research.** One page for each system and each research topic, each with a structure diagram, how it was built and the results.
- **A lens array lab.** A public light field photo that refocuses wherever you click: the 64 views are shifted and overlaid at 37 distances, and the best-aligned one is shown.
- **CV and portfolio.** The public PDFs, in Korean and English, without phone numbers.

## How it is built

- **`source/` holds the page sources**, one HTML file per page (Korean at the top, `en/` and `jp/` beside it), with `v2.css`, `lb.js` and the images; `tools/` holds the scripts that generate some page parts and images. `source/export_live.py` turns them into the published site and runs `source/tools/check_export.py` on the result. The check's banned-word list (`source/tools/content-rules.local.json`) is not committed; without it the word check is skipped and the other checks still run.
- **`site/` is the finished site, written by `export_live.py`; don't edit it by hand.** It is plain HTML, CSS and images: Korean under `/kr/`, English under `/en/`, Japanese under `/jp/`, and a small page at `/` that picks the language from the browser (without JavaScript it opens `/kr/`). The export also holds `sitemap.xml` (with hreflang alternates), `llms.txt` and forwarding pages at old addresses. Each export replaces the folder as a whole.
- **`src/` holds what is kept from this repository:** the CV and portfolio PDFs (`src/files/`), the favicons and `robots.txt`.
- **`build.py` copies both into `dist/` and checks the result** with the Python standard library. It stops if a page shows a phone number, has more or fewer than one `<h1>` (forwarding pages aside), has an image without `alt`, links to a file or anchor that does not exist, or uses 日立 without グループ on a Japanese page. It also stops if a forwarding page is not `noindex` or the sitemap lists a missing or forwarding page. Built locally, it also checks the PDF text and my wording rules (kept in a file that is not committed).
- **Old addresses keep working, in one step.** The Korean pages that used to sit at the root (`/work/…`, `/research/…`, `/cv/`) forward to `/kr/…`, and `/ja/…` forwards to `/jp/…`. `/research/` goes to `research/lens-array/`, `research/rim/` and `research/origin-point/` go to its papers, `/work/` and `/cv/` go to the home page, and an older project address goes to `work/game-server/`. The same holds under `/en/`.

## Layout

| Path | What it holds |
|---|---|
| `source/` | The page sources and `export_live.py`, which writes `site/`. `tools/` holds the export check and the scripts that generate some page parts and images. Their outputs (`export/`, `single/`, `tools/sys_panes.json`) are not committed |
| `site/` | The exported site, generated from `source/`: pages, `assets/` (`v2.css`, `lb.js`), `img/`, `sitemap.xml`, `llms.txt`. `routes.txt` lists the page addresses and is not published |
| `src/files/` | The public CV and portfolio PDFs |
| `src/` | `favicon.ico`, `favicon.svg`, `apple-touch-icon.png`, `robots.txt` |
| `build.py` | Builds `dist/` and checks it |

## Build and deploy

```
python source/export_live.py site   # after editing source/: rewrite site/ and check it
python build.py                     # build dist/ from site/ and src/, and check it
python build.py --serve             # then serve dist/ on http://127.0.0.1:8000
```

Commit `source/` and the rewritten `site/` together. The deploy builds from `site/` as committed; it does not run the export.

`SITE_DIST=/some/dir` builds somewhere other than `dist/`. Pushing to `main` runs `.github/workflows/deploy.yml`, which builds the site and publishes `dist/` to GitHub Pages.

## Data and credits

The light field photos are crops of occlusions_26 and occlusions_25 from the Stanford Lytro Light Field
Archive (A. S. Raj, M. Lowney, R. Shah, G. Wetzstein, 2016, http://lightfields.stanford.edu/LF2016.html).
For `lytro-views-128.webp`, 128 × 128 lenses of the decoded lenslet image (ESLF: 541 × 376 lenses,
14 × 14 pixels each, 16-bit) are cut at lens (88, 60) without resampling, and the central 8 × 8 pixels of
each lens are kept. One white point and gamma 1/2.2 map the values to 8-bit (lossless WebP).
`lytro-photo.webp` is the whole picture (central 8 × 8 of each lens averaged), and `lytro-eslf-zoom.webp`
is a 32 × 24-lens crop of the lenslet image at 1:1. The archive states no licence. The data is credited
wherever it is shown, and only crops are used, for a non-commercial demonstration.

The 李 in the site icon (`src/favicon.svg`, `favicon.ico`, `apple-touch-icon.png`) is the glyph from
Shippori Mincho ExtraBold (SIL Open Font License 1.1), converted to outlines.
