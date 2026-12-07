"""Build data/pace_notes.csv: published corner facts (own words) + shape read from the first trace.

Facts come from published rider/driver/marshal guides (see docs/pace-notes-sources.md).
Nothing is copied: each note is a short fact in our words, with source ids.
Station, direction and radius are measured on data/centreline_v1.csv (same stations as
road_events.csv and roadside_reference.csv; restation.py maps them to the current line).

    python pipeline/pace_notes.py            # writes data/pace_notes.csv
"""
import csv, math, pathlib
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
M_PER_PUB_MILE = 1604.0   # fitted on 7 clear corners (Ballacraine, Sulby Br, Parliament Sq,
                          # Ramsey Hairpin, Creg, Signpost, Governor's): published miles run ~0.3 % long

# corner, published miles ('' = estimated between neighbours), window m, kind,
# bike (gear / mph), car (gear / note), braking, line, vertical, camber/surface, sources, confidence
C = [
 ("Start line (Glencrutchery Road)", 0.00, 100, "straight", "", "", "", "", "", "", "W", "high"),
 ("Bray Hill", 0.64, 400, "fast descent with dip", "flat out; ~180 mph at the dip", "flat out; Higgins' 2011 car had a big slide here above 150 mph", "none", "", "steep drop, car goes light; hard compression at the bottom", "", "MS;SU;WR;W", "high"),
 ("Quarterbridge", 1.58, 250, "slow right (roundabout)", "arrive in 4th then slow; first slow corner", "", "first heavy stop of the lap, downhill, cold brakes", "", "downhill approach", "", "MG;WR;GP", "high"),
 ("Braddan Bridge", 1.86, 250, "S-bend left-right", "", "2nd gear; brake more than it looks", "brake early, entry left has less grip than exit right", "left then right", "", "", "GP;CK", "med"),
 ("Union Mills", 2.65, 400, "fast left-right through village", "~100 mph; bikes leave the road over the bridge", "", "", "", "bridge hump / jump", "", "WR;GU", "med"),
 ("Ballagarey", 3.75, 300, "very fast right", "5th gear; riders call it 'Ballascary'", "", "", "deceptive, fast sweep", "blind", "", "MG;WR;CK", "med"),
 ("Glen Vine", 3.90, 300, "straight through village", "", "", "", "", "downhill, straight", "", "MG;W", "med"),
 ("Crosby", 4.81, 350, "slight left into village, crest after", "", "", "", "take the crest on the right where it is less steep", "jump on the crest leaving Crosby", "", "MG;W", "med"),
 ("Greeba Castle", 5.90, 300, "S-bends left-right", "", "", "", "", "", "", "MG;CK", "med"),
 ("Appledene", "", 400, "bends after Greeba Castle", "", "", "", "", "", "off-camber throughout", "MG", "med"),
 ("Gorse Lea", "", 400, "very fast right", "~131 mph, 49 deg lean", "", "", "", "", "", "BN", "med"),
 ("Ballacraine", 7.65, 250, "right-angle right at junction", "2nd gear", "", "heavy stop; rider uses a tree on the right as brake marker; overtaking spot", "sweep round", "", "", "MG;MS3;W", "high"),
 ("Ballig Bridge", "", 300, "bridge", "", "", "", "", "narrow bridge", "", "MS3", "low"),
 ("Doran's Bend", 8.44, 250, "bend", "", "", "", "", "", "", "W;GP", "med"),
 ("Laurel Bank", "", 300, "twisty, tree-lined", "taken in one flowing run like a short circuit", "", "", "", "", "narrow, variable visibility", "MG;MS3", "med"),
 ("Black Dub", 8.80, 300, "left-right", "", "", "", "", "", "negative camber on the left-right", "MG;W", "med"),
 ("Glen Helen", 9.60, 300, "tight left after rock face", "", "", "", "downhill left, right, then sharp uphill left", "", "", "MG;FO;W", "med"),
 ("Sarah's Cottage", 9.93, 250, "uphill right", "", "", "", "", "climb", "awkward camber; well known for slides in the wet", "BL;W", "med"),
 ("Creg Willey's Hill", 10.00, 300, "uphill bends", "", "", "", "", "climb", "", "W;BL", "med"),
 ("Cronk-y-Voddy Straight", 10.75, 300, "long undulating straight", ">190 mph", "", "", "", "undulating", "", "MS3;W", "med"),
 ("11th Milestone", 11.49, 300, "fast bends", "", "", "", "", "", "", "W;FO", "low"),
 ("Handley's", "", 300, "S-bend", "", "", "", "sweeping line", "", "", "MS3;W", "med"),
 ("Barregarrow", 12.75, 300, "fast left kink then steep drop", "~165 mph through the 30 mph zone", "", "", "", "drop of over 30 ft; hard compression at the bottom", "", "MS3;MS;BN", "high"),
 ("13th Milestone", "", 400, "fast left-right", "", "", "", "", "", "", "W", "low"),
 ("Kirk Michael", "", 400, "right into village, then straight", "3rd gear for the right-hander at the entry", "", "", "", "", "kerbs and pavements line the village", "MG", "med"),
 ("Rhencullen", 14.90, 300, "fast bends", "", "", "", "", "jump / bikes go light", "", "W;MS", "low"),
 ("Bishopscourt", "", 400, "fast straight and bends", "", "", "", "", "", "", "W", "low"),
 ("Ballaugh Bridge", 17.20, 250, "hump-back bridge, left-right", "under 60 mph over the bridge; keep the jump small", "", "brake late and deep from flat out; one rider shifts 5th to 2nd", "upright over the hump, land and drive", "hump-back bridge jump", "", "MG;BN;MS3;RA", "high"),
 ("Ballacrye", 17.84, 300, "fast double left, late apex, then jump", "6th gear, ~185 mph on the approach", "", "", "late apex", "very fast jump (big leap)", "", "MG;MS2;BN;W", "high"),
 ("Quarry Bends", 18.46, 400, "fast S-bends", "~136 mph entry, 49 deg lean", "", "", "exit speed sets up Sulby Straight", "crest and dip on the approach", "described as very smooth (marshal site says surface changes)", "MG;BN;MS3", "med"),
 ("Sulby Straight", 19.16, 400, "long straight with right kink", "~197 mph at the right kink before Sulby Bridge (fastest point)", "", "", "", "", "", "MS;MS3;W", "high"),
 ("Sulby Bridge", 20.13, 250, "slow right over bridge", "", "", "hard stop from top speed", "", "", "", "MS;MS2;W", "high"),
 ("Ginger Hall", 20.30, 250, "climbing left", "", "", "", "", "climb", "", "W;MS2", "med"),
 ("Kerrowmoar", 20.62, 400, "fast bends", "flat out", "", "", "", "one of the bumpiest stretches", "", "MS2;W", "high"),
 ("Glen Duff", "", 600, "flat-out right on a crest", "front wheel lifts over the crest", "", "", "", "crest", "", "MS2", "med"),
 ("Ballaspur", "", 500, "uphill bends", "", "", "", "", "climb", "", "MS2", "low"),
 ("Parliament Square", 23.80, 250, "slow right in Ramsey town", "", "", "", "technical", "lowest point of the lap, almost sea level", "", "CK;MS3", "high"),
 ("May Hill", "", 300, "right then climb", "", "", "", "", "climb", "", "CK", "med"),
 ("Ramsey Hairpin", 24.54, 250, "180 deg left hairpin", "", "", "", "", "steady climb after", "", "MS3;W;GP", "high"),
 ("Waterworks", "", 600, "two uphill rights", "fast entry in 2nd, then 1st to drive out", "", "", "", "quite bumpy", "", "MG;CK", "med"),
 ("Gooseneck", "", 400, "tight uphill right", "1st gear", "3rd-gear pace area (car guide)", "", "", "uphill exit", "", "MG;GP;CK;W", "med"),
 ("Guthrie's Memorial", "", 500, "fast rising S-bend", "", "", "", "", "climb", "", "MS3", "med"),
 ("Mountain Box", "", 500, "fast bends", "", "", "", "", "", "", "", "low"),
 ("Black Hut", "", 500, "bends", "", "", "", "", "", "", "MS3", "low"),
 ("Verandah", 29.80, 400, "fast multi-apex right", "four bends taken as one", "flat section (car guide)", "", "one sweep", "", "", "CK;GP;W", "med"),
 ("Bungalow", 30.93, 300, "quick S-bend over tram crossing", "", "", "", "", "tram line crossing", "", "MS3;GU", "med"),
 ("Hailwood's Rise / Height", "", 300, "crest, highest point; road bends right then left by Brandywell shelter", "", "", "", "", "highest point, 1385 ft (422 m)", "", "MG;W", "high"),
 ("32nd Milestone", "", 400, "left-hand sweeps", "", "2nd-gear-type pace (car guide)", "", "", "", "", "GP", "low"),
 ("Windy Corner", 32.53, 250, "right", "", "2nd gear; brake just past the kink before it (car guide)", "brake just after the kink", "", "", "cross-winds from the gully on the left", "GP;W;BL", "med"),
 ("33rd Milestone", "", 500, "double-apex left", "", "", "", "", "", "", "BL", "low"),
 ("Keppel Gate", "", 400, "short right then slow left", "", "slow 2nd-gear left", "", "", "", "", "BL;W", "low"),
 ("Kate's Cottage", "", 400, "fast left, downhill", "", "", "", "", "downhill", "", "BL;W", "low"),
 ("Creg-ny-Baa", 34.52, 250, "sharp right", "", "", "brake early and gently to protect the exit; boards on the right, start near board 3", "", "downhill approach", "", "SI;W;GU", "high"),
 ("Creg to Brandish run", "", 400, "long downhill straight", "top gear, max revs", "", "", "", "downhill", "", "MG", "med"),
 ("Brandish", 35.41, 300, "fast left", "4th gear (some riders 5th), ~121 mph apex", "", "", "", "", "", "BN;W", "med"),
 ("Hillberry", 36.00, 300, "fast right", "one gear down at the wall", "", "", "", "", "", "SI;W", "med"),
 ("Cronk-ny-Mona", "", 400, "series of left kinks", "four lefts taken as one sweep", "moderate 4th through the kinks; back off at the top of the hill, brake hard when straight (car guide)", "brake hard after the last kink", "one sweep", "", "", "MG;GP;SI", "med"),
 ("Signpost Corner", 36.67, 250, "right angle right", "", "2nd gear (car guide)", "easy to overcook", "", "", "", "GP;SI;W", "high"),
 ("Bedstead", "", 300, "left, slightly faster than Signpost", "", "", "", "", "almost level after", "", "GP", "med"),
 ("The Nook", 37.08, 250, "right", "", "", "", "", "", "", "W", "med"),
 ("Governor's Bridge", 37.30, 200, "hairpin into the dip", "1st gear, walking pace; slowest point of the lap", "", "brake late", "", "dip", "", "MG;BL;W;MS3", "high"),
]

