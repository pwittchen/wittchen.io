# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is a Hugo static site for wittchen.io, a personal website and blog using the PaperMod theme.

## Common Commands

**Development server (with drafts):**
```
hugo server -D
```

**Build for production:**
```
hugo -D
```

**Create new note:**
```
hugo new content/notes/my-new-note.md
```

## Architecture

- `config.yml` - Hugo configuration (theme settings, menus, profile mode)
- `content/` - Markdown content organized by section:
  - `notes/` - Blog posts (158+ articles)
  - `talks/`, `projects/`, `setup/`, `contact/` - Static pages
- `layouts/shortcodes/` - Custom shortcodes (includes `rawhtml` for embedding raw HTML)
- `themes/papermod/` - PaperMod theme (third-party)
- `static/` - Static assets
- `public/` - Generated output (gitignored, built in CI)

## Git Commits

Do not add `Co-Authored-By` lines (or any other AI attribution) to git commit messages.

## Deployment

Automatic via GitHub Actions on push to master (`.github/workflows/deploy.yml`): the workflow builds the site with `hugo` (without drafts) and uploads `public/` with rsync to `/var/www/wittchenio` on the mikr.us VPS, using the `VPS_*` repository secrets. The deploy key has full root access and rsync runs with `--delete`, so the remote path must never be anything but that directory.

On the VPS, nginx serves the site on `127.0.0.1:40027`, and a Cloudflare tunnel (`cloudflared`) connects it to `wittchen.io` and `www.wittchen.io`.

DNS is managed in Cloudflare. Mail stays on cyberfolks: the `mail`, `smtp` and `pop` records must stay DNS only (not proxied), and Cloudflare Email Routing must stay disabled.
