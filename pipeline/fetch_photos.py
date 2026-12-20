"""Index openly licensed, geolocated photos along the Mountain Course.

Searches public photo libraries in a corridor around data/course_centreline.csv, keys every photo
to a course station (metres from the start line), side of the road and offset, and writes:

    <out>/photo_index.csv     one row per photo: source, id, station, side, offset, lat/lon, heading,
                              date, title, author, licence, page URL, image URL, local file
    <out>/raw/<source>.json   raw API answers (for checking fields)
    <out>/img/<source>/...    downloaded images (only with --download)

Sources and keys:
    commons    Wikimedia Commons geosearch                 no key
    geograph   Geograph Britain and Ireland (covers IoM)   GEOGRAPH_KEY env (free key); falls back to keyless
    panoramax  Panoramax meta-catalogue (STAC)             no key
    kartaview  KartaView nearby photos                     no key
    mapillary  Mapillary Graph API                         MAPILLARY_TOKEN env (free client token)
    flickr     Flickr, Creative Commons + geotag only      FLICKR_KEY env (free key)

A source that fails or has no key is skipped with a message; the rest still run.
Licences: everything here is reference-usable. Pixels in textures need the licence's attribution,
and CC BY-SA / share-alike must be carried to the texture (see docs/photo-sources.md).

Run:  python pipeline/fetch_photos.py --out photos --corridor 250 --download
(runs in GitHub Actions: .github/workflows/photo-index.yml; works the same on Windows.)
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[1]
UA = "rf2-track-photo-index/1.0 (open-data research script; python urllib)"
TO_BNG = Transformer.from_crs(4326, 27700, always_xy=True)

# Licences a texture may use (with attribution; SA = share-alike). Anything else is reference only.
TEXTURE_OK = re.compile(r"^(cc0|pd|public domain|cc[ -]by(?![ -]?nc)(?![ -]?nd)[ -]?(sa)?[ -]?[0-9.]*|"
                        r"cc-by(-sa)?(-[0-9.]+)?|etalab.*|odbl.*)$", re.I)


# ------------------------------------------------------------------ course geometry
class Course:
    def __init__(self, path: Path):
        rows = list(csv.DictReader(open(path, newline="")))
        self.s = np.array([float(r["station_m"]) for r in rows])
        self.xy = np.array([[float(r["easting"]), float(r["northing"])] for r in rows])
        self.ll = np.array([[float(r["lon"]), float(r["lat"])] for r in rows])
        self.names = [r.get("name", "") for r in rows]
        self.a = self.xy[:-1]
        self.d = self.xy[1:] - self.xy[:-1]
        self.len2 = np.maximum((self.d ** 2).sum(1), 1e-9)

    def locate(self, lon: float, lat: float):
        """Station, signed offset (+ = right of driving direction), road bearing (deg) and road name."""
        p = np.array(TO_BNG.transform(lon, lat))
        t = np.clip(((p - self.a) * self.d).sum(1) / self.len2, 0, 1)
        foot = self.a + self.d * t[:, None]
        dist = np.hypot(*(p - foot).T)
        i = int(dist.argmin())
        cross = self.d[i, 0] * (p[1] - self.a[i, 1]) - self.d[i, 1] * (p[0] - self.a[i, 0])
        bearing = math.degrees(math.atan2(self.d[i, 0], self.d[i, 1])) % 360
        st = self.s[i] + t[i] * (self.s[i + 1] - self.s[i])
        return float(st), float(-math.copysign(dist[i], cross)), bearing, self.names[i + 1] or self.names[i]

    def samples(self, step_m: float):
        """lon/lat points every step_m along the course."""
        out, nxt = [], 0.0
        for s, (lon, lat) in zip(self.s, self.ll):
            if s >= nxt:
                out.append((lon, lat))
                nxt = s + step_m
        return out

    def bbox_tiles(self, size_deg: float, pad_deg: float):
        """Small lon/lat boxes covering the course (for bbox-only APIs)."""
        keys = set()
        for lon, lat in self.samples(200):
            for dx in (-pad_deg, 0, pad_deg):
                for dy in (-pad_deg, 0, pad_deg):
                    keys.add((math.floor((lon + dx) / size_deg), math.floor((lat + dy) / size_deg)))
        return [(i * size_deg, j * size_deg, (i + 1) * size_deg, (j + 1) * size_deg) for i, j in sorted(keys)]


# ------------------------------------------------------------------ http
def get(url: str, data: dict | None = None, tries: int = 3, raw: bool = False):
    body = urllib.parse.urlencode(data).encode() if data else None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=body, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                b = r.read()
                return b if raw else json.loads(b.decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403, 404) or k == tries - 1:
                raise RuntimeError(f"HTTP {e.code} from {url[:120]}: {e.read()[:300]!r}") from e
            time.sleep(5 * (k + 1))
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(2 * (k + 1))


def strip_html(s) -> str:
    return re.sub(r"<[^>]+>", "", str(s or "")).replace("\n", " ").strip()


# ------------------------------------------------------------------ sources
def src_commons(course: Course, raw: list):
    api = "https://commons.wikimedia.org/w/api.php"
    seen = {}
    for lon, lat in course.samples(600):
        cont = {}
        while True:
            q = {"action": "query", "format": "json", "generator": "geosearch", "ggsnamespace": 6,
                 "ggscoord": f"{lat}|{lon}", "ggsradius": 500, "ggslimit": 500,
                 "prop": "imageinfo|coordinates", "iiprop": "url|extmetadata|size",
                 "iiurlwidth": 1600, "coprop": "type|dim", "colimit": "max", **cont}
            j = get(api + "?" + urllib.parse.urlencode(q))
            raw.append(j)
            for p in (j.get("query", {}).get("pages", {}) or {}).values():
                if p["pageid"] in seen or not p.get("imageinfo"):
                    continue
                ii = p["imageinfo"][0]
                em = ii.get("extmetadata", {})
                c = (p.get("coordinates") or [{}])[0]
                if "lat" not in c:
                    continue
                seen[p["pageid"]] = dict(
                    source="commons", id=p["pageid"], lat=c["lat"], lon=c["lon"], heading="",
                    date=strip_html(em.get("DateTimeOriginal", {}).get("value", ""))[:19],
                    title=p["title"].removeprefix("File:"),
                    description=strip_html(em.get("ImageDescription", {}).get("value", ""))[:300],
                    author=strip_html(em.get("Artist", {}).get("value", ""))[:120],
                    licence=em.get("LicenseShortName", {}).get("value", ""),
                    page_url=ii.get("descriptionurl", ""), image_url=ii.get("thumburl") or ii.get("url", ""),
                    width=ii.get("width", ""), height=ii.get("height", ""))
            if "continue" not in j:
                break
            cont = j["continue"]
        time.sleep(0.3)
    return list(seen.values())


def _geograph_row(it: dict):
    thumb = it.get("thumb") or it.get("thumbnail") or ""
    full = re.sub(r"_\d+x\d+(?=\.jpg$)", "", thumb)  # 640 px main image
    vdir = it.get("view_direction") or it.get("vdir") or ""
    gid = it.get("guid") or it.get("id") or re.sub(r"\D", "", str(it.get("link", "")))
    lat, lon = it.get("lat") or it.get("wgs84_lat"), it.get("long") or it.get("lon") or it.get("wgs84_long")
    if lat is None or lon is None:
        return None
    return dict(source="geograph", id=gid, lat=float(lat), lon=float(lon),
                heading="" if vdir in ("", None, "-1", -1) else vdir,
                date=str(it.get("taken") or it.get("imagetaken") or "")[:10],
                title=strip_html(it.get("title", "")), description=strip_html(it.get("description", ""))[:300],
                author=strip_html(it.get("author") or it.get("realname") or ""),
                licence=it.get("licence") or "CC BY-SA 2.0",
                page_url=it.get("link") or f"https://www.geograph.org.uk/photo/{gid}",
                image_url=full or thumb, width="", height="")


def src_geograph(course: Course, raw: list):
    key = os.environ.get("GEOGRAPH_KEY", "")
    seen = {}
    for lon, lat in course.samples(800):
        items = []
        if key:
            for page in range(1, 11):
                u = ("https://api.geograph.org.uk/syndicator.php?" + urllib.parse.urlencode(
                    {"key": key, "location": f"{lat:.6f},{lon:.6f}", "distance": 0.7, "format": "JSON",
                     "perpage": 100, "page": page}))
                j = get(u)
                raw.append(j)
                got = j.get("items", []) if isinstance(j, dict) else []
                items += got
                if len(got) < 100:
                    break
        else:
            u = f"https://api.geograph.org.uk/api/Latlong/700m/{lat:.6f},{lon:.6f}/?output=json"
            j = get(u)
            raw.append(j)
            items = j if isinstance(j, list) else (j.get("items") or j.get("images") or [])
        for it in items:
            row = _geograph_row(it)
            if row and row["id"] not in seen:
                seen[row["id"]] = row
        time.sleep(0.5)
    return list(seen.values())


def src_panoramax(course: Course, raw: list):
    api = "https://api.panoramax.xyz/api/search"
    seen = {}
    for b in course.bbox_tiles(0.02, 0.004):
        url = api + "?" + urllib.parse.urlencode({"bbox": ",".join(f"{v:.5f}" for v in b), "limit": 1000})
        for _ in range(20):
            j = get(url)
            raw.append({"url": url, "n": len(j.get("features", [])),
                        "sample": j.get("features", [])[:1]})
            for f in j.get("features", []):
                pr, g, a = f.get("properties", {}), f.get("geometry") or {}, f.get("assets", {})
                if f["id"] in seen or not g.get("coordinates"):
                    continue
                lon, lat = g["coordinates"][:2]
                img = (a.get("hd") or a.get("sd") or a.get("thumb") or {}).get("href", "")
                lic = pr.get("license") or ""
                if not lic:
                    for l in f.get("links", []):
                        if l.get("rel") == "license":
                            lic = l.get("title") or l.get("href", "")
                seen[f["id"]] = dict(
                    source="panoramax", id=f["id"], lat=lat, lon=lon,
                    heading=pr.get("view:azimuth", ""), date=str(pr.get("datetime", ""))[:19],
                    title=f.get("collection", ""), description=pr.get("pers:interior_orientation", {}).get(
                        "camera_model", "") if isinstance(pr.get("pers:interior_orientation"), dict) else "",
                    author=", ".join(p.get("name", "") for p in pr.get("providers", []) if isinstance(p, dict)),
                    licence=lic or "CC BY-SA 4.0 (Panoramax default; check)",
                    page_url=f"https://api.panoramax.xyz/#focus=pic&pic={f['id']}",
                    image_url=img, width="", height="")
            nxt = [l["href"] for l in j.get("links", []) if l.get("rel") == "next"]
            if not nxt:
                break
            url = nxt[0]
        time.sleep(0.3)
    return list(seen.values())


def src_kartaview(course: Course, raw: list):
    seen = {}
    for lon, lat in course.samples(500):
        try:
            j = get("https://api.openstreetcam.org/2.0/photo/?" + urllib.parse.urlencode(
                {"lat": lat, "lng": lon, "radius": 300, "itemsPerPage": 1000, "join": "user"}))
            items = (j.get("result") or {}).get("data", [])
        except Exception:
            j = get("https://api.openstreetcam.org/1.0/list/nearby-photos/",
                    data={"lat": lat, "lng": lon, "radius": 300})
            items = j.get("currentPageItems", [])
        raw.append({"at": [lat, lon], "n": len(items), "sample": items[:1]})
        for it in items:
            pid = it.get("id")
            if pid in seen:
                continue
            img = it.get("fileurlProc") or it.get("lth_name") or it.get("fileurlLTh") or ""
            if img and not img.startswith("http"):
                img = "https://api.openstreetcam.org/" + img.lstrip("/")
            seen[pid] = dict(source="kartaview", id=pid, lat=float(it.get("lat")), lon=float(it.get("lng")),
                             heading=it.get("heading", ""), date=str(it.get("shotDate") or it.get("dateAdded") or "")[:19],
                             title=f"sequence {it.get('sequenceId', '')}", description="",
                             author=(it.get("user") or {}).get("username", "") if isinstance(it.get("user"), dict) else str(it.get("username", "")),
                             licence="CC BY-SA 4.0", page_url=f"https://kartaview.org/details/{it.get('sequenceId', '')}/{it.get('sequenceIndex', '')}",
                             image_url=img, width="", height="")
        time.sleep(0.3)
    return list(seen.values())


def src_mapillary(course: Course, raw: list):
    tok = os.environ.get("MAPILLARY_TOKEN", "")
    if not tok:
        raise RuntimeError("no MAPILLARY_TOKEN (free client token from mapillary.com/dashboard/developers)")
    seen = {}
    fields = "id,computed_geometry,geometry,compass_angle,computed_compass_angle,captured_at,thumb_1024_url,creator,sequence,is_pano"
    for b in course.bbox_tiles(0.008, 0.002):
        u = "https://graph.mapillary.com/images?" + urllib.parse.urlencode(
            {"access_token": tok, "bbox": ",".join(f"{v:.5f}" for v in b), "fields": fields, "limit": 2000})
        j = get(u)
        raw.append({"bbox": b, "n": len(j.get("data", []))})
        for it in j.get("data", []):
            g = (it.get("computed_geometry") or it.get("geometry") or {}).get("coordinates")
            if not g or it["id"] in seen:
                continue
            ts = it.get("captured_at")
            seen[it["id"]] = dict(source="mapillary", id=it["id"], lat=g[1], lon=g[0],
                                  heading=it.get("computed_compass_angle", it.get("compass_angle", "")),
                                  date=time.strftime("%Y-%m-%d", time.gmtime(ts / 1000)) if ts else "",
                                  title=f"sequence {it.get('sequence', '')}" + (" (360)" if it.get("is_pano") else ""),
                                  description="", author=(it.get("creator") or {}).get("username", ""),
                                  licence="CC BY-SA 4.0", page_url=f"https://www.mapillary.com/app/?pKey={it['id']}",
                                  image_url=it.get("thumb_1024_url", ""), width="", height="")
        time.sleep(0.2)
    return list(seen.values())


FLICKR_LIC = {"1": "CC BY-NC-SA 2.0", "2": "CC BY-NC 2.0", "3": "CC BY-NC-ND 2.0", "4": "CC BY 2.0",
              "5": "CC BY-SA 2.0", "6": "CC BY-ND 2.0", "7": "No known copyright restrictions",
              "8": "US Government Work", "9": "CC0 1.0", "10": "Public Domain Mark 1.0"}


def src_flickr(course: Course, raw: list):
    key = os.environ.get("FLICKR_KEY", "")
    if not key:
        raise RuntimeError("no FLICKR_KEY (free key from flickr.com/services/apps/create)")
    seen = {}
    for lon, lat in course.samples(1500):
        for page in range(1, 6):
            j = get("https://api.flickr.com/services/rest/?" + urllib.parse.urlencode(
                {"method": "flickr.photos.search", "api_key": key, "format": "json", "nojsoncallback": 1,
                 "lat": lat, "lon": lon, "radius": 1.0, "radius_units": "km", "has_geo": 1,
                 "license": "1,2,3,4,5,6,7,9,10", "per_page": 250, "page": page,
                 "extras": "geo,license,owner_name,date_taken,url_b,url_c,url_z,description"}))
            raw.append({"at": [lat, lon], "page": page, "n": len(j.get("photos", {}).get("photo", []))})
            ps = j.get("photos", {}).get("photo", [])
            for p in ps:
                if p["id"] in seen or not float(p.get("latitude") or 0):
                    continue
                seen[p["id"]] = dict(source="flickr", id=p["id"], lat=float(p["latitude"]), lon=float(p["longitude"]),
                                     heading="", date=p.get("datetaken", "")[:19], title=p.get("title", ""),
                                     description=strip_html((p.get("description") or {}).get("_content", ""))[:300],
                                     author=p.get("ownername", ""), licence=FLICKR_LIC.get(str(p.get("license")), str(p.get("license"))),
                                     page_url=f"https://www.flickr.com/photos/{p['owner']}/{p['id']}",
                                     image_url=p.get("url_b") or p.get("url_c") or p.get("url_z") or "", width="", height="")
            if page >= int(j.get("photos", {}).get("pages", 1)):
                break
        time.sleep(0.3)
    return list(seen.values())


SOURCES = {"commons": src_commons, "geograph": src_geograph, "panoramax": src_panoramax,
           "kartaview": src_kartaview, "mapillary": src_mapillary, "flickr": src_flickr}

COLS = ["source", "id", "station_m", "side", "offset_m", "road", "lat", "lon", "heading_deg", "looks",
        "date", "title", "description", "author", "licence", "texture_use", "page_url", "image_url", "file"]


def looks(heading, road_bearing, offset) -> str:
    """Where the camera points relative to the driving direction."""
    try:
        h = float(heading)
    except (TypeError, ValueError):
        return ""
    if abs(offset) > 60:
        return "towards course" if _angle_to_road(h, road_bearing, offset) else "away"
    d = (h - road_bearing + 540) % 360 - 180
    return "ahead" if abs(d) <= 45 else "behind" if abs(d) >= 135 else ("right" if d > 0 else "left")


def _angle_to_road(h, road_bearing, offset) -> bool:
    to_road = (road_bearing + (-90 if offset > 0 else 90)) % 360
    return abs((h - to_road + 540) % 360 - 180) <= 70


def thin(rows, spacing_m: float):
    """Street-level sequences: keep one frame per spacing_m per source+direction."""
    out, last = [], {}
    for r in sorted(rows, key=lambda r: (r["source"], r["title"], r["station_m"])):
        if r["source"] not in ("panoramax", "kartaview", "mapillary"):
            out.append(r)
            continue
        k = (r["source"], r["title"], r["looks"])
        if k not in last or abs(r["station_m"] - last[k]) >= spacing_m:
            out.append(r)
            last[k] = r["station_m"]
    return out


PROBES = [
    "https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=geosearch&ggsnamespace=6&ggscoord=54.3157|-4.5408&ggsradius=500&ggslimit=3&prop=imageinfo|coordinates&iiprop=url|extmetadata&iiurlwidth=1600",
    "https://api.geograph.org.uk/api/Latlong/700m/54.3157,-4.5408/?output=json",
    "https://api.geograph.org.uk/syndicator.php?location=54.3157,-4.5408&distance=1&format=JSON",
    "https://data.geograph.org.uk/dumps/",
    "https://www.geograph.org.uk/feed/results/?location=SC3493&format=GeoJSON",
    "https://api.panoramax.xyz/api/search?bbox=-4.56,54.30,-4.52,54.33&limit=2",
    "https://api.panoramax.xyz/api/collections?bbox=-4.80,54.04,-4.30,54.42&limit=20",
    "https://kartaview.org/1.0/list/nearby-photos/",
    "https://api.kartaview.org/2.0/photo/?lat=54.3157&lng=-4.5408&radius=500&itemsPerPage=2",
    "https://api.openverse.org/v1/images/?q=Ballaugh%20Bridge&page_size=2",
]


def probe():
    """Print the first part of each API's answer (CI log), to check fields and access."""
    for u in PROBES:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                print(f"=== {u}\nHTTP {r.status} {r.headers.get('content-type')}\n{r.read()[:2500]!r}", flush=True)
        except urllib.error.HTTPError as e:
            print(f"=== {u}\nHTTP {e.code}\n{e.read()[:800]!r}", flush=True)
        except Exception as e:
            print(f"=== {u}\nERROR {e}", flush=True)


