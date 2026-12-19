# Flag images: sources

| File | What | Source | Licence |
| --- | --- | --- | --- |
| `flag_manx.png` | Flag of the Isle of Man, 2048 x 1024 (1:2), red #CF142B, white legs with black outline, gold (#F9DD16) spurs, garters (garnish) and knee pieces, legs running clockwise | rasterised 14 Dec 2026 from Wikimedia Commons [File:Flag_of_the_Isle_of_Mann.svg](https://commons.wikimedia.org/wiki/File:Flag_of_the_Isle_of_Mann.svg) (Fry1989, 2014; sha256 `b6026794...0a41`) with Microsoft Edge headless (screenshot of the SVG at 2048 x 1024) | CC0 on Commons; a national flag, public domain |

The download was saved to its own empty folder (`work/manx_flag_svg/`, not committed), inspected (5 kB: two paths
for the field and one leg, two `<use>` copies of that leg rotated 120 and 240 degrees, no scripts, no links), then
rendered; nothing in it was run.

What the flag is (checked against these, 14 Dec 2026):

- Wikipedia, [Flag of the Isle of Man](https://en.wikipedia.org/wiki/Flag_of_the_Isle_of_Man): 1:2; three armoured
  legs with golden spurs on a red field, centred; standardised in July 1968 with all three feet running clockwise.
- Flags of the World, [Isle of Man](https://crwflags.com/fotw/flags/im.html): red #CF142B (Pantone 186C), gold
  #F9DD16 (Pantone 107C) (Flag Color Codes; Vexilla Mundi gives 185C / 108C); the arms' blazon "Gules a triskele
  Argent garnished and spurred Or" (silver legs, gold garnish and spurs); legs on a circle about 3/4 of the hoist;
  clockwise restored by royal proclamation 9 July 1968; the emblem is two-sided, so the legs run clockwise on both
  faces of an official flag. The Isle of Man Government's pages that FOTW cites call the anticlockwise form
  "singularly inappropriate"; no government colour or construction sheet was found online (FOTW notes the same).

How the pipeline uses it: `pipeline/flags.py` (`design`, the back face's mirrored cell `flag_manx_back`), switch
`config/crowds.yaml` `flags.manx_svg` (false = the drawn triskelion of 0.22.0). docs/crowds.md, "Manx flags".