# corner -> road_events.csv corner names that cover the same place
EV = {"Bray Hill": ["Top of Bray Hill", "Bottom of Bray Hill"], "Quarterbridge": ["Quarterbridge"],
      "Union Mills": ["Union Mills (left-hander exit)", "Union Mills dip"], "Ballagarey": ["Ballagarey"],
      "Crosby": ["Crosby crest (past the pub)"], "Gorse Lea": ["Gorse Lea (exit)"],
      "Barregarrow": ["Top of Barregarrow", "Barregarrow descent", "Bottom of Barregarrow"],
      "13th Milestone": ["13th Milestone"], "Kirk Michael": ["Kirk Michael village"], "Rhencullen": ["Rhencullen"],
      "Bishopscourt": ["Bishopscourt/Alpine"], "Ballaugh Bridge": ["Ballaugh Bridge"], "Ballacrye": ["Ballacrye"],
      "Quarry Bends": ["Quarry Bends"], "Sulby Bridge": ["Sulby Bridge"], "Kerrowmoar": ["Ginger Hall to Ramsey"],
      "Glen Duff": ["Ginger Hall to Ramsey"], "Parliament Square": ["Parliament Square", "Ramsey, Parliament Square approach"],
      "May Hill": ["May Hill"], "Bungalow": ["Bungalow approach", "Bungalow exit"], "33rd Milestone": ["33rd Milestone"],
      "Keppel Gate": ["Keppel Gate"], "Creg-ny-Baa": ["Creg-ny-Baa braking"], "Brandish": ["Brandish (outside)"],
      "Hillberry": ["Hillberry (outside)"], "Cronk-ny-Mona": ["Creg to Cronk-ny-Mona"],
      "Signpost Corner": ["Signpost Corner"], "Governor's Bridge": ["Governor's Bridge"]}

