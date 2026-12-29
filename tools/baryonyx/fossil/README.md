# Baryonyx, the fossil version

![One skeleton, read in six ways](pictures/looks.png)

**State: a base to go on from. Drawn, exported with bones and four plain moves, never opened in the game or in Blockbench.** The animal the bones allow, beside [your concept](../polished/README.md), which stays as it is. Four readings of the same skeleton, each on a published idea and a living animal, and a **mix**, which is the one we would start from. Take one, blend them, or make another. [The mix in motion, 18 s](pictures/moves.mp4). The mix stands in the zoo, at life size, as [a harmless look](../README.md).

![Moments of the four moves](pictures/moves.png)

## The readings

| `models/` | Leans on | Licence |
|---|---|---|
| `base` | the bones and nothing else | colours, lips, soft parts |
| `heron` | hunter of the shore, as its neighbour *Ceratosuchops*, "hell heron" [1]; the low bony crest | how far the horn went beyond the bone; the filaments: *Sciurumimus* had them, and whether it was kin is disputed [2] |
| `pouch` | lower jaws that could spread sideways, as in pelicans [3] | the hanging skin and its red |
| `bear` | the one tall spine of the back read as a hump, an idea of 1997 much criticised [4]; strong digging arms [5]; the deep back of the skull of the first reconstruction, doubted since | the size of the hump |
| `sail` | the same spine read as the low sail of *Suchomimus*; knobs over the eye as in *Ceratosuchops* [1] | both belong to relatives |
| `mix` | half the hump, a low crest, a throat that lights up only in display, a heron's stripes | our choice |

**In all of them:** long low skull with the rosette and its notch, eyes at the sides, level back, S in the neck, one great claw on each thumb, and **palms that face each other**: hunting dinosaurs could not turn them down [6]. The head is some 7 % larger than the largest the bones give.

## What the files hold

412 to 430 boxes seen at once, 53 to 55 bones, texture 1024x512, material `entity_alphatest`, scale 0.5. **Animations:** `idle` (looks to one side, then down to the other), `walk` (loops) · `bite` (coils, then strikes), `show` (rears and displays) (once).

1. **Spare pieces change places**, as in the concept: bones `eyes_wide`, `eyes_needle`, `eyes_shut`, `mouth_open_skin`, and in `pouch` and `mix` also `throat_calm`, `throat_lit`. Every animation shows the right ones and shrinks the rest to 0; a new one must too. With no animation you see all at once.
2. The textures are painted per reading: a texture of one does not fit another.

## Change it

`LOOK=mix uv run --with pillow --with numpy --with scipy python source/fossil_bedrock.py` writes `models/mix/`; any name of the table works. Add `check`, `sheet out.png` or `film out.mp4`.

- `source/fossil_body.py`: body, legs, skull and skin shared by all.
- `source/fossil.py`: head size, arms and hands, and each reading: colours in `S.COATS`, paint in `hide()` and `face()`, parts in `crest`, `horns`, `pouch`, `tuft`, `sail`. A new reading is a new name in `LOOKS`, `BODY`, `HAS`, `OWN`, `TEXT`.
- `../../megafauna/source/legs.py`: how a hind leg bends, steps and is built, for any animal that walks on its toes. This one is `LIGHT`.
- `source/fossil_bedrock.py`: bones and moves. It imports the brushes and the export of [`../polished/source`](../polished/source).

## Still to do

- Run, swim and the young; a skull to drop.
- Size: at scale 0.5 it is 4.6 blocks from snout to tail, half of life; at scale 1, one metre is one block.

## Sources

What is known, line by line: [sheet](../../../.synaptic/knowledge/science/baryonyx.md). Read as summaries or extracts, but for [6], read in the parts on hands.

1. Barker and others 2021, [*Ceratosuchops* and *Riparovenator*](https://pmc.ncbi.nlm.nih.gov/articles/PMC8481559/) · 2. Rauhut and others 2012, [*Sciurumimus*](https://pmc.ncbi.nlm.nih.gov/articles/PMC3406838/) · 3. Hendrickx, Mateus and Buffetaut 2016, [the jaws](https://pmc.ncbi.nlm.nih.gov/articles/PMC4703214/) · 4. Bailey 1997 · 5. Hone and Holtz 2017 · 6. Senter and Sullivan 2019, *Dilophosaurus*, Palaeontologia Electronica.

Measured on, not included here: skeleton by Jaime A. Headden, CC BY 3.0; mounted skull photographed by Kumiko, CC BY-SA 2.0; neck by Evers and others, CC BY 4.0; *Suchomimus* skeleton by Sereno and others, CC BY 4.0. Drawings and photographs were only looked at; every box and texture here is made by the code.
