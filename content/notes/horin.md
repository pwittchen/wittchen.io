---
title: "horin: a native macOS calendar without sign-in"
date: 2026-12-05T00:00:00+01:00
tags:
- rust
- tauri
- macos
- calendar
- mcp
- open-source
---

<img src="/posts/2026/horin/horin_logo.png" alt="horin logo" width="180" style="border: none;">

[horin](https://github.com/pwittchen/horin) is a minimalistic, fast, native calendar for macOS, written in Rust with [Tauri](https://tauri.app). It works similar to Notion Calendar: a clean week grid, a sidebar of calendars you can show or hide, keyboard-first navigation and events created by dragging on the grid. Its tagline is "time, on your terms".

The main idea behind it is simple: no sign-in. Google, iCloud, Exchange and CalDAV accounts are added once in **System Settings → Internet Accounts**, and horin reads and writes them through Apple's EventKit. There's no OAuth screen, no API keys and no server of its own. macOS syncs the accounts, and horin just shows them. Google accounts work without horin ever talking to Google.

Website: [wittchen.io/p/horin](/p/horin/).

<img src="/posts/2026/horin/horin_promo.png" alt="horin" style="border: none;">

## A quiet calendar

horin follows the same "macOS-native + Linear" design language as my other apps - [kayet](/notes/kayet/), [nox](/notes/nox/) and zora: generous whitespace, a soft neutral palette, 1px hairlines, crisp system typography and restrained motion. It's meant to look and feel like their sibling, so it reuses their window chrome, sidebar, command palette, settings sheet and theme files.

Features:

- Day, Week, Month and Year views, plus a mini month in the sidebar
- calendars grouped by account, which you can show or hide without affecting other devices
- creating events by dragging on the grid or pressing `C`; moving, resizing, editing and deleting them; alerts as macOS notifications
- a `Join` button for Google Meet, Zoom, Teams, Webex and Slack links
- keyboard-first navigation: command palette (`⌘K`) with event search, single-key navigation and undo
- world clocks and an optional secondary time zone column
- configuration in `~/.horin/config.toml`, applied live, with a Settings window over the same file
- 17 bundled themes, with light and dark modes following the system

What it deliberately doesn't do: invite people, create Meet or Zoom links, or reply to invitations. EventKit treats attendees as read-only and can't do these things for every account type, so horin shows existing attendees and conference links, and for a pending invitation offers `Open in Calendar` to reply there.

## Menu bar

One of the most useful parts of horin is the menu bar item. It shows the next event with a countdown, e.g. `Design review · in 12m`, and clicking it opens a popover with the next event card, a `Join` button, the rest of the day and the first events of tomorrow.

<img src="/posts/2026/horin/horin_menubar.png" alt="horin menu bar" style="border: none;">

There are a few details I care about here. An event starting within the next 15 minutes wins over an event in progress, because that's the one you need to get ready for. While a meeting is running, the text switches to `12m left`. Digits use the monospaced variant of the system font, so the width doesn't jitter every minute. The icon is a small calendar page with today's day number in it, re-rendered at midnight. The item can also show only the countdown, only the icon, or be turned off completely.

Updates are aligned to the start of each minute - there's no per-second timer, so the app wakes up once a minute when it's idle.

## A calendar for AI agents

horin has no built-in AI. It runs no model and holds no API keys. However, it has an optional local MCP server, so AI agents like Claude Code can read calendars, find free time and create events. It's off by default and can be enabled in Settings → MCP. For Claude Code, the setup is one command:

```sh
claude mcp add --scope user horin -- /Applications/horin.app/Contents/MacOS/horin mcp
```

`horin mcp` is a stdio bridge to the running app. It reads the port and token from `~/.horin/mcp.json` (readable only by the user and present only while the server runs), so the client's config never holds the token. The server listens on 127.0.0.1 only, refuses requests from browsers (any `Origin`) and from other host names (DNS rebinding), and requires a bearer token kept in the Keychain.

Available tools: `list_calendars`, `list_events`, `get_event`, `search_events`, `next_event`, `find_free_time`, `create_event`, `update_event`, `delete_event` and `open_in_horin`. Turning off `Allow changes` makes it read-only. Changes made by an agent show up in the window immediately and can be undone with `⌘Z`. While the server runs, a plug icon sits in the sidebar, and a green dot on it means that a client was active in the last 5 minutes.

## Command line

The app binary doubles as the `horin` command:

```sh
horin today                                         # today's agenda
horin week                                          # the next 7 days
horin next                                          # what the menu bar shows
horin free 1h --days 3                              # free slots of an hour
horin add "Deep work" tomorrow 9:00-11:00 -c Work   # create an event
horin edit Standup --start 9:30                     # move the next "Standup"
horin search dentist --json                         # machine-readable output
```

The command doesn't touch EventKit itself. It asks the running app to do the work over a local Unix socket (starting it in the background when needed), because macOS grants calendar access to horin, not to your terminal.

## Under the hood

horin is built with Tauri 2. The core is Rust (edition 2024) and the frontend is vanilla TypeScript built with Vite - no framework, just like in kayet. Dates on the frontend are handled by a few small helpers on top of `Intl`, without moment or date-fns.

EventKit is accessed directly from Rust via `objc2` and `objc2-event-kit`, without any Swift helper. All EventKit calls run on a dedicated calendar thread that owns the `EKEventStore`. Tauri commands send requests to it over a channel and await the reply, so the UI thread never blocks on a fetch. Overlap layout of events in the time grid and search are done in Rust as well. The frontend receives already positioned blocks and only renders them.

Privacy was an important part of the design:

- no network access except the update check on GitHub Releases - the CSP blocks everything else
- event data stays in memory; nothing from calendars is written to disk - no cache file, no logs with event titles
- the webview has no generic filesystem or shell access, and opening URLs is limited to `http(s)`, `mailto`, `tel`, `maps` and known meeting schemes

As usual, I set performance targets up front:

| Metric | Target |
|---|---|
| Cold start to a painted week with ~2,000 events | < 300ms |
| Switching period / view | < 16ms cached, < 80ms uncached |
| Scrolling and dragging events | 60 fps (120 fps on ProMotion) |
| Menu bar popover opening | < 50ms |
| Idle CPU | ~0% (one wake per minute) |
| Memory | < 80MB main window, < 30MB menu bar only |
| Search over ±1 year, first results | < 100ms |

To keep memory low, the main webview is destroyed after 10 minutes of being hidden and rebuilt when opened again, while the popover window is pre-created at startup so it opens instantly.

Like nox and my other recent projects, horin was built with agentic coding, starting from a detailed [SPEC.md](https://github.com/pwittchen/horin/blob/master/SPEC.md), which is the source of truth for its behaviour. Releases are built by GitHub Actions, signed and notarized, and horin checks GitHub Releases for a new version once a day.

## Install

horin requires macOS 14 or newer, on Apple Silicon or Intel:

```sh
brew install --cask pwittchen/tap/horin
```

Alternatively, download the `.dmg` for your architecture from the [latest release](https://github.com/pwittchen/horin/releases/latest) and drag horin into Applications.

## What's next

There are a few ideas for later versions: natural-language quick add ("Lunch with Ana tomorrow 1pm"), a `Join` action on notifications, an agenda view, reminders in the sidebar, a time zone converter, widgets and Shortcuts integration, and importing `.ics` files by dragging them onto the window.

## Links

- website: [wittchen.io/p/horin](/p/horin/)
- source code: [github.com/pwittchen/horin](https://github.com/pwittchen/horin)
- design: [SPEC.md](https://github.com/pwittchen/horin/blob/master/SPEC.md)

Released under the Apache 2.0 license.
