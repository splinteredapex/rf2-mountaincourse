# What a commercial game's lap video teaches about drawing the course (19 Dec 2026)

Chris, 19 Dec: "It's from the official TT game with John McGuinness commentary. How did they render the world so
perfectly? Can we learn anything from this video?" The video: the publisher's "TT Isle of Man - Full Lap Commented by
John McGuinness" (2018, 18 min 52 s, 1080p), watched as 33 frames across the lap (private copy and sheets in
`work/game_video_review/`, never committed).

**The rule for this source.** It is another studio's work. We look at it only to see *why* a drawn roadside reads as
real: technique, never content. Nothing from it is copied, traced, measured or used to place anything; where things
are and what they look like still come from the films and the map (`CLAUDE.md` "Art and sources"; `data-sources.md`
"other game versions: No" stands for data). Everything below is SEEN in frames of a compressed video unless marked.

## What does the work in their picture

1. **Light and tone before detail.** Greens are dark and muted; the inside and foot of every hedge and tree is near
   black and only the outer leaves catch light; the sky is bright and hazy; the road under trees is deep shade with
   soft dappled sun. Much of it is the camera: tone mapping, bloom, sun glare and a sheen on the Mountain road, lens
   flare, and a strong motion blur that smears everything within a few metres of the rider.
   Our offline renders show the opposite: evenly lit, saturated mid-greens, every facet readable.
2. **Hedges are simple shapes with a fine leaf skin.** The volume is plain (a clipped hedge is nearly a box). What
   reads as leaves is a small-scale, high-contrast leaf texture, small leaf cards standing proud of the top edge, and a
   dark-to-light gradient from foot to top. No ridge or facet shows through it.
3. **The foot is never seen.** A continuous strip of long grass and white umbellifers covers the join between tarmac,
   verge and hedge or wall on almost every rural frame. Nothing meets the road in a clean line.
4. **Trees are crowns, not trunks.** Dense crowns of many small cards, dark inside, meeting over the road. Trunks are
   mostly hidden by the verge growth and the hedge.
5. **Distance is layers in haze.** Field patchwork with hedge lines and clumps of trees, each ridge paler and bluer than
   the one in front, fading into a bright sky with no hard horizon line.
6. **Verticals give the speed.** Telegraph poles with wires, regular fence posts with wire on the Mountain, lamp
   columns, chimneys.
7. **The road is dark and worn**, with a broken white edge line and black-and-white kerbs only at the corners.

It is not perfect, and not our standard for truth: buildings are plain boxes with good textures, crowds are flat
cut-outs, and its roadside is generic planting, not the wall, gate and hedge that stand at each place. Our film survey
is the stronger base. Their advantage is the picture, not the facts.

## What we cannot copy, and why (ESTIMATED from what rFactor 2 offers)

- The motion blur, bloom, flare and colour grade are their own engine's camera. rFactor 2 has a small post-effects
  setting and no such blur, and the rigs draw 5760 x 1080 at 120 Hz where a console title drew one screen at 30 to 60.
  Near detail that their blur hides, ours shows: our hedges are judged sharp, at arm's length, on three projectors.
- Alpha-card foliage as dense as theirs costs overdraw, which is our frame-rate limit at 2.0-2.5 km already (T-002).

## What we take from it (each goes to a task; none is a new rule)

| Lesson | Where it goes |
| --- | --- |
| Hedge: fine leaf skin, card fringe on the top edge, dark foot, shading that hides facets; simple volume | T-091 part 1 (sent to the session at work on it, 19 Dec) |
| The verge strip that hides every foot: long grass and umbellifers, continuous, 0.5-1.5 m | T-012, raised to priority 1 behind the hedges |
| Darker, less saturated greens with a dark interior and lit outer leaves, trees and hedges alike | T-022 (judged in the game with Chris: albedo and vertex shade are ours to set; the grade is not) |
| Paler, bluer far ridges and no hard horizon | T-064 |
| A brighter, hazier sky and lower sun for showing the track | T-022: a weather and time-of-day setting for the rigs, tried on a drive |
| Poles and wires as speed cues | Already drawn (`docs/pole-audit.md`); nothing to do |
