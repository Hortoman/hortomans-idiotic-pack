#!/usr/bin/env python3
"""T27: the tome. Writes its item, recipe, icon, the study boss bar, one picture per animal and scripts/tome_data.js. Run from QoL_BP."""
if __name__ == "__main__": __import__("guard").old(__file__)
import glob, json, math, os, shutil
from PIL import Image, ImageDraw
import sys
H = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(os.path.dirname(H), "QoL_RP")
def load(p):
    with open(p) as f: return json.load(f)
def wj(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f: json.dump(d, f, indent=2)

MEAT, FISH = "raw meat (beef, pork, chicken, mutton or rabbit)", "raw cod, salmon or tropical fish"
def three(food, more=""): return f"Tame: throw {food} beside it, three times.{more}"
def ride(t): return "Ride: tap it. " + t
SEA = "Look to steer, jump to dash, attack button bites, use button with the reins leaps."
# id: (where, food for breeding, [lines]); tameable ones are those with a "Tame:" line
A = {
 "amblypygid": ("Caves under jungle and swamp, lush and dripstone caves, dungeons", "glow berries", [three("glow berries", " Stand still."), ride("Attack button grabs, use button with the reins lunges, push into a wall to climb."), "A whip spider. It grabs smaller prey."]),
 "anomalocaris": ("Ocean, rare", "raw fish", [three(FISH), ride("Look to steer, attack button claws, use button with the reins boosts in water.")]),
 "ant_larva": ("Ant nests", "", ["It does nothing but grow in its cell, and drops itself."]),
 "ant_queen": ("The deepest room of an ant nest", "", ["Eats thrown food and lays eggs. Fights back, calls soldiers at half health and lashes out if left hungry.", "Drops pheromone and eggs."]),
 "baryonyx": ("River banks, swamps, mangroves", "raw fish or meat", ["A clawed hunter: it stalks you, then leaps."]),
 "chupacabra": ("Plains, savanna, desert, mesa, in the dark", "", ["Takes farm animals, leaps with open wings and heals from each bite."]),
 "deinocheirus": ("Swamps and mangroves", "raw fish or kelp", ["A clawed giant: it rears up as a warning. Leave within 3 seconds."]),
 "devils_horse": ("Water in swamps, mangroves and rivers", "", ["An ambush that goes for swimmers and throws them."]),
 "elasmosaur": ("Deep ocean", "raw fish", [three(FISH), ride(SEA)]),
 "frigatebird": ("Warm beaches, mangroves, mushroom islands", "raw fish", ["Tame: feed it raw cod, salmon or tropical fish (50% each).", "A flying chest: tap to wait or follow, crouch and tap to open its 27 slots."]),
 "gigantoraptor": ("Savanna and plains", "raw meat or seeds", ["A clawed giant: it rears up as a warning. Leave within 3 seconds."]),
 "gigatitan": ("From its egg only, for now", "raw meat", ["Tame: wear a mantis head (it takes you for one of its kind) and throw raw meat beside it, three times.", "Ride: tap it. From high ground jump, then jump again in the air: the wings open and it glides. Look to steer, look down for speed. It never climbs. Getting off in the air is safe.", "Attack button: the forelegs shut like a trap. Use button with the reins: it scrapes its wings, and spiders and small animals near it keep still for five seconds.", "Real: wings laid flat over the back, a ribbed field on the front pair, spined grasping forelegs, long feelers. No mantis: a cousin of the crickets, or near them.", "Step: the size (the real one spanned some 30 cm) and legs thick enough for a rider. That it glided is likely, not proven.", "Licence: its colours, the look of its eyes, the sound of its call and what the call does to others."]),
 "hatzegopteryx": ("Savanna and plains", "raw meat", [three(MEAT), ride("Look to steer, jump to rise, attack button pecks. Get off, then crouch and tap with a chest for its 54 slot throat pouch.")]),
 "jaekelopterus": ("Rivers, swamps, ocean, rare", "raw fish", [three(FISH), ride(SEA.replace("bites", "claws"))]),
 "kangaroo": ("Savanna, desert, badlands, by day", "carrots", ["Tame: feed it carrots (50% each).", "Tap to sit. Crouch and tap to climb into its pouch, a small room."]),
 "komodo": ("Savanna and jungle", "raw meat", ["Attacks on sight. Its bite poisons."]),
 "maip": ("Cold biomes, taiga, savanna", "raw meat", ["A clawed hunter: it stalks you, then leaps."]),
 "mantis": ("Jungle, by day", "raw meat", ["Tame: wear a mantis head (the female then leaves you alone) and throw raw meat beside her, three times.", ride("Jump, then jump again in the air. Attack button scythes, use button with the reins lunges."), "Only the female can be tamed. The male is smaller and faster."]),
 "microraptor": ("Jungle and forest", "raw meat or fish", ["Glides from high spots and hunts sharovipteryx and silverfish."]),
 "mixopterus": ("Rivers, swamps, ocean", "raw fish", ["A wild sea scorpion. It poisons."]),
 "mosasaur": ("Deep ocean, rare", "raw fish", [three(FISH), ride(SEA)]),
 "pelican": ("Beaches, rivers, swamps, by day", "raw fish", ["Tame: feed it raw cod, salmon or tropical fish (50% each).", "A flying chest: tap to wait or follow, crouch and tap to open its 27 slots."]),
 "rock_troll": ("Mountains, in the dark; also when you break stone", "", ["An ambush that throws you."]),
 "saurophaganax": ("Savanna and mesa", "raw meat", ["A clawed hunter: it stalks you, then leaps."]),
 "scorpion": ("Desert at night, caves under desert and mesa, dungeons", "spider eyes", ["Tame: at night, hold a soul lantern and throw spider eyes beside it, three times.", ride("Attack button pincers, use button with the reins stings."), "Grabs and squeezes its prey."]),
 "seagull": ("Beaches and stony shores, by day", "raw fish or bread", ["Cannot be tamed. It steals food you are holding; put it away in time."]),
 "sharovipteryx": ("Forests", "spider eyes", ["Glides from high spots. One in twenty is rainbow."]),
 "shrew": ("Forest, plains, taiga, swamp", "spider eyes or seeds", ["Tiny. Hunts silverfish and flees from you."]),
 "soldier_ant": ("Ant nests", "", ["Tame: eat pheromone, then throw sugar beside one that is not angry, three times.", ride("Attack button jaws, use button with the reins lunges. Keep the pheromone on.")]),
 "solifuge": ("Desert, caves under dry land, dungeons", "raw meat", [three(MEAT, " Stand still."), ride("Attack button jaws, use button with the reins lunges.")]),
 "spitter": ("Jungle, swamp, mangrove, mesa", "spider eyes", ["Opens its frill and spits poison that blinds. Attacks on sight."]),
 "therizinosaurus": ("Forest and taiga", "apples or wheat", ["A clawed giant: it rears up as a warning. Leave within 3 seconds."]),
 "tree_lurker": ("Forest, taiga, jungle, in the dark; also when you cut logs", "", ["A headless ambush that throws you hard."]),
 "trilobite": ("Ocean floor and beaches", "kelp or seagrass", ["Harmless."]),
 "uropygid": ("Caves under mesa, swamp and savanna, dripstone caves, dungeons", "fermented spider eyes", [three("fermented spider eyes", " Stand still."), ride("Attack button pincers, use button with the reins sprays poison."), "A whip scorpion."]),
 "worker_ant": ("Ant nests and anthills", "", ["Carries larvae and bites weakly. Eat pheromone and ants leave you alone."]),
}

def matrix(rx, ry, rz):
    x, y, z = (math.radians(v) for v in (-rx, ry, -rz))    # the file mirrors x: boxes are drawn as written, so y and z turn the other way
    X = [[1,0,0],[0,math.cos(x),-math.sin(x)],[0,math.sin(x),math.cos(x)]]
    Y = [[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]
    Z = [[math.cos(z),-math.sin(z),0],[math.sin(z),math.cos(z),0],[0,0,1]]
    mul = lambda a, b: [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mul(Z, mul(Y, X))
def turn(p, pivot, m): return [pivot[i] + sum(m[i][k]*(p[k]-pivot[k]) for k in range(3)) for i in range(3)]

def picture(name):
    if name == "idiot": shutil.copyfile(f"{RP}/textures/entity/qol_idiot.png", f"{RP}/textures/ui/tome/idiot.png"); return    # a flat card: seen from the side it is a bare slab
    d = load(f"{RP}/entity/{name}.entity.json")["minecraft:client_entity"]["description"]
    want = d["geometry"].get("default") or list(d["geometry"].values())[0]
    geo = next(g for f in glob.glob(f"{RP}/models/entity/*.json") for g in load(f).get("minecraft:geometry", []) if g["description"]["identifier"] == want)
    tex = Image.open(f"{RP}/{list(d['textures'].values())[0]}.png").convert("RGBA")
    k = tex.width / geo["description"].get("texture_width", tex.width)
    bones = {b["name"]: b for b in geo["bones"]}
    def colour(c):
        uv = c.get("uv", [0, 0]); w, h, dp = c["size"]
        if isinstance(uv, dict):
            f = uv.get("east") or uv.get("up") or list(uv.values())[0]; (u, v), (uw, vh) = f["uv"], f.get("uv_size", [1, 1])
            box = (min(u, u+uw), min(v, v+vh), max(u, u+uw), max(v, v+vh))
        else: box = (uv[0], uv[1], uv[0] + 2*(w+dp), uv[1] + dp + h)
        x0, y0 = int(box[0]*k), int(box[1]*k)
        px = [p for p in tex.crop((x0, y0, max(x0+1, int(box[2]*k)), max(y0+1, int(box[3]*k)))).getdata() if p[3] > 128]
        return tuple(sum(p[i] for p in px)//len(px) for i in range(3)) if px else None
    faces = []
    view = matrix(0, 0, 0)
    a, e = math.radians(62), math.radians(20)    # seen from the side and a little from the front and above
    for b in geo["bones"]:
        if b.get("neverRender") or "full" in b["name"]: continue
        for c in b.get("cubes", []):
            col = colour(c)
            if not col: continue
            o, s = c["origin"], c["size"]
            pts = [[o[0]+s[0]*i, o[1]+s[1]*j, o[2]+s[2]*l] for i in (0,1) for j in (0,1) for l in (0,1)]
            if c.get("rotation"): pts = [turn(p, c.get("pivot", [0,0,0]), matrix(*c["rotation"])) for p in pts]
            bone = b
            while bone:
                if bone.get("rotation"): pts = [turn(p, bone.get("pivot", [0,0,0]), matrix(*bone["rotation"])) for p in pts]
                bone = bones.get(bone.get("parent"))
            def project(p):
                x, y, z = p
                x, z = x*math.cos(a) - z*math.sin(a), x*math.sin(a) + z*math.cos(a)
                y, z = y*math.cos(e) + z*math.sin(e), z*math.cos(e) - y*math.sin(e)
                return (x, -y, z)
            q = [project(p) for p in pts]
            for idx in ((0,1,3,2), (4,5,7,6), (0,1,5,4), (2,3,7,6), (0,2,6,4), (1,3,7,5)):
                f = [q[i] for i in idx]
                u, v = [f[1][i]-f[0][i] for i in range(3)], [f[2][i]-f[1][i] for i in range(3)]
                n = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
                light = 0.6 + 0.4*abs(n[1])/(math.hypot(*n) or 1)
                faces.append((sum(p[2] for p in f)/4, [(p[0], p[1]) for p in f], tuple(int(v*light) for v in col)))
    xs = [p[0] for f in faces for p in f[1]]; ys = [p[1] for f in faces for p in f[1]]
    span = max(max(xs)-min(xs), max(ys)-min(ys)); S = 240/span
    im = Image.new("RGBA", (256, 256), (0,0,0,0)); d_ = ImageDraw.Draw(im)
    for _, poly, col in sorted(faces, key=lambda f: -f[0]):
        d_.polygon([(128 + (x-(max(xs)+min(xs))/2)*S, 128 + (y-(max(ys)+min(ys))/2)*S) for x, y in poly], fill=col + (255,))
    os.makedirs(f"{RP}/textures/ui/tome", exist_ok=True)
    im.resize((64, 64), Image.LANCZOS).save(f"{RP}/textures/ui/tome/{name}.png")

def health(name):
    e = load(f"{H}/entities/{name}.json")["minecraft:entity"]
    h = e["components"].get("minecraft:health") or max((g["minecraft:health"] for g in e.get("component_groups", {}).values() if "minecraft:health" in g), key=lambda g: g.get("max", g["value"]))
    return h.get("max", h["value"])

SCIENCE = {"gigatitan": "Gigatitan, Middle to Late Triassic, Madygen (Kyrgyzstan). Known mostly from wings; it probably glided and flew badly. The ribbed field may have made a sound, or a flash of light."}
# Rich Creaturepedia dossiers for the two Kings (keep all 35 ANIMALS IDs stable for T27/tome_test).
KINGS_FICHA = {
 "therizinosaurus": {
  "icon": "textures/ui/tome/look_therizinosaurus_canon",
  "rank": "KING · ICON",
  "epithet": "King of the Forest",
  "latin": "Therizinosaurus cheloniformis",
  "size": "4.5m tall · 9-10m long · 5+ t",
  "damage": 14,
  "where": "Forest, Taiga, Birch & Dark Forest (day)",
  "diet": "Herbivore (apples, wheat, leaves)",
  "traits": [
   "Three claw sets, three bills and two tails on Canon, mixed by chance.",
   "Rears up as a 3-second warning before attacking.",
   "Wild Canon spawns with 2 coats; 3 guest looks live in the Zoo.",
  ],
  "science": "Late Cretaceous Mongolia (~70 Ma). Arms & 52 cm claw cores are known; head, neck & plumage are inferred from relatives.",
  "looks": [
   {"key": "canon_bankiva", "label": "Canon · Bankiva", "tag": "Wild · 2 coats", "icon": "textures/ui/tome/look_therizinosaurus_canon", "spawnId": "qol:look_therizinosaurus_canon", "note": "Main Overworld look: cream, rust and white after the wild junglefowl, dark tail, pouch at the throat."},
   {"key": "canon_tragopan", "label": "Canon · Tragopan", "tag": "Wild coat", "icon": "textures/ui/tome/look_therizinosaurus_canon_tragopan", "spawnId": "qol:look_therizinosaurus_canon", "note": "The same body in the colours of the tragopan pheasant, bare face included."},
   {"key": "condor", "label": "Guest · Condor", "tag": "Zoo showcase", "icon": "textures/ui/tome/look_therizinosaurus_condor", "spawnId": "qol:look_therizinosaurus_condor", "note": "Andean-condor inspired bare neck, ruff collar & broad wing fans."},
   {"key": "cassowary", "label": "Guest · Cassowary", "tag": "Zoo showcase", "icon": "textures/ui/tome/look_therizinosaurus_cassowary", "spawnId": "qol:look_therizinosaurus_cassowary", "note": "Heavy casque & blue-crimson wattles inspired by cassowary & Gastornis."},
   {"key": "crane", "label": "Guest · Crane", "tag": "Zoo showcase", "icon": "textures/ui/tome/look_therizinosaurus_crane", "spawnId": "qol:look_therizinosaurus_crane", "note": "Banded crest plume, silver neck & dramatic display fans."},
  ],
 },
 "baryonyx": {
  "icon": "textures/ui/tome/look_baryonyx_concept",
  "rank": "KING · ICON",
  "epithet": "King of the Lakes",
  "latin": "Baryonyx walkeri",
  "size": "3.6m tall · 8-10m long · 1.5-2 t",
  "damage": 9,
  "where": "River banks, Swamps & Mangroves (day)",
  "diet": "Piscivore & carnivore (raw fish or meat)",
  "traits": [
   "S-coiled neck, rosette jaws & 31 cm thumb-hook claws.",
   "Concept features 10 moves including swim, strike & scream.",
   "Wild Concept (3 coats) & Fossil Mix both roam rivers and swamps.",
  ],
  "science": "Early Cretaceous England (~128 Ma). Two-thirds skeleton known; fish scales & young Iguanodon in belly. Palms face inward.",
  "looks": [
   {"key": "concept_blue", "label": "Concept · Blue", "tag": "Wild · 3 coats", "icon": "textures/ui/tome/look_baryonyx_concept", "spawnId": "qol:look_baryonyx_concept", "note": "Main Overworld Concept look: deep slate-blue scales, coiled stare & 10 moves."},
   {"key": "concept_river", "label": "Concept · River", "tag": "Wild coat", "icon": "textures/ui/tome/look_baryonyx_concept_river", "spawnId": "qol:look_baryonyx_concept", "note": "Mossy river-bank camouflage coat on the Concept body."},
   {"key": "concept_mud", "label": "Concept · Mud", "tag": "Wild coat", "icon": "textures/ui/tome/look_baryonyx_concept_mud", "spawnId": "qol:look_baryonyx_concept", "note": "Warm mud-ochre shoreline coat on the Concept body."},
   {"key": "fossil_mix", "label": "Fossil · Shore Mix", "tag": "Wild · rivers & swamps", "icon": "textures/ui/tome/look_baryonyx_fossil_mix", "spawnId": "qol:look_baryonyx_fossil_mix", "note": "Skeletal reconstruction: half hump, low crest, display throat & heron stripes."},
  ],
 },
}

lang = dict(l.strip().split("=", 1) for l in open(f"{RP}/texts/en_US.lang", encoding="utf-8") if "=" in l)
data_only = "--data-only" in sys.argv
data = []
for n, (where, food, lines) in A.items():
    if not data_only: picture(n)
    name = lang.get(f"entity.qol:{n}.name", n.replace("_", " ").title())
    entry = {"id": "qol:" + n, "name": name, "tame": any(l.startswith("Tame:") for l in lines), "health": health(n), "where": where, "food": food, "lines": lines, "icon": "textures/ui/tome/" + n}
    if n in SCIENCE: entry["science"] = SCIENCE[n]
    if n in KINGS_FICHA: entry.update(KINGS_FICHA[n])
    data.append(entry)
# the race and arena lists show every animal of the zoo
if not data_only:
    for f in sorted(glob.glob(f"{H}/entities/*.json")):
        d_ = load(f)["minecraft:entity"]["description"]; n = d_["identifier"].split(":")[1]
        if d_.get("is_spawnable") and n not in A and not n.startswith("look_"):
            try: picture(n)
            except Exception as err: print("no picture:", n, repr(err))
data.sort(key=lambda d: d["name"].lower())
with open(f"{H}/scripts/tome_data.js", "w") as f:
    f.write("// GENERATED by make_tome.py. Do not edit.\nexport const ANIMALS = " + json.dumps(data, indent=1) + ";\n")
if data_only:
    print(len(data), "animals (data-only)")
    sys.exit(0)

# the book
wj(f"{H}/items/tome.json", {"format_version": "1.21.60", "minecraft:item": {"description": {"identifier": "qol:tome", "menu_category": {"category": "equipment"}},
    "components": {"minecraft:icon": {"textures": {"default": "qol_tome"}}, "minecraft:max_stack_size": 1}}})
wj(f"{H}/recipes/qol_tome.json", {"format_version": "1.21.60", "minecraft:recipe_shapeless": {"description": {"identifier": "qol:tome"}, "tags": ["crafting_table"],
    "unlock": {"context": "AlwaysUnlocked"}, "ingredients": [{"item": "minecraft:book"}, {"item": "minecraft:feather"}], "result": {"item": "qol:tome", "count": 1}}})
im = Image.new("RGBA", (16, 16), (0,0,0,0)); d = ImageDraw.Draw(im)
d.rectangle([3,1,13,14], fill=(92,46,30,255), outline=(40,18,12,255)); d.rectangle([4,12,12,13], fill=(232,222,190,255))
d.line([(5,2),(5,11)], fill=(60,28,18,255)); d.polygon([(9,4),(11,6),(9,8),(7,6)], fill=(232,190,60,255))
im.save(f"{RP}/textures/items/qol_tome.png")
atlas = load(f"{RP}/textures/item_texture.json"); atlas["texture_data"]["qol_tome"] = {"textures": "textures/items/qol_tome"}; wj(f"{RP}/textures/item_texture.json", atlas)
# the study bar: an unseen creature whose health is the progress, shown as a boss bar
wj(f"{H}/entities/study_bar.json", {"format_version": "1.21.0", "minecraft:entity": {"description": {"identifier": "qol:study_bar", "is_spawnable": False, "is_summonable": True},
    "components": {"minecraft:type_family": {"family": ["qol_study", "qol_thrown"]}, "minecraft:health": {"value": 100, "max": 100},
        "minecraft:boss": {"should_darken_sky": False, "hud_range": 6}, "minecraft:collision_box": {"width": 0.01, "height": 0.01},
        "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False},
        "minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": False}]}, "minecraft:fire_immune": True}}})
wj(f"{RP}/entity/study_bar.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {"identifier": "qol:study_bar", "materials": {"default": "entity_alphatest"},
    "textures": {"default": "textures/entity/qol_label_blank"}, "geometry": {"default": "geometry.qol_study_bar"}, "render_controllers": ["controller.render.default"]}}})
wj(f"{RP}/models/entity/study_bar.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [{"description": {"identifier": "geometry.qol_study_bar", "texture_width": 16, "texture_height": 16}, "bones": [{"name": "root", "pivot": [0,0,0]}]}]})
names = {"item.qol:tome": "Tome", "entity.qol:study_bar.name": "Investigation"}
p = f"{RP}/texts/en_US.lang"; L = [l for l in open(p).read().split("\n") if l.split("=")[0] not in names and l.strip()]
open(p, "w").write("\n".join(L + [f"{k}={v}" for k, v in names.items()]) + "\n")
print(len(data), "animals,", sum(d["tame"] for d in data), "tameable")
__import__("subprocess").run([__import__("sys").executable, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "make_icons.py")], check=True)   # 2.87.0: every icon is drawn there
