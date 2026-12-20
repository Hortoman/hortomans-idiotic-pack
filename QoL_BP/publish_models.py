#!/usr/bin/env python3
"""Publishes the add-on's Mob Forge models to the Mob Forge repository so anyone can open them in the app's "Our custom mobs" selector.
   python3 publish_models.py /path/to/Mob-forge-1.x        (run from QoL_BP after make_mobs.py; every release should run it)
Copies mobspecs/*.mobspec.json to <forge>/custom/ and rewrites <forge>/custom/index.json with the pack version and the date. A model somebody sent as a
mobspec1 file can be dropped into mobspecs/ and published the same way."""
import json, os, sys, shutil, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
forge = sys.argv[1]; out = os.path.join(forge, "custom"); os.makedirs(out, exist_ok=True)
ver = ".".join(map(str, json.load(open(os.path.join(HERE, "manifest.json")))["header"]["version"]))
mobs = []
for f in sorted(os.listdir(os.path.join(HERE, "mobspecs"))):
    if not f.endswith(".mobspec.json"): continue
    spec = json.load(open(os.path.join(HERE, "mobspecs", f)))
    shutil.copyfile(os.path.join(HERE, "mobspecs", f), os.path.join(out, f))
    mobs.append({"id": spec["name"], "title": spec["name"].replace("_", " ").title(), "file": f, "version": ver, "updated": datetime.date.today().isoformat()})
json.dump({"format": "mobforge-custom-1", "mobs": mobs}, open(os.path.join(out, "index.json"), "w"), indent=1)
print("published", len(mobs), "models (pack", ver + ") to", out)
