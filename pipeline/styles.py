"""Looks for the scenery layer: texture atlases, building styles, roof shapes and tree species.

Every building and tree gets a look that is either read from the map (class, roof shape, roof and wall
material or colour, floors, leaf type) or chosen by rule from where it stands (town or country, height
above sea level, land use, the business inside it, whether it shares walls with its neighbours). Rules are
estimates of what is typical on the Isle of Man; the choice for one building is stable from build to build
(seeded by its map id), so a building does not change colour when the course is rebuilt.

Colours live in three atlases (bld_wall, bld_roof, veg_leaf): one material each, one 64 px cell per look,
so thousands of different-looking buildings cost three materials, not thirty. Today each cell is a flat
colour; a real texture can be painted into the same cell later without touching the geometry.
"""
from __future__ import annotations
import hashlib
import math
from pathlib import Path
import numpy as np
import shapely
from shapely.geometry import LineString, Polygon

# ---------------------------------------------------------------------- atlases
GRID = 8                     # cells per side; 8 x 8 = 64 looks per atlas
CELL_PX = 64

ATLAS = {
    "bld_wall": [
        ("render_white", (0.92, 0.91, 0.88)), ("render_cream", (0.91, 0.88, 0.79)),   # cream paler (villages pass: 2023 film 488.5 s, Kirk Michael: about 226, 221, 207 in sun; was 0.90, 0.85, 0.72, a tan)
        ("render_magnolia", (0.93, 0.88, 0.80)), ("pebbledash_grey", (0.68, 0.67, 0.63)),
        ("pebbledash_buff", (0.78, 0.72, 0.60)), ("pastel_blue", (0.70, 0.80, 0.86)),
        ("pastel_pink", (0.90, 0.76, 0.74)), ("pastel_yellow", (0.93, 0.87, 0.60)),
        ("pastel_green", (0.74, 0.84, 0.72)), ("stone_manx", (0.52, 0.50, 0.46)),
        ("stone_warm", (0.60, 0.54, 0.46)), ("sandstone_red", (0.62, 0.40, 0.32)),
        ("brick_red", (0.58, 0.30, 0.24)), ("brick_buff", (0.76, 0.64, 0.48)),
        ("cladding_grey", (0.60, 0.62, 0.64)), ("cladding_green", (0.34, 0.44, 0.36)),
        ("cladding_cream", (0.82, 0.80, 0.72)), ("timber_dark", (0.30, 0.24, 0.18)),
        ("concrete", (0.66, 0.66, 0.64)), ("window", (0.10, 0.12, 0.15)), ("shopfront", (0.16, 0.20, 0.24)),
        ("door", (0.25, 0.18, 0.14)), ("door_green", (0.12, 0.30, 0.20)), ("door_red", (0.55, 0.10, 0.10)),
        ("trim_black", (0.08, 0.08, 0.08)), ("sign_red", (0.60, 0.10, 0.10)), ("sign_green", (0.10, 0.35, 0.20)),
        ("sign_blue", (0.10, 0.20, 0.45)), ("sign_cream", (0.90, 0.86, 0.70)),
        ("chimney_stone", (0.48, 0.45, 0.42)), ("chimney_brick", (0.55, 0.32, 0.26)),
        ("chimney_render", (0.85, 0.84, 0.80)), ("steel_white", (0.88, 0.88, 0.88)),
        ("steel_grey", (0.45, 0.47, 0.50)), ("banner_yellow", (0.95, 0.80, 0.10)),
        ("bridge_stone", (0.55, 0.53, 0.48)), ("memorial_granite", (0.62, 0.60, 0.58)),
        ("seat_blue", (0.15, 0.30, 0.60)), ("tram_rail", (0.35, 0.33, 0.32)), ("ballast", (0.42, 0.40, 0.38)),
        ("pole_wood", (0.36, 0.28, 0.20)), ("render_black_white", (0.95, 0.95, 0.95)),
        # detailed landmark models (pipeline/landmark_models.py)
        ("frame_white", (0.96, 0.96, 0.94)), ("sill_stone", (0.72, 0.70, 0.66)), ("score_green", (0.10, 0.22, 0.16)),
        ("score_white", (0.95, 0.95, 0.92)), ("tram_teak", (0.42, 0.22, 0.12)), ("tram_cream", (0.90, 0.84, 0.68)),
        ("pot_terracotta", (0.66, 0.38, 0.26)), ("plaque_bronze", (0.36, 0.28, 0.16)),
        ("pot_buff", (0.74, 0.62, 0.46)), ("flashing_lead", (0.36, 0.38, 0.40)),
        # street furniture (pipeline/street_furniture.py)
        ("lamp_red", (0.85, 0.08, 0.06)), ("lamp_amber", (0.95, 0.55, 0.05)), ("lamp_green", (0.10, 0.75, 0.35)),
        ("post_red", (0.78, 0.06, 0.06)),
        ("lens_red_off", (0.24, 0.05, 0.05)), ("lens_amber_off", (0.27, 0.16, 0.04)), ("lens_green_off", (0.04, 0.17, 0.10)),
        # landmark paint seen in photos (Halfway House salmon-pink render)
        ("render_salmon", (0.86, 0.58, 0.50)),
        # Ballacraine (the former hotel): light lilac render. Chris (12 Dec, local): "a light lilac colour on the external
        # walls"; photographs of 15 Aug 2023, 5 Oct 2023 and 22 Sep 2019 (Wikimedia Commons / Geograph, docs/model-makeovers.md)
        # show a very pale pink-lilac, near white in full sun (2023 onboard 250.0 s: wall 222, 217, 222). Value ESTIMATED by eye.
        ("render_lilac", (0.90, 0.85, 0.91)),
        # painted render the 2023 film shows in Kirk Michael (villages pass, 12 Dec): a blue-grey house (488.5 s, 23,370 m R),
        # a grey-mauve one (489.7 s, 23,440 m L), teal (490.4 s, 23,480 m L). Values ESTIMATED by eye from sunlit walls.
        ("render_blue_grey", (0.52, 0.61, 0.68)), ("render_mauve", (0.68, 0.62, 0.66)), ("render_teal", (0.40, 0.64, 0.68)),
    ],
    "bld_roof": [
        ("slate_grey", (0.30, 0.32, 0.36)), ("slate_dark", (0.22, 0.23, 0.26)), ("slate_blue", (0.28, 0.32, 0.38)),
        ("tile_red", (0.55, 0.28, 0.22)), ("tile_brown", (0.40, 0.30, 0.25)), ("tile_grey", (0.38, 0.38, 0.38)),
        ("metal_grey", (0.56, 0.58, 0.60)), ("metal_green", (0.25, 0.38, 0.28)), ("metal_red", (0.50, 0.18, 0.15)),
        ("felt_dark", (0.20, 0.20, 0.21)), ("flat_grey", (0.45, 0.45, 0.44)), ("thatch", (0.62, 0.52, 0.32)),
        ("copper_green", (0.35, 0.55, 0.48)), ("glass", (0.45, 0.55, 0.60)), ("lead_grey", (0.40, 0.42, 0.44)),
        # white PVC marquee roofs (the Grandstand paddock, 2023 onboard 1264.5 s; scenery.marquees). ESTIMATED value
        ("canvas_white", (0.90, 0.90, 0.88)),
    ],
    "veg_leaf": [
        ("oak", (0.20, 0.33, 0.14)), ("ash", (0.27, 0.38, 0.17)), ("sycamore", (0.18, 0.35, 0.15)),
        ("beech", (0.22, 0.38, 0.13)), ("lime", (0.26, 0.40, 0.18)), ("cherry", (0.25, 0.30, 0.16)),
        ("birch", (0.36, 0.46, 0.20)), ("hawthorn", (0.24, 0.32, 0.15)), ("holly", (0.10, 0.22, 0.10)),
        ("spruce", (0.09, 0.19, 0.12)), ("larch", (0.32, 0.43, 0.18)), ("pine", (0.14, 0.24, 0.13)),
        ("leylandii", (0.12, 0.24, 0.12)), ("cordyline", (0.36, 0.42, 0.22)), ("gorse", (0.22, 0.30, 0.12)),
        ("gorse_flower", (0.66, 0.60, 0.16)), ("heather", (0.36, 0.28, 0.30)), ("fuchsia", (0.30, 0.36, 0.18)), ("copper_beech", (0.32, 0.17, 0.17)), ("douglas_fir", (0.11, 0.22, 0.13)), ("ash_dying", (0.36, 0.40, 0.24)), ("bracken", (0.40, 0.45, 0.20)),
        ("bark_brown", (0.30, 0.23, 0.16)), ("bark_grey", (0.31, 0.30, 0.27)), ("bark_silver", (0.70, 0.68, 0.64)),
        ("bark_red", (0.38, 0.29, 0.23)), ("bark_palm", (0.40, 0.34, 0.26)),
        ("bark_smooth", (0.45, 0.44, 0.41)), ("bark_cherry", (0.45, 0.28, 0.22)), ("bark_dark", (0.24, 0.20, 0.17)),
        ("bark_pink_grey", (0.44, 0.40, 0.38)),
    ],
}
CELLS = {name: (atlas, i) for atlas, cells in ATLAS.items() for i, (name, _) in enumerate(cells)}
# Looks drawn only with a textured family (vertex-colour tint, styles.FAMILY), never as a flat atlas cell: the bld_wall
# atlas is full (64 cells) and adding a cell would move every UV. Each must sit at or under its family's brightest look
# per channel, so FAMILY_RGB (and every other look's tint) stays as it was.
FAMILY_ONLY = {
    # Quarterbridge pub (13 Dec): "cream-yellow" render in photographs 2018-2020 (docs/model-makeovers.md); render_cream
    # (0.91, 0.88, 0.79) read pale blue-grey in shade. The 2023 film's shaded walls read 126, 119, 112 (56.8 s) and
    # 130, 124, 119 (55.8 s), so the sunlit albedo is warmer still. ESTIMATED: blue/red about 0.72 (0.78 still rendered grey in shade offline).
    "render_buff": (0.92, 0.83, 0.66),
    # Kate's Cottage (capture review 0.19.2 worst 11, 13 Dec): brilliant white limewash, its own family and material
    # (bld_render_bright, config/materials.yaml), so the lap-wide white-render work on bld_render does not move it. SEEN:
    # 2023 onboard 1126.8-1127.0 s and the car film 2964.7 s, the gable and front read as the whitest thing in view.
    "render_brilliant": (1.0, 1.0, 0.98),
    # Kirk Michael, 23.9 km R (Chris 14 Dec card): the first house of the terrace after the village is painted a mid blue
    # with white bays and a blue front wall. SEEN: 2023 onboard 497.0-497.4 s, sunlit front 111-114, 135-137, 179-181 (the
    # film's sunlit cream reads about as render_cream's atlas value, so this is taken as the albedo); shaded gable 20, 40, 71.
    # Distinctly bluer than render_blue_grey (0.52, 0.61, 0.68). ESTIMATED: the value, by those samples.
    "render_blue": (0.44, 0.53, 0.71),
    # Pub colours from the films (14 Dec, docs/reviews/landmarks-top20.md item 5). The offline render grades saturation
    # x1.5, so each is set conservatively, near neutral; check in the game.
    # Quarterbridge: pale cream, not the ochre render_buff. SEEN 2023 onboard 56.3 s, the east gable in shade 128, 118,
    # 114 and 121, 116, 112 (G/R 0.92-0.96, B/R 0.89-0.93: a warm off-white, against render_buff's B/R 0.72).
    "render_pale_cream": (0.92, 0.87, 0.76),
    # The Raven: pale grey-white roughcast. SEEN 2023 onboard 565.0 and 565.7 s, the sunlit gable 220-232, 213-225,
    # 206-219, a touch greyer than the Swan's sunlit cream in the same film (245, 241, 236 at 774.6 s).
    "render_grey_white": (0.86, 0.85, 0.82),
    # The Central, Ramsey: grey-beige smooth render (photographs in config/landmarks.yaml; SEEN 2023 onboard 774.6 s,
    # the gable 163, 162, 160, near neutral). Was pebbledash_grey, whose roughcast texture read as rubble stone.
    "render_grey_beige": (0.71, 0.70, 0.67),
    # Ballaugh, the villa opposite the Raven: pale grey-green trim. SEEN 2023 onboard 565.0 s (sage dressings and
    # the far house's walls 150-177, 152-177, 153-173 against its white neighbour's 247, 240, 239). ESTIMATED value.
    "render_sage": (0.70, 0.74, 0.68),
    # Co-op Food, Crosby (14 Dec, config/landmarks.yaml): dark charcoal walls. SEEN 2023 onboard 164.1 s, the sunlit
    # end wall about 64, 64, 72 (the sunlit roof beside it reads 250-254, clipped). ESTIMATED: the value, by eye.
    "cladding_charcoal": (0.25, 0.26, 0.28),
    # Glencrutchery Road, the house behind the hedges at 60,553 R (14 Dec, review-v0.25.0 plan 7): its upper storey and
    # gable are clad dark navy over a white ground floor. SEEN 2023 onboard 1264.5 s (the gable in sun reads about
    # 40, 50, 80); one colour per house here, so the house takes the navy. ESTIMATED: the value.
    "render_navy": (0.20, 0.25, 0.38),
    # Bray Hill, the right-hand garden walls 726-803 (0.29, review-v0.28.0 finding 8): low dark grey cement-rendered
    # walls with square piers. SEEN 2023 onboard 28.11 s (the walls in sun read mid-dark grey, near neutral, darker
    # than the pavement). ESTIMATED: the value, by eye.
    "render_dark_grey": (0.47, 0.47, 0.46),
    # Creg-ny-Baa (14 Dec, docs/landmarks/creg-ny-baa.md): a warm off-white, not the yellow render_cream. SEEN 2023
    # onboard 1145.05 s, the sunlit uphill gable 238, 232, 220 and 253, 251, 238 (B/R 0.92-0.94, G/R 0.97-0.99).
    "render_warm_white": (0.93, 0.91, 0.85),
    # Creg-ny-Baa, review-v0.32.0 finding 1.5 (scenery.creg_cream): with scenery IBL on, render_warm_white renders a cool
    # grey-white (offline 0.32.0, r_55380: the front about 140, 157, 142, greener than it is red) where the 2023 frame shows
    # the hotel a warm cream in the sun (1144.2 s: the middle range 192, 191, 184; 1145.05 s: 238, 232, 220). A warmer
    # albedo, between render_warm_white and the yellow render_cream of 0.30. ESTIMATED: the value; check in the game.
    "render_creg_cream": (0.94, 0.90, 0.80),
    # The race box at Creg-ny-Baa (same finding): tan-brown pebble-dash, not pebbledash_buff (rendered pale grey). SEEN
    # 2023 onboard 1144.2 s, the box below its window 143, 133, 124 (B/R 0.87) against the hotel's 225, 230, 225 in the
    # same frame; photographs "brown pebble-dash" (Geograph 5770943, 5770968). ESTIMATED: the albedo, a touch browner than
    # the frame (the offline render greys it in shade). In bld_pebbledash, under its brightest look per channel.
    "pebbledash_tan": (0.64, 0.56, 0.47),
    # Sulby Glen Hotel, the west block's stucco (14 Dec, docs/landmarks/sulby-glen-hotel.md): a warm putty grey-beige.
    # SEEN 2023 onboard 625.78 s, the walls in shade 165-180, 157-176, 144-165 beside the east block's white (221, 220,
    # 215 in the same light; B/R 0.87-0.94). ESTIMATED: the albedo, near neutral as the offline render grades saturation x1.5.
    "render_putty": (0.79, 0.77, 0.72),
    # Ramsey Town Hall's ground floor and dressings (15 Dec, docs/landmarks/parliament-square.md): a pinkish buff
    # reconstituted stone, not the ochre render_buff. SEEN 2023 onboard 775.5 s, the sunlit ground floor 198, 176, 160
    # (B/R 0.81, G/R 0.89) beside the cream first floor 246, 239, 220. ESTIMATED: the albedo, held near neutral.
    "render_stone_buff": (0.80, 0.72, 0.63),
    # Ballacraine, the white cottage before the corner (15 Dec, docs/landmarks/ballacraine.md): maroon painted window
    # frames and eaves board. SEEN 2023 onboard 249.3 s, the frames in sun about 110, 40, 50. ESTIMATED: the albedo.
    "render_maroon": (0.42, 0.14, 0.17),
    # Railway Inn, the race-day deck's slatted screen at the near end (15 Dec, docs/landmarks/railway-inn.md): new
    # orange-brown boards. SEEN 2023 onboard 107.25 s: the boards about 150, 110, 95 beside the cream wall's 156, 147, 138
    # in the same light. Pass E (15 Dec): drawn in the bld_render family, not bld_timber. In bld_timber it was the
    # family's brightest look, so it raised FAMILY_RGB["bld_timber"] above the texture's colour (timber_dark's): the deck
    # drew at the dark timber colour and every timber_dark face on the lap drew darker (tint 0.58, 0.80, 0.95).
    # ESTIMATED: the albedo (0.52, 0.30, 0.19 before, by eye; lighter now from the samples).
    "timber_deck": (0.60, 0.36, 0.25),
    # Crosby, the castellated house at 7,175 R (T-137, QA round 2 of lap 0.40.22: "a plain grey box"): dark grey-brown
    # render, not the pale blue-grey pebbledash_grey. SEEN 2023 onboard 158.5 s, the sunlit front about 158, 142, 126
    # (B/R 0.80); car 2022 (7,160-7,200 R) overcast front about 63, 72, 85 against the road's 114, 121, 128: darker than
    # the road. ESTIMATED: the albedo, between the two. Drawn through config/landmarks.yaml looks_when (qa_buildings_t137).
    "render_dark_taupe": (0.46, 0.43, 0.40),
    # The concrete-tile roofs at Ramsey Hairpin and Hillberry (15 Dec, landmark pass E, scenery.tile_dark_brown on those
    # entries only): tile_brown renders a light tan (offline 160, 144, 107 on a sunlit slope) where the 2023 onboard shows
    # a dark grey-brown (806.6 s, 135, 125, 122; 1187.0 s, 145, 124, 98, both slopes sunlit, the frames hazy). About 0.7
    # of tile_brown's linear value in red and green, a touch less yellow. ESTIMATED: the albedo.
    "tile_dark_brown": (0.30, 0.22, 0.19),
    # May Hill, Ramsey, the terrace on the right (15 Dec, landmark pass G, scenery.may_hill_greige): a taupe-grey
    # ("greige") smooth render, not the pinker render_mauve. SEEN 2023 onboard 786.1 s, the shaded front 105, 102, 106
    # (G/R 0.97, B/R 1.0 in skylight; the Quarterbridge's shaded cream reads B/R 0.89 for an albedo B/R 0.83, so the
    # sunlit albedo is warmer than the shade, B/R about 0.93). ESTIMATED: the albedo, by that comparison.
    "render_greige": (0.74, 0.72, 0.69),
    # Parliament Square, the gabled house behind Kestrel Insurance (T-054, 18 Dec, scenery.ps_shopfronts): a cool mid
    # grey render. SEEN car2022 2172 s (overcast), the gable 103, 111, 124 beside white fronts at 172, 178, 192 in the
    # same frame (about 0.6 of white, blue a touch over red); 2023 onboard 776.6 s in sun 192-193, 192-195, 200-204.
    # render_blue_grey read blue offline. ESTIMATED: the albedo, by that ratio.
    "render_cool_grey": (0.55, 0.57, 0.61),
    # Ramsey Grammar School, the long range on Lezayre Road (T-094, 19 Dec, scenery.ramsey_school_r3): a smooth mauve-brown
    # brick, not the red of chimney_brick (review-v0.40.0 point 21: "a bright, even red-brick block"). SEEN 2022 car film
    # 2139.8 s (overcast), the end wall 131, 116, 111 (G/R 0.89, B/R 0.85), the roofs 130, 120, 121. In the buff-brick
    # family (its texture's courses) and below brick_buff in every channel, so FAMILY_RGB and every other brick_buff face
    # stay as they were. ESTIMATED: the albedo, from those ratios.
    "brick_school": (0.56, 0.48, 0.45),
    # ... its old hall's gate piers, darker: SEEN 2022 car film 2135.9 s, the piers read the darkest masonry in view (73-86,
    # 76-90, 83-100 in the overcast, against the range's 131, 116, 111). ESTIMATED: the albedo. Below brick_buff in every channel.
    "brick_school_dark": (0.34, 0.29, 0.28),
    # ... and its roofs: a mauve-grey-brown concrete tile, below tile_red / tile_grey in every channel (FAMILY_RGB kept).
    "tile_mauve": (0.40, 0.35, 0.35),
    # The red concrete-tile roofs the films show (T-123, scenery.tile_red_t123): a dull red-brown, where tile_red renders a
    # bright orange (offline, lap 0.40.19's Ramsey edge: 200, 120, 80, G/R 0.60, B/R 0.40). SEEN 360 lap 2606.0 and 2609.0 s
    # (Ramsey edge, 39,205-39,239 R, daylight): 143, 96, 93 and 166, 117, 109 (G/R 0.67-0.70, B/R 0.65); 360 lap 2587.5 s
    # (38,950 L, low evening sun, so warmer): 180, 130, 92 (G/R 0.72); 360 lap 1578.9 s (Kirk Michael, the outbuilding
    # behind the Old Courthouse) the same dull red. Below tile_red / tile_grey in every channel (FAMILY_RGB kept).
    # ESTIMATED: the albedo, by those ratios, a little darker than tile_red as the films' roofs read beside white walls.
    "tile_red_brown": (0.46, 0.31, 0.28),
    # Sulby Bridge's parapet (15 Dec, landmark pass G, scenery.sulby_bridge_v2): coursed red-brown sandstone rubble with
    # a flat coping of the same stone, paler. SEEN 2023 onboard 650.2 s (crop z_sb_wall): the road face in shade about
    # 74-80, 71-74, 74-75 (warm purple-brown against the grey road's 153, 150, 149 in sun), the coping's top 108, 101,
    # 99; 650.8 s in sun red-brown. ESTIMATED: the albedos, warmer than the shade's skylight reading.
    "stone_red_rubble": (0.47, 0.39, 0.37),
    "stone_red_coping": (0.58, 0.51, 0.48),
}

