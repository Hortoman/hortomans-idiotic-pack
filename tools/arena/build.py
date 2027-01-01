"""The arena page: any boss against any boss, or against a team of mobs and players. The bosses' own scripts run in the page, seen with the pack's own models, moves and sheets.
    python3 tools/arena/build.py [OUT=/home/claude/arena]        then: node tools/arena/check.mjs OUT [N]      and publish the folder as the same private artifact (note: .synaptic/knowledge/building/arena.md)
Without the rendered music: KEEP=folder python3 tools/arena/build.py, the folder holding the scores.js of the live page; then publish everything but snd/, which stays as it is.
New boss: its scripts into REAL, a line in KIT (sim.js) and BOSSES (roster.js), its entity files into the pattern below. New mob: a line in MOBS (roster.js)."""
import base64, gzip, io, json, os, re, shutil, sys
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent; R = H.parents[1]; RP = R / "QoL_RP"; SC = R / "QoL_BP/scripts"; OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/arena")
sys.path.insert(0, str(H)); import figures
shutil.rmtree(OUT, ignore_errors=True); [(OUT / d).mkdir(parents=True) for d in ("scripts", "m", "t")]
for f in (H / "page").iterdir(): shutil.copy(f, OUT / f.name)
# ---- what is heard: the music (rendered by tools/sound/make.py, not in git), its conductor, the bosses' own voices and guns from the pack, stand-ins for the game's own thuds
SND = R / "tools/sound"; KEEP = os.environ.get("KEEP"); shutil.copy(SND / "conductor.js", OUT / "conductor.js"); (OUT / "snd").mkdir(); scores = {}
for n in () if KEEP else ("babel", "humbaba"):
    d = SND / "out" / n; assert (d / "score.json").exists(), f"no music here: sh tools/sound/fetch.sh, then python3 tools/sound/make.py {n}"; q = json.loads((d / "score.json").read_text()); scores[n] = dict(when=q["when"], sounds={k: {i: v[i] for i in ("ticks", "loop") if i in v} | ({} if "loop" in v else {"rings": max(0, round(v["seconds"] * 20 - v["ticks"]))}) for k, v in q["sounds"].items()}); [shutil.copy(d / f"{k}.ogg", OUT / f"snd/m_{k}.ogg") for k in q["sounds"]]
defs = json.loads((RP / "sounds/sound_definitions.json").read_text())["sound_definitions"]; heard = {}
for k, v in defs.items():
    if re.match(r"qol\.(boss\.|gun\.(handgun|shotgun|kill)$)", k): heard[k] = dict(f=[Path(s["name"]).name for s in v["sounds"]], v=v["sounds"][0].get("volume", 1), a=v.get("min_distance", 4), z=v.get("max_distance", 32)); [shutil.copy(RP / (s["name"] + ".ogg"), OUT / "snd" / (Path(s["name"]).name + ".ogg")) for s in v["sounds"]]
if not KEEP: import standins; stand = standins.main(OUT / "snd")
def shelf(k):          # few files instead of 180: one pack is fetched when the first of its sounds is near
    if k[0] != "m": return "rest" if not re.match(r"(h\d|hy|ny)_", k) else "v_" + k.split("_")[0]
    q = k[2:]; return next((n for n, r in (("m_grove", "grove|gift"), ("m_1", "awake|rise|wild"), ("m_2", "second|decrepit"), ("m_3", "puppet|sinister"), ("m_4", "risen|affront|limb|cripple"), ("m_end", "death|after")) if re.match(r, q)), "m_" + q.split("_")[0])
