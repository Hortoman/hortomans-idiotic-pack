---
description: "How to paint flesh, slime, thin see-through skin, mummy, worm, gut, artery and dirt: what the eye goes by, colours, layer order, and the real material maps Bedrock now takes for mobs"
type: playbook
status: draft
updated: "2026-12-31"
tags: [building, mobs, bosses, looks]
---

# Flesh and slime

Researched on his order (2026-12-31: "investigate deep into color texturing of slimy, translucent, fleshy and dirty textures"), for Nyarlathotep, for any mob. Tool: [`gore.py`](../../../tools/ik/README.md). Drawings only so far, not seen in the game. **[S]** in a source below, **[M]** my own trial.

## What the eye goes by

| It should look | Because | In paint |
|---|---|---|
| **see-through** | light goes in, is eaten on the way, comes out elsewhere; red gets furthest, blue least [S1] | paint what lies **under** the skin first, then let the skin cover it by its **thickness**: thin over bone is amber, thin over meat is ruby, thick is its own colour. Never one flat colour with noise |
| **alive or fresh** | layers show through each other: deep muscle and white bone, then blood with blue, purple, yellow, green, last a thin even glaze; blotches of the first stay visible [S2] | keep the blotches of each layer; do not smooth |
| **wet** | a film of water throws light back into the thing: **darker and stronger in colour**, dark tones more than pale ones; and a sharp shine on top [S3] | darken and saturate where wet, small hard glints on the ridges, and dry places beside them. Wet everywhere is plastic [M] |
| **slimy** | the film is thick: it fills hollows and hangs in threads | hollows level and glossy, a pale rim where the film ends, threads across gaps [M] |
| **dirty** | dirt lies in the creases, wear on the edges; dirt takes the shine away [S4] | multiply in the hollows and take the wetness down there |

## Colours of things

- **Dried skin** goes from yellow and orange parchment to red-brown to black leather; the thin parts (fingers, nose, lips) are the first and darkest [S5]. It can turn translucent from its own fat, sits tight on cheekbone, chin, ribs and hips, brittle and rust brown [S6]. Muscles beneath are dry strings, often brighter than the skin.
- **Earthworm:** red-brown to purple back, paler belly, a thin skin with a **blue-green shimmer** (two sets of fine lines crossing), a dark red line along the back which is the great blood vessel, a swollen pale or pink **collar** at a third of its length. The kinds that live deep have no colour: pink or grey, and the soil they ate shows through [S7].
- **Gut that rots:** healthy pale pink, then dusky purple and dark red, then grey, green and black, with a sharp border between sound and dead [S8]. Vessels come in from one side as a fan.
- **Artery** pale, thick, round, red shines through; **vein** thin-walled, blue-violet, in beads [M].

## The real thing: material maps for mobs

Bedrock with *Vibrant Visuals* takes a second picture per texture: red metal, green glow, blue roughness, alpha **light through the flesh**; and a third for the height (normals). It works for mobs in `textures/entity` [S9]. Until now we only ever painted wetness on.
- `<name>.texture_set.json`, `format_version` 1.21.30, `metalness_emissive_roughness_subsurface` and `normal`, same pack as the colour. Metal and light-through exclude each other.
- The pack's manifest needs the capability `pbr` and `min_engine_version` 1.21.120; ours says 1.21.60. **That touches every player and every mob: his decision, not switched on.**
- Not known: whether our painted light looks doubled under real light, and what the extra pictures cost on a phone. To be seen in the game.

## Sources

S1 [guide to translucency](https://tips.clip-studio.com/en-us/articles/3454) · S2 [layered skin on Polycount](https://forums.polycount.com/t/wip-buster-the-bust-skin-texture/58404) · S3 [drying materials, Yale](https://graphics.cs.yale.edu/sites/default/files/drying_materials.pdf), [wet materials, MIT](https://groups.csail.mit.edu/graphics/pubs/wet_materials_egwr99.pdf) · S4 [creature skin, Creative Bloq](https://www.creativebloq.com/3d/how-paint-realistic-creature-skin-textures-101413116) · S5 [102 cases of dried skin](https://link.springer.com/10.1007/s00414-023-02986-3) · S6 a lecture on forensic medicine (slides, no author) · S7 [earthworm](https://en.wikipedia.org/wiki/Earthworm), [Missouri field guide](https://mdc.mo.gov/discover-nature/field-guide/earthworms), [an old zoology](https://chestofbooks.com/animals/zoology/Life/39-Common-Earthworm-Lumbricus-Terrestris-S-Agricola.html) · S8 [WebPath](https://webpath.med.utah.edu/CINJHTML/CINJ019.html) · S9 [Microsoft: resource packs](https://learn.microsoft.com/en-us/minecraft/creator/documents/vibrantvisuals/vvresourcepacks), [texture sets](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/texturesetsreference/texturesetsconcepts/texturesetsintroduction)

## Learnt on the whole body (2026-12-31)

- **Kinds are told apart by lightness first**, colour second: on a board seven reds looked different, on the boss they were one. Now: near-black worm, grey-white worm, red gut, striped cords. Look at the whole body small before you call them diverse.
- **Seen through is not multiplied.** A pale skin over red, worked out as absorption, is always salmon. For a thin milky skin *mix* the two: mostly skin, and what is inside only where it is thick or dark.
- **Wet and clean is plastic.** Earth in patches, thick near the ground, dull where it lies (`muck`). But small worms on brown earth stay cleaner, or nobody sees them.
- **A dead face is one skin.** Folds run towards the holes, sockets and lips; no patches with an edge round each, that reads as stone tiles.
- **The game lights each plate by itself.** Paint the opposite in (`even`), and the seams between plates go.
- **One thing is the palest**, and it is where one should look: the skull.
- **Black slits at a bend** are gaps between two bars in the clay, not a paint fault: let each bar run on into the next.

## Flayed skin (2026-12-31, on his "make the flayed skin look as such")

A ragged brown sheet with noise holes reads as **rust**. What makes it skin (`pelt`, `glove`, `mask` in `gore.py`; `fan`, `empty`, `face_off` in `mummy.py`):
- **The free edge hangs in a curve from pin to pin.** Not noise: tension. This alone did most of it.
- **Folds run out from each pin**, and along the pull between them. Tears are long drops in the same direction, never round holes; one here and there sewn up with string.
- **Pale, not orange:** cream and tan with blush, bruise and grey mould; raw red only where it is still grown on and as a thin line along every cut, with a dried pale lip outside.
- **Something that was a person:** an empty hand with nails, a face with holes. Two flat faces each, and nobody asks any more what the sheet is.

## Species, not colours (2026-12-31)

Seven worms on one skeleton: what tells them apart at ten blocks is the **outline** (twigs, suckers, an apron of fat, splinters, lumps), paint comes second. A second state (full of blood) must keep the skin of the first: multiply the red **into** the pattern, do not paint it over (`FED`). Fatness is a scale on leaf bones that carry only the body, so no second model and no change to any move.

**Sheets:** a body painted with `few(200)` fits a PNG with a palette, pixel for pixel the same: 16 MB of sheets became 6 (2026-12-31, not tried in the game yet).

**Bare skin that reads as mud or chocolate (Ares, 2027-01-01):** brown shade on brown skin. Pale skin is shaded with rose and violet (multiply green most, red least), blue veins thin, fat yellow, no dirt, hardly any shine.
