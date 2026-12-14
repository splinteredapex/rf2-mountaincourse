# Public releases: keeping private textures out

Some colour maps are made from files under `private/` (git-ignored): the partner hoarding boards
(`private/hoardings/ad_NN.png`, from partner logos; slots ad_05 to ad_17) and, from 0.31.0, the race-day banner print
(`private/brand_art/banner_print.png`, materials `ad_banner_print` and `ad_banner_print_soft`). A build with them is
fine in ModDev and at the Sim Centre, but must never go into a public GitHub release (CLAUDE.md, "Releases only for
milestones"). The house boards in `assets/hoardings` (ad_01 to ad_04, ad_18) and `assets/branding` are public.

## The record

`pipeline/textures.py` writes `build/<section>/textures/private_sources.csv` on every texture run (from 0.31.0):
one row per material whose colour map came from a private file (`material`, `dds`, `private_source`), header only
when there are none. `materials.json` now names the real source of each advert (`private/hoardings/ad_05.png`,
`assets/hoardings/ad_01.png`, or the plain fallback) and carries `private` for the private ones.

Builds made before the record (0.30.0 and older) are judged by the texture step's own rule: an advert prints
`private/hoardings/<art>.png` unless its art is a house board in `assets/hoardings`.

## The check, before every release

```
python tools/release_check.py full-lap-vX.Y.Z.zip            # or a folder: build/lap, out/backup/build_lap_vX.Y.Z
```

It lists every material and DDS from `private/` found anywhere in the zip or folder and exits 1 if there are any
(0 when clean). `.mas` / `.rfcmp` archives cannot be looked into, so they also fail: release the loose files, or
check the files they were packed from.

## A public variant

```
python tools/release_check.py full-lap-vX.Y.Z.zip --public full-lap-vX.Y.Z-public.zip
```

Writes a copy with each private colour map replaced by the pipeline's own plain fallback (`textures.advert` and
`textures.banner_print` with `allow_private=False`): the house art where the slot has one, else the plain grey
board; the banner print's `fallback` colour (blue). `materials.json` sources are updated, `private_sources.csv` is
emptied and `public_fallbacks.csv` lists what was swapped. The variant is checked again before the command exits 0.
Upload only the variant: `gh release create build-vX.Y.Z full-lap-vX.Y.Z-public.zip ...`.

Not covered by this check (look by hand, as CLAUDE.md says): rider recordings and car runs, sound recordings from
`private/sound`, film frames. On 14 Dec 2026 the 0.29.0 backup (`out/backup/build_lap_v0.29.0`) fails it: 13
partner boards (`c_ad_05.dds` to `c_ad_17.dds`), found by the pre-0.31 rule.
