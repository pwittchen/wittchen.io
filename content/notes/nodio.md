---
title: "nodio: Markdown notes with tables that compute"
date: 2026-12-06T00:05:00+01:00
tags:
- rust
- tauri
- svelte
- macos
- markdown
- notes
- mcp
- open-source
---

<img src="/posts/2026/nodio/nodio_logo.png" alt="nodio logo" width="180" style="border: none;">

[nodio](https://github.com/pwittchen/nodio) is a minimalistic note-taking app for macOS, written in Rust with [Tauri](https://tauri.app). It's meant to be a quiet place for notes and a simpler alternative to Notion and Obsidian. Its tagline is "your knowledge, your files, your rules".

The main idea is that every note is a plain `.md` file in a folder you choose, and folders are the only structure. There's no database, no proprietary format and no lock-in. Notes stay readable in any editor, diffable in git and renderable on GitHub. On top of that, nodio adds a few things that make notes useful day to day: a live preview, clickable task lists and **tables that compute** - sums, averages and formulas like in a spreadsheet, plus charts drawn from those tables.

Website: [getnodio.app](https://getnodio.app).

<img src="/posts/2026/nodio/nodio_promo.png" alt="nodio" style="border: none;">

## Notes, not a database

nodio is for working with Markdown notes and building simple knowledge databases, with spreadsheet-like features and charts when you need them. If you're looking for just a simple text editor, there's [kayet](/notes/kayet/).

It follows the same "macOS-native + Linear" design language as its siblings - kayet, [nox](/notes/nox/), [horin](/notes/horin/) and zora: generous whitespace, a soft neutral palette, 1px hairlines, crisp system typography and restrained motion. It also uses the same theme files, so all of them can look alike.

Features:

- notes are plain Markdown files in a working directory; images live next to them in a `.img/` folder
- editor / live preview split (`⌘⇧P`), read mode (`⌘E`) and focus mode (`⌘⇧J`)
- clickable checkboxes in the preview, which update the file
- command palette (`⌘K`), quick open (`⌘P`) and full-text search (`⌘⇧F`)
- a home screen with recent notes, tasks, stats and an activity grid, and a library of all notes
- git awareness: branch, GitHub remote and uncommitted changes in the sidebar footer
- light / dark mode following the system and bundled themes shared with kayet and nox

What it deliberately doesn't do: cloud sync, collaboration, accounts, Notion-like relational databases, board views or WYSIWYG block editing. The source is always Markdown text, rendered side by side. For sync, git or any folder-sync tool is enough.

## Tables that compute

This is the part I like the most. Tables are ordinary GFM tables, and nodio adds spreadsheet behaviour without leaving Markdown. A cell starting with `=` is a formula. The source keeps the formula, while the preview shows its value. Optional table metadata, like an id or column formats, lives in an HTML comment above the table, which is invisible on GitHub. Charts are fenced code blocks with a tiny `key: value` format:

````markdown
<!-- nodio:table id=budget format="Amount: 0.00 €" -->
| Month | Amount         |
|-------|---------------:|
| Jan   | 1200           |
| Feb   | 980            |
| Total | =SUM([Amount]) |

```chart
type: bar
data: budget
x: Month
y: Amount
```
````

<img src="/posts/2026/nodio/nodio_tables.png" alt="nodio tables that compute" style="border: none;">

The formula language is deliberately small and Excel-like: column references like `[Amount]`, row references like `[@Price]*[@Qty]`, references to other tables like `budget![Spent]`, aggregates (`SUM`, `AVG`, `MIN`, `MAX`, `COUNT`), `COUNTIF`, `PROGRESS` and more. Columns can have display formats (currency, percent, progress bars), dropdown options with colors, like Notion's select, and sparklines. Formulas can also be used inline in the text, e.g. ``We've spent `=SUM(budget![Spent])` so far``. Charts can be bar, line, area, pie, donut or scatter, and they're drawn from computed values, so formula columns can be charted too.

The rule is simple: the `.md` file is the single source of truth, and everything nodio shows can be recomputed from it alone. On GitHub, the table is still a valid table, just with the formula text visible. nodio never creates sidecar files, and app state (config, caches, search index) lives in `~/.nodio/`, so it can be deleted at any time without losing data. Everything nodio doesn't understand is preserved byte for byte, and edits from the preview change only the affected lines.

## Notes for AI agents

Similarly to horin, nodio has no built-in AI, but it has an optional local MCP server, so AI agents like Claude Code can read notes, tasks and computed tables, and, if you allow it, write notes. It's off by default and can be enabled in Settings → MCP. The server listens on 127.0.0.1 only, requires a bearer token kept in the Keychain and rejects browser origins. Access is read-only by default, and deleting notes is never offered over MCP. For Claude Code:

```sh
claude mcp add --transport http nodio http://127.0.0.1:7339/mcp --header "Authorization: Bearer <token>"
```

Clients that only speak stdio can run `nodio mcp`.

Available tools include `list_notes`, `read_note`, `read_note_rendered` (with formulas replaced by values), `search`, `list_tasks`, `get_table`, `eval_formula` and, with write access, `create_note`, `update_note`, `append_to_note`, `toggle_task` and `move_note`.

One detail I find important: agents have to learn nodio's notation to write good tables. The server's instructions carry a short cheat sheet, and the `syntax_guide` tool returns the full syntax with examples, generated from the formula engine's own function list. Moreover, write tools check the note they wrote and report what to fix, e.g. `line 6: budget!B4 (column "Amount", summary row 4) — #REF! unknown column "Amout"`, so an agent can correct its own tables and charts. Each write made by an agent shows a toast like "Claude updated Budget - Undo".

## Command line

The app binary doubles as the `nodio` command:

```sh
nodio list --tag project            # notes with a tag
nodio search "quarterly report"     # full-text search
nodio tasks                         # open tasks across the workspace
nodio toggle work/Plan.md 12        # check the task on line 12
nodio table Budget --csv            # a table's computed values
nodio eval Budget "SUM(expenses![Amount])"
echo "- [ ] call Anna" | nodio append Inbox
nodio open Budget                   # show the note in the app
```

<img src="/posts/2026/nodio/nodio_cli.png" alt="nodio cli" style="border: none;">

## Under the hood

nodio is built with Tauri 2. The core is Rust (edition 2024), split into a few crates:

- `nodio-sheet` - the formula engine: parser, evaluator, dependency graph and formats
- `nodio-chart` - the chart spec parser and an SVG renderer
- `nodio-core` - the note model, render pipeline, tasks, images and workspace index
- `app` - the Tauri app: commands, file watcher, git, config, themes, export, MCP server and CLI

The frontend is Svelte 5 with TypeScript and CodeMirror 6 as the editor. Markdown is parsed with `pulldown-cmark`, everything rendered from a note is sanitized with `ammonia`, git is read with `gix`, and the MCP server uses `rmcp` (the official Rust MCP SDK) on top of `axum`. Charts are rendered to SVG in Rust and colored via CSS variables, so they follow the light and dark theme.

Rust owns everything touching the disk, git, parsing, formulas and charts. The webview has no filesystem access - it renders what Rust returns and sends edits back. Edits coming from the preview, like clicking a checkbox or adding a summary row, are computed in Rust as text patches and applied by the editor as normal, undoable transactions. There's no network access except the update check and remote images referenced by notes.

As usual, I set performance targets up front:

| Metric | Target |
|---|---|
| Cold start to interactive home screen (cached index) | < 400ms |
| First index of 10,000 notes | < 3s (in the background) |
| Preview render of a typical note, incl. tables and charts | < 16ms |
| Formula evaluation for a 1,000-row table | < 10ms |
| Search over 10,000 notes | < 50ms |
| Checkbox click → file on disk | < 50ms |
| Idle memory | < 120MB |

Like my other recent projects, nodio was built with agentic coding, starting from a detailed [SPEC.md](https://github.com/pwittchen/nodio/blob/master/SPEC.md), which is the source of truth for its behaviour. The formula engine has unit and property tests, charts have SVG snapshot tests, and preview-originated patches are tested to change only the intended lines. UI flows are covered by Playwright end-to-end tests. Releases are built by GitHub Actions, signed and notarized.

## Install

nodio requires macOS 14 Sonoma or newer on Apple Silicon:

```sh
brew install --cask pwittchen/tap/nodio
```

Alternatively, download `nodio-macos-aarch64.dmg` from the [latest release](https://github.com/pwittchen/nodio/releases/latest).

## What's next

There are a few ideas for later versions: git actions (commit, pull, push and note history), backlinks and `[[wiki links]]`, cross-note references in formulas, workspace-wide queries (e.g. a table of all notes with the `#book` tag), Mermaid and math rendering, CSV import, daily notes and templates, a global quick-capture hotkey and encryption for selected folders.

## Links

- website: [getnodio.app](https://getnodio.app)
- source code: [github.com/pwittchen/nodio](https://github.com/pwittchen/nodio)
- design: [SPEC.md](https://github.com/pwittchen/nodio/blob/master/SPEC.md)
- docs: [CLI](https://github.com/pwittchen/nodio/blob/master/docs/cli.md), [formulas and charts](https://github.com/pwittchen/nodio/blob/master/docs/formulas-and-charts.md)

Released under the Apache 2.0 license.
