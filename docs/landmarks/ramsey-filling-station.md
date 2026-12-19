# The filling station after Parliament Square, Ramsey (about 38,215-38,245 m, right)

T-086, 19 Dec 2026. Chris, after driving 0.39.1 (18 Dec): "Petrol station after parliament square needs improving".
Switch: `scenery.ramsey_fuel_r2` in `config/course.yaml`. False gives the plain canopy (thin red stripe, no brand) and
the red-brick shop of 0.39.1; both are kept in `config/landmarks.yaml`.

Words: **SEEN** = in a film frame; **ESTIMATED** = a rule or a guess.

## Where

The old Raymotors garage site on the right where the course leaves the square, opposite the corner the riders turn
left at; a filling station since April 2020 (iomtoday, 16 Apr 2020). Map outline "Ramsey Automotive Centre" (653 m2),
the canopy drawn over 62 % of it (unchanged). The shop is the 262 m2 outline 30 m back.

## What Chris saw

His stills `c027_004`-`c027_006` (lap 38,218-38,257 m, private): a bare white canopy with a thin red stripe on four
columns over box pumps, red-brick houses behind it, no brand, no sign, no shop front.

## What the films show

- 2023 onboard 778.3-779.3 s (2560 x 1440 frames; alignment here good to about 10 m): a white canopy on white
  columns with a **broad red band** along the fascia and a red three-lobed emblem with a white swirl at its ends; it
  is Manx Petroleum's emblem, the one on the Kaneens canopy at Union Mills. Under the canopy the shop's white fascia
  with **SPAR** in white on a red panel, a dark glazed front. At the forecourt's corner by the junction a **tall white
  pole sign**, the emblem at its top, red price digits under it. Spectators behind yellow barriers along its front.
- 2022 car film 2179.3-2180.0 s: the canopy's white edge and red band at the right of the frame; the car showroom
  beyond (not part of this task).

## What was built (`config/landmarks.yaml`, `config/course.yaml`, `config/branding.yaml`, `pipeline/`)

- The landmark forecourt can now carry a brand of `scenery.petrol_brands` (`model_opts.brand`,
  `pipeline/landmark_models.py` `forecourt`), as the sites by station already did for the rule's canopies.
- Brand `ramsey_mp`: the broad band (`band_m: [0.3, 0.64]`, new; default the old thin stripe), the emblem panel
  `ramsey_mp_emblem` on the fascia's approach end and road face, the SPAR fascia `ramsey_spar_kiosk` on a white band
  across the back of the forecourt, the pole sign `ramsey_mp_totem` (1.2 x 4.4 m) at the forecourt's **approach**
  end (`totem_at: start`, new in `pipeline/street_furniture.py`; default the far end as before).
- The shop behind as a low white flat-roofed shop (was red brick).
- Panels drawn by our code from what the film shows; real fuel and shop branding along the course may be reproduced
  (Chris, 13 Dec 2026). The emblem reuses the Kaneens drawing. ESTIMATED: every size, the SPAR lettering (our plain
  capitals, not the logo's type), no prices drawn.

## Check in the game

Leaving the square, ahead on the right: the canopy's broad red band and the red emblem, the tall white pole sign at
the corner, SPAR under the canopy.

## Cost

- Panels: 102 x 102 + 120 x 440 + 307 x 72 = 85,308 pixels in the existing `bld_brand` atlas (still 2048 x 2048,
  60 panels): no new texture or material.
- Triangles: section b086b (37.45-38.45 km, with the school), switch off against on, `tools/view_budget.py` at 25 m:
  the whole section +1,376 triangles with both Ramsey switches; objects unchanged (331; 256 per view at most).

## Open

- The car showroom beyond (red brick, white band, glazed corner) is still the rule's long brick block.
- The red-brick building with the white upper band to the right of the pole sign is not modelled.

Sheet (private): `work/buildings_r2_t086/fuel/sheet_fuel.jpg`.
