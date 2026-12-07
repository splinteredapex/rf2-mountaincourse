# Frame rate: budgets and the knobs

The Sim Centre runs triple-screen rigs, so the budget is for a view 180 degrees wide: everything in
draw range that is not behind the car.

| Per view | Budget | How it is counted |
| --- | --- | --- |
| Triangles | 1,500,000 | Objects whose nearest part is in draw range and not behind the car |
| Objects (one draw call each, more with shadows) | 1,200 | The same |
| Texture memory | 256 MB | All textures of the lap; they are shared, so this does not change round the lap |

The budget figures are guide values for 90 fps and more on a mid-range card, not measurements. The
gaming PC run replaces them with real ones: `performance.budget` in `config/track.yaml`.

`python pipeline/rf2_files.py lap` prints the worst point of the lap at each detail setting and writes
`build/lap/draw_budget.csv`: the worst point of each 5 km, by kind of object.

## What keeps the numbers down

- **Draw distance per kind** (`performance.draw_m`): paint 350 m, leaf clusters 350 m, furniture 400 m,
  shrubs 450 m, barriers and bales 700 m, hedges 900 m, walls 1,000 m, buildings 2,000 m, tree crowns
  2,200 m. Each object's `LODOut` is this distance plus its own size, so nothing vanishes while part
  of it is still in range.
- **Trees have two levels**: crossed crown cards out to 2,200 m, leaf clusters only within 350 m.
- **Batches, not single items**: every kind is merged into one object per 100 m of road and material
  (a tree is not an object; the trees of one stretch are). That is what keeps the object count in the
  hundreds with 40,000 trees and 6,500 buildings. The game culls each batch against the view, sides
  included.
- **Detail setting** (`performance.detail`): leaf clusters appear at Full; shrubs and tram rails at
  High; street furniture and water at Medium. Nothing the car can hit depends on the setting.
  *Unconfirmed in the game:* the `VisGroups` numbers used for this.
- **Textures**: DXT1 or DXT5 with mipmaps, one grain per surface kind shared round the whole lap.
- **Shadows** to 500 m (`MaxShadowRange`), mirrors to 500 m, fog out at 5 km.

## Not done

- Lower-detail copies of buildings and walls for the distance (they are already a few faces each).
- Game instancing of one tree mesh many times: batching draws fewer objects than 40,000 instances would.
- The far terrain is always drawn; it is the largest single cost in view (about 0.3 to 0.6 M triangles).
  If the frame rate is short, thinning it is the first thing to do in the cloud build.
