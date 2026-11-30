#!/usr/bin/env python3
"""Pick today's creative brief so every episode differs from the last ones.
Writes episodes/<date>/brief.json. The topic itself is chosen by Claude afterwards."""
import argparse, datetime, json, os, random

def load_yaml(path):
    try:
        import yaml
        return yaml.safe_load(open(path))
    except ImportError:  # tiny fallback for the simple files setup_workspace.py writes
        data, key = {}, None
        for raw in open(path):
            line = raw.split("#", 1)[0].rstrip() if not raw.strip().startswith('- "') else raw.rstrip()
            if not line.strip():
                continue
            if not line.startswith(" ") and ":" in line:
                key, val = line.split(":", 1); val = val.strip()
                if val.startswith("["):
                    data[key] = [v.strip() for v in val.strip("[]").split(",")]
                else:
                    data[key] = val.strip('"') if val else []
            elif line.strip().startswith("- ") and isinstance(data.get(key), list):
                data[key].append(line.strip()[2:].strip('"'))
        return data

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=".")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    a = ap.parse_args()
    bank = load_yaml(os.path.join(a.dir, "topic_bank.yaml"))
    hist = json.load(open(os.path.join(a.dir, "history.json")))
    rng = random.Random(a.date)
    recent = hist[-7:]
    def fresh(key):
        used = {h.get(key) for h in recent}
        opts = [o for o in bank[key] if o not in used] or bank[key]
        return rng.choice(opts)
    cats = bank["categories"]
    category = cats[len(hist) % len(cats)]
    brief = {
        "date": a.date,
        "category": category,
        "setting_family": fresh("setting_families"),
        "lighting_mood": fresh("lighting_moods"),
        "palette_pair": fresh("palette_pairs"),
        "camera_signature": fresh("camera_signatures"),
        "ending_type": fresh("ending_types"),
        "recent_topics": [h.get("topic") for h in hist[-60:]],
    }
    out = os.path.join(a.dir, "episodes", a.date)
    os.makedirs(out, exist_ok=True)
    json.dump(brief, open(os.path.join(out, "brief.json"), "w"), indent=2)
    print(json.dumps(brief, indent=2))
    print("\nNext: choose a true topic in this category that is not in recent_topics, fill prompts/master_prompt.md, "
          "save episodes/%s/prompt.md, then append {topic, mechanism, category, setting_families, lighting_moods, palette_pairs, "
          "camera_signatures, ending_types, date} to history.json." % a.date)

if __name__ == "__main__":
    main()
