# GitHub Pages site: the paper's digital twin

This folder is the project's public web page: the capstone paper from abstract to conclusion,
with figures and tables taken from the analysis in this repository.

| Path | Contents |
|---|---|
| `index.html` | The paper page: Abstract, Introduction, Methods, Results, Discussion, Conclusion, References |
| `assets/css/style.css` | Page styles (light and dark themes) |
| `assets/figures/` | Copies of `figures/` (made by `scripts/build_site.sh`) |
| `data/` | Copies of `report/tables/*.tsv`, linkable as downloadable data |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are (no Jekyll build) |

## Update the page

```bash
bash scripts/build_site.sh      # copy new figures and tables into docs/
```

Then edit `index.html`: replace each yellow **Pending** block with the finished text, and commit `docs/`.

## GitHub Pages

Live at **https://alexgaaranes.github.io/BIO191-Capstone/** (enabled 2026-12-02 from branch `main`, folder `/docs`). Every push that changes `docs/` rebuilds it within a minute or two.

### How it was turned on

On GitHub: **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main`, folder: `/docs` → Save**.
The site appears at `https://alexgaaranes.github.io/BIO191-Capstone/` within a few minutes.

Keep large files out of this folder: the pre-commit check (`scripts/check_large_files.sh`) blocks files over 25 MB.
