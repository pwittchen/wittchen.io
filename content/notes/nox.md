---
title: "nox: a native macOS terminal for AI agents"
date: 2026-11-28
tags:
- rust
- gpui
- macos
- terminal
- ai
- open-source
---

<img src="/posts/2026/nox/nox_logo.png" alt="nox logo" width="180" style="border: none;">

[nox](https://github.com/pwittchen/nox) is a minimalistic, fast, native terminal for macOS, written in Rust with [GPUI](https://github.com/zed-industries/zed/tree/main/crates/gpui) - the GPU UI framework behind the [Zed](https://zed.dev) editor. It splits panes and manages tabs the way iTerm does, but it's also built around something I do every day now: running several AI coding agents side by side.

These days a lot of my terminal tabs aren't shells, they're Claude Code sessions. One refactors the backend, another reviews it, a third runs the tests. A regular terminal has no idea about any of that - it doesn't know which tab is waiting for me, it can't let one agent tell another that it's done, and after a reboot all those conversations are gone. I wanted a terminal that stays quiet and fast like a terminal should, but knows what's running in it.

Website: [noxterminal.app](https://noxterminal.app).

<img src="/posts/2026/nox/nox_promo.png" alt="nox" style="border: none;">

## A quiet terminal

The prompt and its output are the only things that matter on screen. The chrome is thin and neutral, and the look follows the same "macOS-native + Linear" language as my other apps, [kayet](/notes/kayet/) and zora: a soft neutral palette, 1px hairlines, crisp typography and restrained motion.

The basics are what you'd expect:

- vertical and horizontal splits, nested arbitrarily
- tabs on top, at the bottom, or in a left sidebar
- a command palette (`⌘K`), find, clickable links and native context menus
- 17 bundled themes and JetBrains Mono by default, with a few other bundled fonts to choose from
- configuration in a single `~/.nox/config.toml`, applied live on save, and a Settings window that edits the same file (comments in it are preserved)
- automatic updates from GitHub Releases

## Workspaces

On top of tabs there are workspaces: named groups of tabs, usually tied to a project directory. Each one has its own tabs, splits and agents, and switching between them is instant (`⌘P`, or `⌃⌘1…9`). `nox .` in a terminal opens the current folder as a workspace, and a project can describe its own tabs and startup commands in `.nox/workspace.toml`.

Closing nox and opening it again brings everything back: every workspace with its tabs, splits and working directories. The session is written atomically on every structural change and periodically, so it survives a crash or a reboot too, not only a clean `⌘Q`. Shells start fresh and scrollback isn't kept - but agents are resumed, which is the part that really matters.

## A host for AI coding agents

nox detects which panes run an agent (Claude Code, Codex, Gemini CLI and others) and tracks its state: **working**, **needs input**, **idle** or **exited**. The state shows up as a dot on tabs and workspaces, and when an agent needs me, nox plays a chime and sends a notification. Two shortcuts I use all the time:

- `⌘⇧A` - the agents panel: every agent in every workspace, with its state and how long it's been in it (`needs input · 30s`), git branch, unread messages and claims
- `⌘J` - jump to the agent that has waited for me the longest; pressing it again cycles through the rest

State detection works without any setup (from OSC notifications, terminal titles and, as a last resort, output activity), but it's more precise with hooks. "Install Agent Hooks…" in the command palette adds Claude Code hooks that report the state and the session id. It shows the change to the settings file as a diff first and writes it only after confirmation - nothing gets installed silently.

The session id is what makes resuming reliable. Several agents of the same kind often work in the same directory, so `claude --continue` would open the same conversation twice. Knowing the id, nox relaunches each agent with `claude --resume <id>` in the pane, directory and workspace it ran in. nox itself stores no conversation content - it only uses each agent's own resume feature.

A few smaller things around agents:

- **New Agent in Worktree…** creates a `git worktree` with a new branch and starts an agent in it, so parallel agents don't trip over each other; when it's closed and clean, nox offers to remove it
- **Send Selection to…** (`⌘⇧S`) sends the selection or the last command output to another pane as a paste, without pressing enter, so I can add a prompt around it
- `⇧↵` inserts a newline in an agent's prompt instead of submitting it
- while any agent is working, nox keeps the Mac from going to sleep, so a long run isn't cut short

It's worth saying what nox doesn't do: it has no built-in AI. It runs no model, has no chat, holds no API keys and sends nothing to any AI service. It hosts agents; it isn't one.

## Agents talking to each other

This is the part I was most curious about. Every pane has a `nox` CLI on its `PATH` and its own identity (a per-pane token in the environment), so agents in different panes can cooperate through nox:

```sh
nox name backend                        # name this pane
nox status working -m "refactoring"     # report state
nox msg reviewer "feat/x is ready"      # message another pane; it reads `nox inbox`
nox wait backend                        # block until backend finishes its turn
nox claim src/parser/ -m "rewriting"    # advisory file claims (exit 3 on conflict)
nox spawn --split right -- cargo test   # open a helper pane
```

A workspace is a team: by default, a pane sees and talks only to panes of its own workspace. A reviewer agent can `nox wait backend`, then read its last output with `nox read backend --last-output`. Claims are advisory locks on files or directories - they aren't enforced on the filesystem, but an instruction like "claim files before editing them" in `CLAUDE.md` is enough for agents to stop editing the same files. An orchestrating agent can spawn helpers in splits or tabs, which are ordinary, visible panes I can watch, type into and close.

The same operations are available as MCP tools, so the setup for Claude Code is one command:

```sh
claude mcp add nox -- nox mcp
```

Everything goes through a Unix socket in `~/.nox/run/` (current user only, never a network port) and stays visible to me: every message, send, spawn and claim lands in an Activity log. There are a few guards too - text can be typed only into agent panes, not plain shells (that would run commands), a send waits if I've just been typing in the target pane, and a pane sending more than 20 messages in 10 seconds gets stopped with a notice, so two agents can't get stuck in a loop.

## Under the hood

nox is fully native - there's no web view anywhere. The terminal grid is the product, so it's drawn by the same GPU renderer as the rest of the UI, with no web view, IPC or JavaScript in the keystroke-to-pixel path. GPUI renders on Metal, paces frames with the display link (120 Hz on ProMotion), redraws only when something changes and shapes text with Core Text, so fonts look like in other Mac apps.

Terminal emulation (VT parsing, the grid, scrollback) is based on [alacritty_terminal](https://github.com/alacritty/alacritty), the core of the Alacritty terminal. Zed's built-in terminal uses exactly this pair, which proved the approach and gave me reference code to look at. nox adds its own rendering, UI and agent features on top.

At runtime, nox is a single process. GPUI owns the main thread, every pane's PTY has its own I/O threads, and agents running inside panes talk back to the app through the `nox` CLI over a Unix socket:

```
+------------------------ nox-app (one process) --------------------------+
|                                                                         |
|  main thread: GPUI on Metal                                             |
|  +-------------------------------------------------------------------+  |
|  |  workspaces -> tabs -> split trees    palette, settings, dialogs  |  |
|  |                                                                   |  |
|  |  +-----------------+  +-----------------+  +-------------------+  |  |
|  |  | Pane            |  | Pane            |  | Coop (workspace)  |  |  |
|  |  |  grid renderer  |  |  grid renderer  |  |  message bus      |  |  |
|  |  |  agent tracker  |  |  agent tracker  |  |  claims, waiters  |  |  |
|  |  +--------^--------+  +--------^--------+  +---------^---------+  |  |
|  +-----------|--------------------|---------------------|------------+  |
|              | dirty signal       |                     | requests      |
|     +--------+--------+  +--------+--------+  +---------+---------+     |
|     | Session         |  | Session         |  | IPC server        |     |
|     | reader / writer |  | reader / writer |  | token auth        |     |
|     | threads, Term   |  | threads, Term   |  | (nox_ipc)         |     |
|     +--------+--------+  +--------+--------+  +---------^---------+     |
|  config.toml |                    |                     |               |
|  watcher     |                    |                     |               |
+--------------|--------------------|---------------------|---------------+
               | PTY                | PTY                 | Unix socket
         +-----v------+       +-----v------+              |
         | zsh        |       | claude     |--------------+
         |            |       | (an agent) |  nox msg / wait / claim
         +------------+       +------------+  (nox CLI or nox mcp)
```

The code is a Cargo workspace of ten crates. Only the UI crates depend on GPUI and only one touches AppKit (through `objc2`), so the rest - PTY sessions, layout, agent state, the message bus, IPC, config, themes - is plain Rust, tested without either. Even the UI is tested on GPUI's headless test platform, with real panes spawned in test windows.

Each pane has its own reader thread. It parses PTY output in chunks and holds the lock for at most ~1 MiB or 4ms at a time, so the UI can always paint. Rendering only ever shows the latest state once per frame, so `cat` of a huge file doesn't build up a queue, and `^C` is written to the PTY directly from the UI thread, so it never gets stuck behind output. Hidden tabs keep parsing but don't paint, and idle is really idle.

As with kayet, I set performance targets up front, measured on an M1 MacBook Air (the slowest supported machine):

| Metric | Target |
|---|---|
| Launch to first prompt (warm) | < 150ms |
| Keypress to glyph on screen | < 8ms p50, < 12ms p99 |
| `cat` of a 100MB text file | < 2s, `^C` stops within 50ms |
| New tab / split to prompt | < 50ms |
| Switching workspace (10 tabs each) | next frame (< 16ms) |
| Memory, 1 tab, 1 pane, idle | < 60MB |
| CPU, idle with 10 panes | ~0% |
| Control socket request (`nox ls`, `nox msg`) | < 5ms p99 |

Parser throughput and other hot paths are covered by criterion benchmarks. Releases are built by GitHub Actions after pushing a version tag: the app is signed, notarized, packaged into a `.dmg` and published to GitHub Releases. The built-in updater checks GitHub Releases daily and verifies the download (SHA-256 and the Developer ID signature) before replacing the app.

Like my other recent projects, nox was built with agentic coding, starting from a detailed [SPEC.md](https://github.com/pwittchen/nox/blob/master/SPEC.md) that is the source of truth for its behaviour.

## Install

nox requires macOS 13 or newer on Apple Silicon:

```sh
brew install --cask pwittchen/tap/nox
```

This installs `nox.app` and the `nox` CLI. Alternatively, download the `.dmg` from the [latest release](https://github.com/pwittchen/nox/releases/latest).

## What's next

The [roadmap](https://github.com/pwittchen/nox/blob/master/ROADMAP.md) has a few unfinished spec items (Kitty keyboard protocol, hook installers for Codex and Gemini CLI) and one bigger planned feature: remote agents over SSH. The idea is that agents running on a VPS inside a nox pane join the local workspace's team, with state, names, messages and claims working the same way as for local ones. Later on: multiple windows, inline images, tmux control mode and maybe builds for other platforms.

## Links

- website: [noxterminal.app](https://noxterminal.app)
- source code: [github.com/pwittchen/nox](https://github.com/pwittchen/nox)
- design: [SPEC.md](https://github.com/pwittchen/nox/blob/master/SPEC.md) and [ARCH.md](https://github.com/pwittchen/nox/blob/master/ARCH.md)

Released under the Apache 2.0 license.
