# Branding images: sources

Real branding along the course may be reproduced (Chris, 13 Dec 2026, who has the brand owners' permission;
CLAUDE.md, branding exception). These files are drawn on the landmarks by `pipeline/branding.py` from the panels in
`config/branding.yaml`. Downloaded 13 Dec 2026. Each download was saved to its own empty folder, inspected
(the SVG holds only paths: no scripts, no links), then converted; nothing in a download was run.

| File | What | Source | Licence / note |
| --- | --- | --- | --- |
| `source/monster_energy_commons.webp` | Monster Energy claw and wordmark, 881 x 400, transparent | Wikimedia Commons, [File:Logo Monster Energy.webp](https://commons.wikimedia.org/wiki/File:Logo_Monster_Energy.webp) | Commons lists it public domain (simple shapes); a trademark |
| `monster_energy.png` | the same as PNG (Pillow); stray specks are cleared when a panel is drawn | converted from the above | |
| `source/rst_logo.svg` | RST wordmark, white outline, vector | RST's own site, <https://rst-assets.imgix.net/Important/RST-Logo.svg> (the logo in the header of rst-moto.com) | trademark of RST |
| `rst.png` | the same, 3200 px wide | rendered from the SVG with resvg (`resvg_py` 0.5.0) | |
| `source/sure_logo_commons.png` | Sure yellow disc with white "sure" and a dot, 384 x 352 | Wikimedia Commons, [File:Sure logo.png](https://commons.wikimedia.org/wiki/File:Sure_logo.png) | Commons lists it public domain; a trademark. The disc is what the Grandstand tower shows in 2023 and 2025 (Geograph 8155090, 8170923); Sure's 2025 "Sure by Beyon" mark is not on the tower in those photographs |
| `sure.png` | the same as PNG | copied | |
| `source/tt_logo_iomttraces.svg` | Isle of Man TT Races logo: white TT, orange swoosh and triskelion, vector (133 x 40 viewBox, five paths, nothing else) | the official site's header logo, <https://www.iomttraces.com/assets/images/logo.svg>, downloaded 13 Dec 2026 (Commons has no copy; the English Wikipedia JPEG is 426 x 234, fair use) | trademark of the Isle of Man Government (Department for Enterprise) |
| `tt.png` | the same, 2400 x 722 | rendered from the SVG with resvg (`resvg_py` 0.5.0) | |

Lettering painted on buildings has no logo file: it is set in a serif face to look like the sign-writing in the films
and photographs (`config/branding.yaml` qb_*, creg_*):

- The Quarterbridge, east end: OKELL'S over FINE ALES in dark Roman capitals with serifs (2023 onboard, 55.6-56.3 s);
  north front: THE QUARTERBRIDGE in black Roman capitals (Geograph 5734331, 31 Mar 2018). The Okell's script logo on
  okells.co.uk is not what is painted on the pub, so it is not used.
- Creg-ny-Baa, both gables: CREG·NY·BAA bowed over THE DINING ROOM / THE RESTAURANT, dark brown Roman capitals
  (2023 onboard, 1144.0-1146.5 s).
- The Joey Dunlop Foundation, Braddan Bridge: "The Joey Dunlop Foundation" in yellow bold serif on the black fascia
  along the balcony front (Google Street View, Sept 2010, Chris's screenshot of 14 Dec 2026, reference only and not
  copied; still yellow on black in the 2023 onboard, 75.9-76.2 s). Set in Georgia Bold (`config/branding.yaml`
  jdf_fascia); the sign's own face is not identified.
- Ginger Hall, the front over the arched ground floor: "Ginger Hall Hotel" in black blackletter (2023 onboard 657.2 s
  shows "...Hotel" in black blackletter over the black arched hoods; photographs named in `config/landmarks.yaml`, Chris's
  landmark set of 8 Dec 2026, CAMRA, gef.im 29 Nov 2023: GINGER HALL HOTEL on both street faces). Set in
  UnifrakturMaguntia (SIL Open Font License 1.1, Google Fonts, <https://github.com/google/fonts/tree/main/ofl/unifrakturmaguntia>,
  downloaded 14 Dec 2026; `config/branding.yaml` gh_name); the sign's own face is not identified. The font is not
  committed: re-render with `BRANDING_FONTS=<folder with the .ttf> python pipeline/branding.py` (else Palatino Bold).
- Face: Palatino Linotype Bold (Windows) stands in for the sign-writer's Roman; on Linux DejaVu Serif Bold. The panels
  are rendered once into `panels/` and committed, so a build needs no fonts.

The TT sign on the tower's top canted corners (Chris, 13 Dec: "Use the TT logo on the tower corner") is composed
from these files as photographed in Geograph 8170923: a white-framed sign, navy top with the TT logo, RST in navy on
white, a red strip at the foot (`config/branding.yaml` gs_tt_cant).

Photographs used to place and check the artwork (not copied into the model): Geograph 8170923 (6 Oct 2025) and
8155090 (6 Oct 2023), Grandstand tower; Geograph 8403065 (8 Oct 2025), Bungalow footbridge; Geograph 5734331
(31 Mar 2018), The Quarterbridge. Geograph images are CC BY-SA 2.0 by their photographers.
