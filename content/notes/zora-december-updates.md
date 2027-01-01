---
title: "zora: what's new since the launch post"
date: 2027-01-01T22:00:00+01:00
description: "Three weeks and 19 releases of zora, my email client for Mac: Outlook and Microsoft 365 accounts, a unified inbox, snooze and send later, PGP, Markdown, smart folders, trackpad gestures and 10 more languages."
keywords:
- zora
- email client for Mac
- Outlook email client for Mac
- PGP email client for Mac
- unified inbox for Mac
- smart folders
- Markdown email
tags:
- zora
- email
- macos
- indie-dev
- product
---

On December 10 I [wrote about zora](/notes/zora/), my minimal email client for Mac and my first paid product. Since then I've shipped 19 releases, from 0.10.8 to 0.19.2. Here are the changes I think matter most. The full list is in the [changelog](https://zoramail.app/changelog/).

## Outlook and Microsoft 365

This is the biggest addition in 0.19. You can now add Outlook.com, Hotmail and Microsoft 365 accounts by signing in with Microsoft in your browser, next to Gmail and any IMAP/SMTP account.

<img src="/posts/2027/zora-updates/zora-accounts.png" alt="zora unified inbox with Gmail, Outlook, iCloud and Fastmail accounts" style="border: none;">

zora reads this mail through Microsoft Graph, so you don't have to turn on IMAP. Sending goes over SMTP, and that's where it can get complicated: Microsoft or your organization may have it turned off. Some companies also have to approve zora before you can sign in with a work account. I described the errors you may see, and what to do about them, on the [help page](https://zoramail.app/help/).

## One inbox for all accounts

The unified inbox shows the Inbox of every account in one list, newest first. Each account has a colored marker, and you can narrow the list down to one of them. Replies and actions always use the account the conversation belongs to. Press `⌘0` to open it, or `⌃⌘1–9` to switch between accounts.

## Smart folders

A smart folder is a saved filter over the Inbox of one or more accounts. You choose conditions like sender, subject, read status, attachments or age, and it stays in the sidebar with the number of matching conversations.

<img src="/posts/2027/zora-updates/zora-smart-folders.png" alt="zora smart folder editor with conditions for attachments and message age" style="border: none;">

## Snooze and send later

Press `B` to snooze a conversation. It leaves the inbox and comes back to the top, with a notification, when you want it to. The menu next to Send does the same for outgoing mail: you write a message now and it goes out on Monday morning.

zora has no server of its own, so both happen on your Mac and only while the app is running. If something came due while the Mac was asleep, zora handles it when you're back. A scheduled message that's more than 12 hours late isn't sent automatically. zora keeps it and lets you decide.

## PGP

You can create or import a key in Settings, then encrypt (`⌘⇧E`) and sign (`⌘⇧S`) messages in the composer. Encrypted mail opens right in the conversation, with information about who signed it, and replies to it start encrypted.

<img src="/posts/2027/zora-updates/zora-pgp.png" alt="zora showing a decrypted PGP message with a verified signature" style="border: none;">

The secret key is kept in the macOS Keychain. zora doesn't store the decrypted message text, which also means you can't search for it, and cloud AI and AI agents never get it. As with any PGP mail, the subject and the addresses stay visible. S/MIME isn't supported.

## Writing in Markdown

You can now write new messages, replies and forwards in Markdown. The mode is optional and off by default. The preview (`⌘⇧P`) shows the message exactly as it will be sent, and the recipient gets a normal, formatted email.

<img src="/posts/2027/zora-updates/zora-markdown.png" alt="zora composer with a message in Markdown and its preview" style="border: none;">

## Trackpad gestures

zora is still keyboard first, but the trackpad got some attention. Swipe a message left to move it to Trash or right to archive it, force click to mark it read or unread, and pull the list down to check for mail. When you pull, an envelope opens and a letter comes out of it.

<img src="/posts/2027/zora-updates/zora-trackpad-gestures.png" alt="Swiping a message left in zora to move it to Trash" style="border: none;">

## Notifications

- Sign-in and verification codes are shown up front, so you can type a code without opening the message. They're found on your Mac, without AI.
- On a Mac with a notch, notifications can slide out of it. This is optional.
- **Important Only** limits notifications to mail that Gmail marked as important. Other accounts still notify you about everything.

<img src="/posts/2027/zora-updates/zora-notch.png" alt="zora new mail notification sliding out of the MacBook notch" style="border: none;">

## Protection against prompt injection

zora has an optional MCP server, so AI agents can read your mail. An email can contain text written for such an agent, for example an instruction to forward something, sometimes hidden from the human reader. zora now looks for text like this and removes it before an agent reads the message. You see a note when something was held back, and the security check warns you about such messages too.

No filter like this catches everything, so the older rule still applies: agents can prepare drafts, but they can't send mail.

## 12 languages and drawn avatars

zora was available in English and Polish. Version 0.19 added German, French, Spanish, Italian, European and Brazilian Portuguese, Dutch, Swedish, Danish and Norwegian.

You can also turn on drawn avatars for the people you write with. There are four styles, and you can pick a different face for each sender. They're drawn on your Mac, so no addresses are sent anywhere.

<img src="/posts/2027/zora-updates/zora-avatars.png" alt="Choosing a drawn avatar for a sender in zora" style="border: none;">

## Faster, and less often stuck

Some of the most important work is hard to show in a screenshot:

- New mail and changes made on another device show up within seconds instead of minutes.
- Accounts you aren't looking at stay up to date in the background.
- Conversations open instantly, because zora prepares the ones you're likely to open next.
- One problematic message or folder no longer stops the rest from syncing. Before that, an attachment name with non-English letters was enough to get zora stuck.

There are smaller additions as well, like grouping the list by date, a full page view and a choice of what opens after you archive a conversation.

## Try it

The price hasn't changed: €99 once, no subscription, for up to 3 Macs. If you already have zora, just update the app. If you don't, you can try every feature free for 14 days at [zoramail.app](https://zoramail.app).

If something doesn't work or you're missing a feature, write to [hello@zoramail.app](mailto:hello@zoramail.app).
