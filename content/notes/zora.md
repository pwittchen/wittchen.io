---
title: "zora: a minimal email client for Mac"
date: 2026-12-10T12:00:00+01:00
description: "zora is a calm, minimal macOS email client for Gmail, Outlook and IMAP accounts. I built it as an alternative to Notion Mail after Notion stopped developing it. It's my first paid product as an indie developer: a one-time €99 license with a free 14-day trial."
keywords:
- zora
- email client for Mac
- minimal email app for Mac
- Notion Mail alternative
- Gmail app for Mac
- Outlook email client for Mac
- macOS mail client
- indie developer
tags:
- zora
- email
- macos
- rust
- tauri
- svelte
- indie-dev
- startup
- product
---

<img src="/posts/2026/zora/zora-logo.png" alt="zora logo, a minimal email client for Mac" width="160" style="border: none;">

**[zora](https://zoramail.app) is a calm, minimal email client for macOS.** It works with Gmail, Outlook and any IMAP/SMTP account (iCloud Mail, Fastmail, Yahoo and others), keeps mail on your Mac, opens it instantly and works offline. Its tagline is "email for your Mac, without the noise". I built it as an alternative to Notion Mail, and it's **my first paid product as an indie developer**.

Website: [zoramail.app](https://zoramail.app).

<img src="/posts/2026/zora/zora-x-1-hero.png" alt="zora email client for Mac: inbox with labels and a conversation in the side-peek panel" style="border: none;">

## TL;DR

- **What it is:** a native email app for Mac (macOS 14 or later, Apple Silicon and Intel).
- **Accounts:** Gmail (signed in with Google, labels included), Outlook.com and Microsoft 365 (signed in with Microsoft) and any IMAP/SMTP account, several of them in one window.
- **Who it's for:** people who want a clean, minimalistic, keyboard-first email app for Mac without clutter.
- **Why it exists:** Notion stopped developing Notion Mail. zora is my take on what Notion Mail could have been: better, faster, smarter, more minimalistic, less buggy and more configurable.
- **Price:** a one-time €99 lifetime license, no subscription, with a free 14-day trial. One license covers up to 3 Macs.
- **Privacy:** no zora server between you and your mail, no analytics, no telemetry. AI features are optional and off by default.

## Watch the video

{{< youtube w-k0p-PjDhA >}}

## Why I built zora: a better Notion Mail

I liked Notion Mail. It was clean and quiet, it sat on top of Gmail and it got the basics of a calm inbox right. Then Notion stopped developing it. Bugs stayed unfixed, features I was waiting for never came, and it was clear the app wasn't going anywhere.

I looked around for a replacement. I wanted an email client for Mac that was fast, good-looking, reliable and configurable at the same time, and I couldn't find one that ticked all of these boxes. Some were beautiful but slow, some were powerful but noisy, and most of them wanted a monthly subscription.

So I built my own. **zora is my approach to Notion Mail, but better, faster, smarter, more minimalistic, less buggy and configurable.** If you used Notion Mail, switching takes a minute: Notion Mail worked on top of Gmail, and so does zora. You sign in with the same Google account and your threads, labels (nested ones too), drafts, spam and trash are there, with nothing to export or import. There's a dedicated page about it: [Notion Mail alternative](https://zoramail.app/notion-mail-alternative/).

## Who zora is for

If you're looking for a **clean, minimalistic email app for Mac**, zora is for you. It's made for people who:

- want an inbox that shows content first and stays quiet around it,
- prefer the keyboard over the mouse,
- use Gmail labels and want them to behave like labels, not folders,
- have more than one account (for example Gmail plus Outlook, iCloud or Fastmail),
- would rather pay once than keep paying a subscription,
- care about where their mail and passwords go.

It's not for everyone, and that's on purpose. zora is Mac only (no iPhone, Windows or web version), it doesn't connect to a company's own Exchange server other than over IMAP, and it has no team features. It does fewer things, and tries to do them well.

## Main features

**A calm inbox.** Conversations open in a side-peek panel next to the message list, so you never lose your place. Mail is cached locally, opens instantly and stays readable offline.

**Keyboard first.** There's a command palette on `⌘K`, `J`/`K` to move, `E` to archive, `R` to reply and `⌘F` to search with filters for sender, excluded words, dates and attachment size.

<img src="/posts/2026/zora/zora-x-2-keyboard.png" alt="zora command palette on Cmd+K with keyboard shortcuts for reply, archive and other actions" style="border: none;">

**Snooze and send later.** Press `B` to snooze a conversation: it leaves the inbox and comes back to the top with a notification at the time you choose. The menu next to Send schedules a message or reply for later. Both have their own list in the sidebar, where you can change your mind. They happen on your Mac, not on a server, so zora has to be running. Anything that came due while it was closed or the Mac was asleep is handled when you open zora or wake the Mac.

**Configurable.** Light and dark mode and eighteen color themes, including Nord, Gruvbox, Catppuccin, Rosé Pine, Solarized and Tokyo Night. zora also shares its design language and theme files with my other Mac apps: [nodio](/notes/nodio/), [kayet](/notes/kayet/), [nox](/notes/nox/) and [horin](/notes/horin/).

**AI, only if you want it.** Thread summaries, suggested replies, help with writing and polishing a message, and translation. All of it is off by default. When you turn it on, you choose where it runs: on your Mac with Apple Intelligence or a downloaded local model (no key, mail never leaves the Mac), or with your own OpenAI, Anthropic, Google Gemini or xAI API key. There's no AI plan to buy.

<img src="/posts/2026/zora/zora-x-4-ai.png" alt="zora AI writing menu in the message composer: polish, write from notes, change the tone or make it shorter" style="border: none;">

**Phishing check.** An optional AI security check reads the message source for signs of an attack, like a lookalike domain or a link that goes somewhere else than it says, and explains what it found.

<img src="/posts/2026/zora/zora-x-9-security.png" alt="zora phishing check flagging a dangerous email with a lookalike sender domain" style="border: none;">

**Email for AI agents.** zora has an optional local MCP server and a `zora` command line tool, so Claude Code and other MCP clients can search and read mail, label, archive and save drafts. They never send mail, and the server only listens on your Mac while zora runs.

## Privacy and security

zora has no server of its own between you and your mail. Mail goes from your provider straight to your Mac, passwords and sign-in tokens are stored in the macOS Keychain, remote images are blocked until you allow them, and there are no analytics or telemetry in the app.

zora is verified by Google for Gmail access and passed an independent CASA security assessment. More details are on the [security page](https://zoramail.app/security/).

## Core technologies

zora isn't open-source, so I won't go deep into its internals, but I can share the main building blocks:

- [Rust](https://www.rust-lang.org) for the mail engine: syncing, sending, parsing and the local store,
- [Tauri 2](https://tauri.app) as the app shell, which keeps the app small and native on macOS,
- [Svelte](https://svelte.dev) and TypeScript for the UI,
- SQLite as the local mail cache, which is why everything opens instantly and works offline,
- IMAP, SMTP and OAuth for Gmail and other providers,
- the macOS Keychain for passwords, tokens and API keys.

It's the same stack I use in my other Mac apps, and I'm really happy with it. Rust does the heavy lifting, and the UI stays light.

## My first paid product as an indie developer

Most of my projects so far were open-source and free. zora is different. It's **my first paid product developed as an indie dev**, and it's sold as a one-time lifetime license instead of a subscription. That's possible because zora has no server of its own to pay for every month.

I have to be honest: it's quite challenging. Building the app was the part I knew how to do. Everything around it was new to me: payments and licensing, Google's app verification and a security assessment, a website, documentation, support and, above all, **acquiring new customers**. Writing code is one thing. Getting people to find the app, try it and decide to pay for it is a completely different skill, and I'm learning it as I go.

So if you like zora, the best thing you can do is try it, tell me what you think and share it with someone who's looking for a better email app for Mac. It really helps a one-person product.

## FAQ

**What is zora?**
zora is a minimal email client for macOS that works with Gmail, Outlook and any IMAP/SMTP account. It's made by one independent developer, Piotr Wittchen.

**Is zora a good Notion Mail alternative?**
Yes. zora was built specifically as an alternative to Notion Mail after Notion stopped developing it. Like Notion Mail, it works on top of Gmail, so you sign in with the same Google account and your mail and labels are already there.

**How much does zora cost?**
zora costs €99 once, as a lifetime license with no subscription. Every feature is included in the free 14-day trial, and one license covers up to 3 Macs.

**Which email accounts does zora support?**
Gmail, Outlook.com, Microsoft 365 and any IMAP/SMTP account, such as iCloud Mail, Fastmail or Yahoo. Some organizations have to approve zora before you can sign in with a Microsoft 365 work account.

**Does zora send my email through its own servers?**
No. zora has no server between you and your mail provider. Mail is stored on your Mac, and credentials are kept in the macOS Keychain.

**Does zora require AI?**
No. AI features are optional and off by default. If you turn them on, they run on your Mac or with your own API key.

**What are the system requirements?**
macOS 14 Sonoma or later, on Apple Silicon or Intel Macs.

## Try it

You can download zora and try every feature free for 14 days at [zoramail.app](https://zoramail.app). If you have questions, feedback or find a bug, write to [hello@zoramail.app](mailto:hello@zoramail.app).