# Walls and roofs of buildings are drawn with real textured materials (config/materials.yaml), one per
# family, tinted per look and per house by vertex colour; UVs in metres, so brick courses and slate
# rows keep their real size on every building. Looks not listed stay flat atlas colours.
FAMILY = {
    "bld_render": ["render_white", "render_cream", "render_magnolia", "pastel_blue", "pastel_pink",
                   "pastel_yellow", "pastel_green", "render_black_white", "chimney_render", "render_salmon", "render_lilac",
                   "render_blue_grey", "render_mauve", "render_teal", "render_buff", "render_blue",
                   "render_pale_cream", "render_grey_white", "render_grey_beige", "render_sage", "render_navy",
                   "render_dark_grey", "render_warm_white", "render_creg_cream", "render_putty", "render_stone_buff", "render_maroon",
                   "timber_deck", "render_greige", "render_cool_grey", "render_dark_taupe"],
    "bld_render_bright": ["render_brilliant"],
    "bld_pebbledash": ["pebbledash_grey", "pebbledash_buff", "pebbledash_tan"],
    "bld_stone": ["stone_manx", "stone_warm", "sandstone_red", "chimney_stone", "bridge_stone", "memorial_granite",
                  "stone_red_rubble", "stone_red_coping"],
    "bld_brick": ["brick_red", "chimney_brick"],
    "bld_brick_buff": ["brick_buff", "brick_school", "brick_school_dark"],
    "bld_cladding": ["cladding_grey", "cladding_green", "cladding_cream", "cladding_charcoal"],
    "bld_timber": ["timber_dark"],
    "bld_concrete": ["concrete"],
    "bld_slate": ["slate_grey", "slate_dark", "slate_blue", "lead_grey"],
    "bld_tile": ["tile_red", "tile_brown", "tile_grey", "tile_dark_brown", "tile_mauve", "tile_red_brown"],
    "bld_metalroof": ["metal_grey", "metal_green", "metal_red"],
    "bld_flatroof": ["felt_dark", "flat_grey"],
    # tree trunks (bark textures, config/materials.yaml)
    "tree_bark_rough": ["bark_brown", "bark_grey", "bark_palm", "bark_dark"],
    "tree_bark_smooth": ["bark_smooth", "bark_pink_grey"],
    "tree_bark_cherry": ["bark_cherry"],
    "tree_bark_birch": ["bark_silver"],
    "tree_bark_plates": ["bark_red"],
}
_LOOK_RGB = {**{name: rgb for cells in ATLAS.values() for name, rgb in cells}, **FAMILY_ONLY}
FAMILY_RGB = {fam: tuple(max(_LOOK_RGB[l][k] for l in looks) for k in range(3)) for fam, looks in FAMILY.items()}
LOOK_FAMILY = {l: fam for fam, looks in FAMILY.items() for l in looks}