def dump_to_log(out: Path):
    """GitHub Actions artifacts can't be fetched from the cloud sessions; put the index in the log."""
    import base64, io, tarfile
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for n in ("photo_index.csv", "status.json", "raw"):
            if (out / n).exists():
                t.add(out / n, arcname=n)
    print("PHOTO_INDEX_B64_BEGIN\n" + base64.b64encode(buf.getvalue()).decode() + "\nPHOTO_INDEX_B64_END", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="photos")
    ap.add_argument("--centreline", default=str(ROOT / "data/course_centreline.csv"))
    ap.add_argument("--corridor", type=float, default=250, help="max distance from the road centre, m")
    ap.add_argument("--sources", default=",".join(SOURCES))
    ap.add_argument("--street-spacing", type=float, default=20, help="street-level thinning, m")
    ap.add_argument("--download", action="store_true", help="also download images")
    ap.add_argument("--download-corridor", type=float, default=120)
    a = ap.parse_args()

    in_ci = os.environ.get("GITHUB_ACTIONS") == "true"
    if in_ci:
        probe()
    out = Path(a.out)
    (out / "raw").mkdir(parents=True, exist_ok=True)
    course = Course(Path(a.centreline))
    rows, status = [], {}
    for name in a.sources.split(","):
        raw = []
        t0 = time.time()
        try:
            got = SOURCES[name](course, raw)
            status[name] = f"{len(got)} photos found ({time.time() - t0:.0f} s)"
        except Exception as e:  # keep going with the other sources
            got = []
            status[name] = f"skipped: {type(e).__name__}: {e}"
        print(f"{name}: {status[name]}", flush=True)
        json.dump(raw[:400], open(out / "raw" / f"{name}.json", "w"), indent=1, default=str)
        for r in got:
            try:
                st, off, brg, road = course.locate(float(r["lon"]), float(r["lat"]))
            except (TypeError, ValueError):
                continue
            if abs(off) > a.corridor:
                continue
            lic = str(r["licence"]).strip()
            hd = r.pop("heading", "")
            r.update(station_m=round(st, 1), offset_m=round(off, 1), side="R" if off > 0 else "L", road=road,
                     heading_deg=hd, looks=looks(hd, brg, off),
                     texture_use="yes, with attribution" + (" + share-alike" if "SA" in lic.upper() else "")
                     if TEXTURE_OK.match(lic.lower()) else "reference only")
            rows.append(r)
    rows = thin(rows, a.street_spacing)
    rows.sort(key=lambda r: (r["station_m"], r["source"]))

    if a.download:
        n = 0
        for r in rows:
            if abs(r["offset_m"]) > a.download_corridor or not r["image_url"]:
                continue
            ext = ".jpg" if not str(r["image_url"]).lower().endswith(".png") else ".png"
            f = out / "img" / r["source"] / f"{int(r['station_m']):05d}_{re.sub(r'[^A-Za-z0-9_-]', '_', str(r['id']))[:60]}{ext}"
            if not f.exists():
                try:
                    f.parent.mkdir(parents=True, exist_ok=True)
                    f.write_bytes(get(r["image_url"], raw=True))
                    n += 1
                    time.sleep(0.15)
                except Exception as e:
                    print(f"  download failed {r['source']} {r['id']}: {e}", flush=True)
                    continue
            r["file"] = str(f.relative_to(out)).replace("\\", "/")
        print(f"downloaded {n} images", flush=True)

    with open(out / "photo_index.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    json.dump(status, open(out / "status.json", "w"), indent=1)
    if in_ci:
        dump_to_log(out)
    print(f"{len(rows)} photos within {a.corridor:.0f} m of the course -> {out / 'photo_index.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
