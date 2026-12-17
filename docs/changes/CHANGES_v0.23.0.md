# 0.23.0 (14 Dec 2026): hedges by film class, Mountain Mile walls, poles from the films, review fixes

Each item has a switch. It answers review-v0.21.0.

- **Manx banks by film class** (review item 3):
  - the gappy, gorse-topped form only where the films log gorse or scrub;
  - tall, dense hedges are solid again.
- **Mountain Mile walls** (43.58-43.64 km):
  - the walls are moved to the stations three films show (2017, 2023, 2025);
  - rock netting on the left and a post-and-wire fence on the right between the two crossings;
  - the 2025 survey's phantom white air fence is removed;
  - the W06 black pad now sits at the wall's start (2023 film 918.4 s).
- **Texture trims** (review item 6): -183 MB (`mtn_wall_trim`, `spec_trim`).
- **Telegraph poles from the films** (`dressing.poles.mode: film`; `rule` = 0.21.0):
  - 258 poles in place of 591;
  - 486 of the old poles had no pole in the films at that spot;
  - 14 film pole lines and 8 road crossings;
  - OSM power poles are no longer drawn twice.
  - See docs/pole-audit.md.
- **White-paint emissive fill 0.18 -> 0.10** (review item 5: glow risk in shade, dusk, mist). 0.22.0 keeps 0.18 for comparison.
- **Film-check regressions** (review item 7):
  - 10,900 L: the pub's low wall is restored between the car-park mouths;
  - Ginger Hall left: the road-car log's kerb railings are stood down (`scenery.log_skip_rows`);
  - Parliament Square 38,245 R: the boards are moved to the kerb.
- **Marshal tabards** (review item 8, `crowds.marshals.tabards`): orange tabards at Quarterbridge and Ballacraine.
- **Tooling:** film_check treats the near-tree dapple shade as non-edge.