# T-123 (scenery.tile_red_t123): every textured tile_red roof drawn in this look instead (set by Scenery). [None] = as 0.40.20.
TILE_RED_AS = [None]

# T-137 (scenery.paint_t137, set by Scenery): house paint as the films show it, mostly white and cream with the odd colour.
# The QA of lap 0.40.21 (docs/reviews/qa-lap-v0.40.21.md, 4,300, 23,394, 38,705) saw saturated sky-blue, yellow, pink,
# turquoise and olive fronts where both films show white and cream render with one coloured house here and there.
# [None] = off (as lap 0.40.22); else the config dict: tones {look: rgb}, rule_colour_weight, one_per_row.
PAINT_T137 = [None]
# the paint colours (not white, cream, magnolia, pebble-dash, stone, brick): a film row or a rule may give these
PAINT_COLOURS = ("pastel_blue", "pastel_pink", "pastel_yellow", "pastel_green", "render_teal", "render_blue_grey",
                 "render_mauve")


def paint_on():
    return PAINT_T137[0] is not None


def is_paint_colour(look):
    return look in PAINT_COLOURS


def look_rgb(look):
    """A look's albedo: T-137's toned value for a paint colour while scenery.paint_t137 is on, else the table's."""
    P = PAINT_T137[0]
    if P and look in (P.get("tones") or {}):
        return tuple(float(v) for v in P["tones"][look])
    return _LOOK_RGB[look]


