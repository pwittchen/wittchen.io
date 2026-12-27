---
title: "varun.surf: a redesign"
date: 2026-12-27T19:00:00+01:00
description: "varun.surf, my kite spot database and wind forecast site, has a new look: redesigned spot cards, a command palette, keyboard shortcuts, one icon set and calmer empty states. It also grew to 942 spots in 60 countries."
tags:
- kitesurfing
- design
- frontend
- javascript
- css
- open-source
---

[varun.surf](https://varun.surf), my [kite spot database and wind forecast site](/notes/varun-surf/), has a new look. I went through the whole web frontend, from the spot cards to the error messages, and restyled it into one compact, line-drawn design. The main commit touched 51 files, with about 3200 lines added and 2600 removed.

{{< rawhtml >}}
<img src="/posts/2026/varun-redesign/varun_redesign_hero.png" alt="Redesigned varun.surf wind map on the web next to the Android app" style="border: none;">
{{< /rawhtml >}}

## Watch the video

There's also a one-minute video that shows varun.surf in action:

{{< youtube id="lb8X-2_qyp4" title="varun.surf promo video" >}}

## Before and after

This is how the site looked before:

{{< rawhtml >}}
<img src="/posts/2026/varun/varun_web.png" alt="varun.surf before the redesign, with a long sidebar and filled icons" style="border: none;">
{{< /rawhtml >}}

And this is the new version:

{{< rawhtml >}}
<img src="/posts/2026/varun-redesign/varun_redesign_overview.png" alt="varun.surf after the redesign, with a short sidebar, view switch in the header and new spot cards" style="border: none;">
{{< /rawhtml >}}

The sidebar had collected almost everything: views, filters, tools, links and admin pages, in five groups. Each spot card showed a full timestamp, a row of links and a table where wind, gusts, temperature and waves all competed in different colours.

## What changed

**Spot cards.** The current wind is now the biggest thing on the card. Below it, a small sparkline shows the wind for the coming days, with gusts shaded and a reference line at 12 knots. In the table, only wind and gusts are coloured. The drag handle and external links stay hidden until you hover over the card, and are always visible on touch screens.

**Navigation.** The view switch (grid, list, map, globe) and the filters (favorites, firing now, live stations) moved from the sidebar to the header, right above the content they change. Theme and language went into a settings menu at the bottom of the sidebar.

**No more hero banner.** The main page used to have a banner with a random spot photo. It had its own toggle, its own stored setting and even a dialog explaining how to bring it back after you closed it. I removed all of it, so the page now starts with the spots.

**One icon set.** Filled icons were replaced with a single line-drawn set, shared by the sidebar, the header, the mobile menu and the TV view.

**Everything else, too.** The status, sources, metrics and privacy pages, the TV view and the embeddable widget got the same treatment. The widgets are also shorter, so they take less space on your website.

## Command palette and keyboard shortcuts

With over 900 spots, scrolling isn't a good way to find one. Press `Ctrl+K` or `⌘K` and you can jump to any spot or country, or run a command like switching the view, changing the theme or opening the kite calculator.

There are also shortcuts for people who prefer the keyboard:

| keys | action |
|------|--------|
| `G` then `S` / `G` / `L` / `M` / `O` | go to spots, grid, list, map or globe |
| `J` / `K` | move through the spots |
| `Enter` | open the selected spot |
| `F` | add it to favorites |

The palette has a simple implementation that I like: a command presses the button that's already on the page. It does exactly what the button does, and if a page doesn't have the button, the command isn't listed. There's no second copy of the logic to keep in sync.

The regular search field got better as well. It now suggests matching spots while you type, in every view. On the map, picking a suggestion flies you to the spot.

## Empty and error states

The old error messages were red boxes with emoji. Now there's one neutral panel with a line icon, a short message and a way out. If no spots match, it tells you which filters are active and lets you clear them. If loading fails, there's a "try again" button. I rewrote the messages in English and Polish, too.

It's a part of the UI that's easy to forget, because you rarely see it when everything works. It's also where a visitor needs help the most.

## Maps and the 3D view

The wind map keeps its heatmap, particles and timeline, and its side panel is tidier: the scrollbar shows up only when you scroll, and the forecast table fits without scrolling sideways.

{{< rawhtml >}}
<img src="/posts/2026/varun-redesign/varun_redesign_wind_map.png" alt="varun.surf animated wind map with the hourly forecast timeline" style="border: none;">
{{< /rawhtml >}}

The [3D view](/notes/varun-surf-3d-view/), which I described earlier this month, now has an hourly forecast slider under the scene. You can move through the forecast and watch the water and the wind streaks change. The slider shares the selected hour with the wind map, so switching tabs doesn't lose your place.

{{< rawhtml >}}
<img src="/posts/2026/varun-redesign/varun_redesign_spot_3d.png" alt="varun.surf 3D view of a kite spot with live wind conditions" style="border: none;">
{{< /rawhtml >}}

## More spots, and a CLI

Not everything new is visual. Since the first post in October:

- the database grew from about 830 to **942 spots in 60 countries**, including 104 new spots in Sweden and the first ones in Madagascar,
- there's a command-line client called `varun`, written in Rust, with its own page at [varun.surf/cli](https://varun.surf/cli),
- spots that are missing a forecast are now retried every 15 minutes, instead of waiting up to 3 hours for the next full update.

## Still vanilla

The stack didn't change. The frontend is still plain JavaScript, HTML and CSS, bundled with Bun, with no framework.

One bug from the process is worth sharing. The CSS minifier removed the space before a colon, so `.a :is(.b)` became `.a:is(.b)`. The first selector matches a descendant and the second matches the element itself, so the minified styles meant something different from the source. The build now keeps that space.

## Try it

Open [varun.surf](https://varun.surf), press `Ctrl+K` or `⌘K` and type the name of your favourite spot. There's also the [Android app](https://play.google.com/store/apps/details?id=surf.varun.app) for checking the wind on the beach.

{{< rawhtml >}}
<img src="/posts/2026/varun-redesign/varun_redesign_web_android.png" alt="varun.surf on the web and on Android" style="border: none;">
{{< /rawhtml >}}

If something looks off or a spot is missing, open an issue on [GitHub](https://github.com/pwittchen/varun.surf/issues).

See you on the water! 🤙 🌊