# agreement with the film commentary (road_events.csv), our judgement per corner
CMP = {
 "Bray Hill": "agrees: crest at top, severe compression at bottom, big slide in the film",
 "Quarterbridge": "agrees: heavy braking on cold brakes",
 "Union Mills": "agrees: bump/dip; guides add that bikes leave the road over the bridge, so the film's bump amplitude (0.08 m) may be low",
 "Ballagarey": "agrees: blind, fast",
 "Crosby": "agrees on the crest; guides call it a jump, so raise from crest sev 2 toward jump",
 "Gorse Lea": "no conflict: film notes a wall at the exit, guides give speed only",
 "Barregarrow": "agrees: steep drop (>30 ft) and severe compression at the bottom",
 "13th Milestone": "agrees: very fast; film has a compression",
 "Kirk Michael": "agrees: kerbs/pavements in the village",
 "Rhencullen": "agrees: jump",
 "Ballaugh Bridge": "agrees: jump sev 3; guides say slow (<60 mph bikes) and keep it small",
 "Ballacrye": "agrees and strengthens: 'very fast jump', raise confidence from med to high",
 "Quarry Bends": "no conflict: film notes hedges close; guides disagree with each other on surface (smooth vs changing)",
 "Sulby Bridge": "agrees: kerb used at a slow bridge corner",
 "Kerrowmoar": "agrees: film's bumpy section Ginger Hall to Ramsey",
 "Glen Duff": "new: crest where bikes lift the front; inside the film's bumpy section but no crest row",
 "Parliament Square": "agrees: bump and pavement on approach",
 "Bungalow": "agrees: bump on approach is the tram crossing",
 "Creg-ny-Baa": "agrees: long braking zone",
 "Cronk-ny-Mona": "agrees: bumpy run down to Cronk-ny-Mona",
 "Signpost Corner": "agrees: braking zone",
 "Governor's Bridge": "agrees: dip",
 "Waterworks": "new: bumpy, not in the film rows",
 "Sarah's Cottage": "new: awkward camber",
 "Appledene": "new: off-camber",
 "Black Dub": "new: negative camber",
 "Hailwood's Rise / Height": "check: our ride heights peak at 426 m near here vs published 422 m (agree within 4 m)",
}

