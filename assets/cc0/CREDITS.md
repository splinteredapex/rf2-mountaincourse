# CC0 texture sources: credits

Every source below is released under **CC0 1.0** (public domain dedication: no conditions, no attribution required),
checked on its page when fetched. We credit the authors anyway, as a courtesy, here and in the release notes. Each
folder holds our processed copy (`tools/cc0_import.py`), not the original download; `source.json` in each folder
records the same facts. Regenerate this file with `python -I tools/cc0_import.py credits`.

## Scanned PBR sets (grain, relief, roughness, AO)

Resized, non-square scans cropped, normals renormalised, roughness / AO / height packed in `rah.jpg`. The build
recolours each scan to the material's own film-calibrated colour (`config/materials.yaml` `cc0`): brightness only,
or with part of the scan's own colour kept around that mean where a detail sets `chroma` (the T-113 photo-texture items).

| Folder | Set | Library | Authors | URL | Licence | Fetched | Real size -> tile, stored |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `asphalt_04` | Asphalt 04 | Poly Haven | Jenelle van Heerden, Sergej Majboroda | https://polyhaven.com/a/asphalt_04 | CC0 1.0 | 2026-12-19 | 4.04 m -> 4 m, 2048 px |
| `Bark005` | Bark 005 | ambientCG | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=Bark005 | CC0 1.0 | 2026-12-20 | 2.0 m -> 2.0 m, 2048 px |
| `bark_brown_02` | Bark Brown 02 | Poly Haven | Rob Tuytel | https://polyhaven.com/a/bark_brown_02 | CC0 1.0 | 2026-12-13 | 1.0 m -> 1.0 m, 2048 px |
| `castle_wall_slates` | Castle Wall Slates | Poly Haven | Rob Tuytel | https://polyhaven.com/a/castle_wall_slates | CC0 1.0 | 2026-12-13 | 2.5 m -> 2.0 m, 2048 px |
| `chinese_hackberry_bark` | Chinese Hackberry Bark | Poly Haven | Charlotte Baglioni | https://polyhaven.com/a/chinese_hackberry_bark | CC0 1.0 | 2026-12-13 | 1.8 m -> 2.0 m, 2048 px |
| `concrete_floor_02` | Concrete Floor 02 | Poly Haven | Rob Tuytel | https://polyhaven.com/a/concrete_floor_02 | CC0 1.0 | 2026-12-19 | 2.0 m -> 2 m, 2048 px |
| `CorrugatedSteel006A` | Corrugated Steel 006 A | ambientCG | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=CorrugatedSteel006A | CC0 1.0 | 2026-12-13 | 3.6 m -> 4.0 m, 1024 px |
| `fence_boards` | Close-board fence (feather-edge boards laid from Brown Planks 03 and Wood Planks Grey) | Poly Haven | Rob Tuytel | https://polyhaven.com/a/brown_planks_03, https://polyhaven.com/a/wood_planks_grey | CC0 1.0 | 2026-12-20 | 2.0 m -> 2.0 m, 2048 px |
| `forest_leaves_02` | Forest Leaves 02 | Poly Haven | Rob Tuytel | https://polyhaven.com/a/forest_leaves_02 | CC0 1.0 | 2026-12-19 | 3.001 m -> 4 m, 2048 px |
| `granular_concrete` | Granular Concrete | Poly Haven | Dario Barresi, Michael Jenkins | https://polyhaven.com/a/granular_concrete | CC0 1.0 | 2026-12-13 | 2.4 m -> 2 m, 1024 px |
| `Grass001` | Grass 001 | ambientCG | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=Grass001 | CC0 1.0 | 2026-12-13 | 1.4 m -> 2.0 m, 2048 px |
| `Grass004` | Grass 004 | ambientCG | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=Grass004 | CC0 1.0 | 2026-12-13 | 1.4 m -> 2.0 m, 2048 px |
| `grass_ground` | Grass Ground | Poly Haven | Charlotte Baglioni | https://polyhaven.com/a/grass_ground | CC0 1.0 | 2026-12-20 | 2.51 m -> 2 m, 2048 px |
| `gravel_floor_02` | Gravel Floor 02 | Poly Haven | Jenelle van Heerden, Dimitrios Savva | https://polyhaven.com/a/gravel_floor_02 | CC0 1.0 | 2026-12-13 | 2.0 m -> 2 m, 1024 px |
| `hedge_photo` | Hedge face (beech, quilted from CC0 photos) | Wikimedia Commons | Abraham | https://commons.wikimedia.org/wiki/File:20250630_Fagus_sylvatica_beech_hedge_Panewniki_Katowice_02.jpg | CC0 1.0 | 2026-12-20 | 4.0 m -> 4.0 m, 4096 px |
| `pebble_cemented_floor` | Pebble Cemented Floor | Poly Haven | Dario Barresi, Dimitrios Savva | https://polyhaven.com/a/pebble_cemented_floor | CC0 1.0 | 2026-12-13 | 1.56 m -> 2.0 m, 2048 px |
| `Rock030` | Rock 030 | ambientCG | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=Rock030 | CC0 1.0 | 2026-12-13 | 2.0 m -> 2 m, 1024 px |
| `rock_wall_05` | Rock Wall 05 | Poly Haven | Dario Barresi, Charlotte Baglioni | https://polyhaven.com/a/rock_wall_05 | CC0 1.0 | 2026-12-13 | 2.26 m -> 2.0 m, 4096 px |
| `roof_slates_03` | Roof Slates 03 | Poly Haven | Rob Tuytel | https://polyhaven.com/a/roof_slates_03 | CC0 1.0 | 2026-12-13 | 3.0 m -> 4 m, 1024 px |
| `roof_tiles` | Roof Tiles | Poly Haven | Stephan Seeliger | https://polyhaven.com/a/roof_tiles | CC0 1.0 | 2026-12-13 | 2.0 m -> 2 m, 1024 px |
| `sparse_grass` | Sparse Grass | Poly Haven | Amal Kumar | https://polyhaven.com/a/sparse_grass | CC0 1.0 | 2026-12-13 | 2.0 m -> 2 m, 1024 px |
| `stacked_stone_wall` | Stacked Stone Wall | Poly Haven | Dimitrios Savva | https://polyhaven.com/a/stacked_stone_wall | CC0 1.0 | 2026-12-13 | 2.0 m -> 2.0 m, 4096 px |
| `white_stucco_02` | White Stucco 02 | Poly Haven | Dimitrios Savva | https://polyhaven.com/a/white_stucco_02 | CC0 1.0 | 2026-12-13 | 1.8 m -> 2.0 m, 2048 px |
| `WoodSiding008` | Wood Siding 008 | ambientCG | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=WoodSiding008 | CC0 1.0 | 2026-12-13 | 3.6 m -> 4.0 m, 1024 px |

