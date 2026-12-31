"""Animals without one hole in their paint. They wear the plain material, which draws only the outside of each box; "entity_alphatest" draws the inside too, and tests every texel for holes.
On the first Pixel measured that second pass was two thirds of what a plain test body costs (perf: SOLID SKIN). The scripts that write entity files ask skin(); tests/solid_test.mjs keeps the list true.
A new animal: python3 tools/light/solid.py <name> says whether it may go in. A coat with holes painted later takes its animal out."""
SOLID = frozenset("""ant_queen soldier_ant worker_ant amblypygid anomalocaris baryonyx devils_horse elasmosaur far_herd gigantoraptor hatzegopteryx jaekelopterus maip microraptor mixopterus mosasaur
    rock_troll saurophaganax scorpion solifuge therizinosaurus tree_lurker uropygid
    look_beetle_adult look_beetle_ball look_rhino_female look_rhino_grub look_rhino_male look_termite_glue look_termite_jaws look_termite_king look_termite_queen look_termite_worker""".split())
def skin(name): return "entity" if name in SOLID else "entity_alphatest"
