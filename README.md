# Banta.pro — portfolio + Notes & ramblings

The existing portfolio layout with an updated bold lowercase logo and a static Markdown blog. No database, API keys, server-side application, or runtime GitHub API calls are needed.

## Preview

```sh
python -m pip install -r requirements.txt
python scripts/build.py --include-drafts --output preview
python -m http.server 8000 --directory preview
```

Open http://localhost:8000/. Drafts appear with a visible draft label. Do not upload the `preview/` directory to a public host. To build a production copy, use `python scripts/build.py` and publish only `dist/`. Draft posts never become production pages or RSS entries. Draft Markdown files in a public source repository, however, **are still publicly readable**. Keep sensitive or unpublished drafts off public branches/repos; use a private repository if supported by your GitHub Pages plan or write offline until approved. Never put confidential work information in this repository.

## Publish through GitHub Pages

1. Create or choose a dedicated website repository (suggested: `bantachris-commits/banta-pro`). Copy the source files, including `.github/workflows/pages.yml`, into its root. The default branch should be `main`. Do not commit `dist/` or `preview/`.
2. In the repo Settings → Pages, set Source to **GitHub Actions**. The included workflow builds on pull requests, then deploys only after a push to `main` (or a manual run on `main`). Review the first deployment at the GitHub-provided address before changing the live domain.
3. If moving `banta.pro` to GitHub Pages, configure the custom domain in Pages settings and verify domain ownership; follow GitHub's current DNS instructions, preserve unrelated DNS entries, and enable HTTPS when available. Do not change DNS until the test site works. Custom domain and Pages availability depend on repository visibility and GitHub plan. Existing hosting can instead serve the generated `dist/` folder, using an appropriate deployment integration; the included workflow targets GitHub Pages, not the existing host.
4. Enable branch protection or a ruleset requiring PR review/checks on `main` where supported. Test the workflow once before giving an agent access.

## Publish a note

Create a file like `posts/2026-12-04-plug-in-solar.md`:

```markdown
---
title: "A descriptive title"
date: "2026-12-04"
slug: unique-short-slug
tags: [Solar, Hardware]
summary: "A short description for the homepage."
status: draft
---

Write the article here using ordinary Markdown. Raw HTML is disabled.
```

After reviewing the content, change `status: draft` to `status: published` and merge. Each build updates the three newest notes on the homepage, searchable archive, individual article pages and RSS. Keep slugs stable to avoid breaking links. Photos can go under `site/images/`; use appropriate relative paths (e.g. `../../images/my-photo.jpg` from a post). Avoid private details, embedded tracking and third-party scripts. The starting solar note is delivered separately for review and has not been included in this public-repository package.

## Dot agent workflow

See `DOT-INSTRUCTIONS.md` for copy/paste instructions. Connect GitHub only if available and grant access to the website repo, not unrelated work repositories. Test that the agent can create branches and PRs; read-only GitHub access alone cannot publish. If writes are unavailable, ask the Dot to produce a Markdown file for manual upload. Keep publishing gated by your review initially.

## Project pages

`pages/<slug>.html` becomes `banta.pro/<slug>/` with the shared header, footer and theme. Files it needs (icons, share image) go in `site/<slug>/`. The Promptodactyl bookmarklet itself is `pages/promptodactyl.bookmarklet.txt`; to update it, replace that file with a new build.

## Structure

- `site/index.html`: portfolio template (maintain the two adjacent NOTES markers).
- `site/logo.svg`: favicon/logo vector, matching the bold monogram in the homepage.
- `posts/`: Markdown source.
- `pages/`: standalone project pages.
- `scripts/build.py`: validates front matter, generates pages and RSS, excludes drafts.
- `.github/workflows/pages.yml`: CI + GitHub Pages deployment.

GitHub docs: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