def geometry():
    rows = list(csv.DictReader(open(ROOT / "data/centreline_v1.csv")))
    s = np.array([float(r["station_m"]) for r in rows])
    x = np.array([float(r["easting"]) for r in rows]); y = np.array([float(r["northing"]) for r in rows])
    S = np.arange(0, s[-1], 2.0)
    X, Y = np.interp(S, s, x), np.interp(S, s, y)
    h = np.unwrap(np.arctan2(np.gradient(Y), np.gradient(X)))
    H = lambda st: np.interp(st, S, h)
    k40 = (H(S + 20) - H(S - 20)) / 40.0          # +ve = left
    k20 = (H(S + 10) - H(S - 10)) / 20.0
    return S, H, k40, k20, s[-1]

# our placement where no mileage was found (published-mile scale); position confidence low
EST = {"Appledene": 6.6, "Gorse Lea": 7.05, "Ballig Bridge": 8.0, "Laurel Bank": 8.6, "Handley's": 12.0,
       "13th Milestone": 13.5, "Kirk Michael": 14.3, "Bishopscourt": 16.3, "Glen Duff": 21.8, "Ballaspur": 22.6,
       "May Hill": 24.03, "Waterworks": 24.92, "Gooseneck": 25.53, "Hailwood's Rise / Height": 31.6, "Guthrie's Memorial": 26.85, "Mountain Box": 27.4,
       "Black Hut": 29.0, "32nd Milestone": 31.7, "33rd Milestone": 33.0, "Keppel Gate": 33.5,
       "Kate's Cottage": 33.83, "Creg to Brandish run": 35.0, "Cronk-ny-Mona": 36.4, "Bedstead": 36.85}
