# Milntown, the estate's corner at the Glen Auldyn Road mouth (about 36,885-36,905 m, right)

T-047, 19 Dec 2026. Chris, after 0.36.0: "Milntown estate entrance and signage missing." Switch:
`scenery.milntown_entrance` in `config/course.yaml`. False gives 0.40.4 (the walls at the corner and nothing else).

Words: **SEEN** = in a film frame or photo; **ESTIMATED** = a rule or a guess.

## Where

On the right at the map's Glen Auldyn Road mouth (lap 36,890, bellmouth about 36,885-36,898), opposite the white
lodge on the left (map 36,906 / 36,919 L), just after the 30 limit roundels (map 36,886, both sides).

**The films' alignment runs 30-40 m late here.** The 2022 car film at 2080.8 s is labelled 36,916, but the car is
about 8 m short of the mouth's near corner (about 36,877); its anchor at 2083.0 s (36,962, green building abeam) shows
that building still 20-30 m ahead. The roadside survey rows for this stretch (the estate wall from 36,904 R, "white
estate information board" at 36,904 R, "open space" at 36,933 R) carry the same error. So everything here is tied to
the mapped mouth and the lodge, which both films show opposite each other, not to the rows' stations.

## What the films show

- SEEN, 2022 car film 2080.8-2081.6 s (pre-TT, April, bare trees; full-size frames): **no gate piers and no gates at
  the road.** The near wall ends square at the mouth; the mouth has a white edge line across it; the far wall (grey
  rubble, about 1.0-1.2 m, mossy, uncoped: the long estate wall that runs on towards Milntown corner) curves round the
  far corner. At that corner a **blue "no through road" sign** on a grey post. Just past it, **behind the wall on the
  estate's lawn, a large white board on two dark posts**, about twice as wide as high, its bottom about a metre above
  the wall top, turned towards the traffic coming: a **green title line**, a smaller line under it, two lines of dark
  small print at the bottom. Open parkland under tall copper beeches behind.
- SEEN, 2023 onboard 747.9-748.1 s (sun, race week): the same board and blue sign at the far corner, red and yellow
  race-day barriers at the mouth.
- SEEN, Harrison 2025 611.4 s: the white board on its posts at the right (corroboration only, the wide lens is blurred).
- No film reads the board's words.

## The house

**Milntown House is not seen from the road** in any of the three films. Map: footprint 873 m2 ("Milntown Estate &
Gardens", alternate name "Milntown House"), centroid about 165 m from the road at about 36,945 R. From the mouth it
stands about 75-90 degrees right of the road; the 2023 wide lens (746.8-747.7 s) shows only dense summer trees on the
right before the mouth, the 2022 car film (2077-2081.6 s) only tree trunks, shrubs and the lawn. The white castellated
front in the Geograph photo (work/refpack/photos/milntown/005) is taken from inside the grounds. **Not built.** So it is
unlikely to be the "famous house on the way to Ramsey" Chris has missed, unless he means the white lodge on the left
opposite the mouth (2022 car film 2081.4 s: white render, a pointed-arch doorway, slate roof and chimney), which the
model has as a plain white two-storey cottage.

## The reference photos (work/refpack/photos/milntown, Geograph, CC BY-SA 2.0, observation only)

- 000 "Approaching Milntown": the "stone plinth with a sign" at a gap in a low hedge-topped wall, with a white bungalow
  beside it, is **not the estate entrance**: it matches the 2022 car film at 2073.5-2074.5 s (about 36,700-36,730 R),
  a house drive's white-capped pier among the bungalows before the 30 limit. Not changed (edge lane).
- 001 "Lezayre Road A3 Milntown": the white block at the outside of the left-hand bend is at Milntown corner (about
  37,000), past the estate wall. Not changed.
- 005 and 006: the house and an avenue inside the grounds; not seen from the road.

## What was built (`config/landmarks.yaml`, "Milntown")

- **Estate board:** `type: board` at 36,905 R, 4.4 m beyond the edge (behind the wall, clear of the side road's far
  wall at 36,899-36,900), 2.4 x 1.1 m, bottom 1.5 m, on two black posts, faces the traffic coming turned 35 degrees
  towards the road; white face (`frame_white`), **MILNTOWN** in green (`sign_green`) over **ESTATE AND GARDENS** in
  black. Our own block lettering.
- **No through road sign:** `type: board`, one grey post, at 36,899 R, 0.9 m beyond the edge (the far corner), 0.6 m
  square, blue (`sign_blue`) with a white T, turned 45 degrees.
- Code: `name_board` (`pipeline/landmark_models.py`) takes `inks:`, one ink per row; and on one post the board's face
  now stands proud of its frame box (before, the frame hid a lettered face; the two existing single-post boards, The
  Crosby and The Mitre, use pictures and are unchanged).

The walls, the mouth, the speed signs and the lodge are the model's own and are unchanged.

ESTIMATED: the wording (the map's place name "Milntown Estate and Gardens", not read off the board; the small print is
left off); the board's size, height, set-back and turn; the sign's size and a T without the real sign's red bar; both
stations (+-4 m, tied to the mapped mouth).

## Not built (left over)

- Milntown House (not seen from the road).
- The board's small print; the red bar on the no-through-road sign.
- The lodge's pointed-arch doorway (left, opposite the mouth).
- For the edge lane: the survey rows for 36,880-36,990 are placed 30-40 m late (car2022 anchor at 2083.0 s); and the
  model's green direction board on a red post at the mouth's near corner (`sign_junctions.csv` 36,895 R "Glen Auldyn
  Road, B16", drawn about 36,880-36,886 R) is in no film here, where only the blue sign stands at the mouth and a brown fingerpost on the left
  by the lodge.

## Check in the game

Past the 30 roundels before Ramsey, at the side road on the right opposite the white lodge: a large white MILNTOWN
board behind the wall at the far corner with a blue no-through-road sign at the corner, both readable on the approach,
nothing standing on the side road's tarmac.

## Cost

Section m047a (36.2-37.3 km), switch off against on: `scenery.obj` 427,534 -> 427,900 triangles (+366); `lod1.obj`
unchanged; no new object (the boards join the section's building-wall object), no new texture or atlas cell.
Switch off gives the same `scenery.obj`, `lod1.obj`, `buildings.csv`, `landmarks.csv`, `objects.csv` and
`placements.csv` as before the change. `tools/walls_on_pad.py`: 0 before and after; `tools/lone_piers.py --all`:
7 piers, 0 lone, before and after (same list); `tools/feet_on_pad.py`: nothing on a pad before or after.

Sheet (private): `work/milntown_t047/sheet_t047.jpg` (car2022 2078.5 and 2081.0 s, 2023 747.1 and 747.85 s, renders
at 36,845 and 36,885 before and after, with the 0.40.1 textures).
