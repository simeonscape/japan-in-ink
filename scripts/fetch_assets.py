"""Download free CC0 photo textures from Poly Haven (polyhaven.com, CC0, no account) for the engine's surface types.
python scripts/fetch_assets.py   -> assets/polyhaven/<type>/{diff,nor,rough}.jpg + assets/polyhaven/manifest.json
Runs on the GitHub runner (cached). Without it, the engine falls back to its procedural textures."""
import json, os, sys, urllib.request
OUT = "assets/polyhaven"; RES = os.environ.get("PH_RES", "1k")
# engine surface type -> Poly Haven search (category, words that must appear in the asset id)
WANT = {
    "grass": ("terrain", ["grass"]), "sand": ("terrain", ["sand"]), "dirt": ("terrain", ["mud", "dirt", "soil", "ground"]),
    "gravel": ("terrain", ["gravel"]), "snow": ("terrain", ["snow"]), "stone": ("rock", ["rock", "stone"]),
    "brick": ("brick", ["brick"]), "wood": ("wood", ["wood", "plank"]), "floor": ("floor", ["floor", "tiles", "wood"]),
    "tiles": ("floor", ["tile"]), "metal": ("metal", ["metal"]), "plaster": ("plaster-concrete", ["plaster", "concrete"]),
    "road": ("road", ["asphalt", "road"]), "roof": ("roofing", ["roof"]), "fabric": ("fabric", ["fabric"]),
}
H = {"User-Agent": "stickman-shorts-engine/1.0"}
def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))
def main():
    os.makedirs(OUT, exist_ok=True); man = {}
    for typ, (cat, words) in WANT.items():
        try:
            assets = get(f"https://api.polyhaven.com/assets?t=textures&c={cat}")
        except Exception as e:
            print("skip", typ, e); continue
        ids = sorted(assets, key=lambda k: -assets[k].get("download_count", 0))
        pick = next((k for k in ids if any(w in k for w in words)), ids[0] if ids else None)
        if not pick: continue
        files = get(f"https://api.polyhaven.com/files/{pick}"); d = os.path.join(OUT, typ); os.makedirs(d, exist_ok=True); got = {}
        for key, name in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
            try:
                url = files[key][RES]["jpg"]["url"]; p = os.path.join(d, name + ".jpg")
                if not os.path.exists(p): urllib.request.urlretrieve(url, p)
                got[name] = f"/{p}"
            except Exception:
                pass
        if "diff" in got:
            man[typ] = {**got, "id": pick, "size_m": assets[pick].get("dimensions", [2000])[0] / 1000 if assets[pick].get("dimensions") else 2}
            print(f"{typ:8s} <- {pick}")
    json.dump(man, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
    print(len(man), "texture sets; CC0 from polyhaven.com")
if __name__ == "__main__":
    main()
