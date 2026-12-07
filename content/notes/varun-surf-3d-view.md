---
title: "varun.surf: 3D view of kite spots"
date: 2026-12-07T21:00:00+01:00
tags:
- kitesurfing
- javascript
- three-js
- webgl
- open-source
---

A few weeks ago I wrote about [varun.surf](/notes/varun-surf/), my kite spot database and wind forecast site. Since then, every spot page on desktop has a new tab next to **Map** and **Wind Map**: **3D View**. It shows the few kilometres around a spot as a 3D scene with the real terrain, satellite imagery, water moving with the wind and wind streaks flowing over it. You can rotate it, pan it and zoom in.

{{< rawhtml >}}
<img src="/posts/2026/varun3d/varun_3d_spot_page.png" alt="varun.surf spot page with the 3D view tab open for Tarifa, Valdevaqueros" style="border: none;">
{{< /rawhtml >}}

## Why

A flat map tells you where the spot is. It doesn't tell you much about what the place looks like. When you go to a new spot, you want to know where the beach is, how the coastline bends, whether there's a dune or a hill upwind and which way the wind blows relative to the shore. The 3D view answers most of these questions at a glance. You can also combine it with the forecast: the scene shows the wind for the hour you're looking at, so you can see whether it's side-shore, onshore or offshore without doing the maths in your head.

## What's in the scene

The scene covers about 8 km around the spot, which is roughly the area where a session actually happens: the beach, the water in front of it and the land around it.

- **Terrain** comes from [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Terrarium encoding, about 10 m per pixel), so dunes, cliffs and hills have their real shape.
- **Imagery** is the same Esri satellite layer the map tab uses, draped over the terrain.
- **Water** is an animated shader with waves driven by the wind, a sun glint and whitecaps once it blows harder than about 15 knots.
- **Wind streaks** follow the live or forecast wind speed and direction of the spot. Gusts roll through as bands moving downwind. Real wind would crawl across an 8 km scene, so the streaks move about 22 times faster than the real thing.
- **Sky and light** use the real sun direction for the spot's location and time. The elevation is kept in a flattering range, so the scene still has light at night and doesn't look flat at noon. The camera starts looking towards the sun, so the water catches the glint.
- **Haze** at the edges of the area, so the scene fades out instead of ending as a cut-out square.

A small box in the top left corner shows the wind, gusts and direction, and whether they come from a live station or the forecast.

{{< rawhtml >}}
<img src="/posts/2026/varun3d/varun_3d_view.png" alt="varun.surf 3D view of Tarifa, Valdevaqueros with wind streaks over the water" style="border: none;">
{{< /rawhtml >}}

## How it's built

The whole feature lives in one frontend module, `common/spot3d.js`, written with [three.js](https://threejs.org). I didn't want to make the spot page heavier for everyone, so three.js is loaded from unpkg only the first time someone opens the tab, the same way d3 is loaded for the globe view.

A few details I found interesting while building it:

- **Where is the water?** The terrain and the imagery don't say directly which pixel is sea. Using height alone floods polders and coastal lowlands, and using colour alone turns shadows into lakes. So the app bakes a water mask: a pixel is water when it's well below sea level, or close to sea level and looks like water in the imagery.
- **The sun** is computed from the day of the year, the time and the spot's coordinates (declination and hour angle), without any library.
- **Camera controls** are custom: drag to rotate, right-drag to pan, scroll to zoom, a slow idle spin until you touch it and a button to reset the view.
- **Surviving refreshes**: the spot card is rebuilt every minute when new live conditions arrive. The scene is kept across these rebuilds, so it doesn't reload the terrain and lose your camera position every minute.

The tab is offered only on the desktop layout and only when the browser supports WebGL 2. If it doesn't, the tab isn't shown at all, so nobody sees a tab that can't work. Labels are available in English and Polish, like the rest of the site.

## Summary

The 3D view doesn't replace the forecast, but it's a nice way to get to know a spot before you drive there, and it's fun to watch the wind blow over a place you know. Open any spot on [varun.surf](https://varun.surf) on a desktop browser and click **3D View**. The source code is on [GitHub](https://github.com/pwittchen/varun.surf).

See you on the water!
