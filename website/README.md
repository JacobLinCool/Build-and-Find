# Build-and-Find project page

This directory holds the project page at
https://jacoblincool.github.io/Build-and-Find/. It is an [Astro](https://astro.build/)
site built from Roman Hauksson-Neill's
[academic project page template](https://github.com/RomanHauksson/academic-project-astro-template).

## Edit the page

- `src/paper.mdx` holds all page text: the header, the abstract, the sections,
  and the BibTeX entry. The sections carry the same content as the NeurIPS
  poster, and the numbers come from the camera-ready paper; change them only
  together with the paper.
- `src/assets/` holds the figures: the $R_b$ plot shared with the poster
  (`fig_builder_rb_forest_poster.svg`) and the paper's affinity matrix. PNG and
  JPEG images placed here are converted to AVIF at several sizes during the
  build.
- `scripts/plot_rb_forest.py` draws the $R_b$ plot from the release table
  `runs_release/reports/artifact_conformance_consensus/impact/conditioned_builder_scores.csv`.
  From the repository root, run
  `uv run --extra paper python website/scripts/plot_rb_forest.py --font-dir DIR`,
  where `DIR` holds the IBM Plex Sans TTF files named in the script.
- `src/components/` holds the template's components and three added for this
  page: `Protocol` (the builder-finder diagram), `Stages` (the two scoring
  stages), and `Note` (a short note under a table).
- `public/og.png` is the link-preview image, a 1200 × 630 capture of the page
  header. Retake it if the header changes.

The template's own documentation, including every component's options, is in
the [upstream repository](https://github.com/RomanHauksson/academic-project-astro-template/blob/main/documentation.md).

## Preview and build

Requires Node.js 24 or later.

```bash
cd website
npm ci
npm run dev      # preview at http://localhost:4321
npm run build    # type-check and write the static site to dist/
```

## Deploy

`.github/workflows/pages.yml` builds this directory and deploys it to GitHub
Pages whenever a push to `main` changes `website/`; it can also be run by hand
from the Actions tab. In the repository settings, Settings > Pages > Source must
be set to "GitHub Actions".

## License

The template is licensed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), so this
directory is shared under the same license. The template was adapted by Roman
Hauksson-Neill from Eliahu Horwitz's
[Academic Project Page Template](https://github.com/eliahuhorwitz/Academic-project-page-template),
which was adapted from Keunhong Park's [Nerfies project page](https://nerfies.github.io/).
The paper's figures and text are by the paper's author.