def paint_pick(rng, table, key):
    """A rule's wall pick (styles.pick on `table`) with T-137's rule_colour_weight: a paint colour the dice give is kept
    at that share and otherwise becomes one of the table's other looks, drawn with a generator of its own (seeded by
    `key`), so the rng's later draws and every building the dice made white, cream, stone or brick are as before. The
    rule has no film to say a house is coloured: the films show about one coloured house in ten to twenty in the
    villages and towns. Off: styles.pick as before."""
    return paint_keep(pick(rng, table), table, key)


def paint_keep(wall, table, key):
    """T-137: `wall`, a rule's pick from `table` (a dict of weights or a list), kept if it is not a paint colour or at
    rule_colour_weight if it is; otherwise one of the table's other looks, drawn with a generator seeded by `key`."""
    P = PAINT_T137[0]
    if not P or wall not in PAINT_COLOURS:
        return wall
    r2 = rng_for(("paint_t137", key))
    if r2.random() < float(P.get("rule_colour_weight", 1.0)):
        return wall
    table = table if isinstance(table, dict) else {w: 1.0 for w in table}
    plain = {w: v for w, v in table.items() if w not in PAINT_COLOURS}
    return pick(r2, plain) if plain else "render_white"


def paint_other(key):
    """T-137: the wall of a house a film row's colour does not belong to (the row names one painted house; this is one
    of its neighbours): a pick from scenery.paint_t137.others (white and cream, as the films show most of them), seeded
    by `key`. None when off or no `others` (the caller leaves the wall to the rules)."""
    P = PAINT_T137[0]
    if not P or not P.get("others"):
        return None
    return pick(rng_for(("paint_other", key)), dict(P["others"]))


def paint_units(rng, film_walls, n, plural=False):
    """T-137: the wall of each of n houses drawn from one footprint whose film row names `film_walls` (a terrace, pairs
    of semis). A paint colour goes to one house of the n, not every other one, unless the row speaks of several houses
    and names only colours ("long pink council terrace"); the others take the row's white, cream, stone or brick at
    random. Returns None when off or when there is nothing to choose (the caller keeps its own pick)."""
    if not paint_on() or not film_walls:
        return None
    cols = [w for w in film_walls if w in PAINT_COLOURS]
    plain = [w for w in film_walls if w not in PAINT_COLOURS]
    if not cols:
        return None
    if not plain:
        if plural or n <= 1:
            return [cols[i % len(cols)] for i in range(n)]
        plain = ["render_white"]
    out = [str(rng.choice(plain)) for _ in range(n)]
    for c, i in zip(cols, rng.permutation(n)):  # one house each colour named, at most n
        out[int(i)] = c
    return out


def family_of(look):
    """(material, tint 0..1) for a look drawn with a textured family, else None."""
    if look == "tile_red" and TILE_RED_AS[0]:
        look = TILE_RED_AS[0]
    fam = LOOK_FAMILY.get(look)
    if fam is None:
        return None
    tint = tuple(look_rgb(look)[k] / FAMILY_RGB[fam][k] for k in range(3))
    W = _white_paint()
    if W and fam in W["colour"]:
        new, was = W["colour"][fam], W["was"].get(fam, W["colour"][fam])
        if look in W["looks"]:      # a white look: its own albedo on the new family colour
            return fam, tuple(min(W["looks"][look][k] * 255.0 / new[k], 1.0) for k in range(3))
        return fam, tuple(tint[k] * was[k] / new[k] for k in range(3))   # any other look: its albedo as before
    return fam, tint


