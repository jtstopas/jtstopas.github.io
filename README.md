# jtstopas.github.io

Source for <https://jtstopas.github.io>, a portfolio site built with [Quarto](https://quarto.org).

## Layout

| Path | What it is |
| --- | --- |
| `index.qmd`, `projects.qmd`, `about.qmd` | Page sources. Edit these. |
| `retail-sales-projection.qmd`, `safety-stock-pooling.qmd`, `sourcing-under-uncertainty.qmd`, `market-call-evaluation.qmd` | Case-study pages, linked from Projects and Home. |
| `_quarto.yml` | Site title, navigation, footer. |
| `custom.scss` | Colors, type and layout. |
| `files/` | Project reports, notebooks and the resume PDF. |
| `images/` | Photos used on the pages. `images/charts/` holds the case-study charts. |
| `charts/build_charts.py` | Redraws the case-study charts: `python charts/build_charts.py`. |
| `*.html`, `site_libs/` | Rendered output. Do not edit by hand. |

## Updating the site

GitHub Pages serves the rendered files committed at the root of `main`, so a change only goes live once the `.html` files are regenerated and pushed.

1. Edit the `.qmd` files.
2. Run `quarto render` in this folder.
3. Commit everything, including the regenerated `.html` files and `site_libs/`, and push to `main`.
