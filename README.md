# jasonong0109.github.io

Personal portfolio of Ong Jia Xi (Jason). Static HTML, CSS and a little JavaScript. No framework, no trackers, no cookies.

The files at the top level of this repository are the built site, served by GitHub Pages. Everything needed to rebuild it is in `source/`.

## Rebuild

```bash
cd source
pip install jinja2 numpy scipy           # once
SITE_EMAIL="your address" python3 cv.py   # builds the one-page CV (needs Google Chrome)
python3 sprites.py                         # draws the pixel character: sprites/ and the tab icons
SITE_EMAIL="your address" python3 build.py
cp -r out/. ..                            # the built site goes to the repository root
```

`SITE_EMAIL` is optional. Without it, the site has no email button and the CV has no email line. The address is never stored in the code.

## Where things are

| File | What it holds |
|---|---|
| `source/site_config.py` | Site address, GitHub link, LinkedIn link (still a placeholder) |
| `source/content_projects.py` | The five project pages, and the short list of other public work |
| `source/content_articles.py` | The four notes in the internship section |
| `source/build.py` | Page templates: home, work, project, internship, note, about |
| `source/charts.py` | Bar charts, interval plots, line plots and flow diagrams, as plain HTML and SVG |
| `source/sims.py` | The simulations behind the notes. Synthetic data only. Output: `data/sims.json` |
| `source/cv.py` | The public one-page CV |
| `source/static/` | CSS, JavaScript, fonts, images |
| `source/tests/` | Link, accessibility and user-journey checks |
| `source/SOURCES.md` | Where each number on the site comes from |

## Add a project

Add one dictionary to `PROJECTS` in `source/content_projects.py` (a full page), or to `MORE` (a card that links out). Then rebuild. The home page shows the first five; the Work page shows all of them.

## Rules for the content

- Every number comes from a source in `source/SOURCES.md`. Nothing is rounded up.
- The internship pages show public ideas only: published papers, public datasets and simulations. No code, data, screens or results from the internship.
- The fraud project's code is private and belongs to the course. Teammates are not named.
- No patient rows from the breast cancer project, and no X-ray images.

## Fonts

Bricolage Grotesque, Instrument Sans and Geist Mono, all under the SIL Open Font License 1.1.