shelves, on = {}, {}
for f in sorted((OUT / "snd").glob("*.ogg")): on[f.stem] = shelf(f.stem); shelves.setdefault(shelf(f.stem), {})[f.stem] = base64.b64encode(f.read_bytes()).decode(); f.unlink()
for k, v in shelves.items(): (OUT / f"snd/{k}.json").write_text(json.dumps(v))
if KEEP: shutil.rmtree(OUT / "snd"); shutil.copy(Path(KEEP) / "scores.js", OUT / "scores.js")          # the sounds that are on the page already stay there: only this list of them is needed here
else: (OUT / "scores.js").write_text("export const ON = " + json.dumps(on, separators=(",", ":")) + ";\nexport const SCORES = " + json.dumps(scores, separators=(",", ":")) + ";\nexport const HEARD = " + json.dumps(heard, separators=(",", ":")) + ";\nexport const STAND = " + json.dumps(stand, separators=(",", ":")) + ";\n")
# ---- scripts: the real ones, and small stand-ins for what drags half the pack along
REAL = "util ruler boss_voice voice_data boss_kit boss_habit boss_brain boss_flow humbaba humbaba_data humbaba_summit hydra hydra_data nyarlathotep nyarlathotep_data nyar_blood nyar_worms nyar_worms_data ares ares_data".split()
STAND = dict(phoenix="export const hatch = () => undefined;", thirdview="export function gripped() {}", lasers="export const BODIES_OF_LIMBS = new Set();", gun_melee="export function bayonet() {}", chainsword="export const bigTargets = [];", boogie="export const isDancing = () => false;", babel="export const babelSites = () => [];", babel_rooms="export const ARENA_Y = 287;", stink="export const M = { fling: 1 }; export function stink(e) { e.addEffect('slowness', 60, { amplifier: 0 }); }", gloom="import { system } from '../mc.js'; export function gloom(e, n = 1) { e.addEffect('slowness', 160, { amplifier: 0 }); for (let i = 1; i < 5; i++) system.runTimeout(() => { try { e.applyDamage(1, { cause: 'wither' }); } catch {} }, i * 40); }")
for n in REAL:
    s = (SC / f"{n}.js").read_text().replace('"@minecraft/server"', '"../mc.js"'); miss = set(re.findall(r'from "\./(\w+)\.js"', s)) - set(REAL) - set(STAND); assert not miss, (n, miss); (OUT / f"scripts/{n}.js").write_text(s)
for n, s in STAND.items(): (OUT / f"scripts/{n}.js").write_text(s + "\n")
# ---- models
z = lambda o: json.dumps({"z": base64.b64encode(gzip.compress(json.dumps(o, separators=(",", ":")).encode(), 9, mtime=0)).decode()}); INDEX, done = {}, {}
geos, anims = {}, {}
for f in RP.glob("models/entity/*.geo.json"):
    if re.match(r"(humbaba|hydra|nyar|ares|" + "|".join(figures.PACK) + ")", f.name): [geos.__setitem__(g["description"]["identifier"], g) for g in json.loads(f.read_text())["minecraft:geometry"]]
for f in RP.glob("animations/*.json"):
    if re.match(r"(humbaba|hydra|nyar|ares|qol_|" + "|".join(figures.PACK) + ")", f.name): anims |= {k: v for k, v in json.loads(f.read_text())["animations"].items()}
def geo(i):
    k = "g_" + i.split(".")[-1].replace("qol_", "")
    if k not in done: g = geos[i]; done[k] = 1; d = g["description"]; (OUT / f"m/{k}.json").write_text(z(dict(w=d["texture_width"], h=d["texture_height"], bones=g["bones"])))
    return k
def tex(p):
    k = Path(p).name
    if k not in done:
        done[k] = 1; f = RP / (p + ".png"); im = Image.open(f).convert("RGBA"); b = io.BytesIO(); im.save(b, "WEBP", lossless=True, method=6, exact=True); (OUT / f"t/{k}.webp").write_bytes(b.getvalue())
    return k
def moves(k, clips): (OUT / f"m/a_{k}.json").write_text(z(clips))
for f in sorted(RP.glob("entity/*.entity.json")):
    if f.name.startswith(("ares_phoenix", "ares_wall_chains")): continue          # they do not fight
    if not re.match(r"(humbaba_(phase[0-4]|dying|erased|skin|torn)|hydra_([1-5rl]|goop)\.|nyar|ares)", f.name): continue
    d = json.loads(f.read_text())["minecraft:client_entity"]["description"]; i = d["identifier"]; k = i.split(":")[1]; clips = {n[1:]: anims[a] for n, a in d["animations"].items() if re.fullmatch(r"a\d+", n) and a in anims}; coats = list(d["textures"].values()); s = d.get("scripts", {}).get("scale", "1"); more = {}
    if fits := {n[5:]: a for n, a in d["animations"].items() if n.startswith("lean_")}:          # into the bend, and (Ares) his weight thrown on: layers over the gaits, as strong as the script says
        clips |= {"lean" + next(n[1:] for n, b in d["animations"].items() if re.fullmatch(r"a\d+", n) and b.endswith("." + g)): anims[a] for g, a in fits.items()}
        if "layer_surge" in d["animations"]: clips["surge"] = anims[d["animations"]["layer_surge"]]
        if "layer_gaze" in d["animations"]: clips["gaze"] = anims[d["animations"]["layer_gaze"]]; more["gaze"] = [int(s_[1:]) for c_ in json.loads(next(RP.glob(f"animation_controllers/{f.name.split(chr(46))[0]}.*")).read_text())["animation_controllers"].values() for s_, v_ in c_["states"].items() if "layer_gaze" in json.dumps(v_["animations"])]
    if k == "nyar_worm": clips |= {n: anims[a] for n, a in d["animations"].items() if n.startswith("fat")}; more["worm"] = 1; s = 1
    if k in ("hydra_r", "hydra_l"): clips |= {n: anims[a] for n, a in d["animations"].items() if n.startswith("j") and a in anims}; more["jolt"] = 1          # what is laid over the gallop
    if k == "hydra_goop": clips = {"0": anims[d["animations"]["run"]]}; more["small"] = .17; s = 1
    if k in ("hydra_r", "hydra_l"): more["hide"] = {"hydra_r": ["*L", "wt*", "lace"], "hydra_l": ["*R", "cd*", "lace"]}[k]
    if "dress" in d["geometry"]: more["dress"] = 1; clips |= {"dress": anims[a] for n, a in d["animations"].items() if n == "dress"}          # a second look for the same bones
    if k == "ares_1": more |= dict(dress=1, hides=[["jbc_*", "jbr_*", "jbo_*", "jbj_*"], ["jwc_*", "jwr_*"]]); clips |= {"open" + next(n[1:] for n, b in d["animations"].items() if re.fullmatch(r"a\d+", n) and b.endswith("." + g[5:])): anims[a] for g, a in d["animations"].items() if g.startswith("open_")}          # one body, two looks: the pistons of his mouth whole, then blown, and the gaits with the jaw hanging
    if "erased" in k: coats = coats[::2] + coats[-1:]; more["every"] = 2
    moves(k, clips); INDEX[i] = dict(g=[geo(g) for g in d["geometry"].values()] * (2 if "hides" in more else 1), a="a_" + k, t=[tex(t) for t in coats], s=float(s), **more)
