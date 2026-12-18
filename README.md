# Md Mehedi Hasan · Academic portfolio

[Website](https://mehedi16009.github.io/research-portfolio/) · Northern Arizona University

All routes are generated as separate HTML documents. Relative navigation works under a GitHub Pages project path. The build needs Python 3.12, Pillow and curl. No database, access token or client-side router is required.

## Editing on GitHub

Open a JSON file, use the pencil, edit, preview the diff and commit. Use double quotes and no trailing commas. The first array item appears first. Work on a branch for multi-file changes and merge when the records agree.

- **Biography and contacts** — edit profile in profile.json. Keep education, appointments and public descriptions current. Do not publish private contact details.
- **Projects** — copy an object in projects.json and give it a unique URL-safe key. Supply title, area, stage, question, method, test, result, limit, exactly three steps and links. Set repo to a zero-based position in profile.json repositories or null. Append new repositories without reordering the existing ones. Update research theme lists and resources as appropriate. Add optional figures to images in profile.json and the fig caption list in build.py.
- **Publications** — copy a record in publications.json. The id must match a project key. Preserve author order, venue and status. Use a bare DOI and a full PDF link or an empty string for unavailable links. Publication filters populate automatically. Use Journal article for the featured articles. The pending chapter is a short note in build.py until its bibliography is public.
- **Research images** — add an image URL to profile.json or upload a local images/KEY.webp using the same key. The local image takes precedence. Use only public, permitted illustrations. Avoid patient data. The deployment build caches and converts missing figures to WebP. The source archive includes optimized local copies for resilience.
- **CV** — upload a public, redacted cv.pdf at repository root. It overrides the initial cv.b64 fallback. Open the download after deployment. Do not upload transcripts, personal addresses, or a private application CV.
- **Achievements** — insert an experience row with date, role, organization, description and optional certificate image key. Update education or skills in profile.json as needed.
- **Updates** — prepend a row in updates in profile.json with date, type, headline, paragraph and project key or top-level route. The homepage shows the first three.
- **Layout** — build.py generates semantic HTML, metadata, search, theme, navigation and diagrams. style.css contains the palette, responsive typography and motion rules. The chart on the homepage reflects the December 2026 paper. Review its labels and coordinates before changing any plotted values.

## Preview and publish

Run these commands at repository root in a Python environment:

    python -m pip install Pillow
    python build.py
    python -m http.server 8000 --directory dist

Open http://localhost:8000/ and check the CV, menus, themes and filters. Use a clean output directory after removing a route. On first build the script retrieves any missing images from the listed public sources and Inter and Source Serif 4 from Fontsource via jsDelivr, with their licenses. The generated site serves them locally.

In Settings → Pages choose GitHub Actions. A push to main runs .github/workflows/pages.yml. Monitor Actions → Publish research portfolio. A manual re-run is also available. Set SITE_URL in the build environment if moving hosts. GitHub Pages hosts only dist. Use a revert commit to roll back an edit.

## Materials

The portrait and diagrams originate from the author's public portfolio and the mammography audit repository. Original papers and third-party data remain subject to their respective terms. Third-party profiles or dataset workspaces may require sign-in.
