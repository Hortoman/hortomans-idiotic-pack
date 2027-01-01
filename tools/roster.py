"""Which animal is where on the way to a good body. Writes the table of .synaptic/knowledge/building/mob-status.md from roster.json and the pack's own files.
    python3 tools/roster.py
roster.json, one row per animal, in the order of the Pantheon:
    hall    large, medium, small: its size among the others
    family  the page of Spawn Mobs, and who stands together in the Pantheon
    state   new, repaint, redo, leave (told in the note)
    turn    redo only: 1 before 2
    radar   boss, mega, arthropod, aquatic, plain: its sign on the minimap
    crowd   star, herd, swarm: what it costs of the room for animals near a player
    food    plants, prey, ants, none: the land that brings more of it
    nospawn, noicon   why it has no biome row or no portrait on purpose (tests/roster_test.mjs asks)
    house   insects, gods: which house of the museum island would have its room; none: the hall. A room has who stands in a scene (scripts/zoo_dioramas.js)
    figure  true: no animal to call, only its statue stands in the museum (the bosses); icon: its portrait, where that has another name
    nomuseum          why it is no mob of the zoo's lists
The Pantheon (the Tests island: every body, standing still) reads the same rows:
    show    museum, active, archive: what it is for. Museum: has a scene on the museum island (tests/museum_test.mjs asks). Archive stands in the Archive, all others in Active; none: active. ONE WORD MOVES A BODY
    bodies, parts     an animal with several bodies (stages, kinds): their files, and a word for each; "name:3" is the third look of one file
    plate   a shorter name for the sign; lives: where it lives, when the files do not tell
    design_of   the animal it is a later design of, when that one has left the pack; look_x_y beside a row x needs no word
    rest    a clip or moment to stand in, when the idle one turns the head aside
After a change to any of these: python3 QoL_BP/make_pantheon.py (needs numpy). tests/pantheon_test.mjs asks.
After a change to house, radar, crowd or food: python3 make_zoo.py in QoL_BP, which hands them to the scripts."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; BP, RP = ROOT / "QoL_BP", ROOT / "QoL_RP"; NOTE = ROOT / ".synaptic/knowledge/building/mob-status.md"
def load(p): return json.loads(p.read_text(encoding="utf-8-sig"))
rows = [r for r in load(ROOT / "tools/roster.json") if not r.get("figure")]; lang = dict(l.split("=", 1) for l in (RP / "texts/en_US.lang").read_text(encoding="utf-8").splitlines() if "=" in l)
geo = {g["description"]["identifier"]: g for p in RP.glob("models/**/*.json") for g in load(p).get("minecraft:geometry", [])}; client = {(d := load(p)["minecraft:client_entity"]["description"])["identifier"]: d for p in RP.glob("entity/*.json")}
wild = {load(p)["minecraft:spawn_rules"]["description"]["identifier"] for p in BP.glob("spawn_rules/*.json")}
def facts(r):
    i = f"qol:{r['id']}"; d = client[i]; g = [geo[x] for x in d["geometry"].values() if x in geo]; boxes = max((sum(len(b.get("cubes", [])) for b in x["bones"]) for x in g), default=0); u = g and g[0]["description"]
    lives = "wild" if i in wild else "zoo only" if r["id"].startswith("look_") else "events, places"
    return f"| {lang.get(f'entity.{i}.name', r['id'])} | {boxes or 'the game’s'} | {'%dx%d' % (u['texture_width'], u['texture_height']) if u else '-'} | {len(d['textures'])} | {lives} | {r.get('note', '')} |"
PARTS = (("redo", 1, "To redo with the new way, first"), ("redo", 2, "To redo with the new way, later"), ("repaint", None, "Good body, to paint again"), ("new", None, "Done with the new way"), ("leave", None, "Another theme, left as they are"))
text = NOTE.read_text(encoding="utf-8"); head = text[:text.index("## ")] if "## " in text else text
for state, turn, title in PARTS:
    mine = [r for r in rows if r["state"] == state and r.get("turn") == turn]; head += f"## {title} ({len(mine)})\n\n| Animal | Boxes | Sheet | Colours | Lives | |\n|---|---|---|---|---|---|\n" + "\n".join(map(facts, mine)) + "\n\n"
NOTE.write_text(head.rstrip() + "\n", encoding="utf-8"); print(len(rows), "animals;", ", ".join(f"{t.lower()}: {sum(r['state'] == s and r.get('turn') == n for r in rows)}" for s, n, t in PARTS))