for m in figures.PACK:
    d = json.loads((RP / f"entity/{m}.entity.json").read_text())["minecraft:client_entity"]["description"]; A = d["animations"]; clips = {q: anims[A[n]] for q, n in (("walk", "walk"), ("attack", "attack")) if n in A and A[n] in anims}
    moves(m, clips | {"dead": figures.DEAD}); INDEX[f"qol:{m}"] = dict(g=[geo(list(d["geometry"].values())[0])], a="a_" + m, t=[tex(list(d["textures"].values())[0])], s=float(d.get("scripts", {}).get("scale", 1)))
for k, (g, A, s) in figures.figures().items(): (OUT / f"m/g_{k}.json").write_text(z(g)); moves(k, A); INDEX[k] = dict(g=["g_" + k], a="a_" + k, t=["figures"], s=s)
figures.sheet().save(OUT / "t/figures.png"); im = Image.open(OUT / "t/figures.png"); im.save(OUT / "t/figures.webp", "WEBP", lossless=True); (OUT / "t/figures.png").unlink()
# ---- a few packs instead of 150 small files: a pack is fetched when the first of its bodies walks in
def home(i): k = i.split(":")[-1]; return "humbaba_limbs" if re.match(r"humbaba_4[a-d]", k) else "humbaba_end" if re.match(r"humbaba_[a-z]", k) else "hydra" if k.startswith("hydra") else "ares" if k.startswith("ares") else k if re.match(r"humbaba|nyar", k) else "mobs"
packs, where = {}, {}
for i, d in INDEX.items():
    for f in [f"m/{q}.json" for q in [d["a"], *d["g"]]] + [f"t/{q}.webp" for q in d["t"]]:
        if f not in where: where[f] = home(i); packs.setdefault(home(i), {})[f] = json.loads((OUT / f).read_text())["z"] if f.startswith("m/") else base64.b64encode((OUT / f).read_bytes()).decode()
shutil.rmtree(OUT / "m"); shutil.rmtree(OUT / "t"); (OUT / "packs").mkdir(); [(OUT / f"packs/{k}.json").write_text(json.dumps(v)) for k, v in packs.items()]; INDEX["where"] = where
(OUT / "index.json").write_text(json.dumps(INDEX, separators=(",", ":")))
src = (R / "tools/ik/live.html").read_text(); i, j = src.index("function faces("), src.index("async function load("); t = src.index("const turn="); t2 = src.index("let B=null")
(OUT / "maths.js").write_text("// from tools/ik/live.html: how the game turns bones and unfolds boxes\nconst R=Math.PI/180;\nexport " + src[t:t2].strip().replace("\nconst mm", "\nexport const mm", 1) + "\nexport " + src[i:j].replace("\nfunction channel", "\nexport function channel", 1).replace("\nfunction at(", "\nexport function at(", 1))
n = [f for f in OUT.rglob("*") if f.is_file()]; print(OUT, len(n), "files", round(sum(f.stat().st_size for f in n) / 2**20, 1), "MB;", len(INDEX), "bodies")
