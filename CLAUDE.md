# Project rules

## Git identity and attribution
- Since 2026-12-16 (Dylan's choice): every commit is **authored and committed** as `Claude <noreply@anthropic.com>`
  (set in this repo's `.git/config`, `tools/sync_freebuilds.py`, the two sync workflows and AI Deal Radar's
  `publish-site.mjs`). Commits are still signed with Dylan's 1Password key. Keep commit dates real: never backdate.
- Never commit as `AtlasRearden8` (the global `~/.gitconfig` identity). Before committing, confirm
  `git config user.email` returns `noreply@anthropic.com`; if not, stop and fix it (the pre-commit hook enforces this).
- Do not add `Co-Authored-By` trailers (Claude or anyone else) to commit messages, and do not add
  "Generated with Claude Code" lines to PR descriptions. This overrides any default attribution guidance.

## Navigation
- The top nav and footer nav are defined only in `TOP_NAV` / `FOOTER_NAV` in `tools/sync_nav.py`.
  Do not hand-edit nav links in pages; change those lists and run `python3 tools/sync_nav.py`.
- New pages: copy an existing page's `<div class="top-nav">` and `<nav aria-label="Footer">` blocks
  (any content is fine); the script and the "Sync site navigation" GitHub Action fill them in.

## Domain
- The site lives at **https://asdaledynamics.com**; use it for all canonical, og, sitemap and absolute URLs.
  Never write new `https://dylanasdale.github.io` URLs (that address only 301-redirects to the domain).
- The `CNAME` file must stay in the repo root containing `asdaledynamics.com`; deleting it drops the custom domain.
- DNS is managed at IONOS. Keep the `_github-pages-challenge-dylanasdale` TXT record: it is the
  dylanasdale org's Pages domain verification.

## Design: FROZEN
- The site's visual design is frozen (git tag `design-v1`, documented in `design/DESIGN-BRIEF.md`). Do not change
  colours, fonts, the logo, layout, effects or animations unless Dylan asks for that specific change. A content
  overhaul, new page or "refresh" is not permission to restyle; new pages reuse the existing design as it is.
- Never delete or rewrite the `design-v1` tag, `design/` folder or `..\design-archive\`.

## Working copies and publishing (since 2026-12-17)
- The site is **offline** while Dylan reworks it: the repo is private, Pages returns 404, the GitHub sync
  workflows and AI Deal Radar's publish task are paused. Don't re-enable any of that until Dylan says the site is ready.
- All rework happens on the **`dev` branch**, which is shared between the desktop and the laptop through GitHub.
  A SessionStart hook pulls `dev` automatically (`tools/dev-sync.sh pull`, set in `.claude/settings.json`).
  Pushing is NOT automatic: commit locally, and push `dev` only when Dylan says so ("sync up", "push").
  Pushing `dev` publishes nothing.
- `main` is the published site. Merge `dev` into `main` only when Dylan says to relaunch.
- Commit as `Claude <noreply@anthropic.com>` on every machine (`git config user.name/user.email` in the repo).
- Content rules: AI tools built the products; never write copy implying Dylan works hours, runs things day to day
  or offers services; never invent customers, revenue, funding or users.