def paint_house(look, house):
    """The per-house tint (paint age, scenery._building) for a face in `look`: white looks keep only
    settings.white_paint.house_shade of its darkening while the switch is on."""
    W = _white_paint()
    if not W or look not in W["looks"] or house is None:
        return house
    k = float(W.get("house_shade", 1.0))
    return tuple(1.0 - (1.0 - float(h)) * k for h in house)


def _white_paint():
    """config/materials.yaml settings.white_paint (texbudget.white_paint), or None when off or unreadable."""
    try:
        import texbudget
        W = texbudget.white_paint()
    except Exception:
        return None
    if not W:
        return None
    return {"colour": W.get("colour") or {}, "was": W.get("was") or {}, "looks": W.get("looks") or {},
            "house_shade": W.get("house_shade", 1.0)}


# Windows: one 4 x 2 atlas of drawn window styles (pipeline/textures.py windows()), glass with a baked
# sky reflection and a high spec level. One style per house.
WINDOW_STYLES = ["sash_white", "casement_white", "sash_timber", "modern_dark", "cottage_white", "sash_black"]
WINDOW_CELL = {s: i for i, s in enumerate(WINDOW_STYLES + ["shopfront", "shopfront_timber"])}


# Front doors: 4 x 2 atlas (pipeline/textures.py doors()), four-panel doors with a glazed fanlight,
# letterbox and knob; colours as seen on Manx terraces. Weights for the per-house pick.
DOOR_STYLES = {"door_black": 3, "door_green": 2, "door_red": 2, "door_navy": 2, "door_white": 3,
               "door_oak": 2, "door_cream": 1, "door_grey": 2}
DOOR_CELL = {s: i for i, s in enumerate(DOOR_STYLES)}


# The reveal ring painted round each window and door cell (pipeline/textures.py DEPTH_DEFAULTS, village depth pass
# 13 Dec): share of the cell. An opening that has real reveals in geometry (house_types near the road) takes the cell
# inside the ring (inset=True), so the reveal is not drawn twice. Shop cells have no ring.
WINDOW_RING = 0.06
DOOR_RING = (0.05, 0.025)          # sides, head (no ring at the foot)


def door_uv(style, inset=False):
    i = DOOR_CELL[style]
    c, r = i % 4, i // 4
    rx, ry = DOOR_RING if inset else (0.0, 0.0)
    u0, u1 = (c + max(0.02, rx)) / 4, (c + 1 - max(0.02, rx)) / 4
    v1, v0 = 1 - (r + max(0.01, ry)) / 2, 1 - (r + 0.99) / 2
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def window_uv(style, inset=False):
    i = WINDOW_CELL[style]
    c, r = i % 4, i // 4
    m = WINDOW_RING if inset and not style.startswith("shop") else 0.01
    u0, u1 = (c + m) / 4, (c + 1 - m) / 4
    v1, v0 = 1 - (r + m) / 2, 1 - (r + 1 - m) / 2
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def cell_uv(look: str, corners: bool, n: int):
    """UVs for a face of n points in the atlas cell of `look`: the cell's corners for a quad (so a texture
    painted into the cell later maps once across the face), else the cell centre."""
    _, i = CELLS[look]
    c, r = i % GRID, i // GRID
    u0, u1 = (c + 0.03) / GRID, (c + 0.97) / GRID
    v1, v0 = 1 - (r + 0.03) / GRID, 1 - (r + 0.97) / GRID
    if corners and n == 4:
        return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    return [((u0 + u1) / 2, (v0 + v1) / 2)] * n


def atlas_colours():
    """Material -> mean colour, for the .mtl Kd (preview only)."""
    return {a: tuple(float(x) for x in np.mean([c for _, c in cells], axis=0)) for a, cells in ATLAS.items()}


def write_atlases(folder: Path):
    """One 512 x 512 TGA per atlas (what the game loads) plus a PNG of each for people to look at."""
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for name, cells in ATLAS.items():
        img = np.full((GRID * CELL_PX, GRID * CELL_PX, 3), 255, np.uint8)
        for i, (_, rgb) in enumerate(cells):
            r, c = divmod(i, GRID)
            img[r * CELL_PX:(r + 1) * CELL_PX, c * CELL_PX:(c + 1) * CELL_PX] = np.round(np.array(rgb) * 255)
        if name == "bld_wall":                     # T-115 round 2 photo_trims: None when the switch is off
            import bldphoto
            PT = bldphoto.trims_cfg()
            if PT:
                img = bldphoto.trim_cells(PT, img, [n for n, _ in cells], GRID, CELL_PX)
        size = img.shape[0]
        head = bytes([0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, size & 255, size >> 8, size & 255, size >> 8, 24, 0])
        (folder / f"{name}.tga").write_bytes(head + np.flipud(img)[:, :, ::-1].tobytes())   # bottom-up, BGR
        try:
            import matplotlib.image as mpimg
            mpimg.imsave(folder / f"{name}.png", img)
        except Exception:
            pass
        out.append(name)
    return out


# ---------------------------------------------------------------------- picking
def rng_for(key) -> np.random.Generator:
    h = hashlib.sha1(str(key).encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8], "little"))


def _mix64(z):
    """splitmix64's finaliser on a uint64 array (wraps on overflow, as meant)."""
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return z ^ (z >> np.uint64(31))


def place_uniform(key, x, y, n=1) -> np.ndarray:
    """(len(x), n) uniform numbers in [0, 1), each fixed by `key` (any str-able: the kind of decision) and its own place
    (x, y rounded to 0.1 m): the vectorised rng_for of T-065 (stable woods), for grids of hundreds of thousands of points
    where one generator per point would be slow. The same place gives the same numbers whatever else is drawn, in any order,
    in any run (sha1 and splitmix64, not Python's hash())."""
    k = np.uint64(int.from_bytes(hashlib.sha1(str(key).encode()).digest()[:8], "little"))
    qx = np.round(np.atleast_1d(np.asarray(x, float)) * 10.0).astype(np.int64).view(np.uint64)
    qy = np.round(np.atleast_1d(np.asarray(y, float)) * 10.0).astype(np.int64).view(np.uint64)
    with np.errstate(over="ignore"):
        h = _mix64(_mix64(_mix64(k ^ qx) ^ qy) + k)
        out = np.empty((len(h), n))
        for j in range(n):
            out[:, j] = (_mix64(h + np.uint64(0x9E3779B97F4A7C15) * np.uint64(j + 1)) >> np.uint64(11)) * (1.0 / (1 << 53))
    return out


def pick(rng, table: dict):
    keys = list(table)
    p = np.array([table[k] for k in keys], float)
    return keys[int(rng.choice(len(keys), p=p / p.sum()))]


HEX_WALL = {"#FFFFFF": "render_white", "#E1C1C1": "pastel_pink", "#778899": "pebbledash_grey"}
ROOF_MATERIAL = {"slate": "slate_grey", "roof_tiles": "tile_red", "thatch": "thatch", "metal": "metal_grey",
                 "concrete": "flat_grey", "glass": "glass", "copper": "copper_green", "tar_paper": "felt_dark"}
