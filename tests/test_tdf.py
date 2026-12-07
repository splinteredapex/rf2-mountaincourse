"""pipeline/tdf.py against a made-up terrain file (the real one belongs to the game and is not in the repo)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import tdf

STOCK = """// stock
[TRACKVARS]
RoadDryGrip=1.00

[FEEDBACK]
Dry=RoadDryGrip Wet=0.80 Resistance=0.0 BumpAmp=0.004 BumpWavelen=10.0 Legal=true
Sound=dry
Materials=road

[FEEDBACK]
Dry=0.60 Wet=0.40 Resistance=1500.0 BumpAmp=0.03 BumpWavelen=2.0 Legal=false
Materials=gras

[FEEDBACK]
CollFrict=0.6
Materials=cem,wall,cmwl
"""
SURFACES = {
    "road": {"stock": "road", "materials": ["road_asphalt", "carpark"]},
    "bumpy": {"stock": "road", "materials": ["tarmac_bumpy"], "set": {"BumpAmp": 0.012, "BumpWavelen": 4.0}},
    "grip": {"stock": "road", "materials": ["tarmac_highgrip"], "set": {"Dry": 1.06, "Wet": 0.92, "Nope": 1}},
    "grass": {"stock": "gras", "materials": ["field", "unused_material"]},
    "wall": {"stock": "cem,wall,cmwl", "materials": ["stone_wall"]},
}


def test_build():
    text, notes = tdf.build(STOCK, SURFACES, used={"road_asphalt", "carpark", "tarmac_bumpy", "tarmac_highgrip", "field", "stone_wall"})
    blocks = text.split("[FEEDBACK]")[1:]
    assert len(blocks) == 5                                    # two of our own, then the three stock ones
    assert "Materials=tarmac_bumpy\n" in blocks[0] and "BumpAmp=0.012" in blocks[0] and "BumpWavelen=4.0" in blocks[0]
    assert "Dry=RoadDryGrip" in blocks[0]                      # untouched values stay stock
    assert "Dry=1.06 Wet=0.92" in blocks[1] and "Sound=dry" in blocks[1]
    assert "Materials=road,road_asphalt,carpark\n" in blocks[2] and "BumpAmp=0.004" in blocks[2]
    assert "Materials=gras,field\n" in blocks[3]               # a material the build does not have is left out
    assert "Materials=cem,wall,cmwl,stone_wall\n" in blocks[4]
    assert any("no Nope=" in n for n in notes)
    assert any("stone_wall" in n and "'wall'" in n for n in notes) is False   # its own block's token is fine
    assert text.startswith("// stock\n[TRACKVARS]")