# direction the guides give for the main (or first) bend; geometry snaps to a peak of this sign
DIRPUB = {"Quarterbridge": "R", "Braddan Bridge": "L", "Union Mills": "L", "Ballagarey": "R", "Crosby": "L",
          "Greeba Castle": "L", "Gorse Lea": "R", "Ballacraine": "R", "Black Dub": "L", "Glen Helen": "L",
          "Sarah's Cottage": "R", "Handley's": "", "Barregarrow": "L", "Kirk Michael": "R", "Ballaugh Bridge": "L",
          "Ballacrye": "L", "Sulby Bridge": "R", "Ginger Hall": "L", "Glen Duff": "R", "Parliament Square": "R",
          "May Hill": "R", "Ramsey Hairpin": "L", "Waterworks": "R", "Gooseneck": "R", "Verandah": "R",
          "Windy Corner": "R", "33rd Milestone": "L", "Keppel Gate": "L", "Kate's Cottage": "L", "Creg-ny-Baa": "R",
          "Brandish": "L", "Hillberry": "R", "Cronk-ny-Mona": "L", "Signpost Corner": "R", "Bedstead": "L",
          "The Nook": "R", "Governor's Bridge": "R"}

def main():
    S, H, k40, k20, L = geometry()
    ev = {r["corner"]: r for r in csv.DictReader(open(ROOT / "data/road_events.csv"))}
    out = []
    for name, mi, win, kind, bike, car, brake, line, vert, camb, src, conf in C:
        if mi == "":
            centre = EST[name] * M_PER_PUB_MILE
            pos_src = "our placement (no published mileage found)"
        else:
            centre = mi * M_PER_PUB_MILE
            pos_src = "published mileage, snapped to road shape"
        want = DIRPUB.get(name, "")
        m = (S > centre - win / 2) & (S < centre + win / 2)
        if want:
            m &= (k40 > 0) if want == "L" else (k40 < 0)
        if "straight" in kind or kind.startswith("crest") or not m.any():
            st, d, turn, rmin = centre, "", "", ""
            pos_src = pos_src.replace(", snapped to road shape", "")
        else:
            j = int(np.argmax(np.abs(k40) * m))
            st = S[j]
            mm = (S > st - 40) & (S < st + 40)
            kmax = np.max(np.abs(k20[mm]))
            rmin = int(round(1 / kmax)) if kmax > 1e-4 else ""
            d = "L" if k40[j] > 0 else "R"
            turn = int(round(abs(math.degrees(H(st + 60) - H(st - 60)))))
        note = CMP.get(name, "")
        if mi != "" and abs(st - centre) > 250:
            note = (note + "; " if note else "") + f"published mileage is {abs(st - centre):.0f} m from the matching bend"
        evn = ";".join(e for e in EV.get(name, []) if e in ev)
        out.append({
            "corner": name, "station_m": int(round(min(max(st, 0), L))),
            "pub_miles": mi, "position_from": pos_src, "kind": kind,
            "direction_published": want, "direction_shape": d, "bend_turn_deg": turn, "min_radius_m": rmin,
            "bike_gear_speed": bike, "car_gear_speed": car, "braking": brake, "line": line,
            "vertical": vert, "camber_surface": camb, "road_events_rows": evn,
            "vs_road_events": note, "sources": src, "confidence": conf})
    with open(ROOT / "data/pace_notes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)
    print(len(out), "corners ->", ROOT / "data/pace_notes.csv")

if __name__ == "__main__":
    main()