## Single-plant photos (moor plant cards, `cc0.moor_photo`)

A square crop of a frame-filling photo of the plant; `pipeline/plantphoto.py` fills the drawn plant cards from it.

| Folder | File | Library | Author | URL | Licence | Fetched | Used |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `plants/bilberry` | File:Close-up van de kruidlaag van een bosbessen-dennenbos (Vaccinio-Pinetum).jpg | Wikimedia Commons | Cultureel Gelderland | https://commons.wikimedia.org/wiki/File:Close-up_van_de_kruidlaag_van_een_bosbessen-dennenbos_(Vaccinio-Pinetum).jpg | CC0 | 2026-12-20 | crop [624, 0, 3407, 2780] -> 512 px |
| `plants/bracken` | File:Bracken ferns by north Myrstigen track.jpg | Wikimedia Commons | W.carter | https://commons.wikimedia.org/wiki/File:Bracken_ferns_by_north_Myrstigen_track.jpg | CC0 | 2026-12-13 | crop [384, 0, 1464, 1080] -> 512 px |
| `plants/bracken_dead` | File:FERN, BRACKEN (pteridium aquilinum) (7-4-07) coon ck, mdo (722300464).jpg | Wikimedia Commons | ALAN SCHMIERER | https://commons.wikimedia.org/wiki/File:FERN,_BRACKEN_(pteridium_aquilinum)_(7-4-07)_coon_ck,_mdo_(722300464).jpg | CC0 | 2026-12-13 | crop [288, 0, 1568, 1280] -> 512 px |
| `plants/gorse` | File:Ulex europaeus - L M Maule - 494673226.jpeg | Wikimedia Commons | L M Maule | https://commons.wikimedia.org/wiki/File:Ulex_europaeus_-_L_M_Maule_-_494673226.jpeg | CC0 | 2026-12-13 | crop [0, 614, 1155, 1769] -> 512 px |
| `plants/heather` | File:Calluna vulgaris 107991844.jpg | Wikimedia Commons | Tomas P. | https://commons.wikimedia.org/wiki/File:Calluna_vulgaris_107991844.jpg | CC0 | 2026-12-13 | crop [576, 576, 1440, 1440] -> 512 px |