FACADE_MATERIAL = {"brick": "brick_red", "stone": "stone_manx", "plaster": "render_white", "wood": "timber_dark",
                   "concrete": "concrete", "metal": "cladding_grey", "glass": "shopfront"}


def nearest_hex(hexcol: str, atlas: str):
    try:
        rgb = np.array([int(hexcol[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    except (ValueError, TypeError):
        return None
    names = [(n, np.array(c)) for n, c in ATLAS[atlas] if n not in ("window", "shopfront", "door", "trim_black")]
    return min(names, key=lambda t: np.linalg.norm(t[1] - rgb))[0]


HOUSE_CLASSES = ("house", "detached", "semidetached_house", "residential", "bungalow", "terrace", "apartments")
SHOP_CATEGORIES = ("store", "shop", "restaurant", "cafe", "eatery", "pharmacy", "bank", "salon", "beauty",
                   "barber", "service", "office", "dealer", "coffee", "takeaway", "bakery", "butcher")
PUB_CATEGORIES = ("bar", "pub", "hotel", "lodging", "inn")


def building_style(b: dict) -> dict:
    """b: facts about one building (see Scenery._building_facts). Returns the style dict used to build it.

    Keys returned: kind, storeys, wall_h (ground to eaves), roof_shape (gabled/hipped/flat/mono/pyramid),
    pitch_deg, wall, roof, chimneys, windows, door, ridge ('long' or 'road'), shopfront, sign,
    and `source`: which parts came from the map ('map:...') and which were chosen by rule."""
    rng = rng_for(b["id"])
    cls, area, poi = b["cls"], b["area"], b.get("poi") or ""
    town, urban, shared = b["density"] >= 10, b["density"] >= 28, b["shared"]
    rect = b["rect_fill"] > 0.82
    src = []
    # ---- kind
    if cls in ("church", "chapel", "cathedral") or b.get("subtype") == "religious":
        kind = "church"
    elif cls in ("industrial", "warehouse", "manufacture") or b["landuse"] in ("industrial", "depot") \
            or (area > 700 and not poi):
        kind = "industrial"
    elif cls in ("barn", "farm_auxiliary", "stable", "cowshed", "agricultural") or b["landuse"] == "farmyard" \
            or (not town and area > 140 and b["aspect"] > 1.9 and not shared
                and not (b.get("barn_fix_t120") and (cls in HOUSE_CLASSES or b["landuse"] == "residential")
                         and b["aspect"] <= 4.0)):
        # T-120 (scenery.barn_fix_t120; QA of lap 0.40.19): a long footprint the map tags as a house, or one inside
        # residential land, is a house, not a farm barn (the bungalows at 58,712-58,755 R, the guest house at 30,719 R).
        # A very long one (aspect over 4: a row of garages) stays as before. false = as lap 0.40.20.
        kind = "barn"
    elif cls in ("garage", "garages", "shed", "hut", "carport", "roof", "shelter", "greenhouse") \
            or area < 16 or (area < 36 and not shared and not poi):
        kind = "outbuilding"
    elif any(k in poi for k in PUB_CATEGORIES):
        kind = "pub"
    elif any(k in poi for k in SHOP_CATEGORIES) or cls in ("retail", "commercial", "supermarket", "office"):
        kind = "shop"
    elif shared >= 2 or cls == "terrace":
        kind = "terrace"
    elif shared == 1 or cls == "semidetached_house":
        kind = "semi"
    elif not town and area < 90:
        kind = "cottage"
    elif cls == "apartments" or (area > 300 and town):
        kind = "apartments"
    else:
        kind = "detached"
    if cls:
        src.append(f"map:class={cls}")
    if poi:
        src.append(f"map:poi={poi}")

    # ---- storeys and height
    bung = (b.get("flavour") or {}).get("bungalow_share", 0.3)
    storeys = {"terrace": 3 if urban and rng.random() < 0.45 else 2, "semi": 2, "detached": 1 if rng.random() < bung else 2,
               "cottage": 1.5, "pub": 2 if not urban else 3, "shop": 2 if not urban else 3, "apartments": 3,
               "church": 1, "industrial": 1, "barn": 1, "outbuilding": 1}[kind]
    if b.get("num_floors"):
        storeys = int(b["num_floors"])
        src.append("map:floors")
    storey_h = 2.8
    wall_h = {"church": 7.0, "industrial": 6.5 + rng.uniform(-1, 1.5), "barn": 4.5 + rng.uniform(-0.5, 1.0),
              "outbuilding": 2.4 + rng.uniform(0, 0.4)}.get(kind, storeys * storey_h + 0.3)

    # ---- roof shape
    if b.get("roof_shape") in ("gabled", "hipped", "flat", "pyramidal", "skillion", "half-hipped"):
        roof_shape = {"pyramidal": "pyramid", "skillion": "mono", "half-hipped": "hipped"}.get(b["roof_shape"], b["roof_shape"])
        src.append("map:roof_shape")
    elif not (b["rect_fill"] > 0.6) or area > 2500:
        roof_shape = "flat"
    elif kind == "outbuilding":
        roof_shape = "mono" if rng.random() < 0.4 else ("flat" if rng.random() < 0.5 else "gabled")
    elif kind in ("detached",):
        roof_shape = "hipped" if rng.random() < 0.45 else "gabled"
    elif kind == "semi":
        roof_shape = "hipped" if rng.random() < 0.3 else "gabled"
    elif kind == "apartments":
        roof_shape = "hipped" if rng.random() < 0.5 else "gabled"
    elif kind == "shop" and urban:
        roof_shape = "gabled" if rng.random() < 0.6 else "flat"
    else:
        roof_shape = "gabled"
    if roof_shape == "hipped" and b["aspect"] < 1.15:
        roof_shape = "pyramid"
    pitch = {"church": 48, "cottage": 40, "barn": 15, "industrial": 8, "outbuilding": 12}.get(kind, 35 + rng.uniform(-4, 5))

    # ---- wall look
    if kind in ("industrial",):
        wall = pick(rng, {"cladding_grey": 5, "cladding_green": 2, "cladding_cream": 2, "concrete": 1})
    elif kind == "barn":
        wall = pick(rng, {"stone_manx": 4, "cladding_green": 2, "cladding_grey": 2, "render_white": 1, "timber_dark": 1})
    elif kind == "outbuilding":
        wall = pick(rng, {"render_white": 2, "pebbledash_grey": 2, "timber_dark": 2, "stone_manx": 2, "concrete": 1})
    elif kind == "church":
        wall = pick(rng, {"stone_manx": 6, "stone_warm": 2, "sandstone_red": 1, "render_white": 1})
    elif kind == "cottage":
        wall = pick(rng, {"render_white": 6, "render_cream": 2, "stone_manx": 2})
    elif kind in ("terrace", "shop", "pub") and town:
        wall = paint_pick(rng, {"render_white": 4, "render_cream": 3, "render_magnolia": 2, "pastel_blue": 1, "pastel_pink": 1,
                                "pastel_yellow": 1, "pastel_green": 1, "pebbledash_grey": 2, "brick_red": 1, "stone_manx": 1},
                          b["id"])
    else:
        wall = pick(rng, {"render_white": 4, "render_cream": 3, "pebbledash_grey": 2, "pebbledash_buff": 2,
                          "render_magnolia": 2, "brick_buff": 1, "brick_red": 1, "stone_manx": 1})
    if b.get("facade_color") and nearest_hex(b["facade_color"], "bld_wall"):
        wall = HEX_WALL.get(b["facade_color"].upper()) or nearest_hex(b["facade_color"], "bld_wall")
        src.append("map:facade_colour")
    elif b.get("facade_material") in FACADE_MATERIAL:
        wall = FACADE_MATERIAL[b["facade_material"]]
        src.append("map:facade_material")

    # ---- roof look
    roof_rule = False
    if roof_shape == "flat":
        roof = pick(rng, {"felt_dark": 3, "flat_grey": 2})
    elif kind in ("industrial", "barn"):
        roof = pick(rng, {"metal_grey": 5, "metal_green": 2, "metal_red": 1})
    elif kind == "outbuilding":
        roof = pick(rng, {"felt_dark": 2, "metal_grey": 1, "slate_grey": 2})
    elif kind in ("cottage", "church", "terrace", "pub"):
        roof = pick(rng, {"slate_grey": 6, "slate_dark": 2, "slate_blue": 2})
    else:
        roof = pick(rng, {"slate_grey": 4, "slate_dark": 1, "tile_grey": 2, "tile_brown": 2, "tile_red": 1})
        roof_rule = True                # T-120: the generic pick, which Scenery._building may re-pick (roof_rule_t120)
    if b.get("roof_color") and nearest_hex(b["roof_color"], "bld_roof"):
        roof = nearest_hex(b["roof_color"], "bld_roof")
        src.append("map:roof_colour")
        roof_rule = False
    elif b.get("roof_material") in ROOF_MATERIAL:
        roof = ROOF_MATERIAL[b["roof_material"]]
        src.append("map:roof_material")
        roof_rule = False

    homes = kind in ("terrace", "semi", "detached", "cottage", "pub", "shop", "apartments")
    fl = b.get("flavour") or {}
    if homes and "map:facade" not in ";".join(src) and fl.get("walls"):
        wall = paint_pick(rng, fl["walls"], b["id"])
    if homes and "map:roof_" not in ";".join(src) and fl.get("roofs") and roof_shape != "flat":
        roof = pick(rng, fl["roofs"])
    chim = "chimney_stone" if wall.startswith("stone") else ("chimney_brick" if wall.startswith("brick") else "chimney_render")
    return dict(kind=kind, storeys=storeys, storey_h=storey_h, wall_h=wall_h, roof_shape=roof_shape, pitch_deg=pitch,
                wall=wall, roof=roof, chimneys=2 if kind in ("terrace", "cottage", "pub") else (1 if homes else 0),
                chimney=chim, windows=homes or kind == "church", door=homes,
                door_look=pick(rng, {"door": 3, "door_green": 1, "door_red": 1, "render_white": 1}),
                ridge="road" if kind in ("terrace", "shop", "pub") else "long",
                # v14: terraces in the villages and towns have the odd shop on the ground floor (film: Kirk Michael,
                # Ballaugh, Sulby, Ramsey), at `shop_share` per stretch; houses get a porch at `porch_share`.
                shopfront=(kind == "shop" and town) or (kind == "terrace" and town and rng.random() < fl.get("shop_share", 0.08)),
                porch=kind in ("semi", "detached", "cottage") and rng.random() < fl.get("porch_share", 0.3),
                sign=None, source=";".join(src) or "rule", _roof_rule=roof_rule,
                # Victorian/Edwardian canted bay windows on terraces and semis (share per stretch, scenery_style.yaml)
                bays=(int(fl.get("bay_storeys", 1)) if kind in ("terrace", "semi", "detached") and storeys >= 2
                      and rng.random() < fl.get("bay_share", 0.0) else 0))


# ---------------------------------------------------------------------- roofs on any footprint
def roof_function(shape, L, W, rise):
    """Height above the eaves at local (a, b): a along the ridge, b across it; L, W half extents."""
    k = max(L - W, 0.0)
    if shape == "gabled":
        return lambda a, b: rise * np.clip(1 - np.abs(b) / W, 0, 1)
    if shape in ("hipped", "pyramid"):
        return lambda a, b: rise * np.clip(np.minimum(1 - np.abs(b) / W, (L - np.abs(a)) / W), 0, 1)
    if shape == "mono":
        return lambda a, b: rise * np.clip((b + W) / (2 * W), 0, 1)
    return lambda a, b: np.zeros_like(np.asarray(a, float))


def roof_regions(shape, L, W):
    """Pieces (in local a, b) over which the roof is one plane."""
    big = 4 * (L + W) + 10
    k = max(L - W, 0.0)
    if shape == "gabled":
        return [Polygon([(-big, 0), (big, 0), (big, big), (-big, big)]), Polygon([(-big, 0), (big, 0), (big, -big), (-big, -big)])]
    if shape in ("hipped", "pyramid"):
        return [Polygon([(-k, 0), (k, 0), (k + big, big), (-k - big, big)]),
                Polygon([(-k, 0), (k, 0), (k + big, -big), (-k - big, -big)]),
                Polygon([(k, 0), (k + big, big), (k + big, -big)]),
                Polygon([(-k, 0), (-k - big, big), (-k - big, -big)])]
    return [Polygon([(-big, -big), (big, -big), (big, big), (-big, big)])]


def roof_breaks(shape, L, W):
    """Lines (in local a, b) where the roof bends; wall tops need a vertex where the outline crosses them."""
    big = 4 * (L + W) + 10
    k = max(L - W, 0.0)
    if shape == "gabled":
        return [LineString([(-big, 0), (big, 0)])]
    if shape in ("hipped", "pyramid"):
        return [LineString([(-k, 0), (k, 0)]), LineString([(k, 0), (k + big, big)]), LineString([(k, 0), (k + big, -big)]),
                LineString([(-k, 0), (-k - big, big)]), LineString([(-k, 0), (-k - big, -big)])]
    return []


class Frame:
    """Local axes of a footprint: u along the ridge, v across it, origin at the footprint's middle."""

    def __init__(self, poly: Polygon, ridge_dir=None):
        if ridge_dir is None:
            c = np.asarray(poly.minimum_rotated_rectangle.exterior.coords)[:4]
            e1, e2 = c[1] - c[0], c[2] - c[1]
            ridge_dir = e1 if np.linalg.norm(e1) >= np.linalg.norm(e2) else e2
        u = np.asarray(ridge_dir, float)
        self.u = u / np.linalg.norm(u)
        self.v = np.array([-self.u[1], self.u[0]])
        xy = np.asarray(poly.exterior.coords)[:, :2]
        a, b = (xy - xy.mean(0)) @ self.u, (xy - xy.mean(0)) @ self.v
        self.o = xy.mean(0) + self.u * (a.max() + a.min()) / 2 + self.v * (b.max() + b.min()) / 2
        a, b = (xy - self.o) @ self.u, (xy - self.o) @ self.v
        self.L, self.W = max((a.max() - a.min()) / 2, 0.5), max((b.max() - b.min()) / 2, 0.5)

    def to_local(self, xy):
        xy = np.atleast_2d(xy)
        return (xy - self.o) @ self.u, (xy - self.o) @ self.v

    def to_world(self, a, b):
        return self.o + np.outer(a, self.u) + np.outer(b, self.v)


def roof_pieces(poly: Polygon, frame: Frame, shape: str, rise: float):
    """Triangles of the roof over `poly`: list of (3, 2) world xy arrays and the height function."""
    f = roof_function(shape, frame.L, frame.W, rise)
    tris = []
    for reg in roof_regions(shape, frame.L, frame.W):
        wreg = Polygon(frame.to_world(*np.asarray(reg.exterior.coords).T))
        piece = poly.intersection(wreg)
        for pp in getattr(piece, "geoms", [piece]):
            if pp.geom_type != "Polygon" or pp.area < 0.01:
                continue
            for t in getattr(shapely.constrained_delaunay_triangles(pp), "geoms", []):
                tris.append(np.asarray(t.exterior.coords)[:3, :2])
    return tris, (lambda xy: f(*frame.to_local(xy)))


def outline_with_breaks(ring: np.ndarray, frame: Frame, shape: str) -> np.ndarray:
    """The footprint outline with a vertex added wherever it crosses a ridge or hip line."""
    breaks = roof_breaks(shape, frame.L, frame.W)
    if not breaks:
        return ring
    wb = [LineString(frame.to_world(*np.asarray(l_.coords).T)) for l_ in breaks]
    out = []
    n = len(ring)
    for k in range(n):
        a, b = ring[k], ring[(k + 1) % n]
        out.append(a)
        seg = LineString([a, b])
        ts = []
        for l_ in wb:
            x = seg.intersection(l_)
            for p in getattr(x, "geoms", [x]):
                if p.geom_type == "Point":
                    t = np.dot(np.array([p.x, p.y]) - a, b - a) / max(np.dot(b - a, b - a), 1e-9)
                    if 1e-4 < t < 1 - 1e-4:
                        ts.append(t)
        for t in sorted(ts):
            out.append(a + (b - a) * t)
    return np.array(out)


# ---------------------------------------------------------------------- trees
SPECIES = {   # crown: shape, height of crown base as a share of the height, crown radius as a share of the height
    "oak":       dict(shape="round", base=0.30, rad=0.42, leaf="oak", bark="bark_brown"),
    "ash":       dict(shape="round", base=0.38, rad=0.32, leaf="ash", bark="bark_grey"),
    "sycamore":  dict(shape="round", base=0.30, rad=0.38, leaf="sycamore", bark="bark_pink_grey"),
    "beech":     dict(shape="round", base=0.28, rad=0.40, leaf="beech", bark="bark_smooth"),
    "copper_beech": dict(shape="round", base=0.28, rad=0.40, leaf="copper_beech", bark="bark_smooth"),
    "lime":      dict(shape="oval", base=0.25, rad=0.26, leaf="lime", bark="bark_brown"),
    "cherry":    dict(shape="round", base=0.35, rad=0.40, leaf="cherry", bark="bark_cherry"),
    "birch":     dict(shape="oval", base=0.35, rad=0.22, leaf="birch", bark="bark_silver"),
    "hawthorn":  dict(shape="windswept", base=0.30, rad=0.45, leaf="hawthorn", bark="bark_brown"),
    "spruce":    dict(shape="cone", base=0.10, rad=0.17, leaf="spruce", bark="bark_dark"),
    "larch":     dict(shape="cone", base=0.20, rad=0.20, leaf="larch", bark="bark_brown"),
    "douglas_fir": dict(shape="cone", base=0.15, rad=0.16, leaf="douglas_fir", bark="bark_red"),
    "ash_dying": dict(shape="oval", base=0.40, rad=0.24, leaf="ash_dying", bark="bark_grey"),   # thin, pale crown (ash dieback)
    "pine":      dict(shape="umbrella", base=0.45, rad=0.25, leaf="pine", bark="bark_red"),
    "leylandii": dict(shape="cone", base=0.03, rad=0.20, leaf="leylandii", bark="bark_brown"),
    "cordyline": dict(shape="palm", base=0.70, rad=0.30, leaf="cordyline", bark="bark_palm"),
    # v12 additions (Manx lowland and coastal trees; species shares in config/scenery_style.yaml, ESTIMATED)
    "horse_chestnut": dict(shape="round", base=0.25, rad=0.44, leaf="sycamore", bark="bark_brown"),
    "alder":     dict(shape="oval", base=0.25, rad=0.24, leaf="oak", bark="bark_dark"),      # rivers: Dhoo, Neb, Sulby
    "willow":    dict(shape="round", base=0.22, rad=0.48, leaf="ash", bark="bark_brown"),    # the Curraghs, stream sides
    "rowan":     dict(shape="oval", base=0.35, rad=0.30, leaf="ash", bark="bark_smooth"),    # uplands, glens
    "holly":     dict(shape="oval", base=0.12, rad=0.26, leaf="holly", bark="bark_smooth"),  # glen understorey, hedges
    "elder":     dict(shape="windswept", base=0.30, rad=0.50, leaf="hawthorn", bark="bark_brown"),   # hedges, in flower in June
    "monterey_cypress": dict(shape="umbrella", base=0.25, rad=0.34, leaf="leylandii", bark="bark_red"),  # coastal shelter belts
}


# Sources for the mix (2026-12-07): DEFA plantations are mainly Sitka spruce, Douglas fir, Corsican, lodgepole and
# Scots pine; Phytophthora ramorum has killed much of the larch (biosphere.im; DEFA plantation plans 2025-2045).
# Lowland estates: mainly sycamore, ash and beech (Government House survey, manx.news 2026). About one hedgerow
# tree in five is ash, and most ash now has dieback (gov.im 2017; Manx Radio). Glen Helen: beech, sycamore, oak,
# spruces, Douglas fir, thuja, sequoia (gov.im national glens). Cordyline "Manx palm" common in gardens.
DYING_ASH_SHARE = 0.35
CONIFER_PLANTATION = {"spruce": 6, "douglas_fir": 2, "pine": 2, "larch": 0.4}


def choose_species(rng, ctx: dict) -> str:
    """ctx: height_m, elev_m, leaf_type (map, may be None), town (bool), woodland (bool, inside a block of
    canopy), near_house (bool), flavour (config/scenery_style.yaml section)."""
    sp = _choose(rng, ctx)
    if sp == "ash" and rng.random() < DYING_ASH_SHARE:
        return "ash_dying"
    return sp


def _choose(rng, ctx):
    h, elev = ctx["height_m"], ctx["elev_m"]
    lt = ctx.get("leaf_type")
    fl = ctx.get("flavour") or {}
    mix = fl.get("trees") or {"sycamore": 4, "ash": 4, "beech": 2, "oak": 1}
    if lt == "needleleaved":
        return pick(rng, CONIFER_PLANTATION)
    if ctx.get("town") or ctx.get("near_house"):
        if ctx.get("near_house") and h < 8 and rng.random() < fl.get("palm_share", 0.05) * 2:
            return "cordyline"            # the "Manx palm": common in gardens all over the island
        if ctx.get("near_house") and rng.random() < 0.12:
            return "leylandii"
        return pick(rng, mix)
    if lt == "broadleaved":
        return pick(rng, {k: v for k, v in mix.items() if k not in ("spruce", "larch", "pine", "leylandii", "douglas_fir", "monterey_cypress")} or {"sycamore": 1})
    if ctx.get("woodland"):
        if elev > 150 and h > 10 and lt != "broadleaved":   # upland woods on the island are mostly DEFA conifer plantation
            return pick(rng, CONIFER_PLANTATION)
        if rng.random() < (0.4 if lt == "mixed" else 0.08):
            return pick(rng, {"douglas_fir": 2, "spruce": 1, "pine": 0.3, "larch": 0.3})   # pine 1 -> 0.3 (12 Dec): bare-poled pines crowded the glens; Glen Helen is beech, sycamore, oak, spruce, Douglas fir (gov.im)
        return pick(rng, mix)
    if fl.get("exposed") or h < 7.5:
        return "hawthorn" if rng.random() < 0.6 else pick(rng, mix)
    return pick(rng, mix)