## Building photos (window glass and door leaves, T-115 `cc0.bld_photo`)

Photographs of real windows and doors, observed square-on; `pipeline/bldphoto.py` fills the drawn window panes and door
leaves of the `bld_window` / `bld_door` atlases from crops of them (the drawn frames, colours and depth are kept).

| Folder | File | Library | Author | URL | Licence | Fetched | Used |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `building/cottage_sash_ie` | File:Newtown thatched cottage detail.png | Wikimedia Commons | A.-K. D. | https://commons.wikimedia.org/wiki/File:Newtown_thatched_cottage_detail.png | CC0 | 2026-12-20 | crop [0, 0, 1665, 1497] -> 1600 px |
| `building/curtain_casement_pgh` | File:Front Door, South Side, 2019-10-07, 05.jpg | Wikimedia Commons | Cbaile19 | https://commons.wikimedia.org/wiki/File:Front_Door,_South_Side,_2019-10-07,_05.jpg | CC0 | 2026-12-20 | crop [0, 0, 2060, 2748] -> 1600 px |
| `building/door_four_panel_edi` | File:Door of 12 Carlton Terrace, Edinburgh, Scotland, GB, IMG 3619 edit.jpg | Wikimedia Commons | Christoph Braun | https://commons.wikimedia.org/wiki/File:Door_of_12_Carlton_Terrace,_Edinburgh,_Scotland,_GB,_IMG_3619_edit.jpg | CC0 | 2026-12-20 | crop [0, 0, 2734, 4944] -> 1600 px |
| `building/lace_bay_pgh` | File:Front window, house on Jane Street, South Side. 2021-10-02.jpg | Wikimedia Commons | Cbaile19 | https://commons.wikimedia.org/wiki/File:Front_window,_house_on_Jane_Street,_South_Side._2021-10-02.jpg | CC0 | 2026-12-20 | crop [0, 0, 2754, 3442] -> 1600 px |
| `building/sashes_pgh` | File:Windows, 2120 East Carson Street, South Side, 2026-03-05.jpg | Wikimedia Commons | Cbaile19 | https://commons.wikimedia.org/wiki/File:Windows,_2120_East_Carson_Street,_South_Side,_2026-03-05.jpg | CC0 | 2026-12-20 | crop [0, 0, 4000, 3000] -> 1600 px |
| `building/shop_reflections_pgh` | File:Sharpsburg reflected in the window of a building on Main Street, 2023-07-30.jpg | Wikimedia Commons | Cbaile19 | https://commons.wikimedia.org/wiki/File:Sharpsburg_reflected_in_the_window_of_a_building_on_Main_Street,_2023-07-30.jpg | CC0 | 2026-12-20 | crop [0, 0, 4320, 3240] -> 1600 px |

## Weathering decals (rain streaks on rendered walls, T-115 round 2 `cc0.bld_photo.walls`)

ambientCG decals of water staining ("a photo texture with PBR maps" on its pages; its API lists the creation method as
PBRProcedural, so how much is photographed is not stated). Only the stain's mask and mean colour are stored;
`pipeline/bldphoto.py` lays crops of them over the rendered walls' albedo as darkening, the house keeps its paint.

| Folder | Decal | Library | Author | URL | Licence | Fetched | Stored |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `weathering/leak_001` | Leaking 001 | ambientCG | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=Leaking001 | CC0 1.0 (public domain dedication) | 2026-12-20 | mask 1024 px |
| `weathering/leak_002` | Leaking 002 | ambientCG | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=Leaking002 | CC0 1.0 (public domain dedication) | 2026-12-20 | mask 1024 px |
| `weathering/leak_003` | Leaking 003 | ambientCG | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=Leaking003 | CC0 1.0 (public domain dedication) | 2026-12-20 | mask 1024 px |
| `weathering/leak_004` | Leaking 004 | ambientCG | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=Leaking004 | CC0 1.0 (public domain dedication) | 2026-12-20 | mask 1024 px |
| `weathering/leak_005` | Leaking 005 | ambientCG | ambientCG (Lennart Demes) | https://ambientcg.com/view?id=Leaking005 | CC0 1.0 (public domain dedication) | 2026-12-20 | mask 1024 px |
