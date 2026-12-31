# A sheet to comment on

One page with the animal in 3D and a list: looks, parts, moves, numbers, and what is still to talk about. Touch anything and the yellow bar names it, with the second of the move. **What for:** "the neck, there, when it walks" becomes a line that opens the same place again. To watch every move and weigh the files there is [`live.py`](../ik/README.md#a-live-page-from-the-game-files); this one is for pointing and commenting.

`python3 tools/sheet/sheet.py mantis --out page.html`: any entity, by the end of its name. Nothing to write by hand, under a second, no dependencies (with Pillow the page weighs less). One file, no network. 196 of the 203 entities have one (2026-12-31); `--all` says which cannot and why.

## A round with him, on his phone

1. Make the page, publish it as his private page, give him the link. The next version goes to the same one.
2. He turns the animal, touches a part or a line, presses **Note**, writes or dictates. The page stops at that moment and keeps the notes on that phone.
3. **Copy all**, and he pastes it in the chat. That is the whole errand.
4. Each note comes with its place: `[P.neck,neck2/3,M.walk,0.80,L.green @ -125 9 197]`. Read the words first; for the ones that need an eye, `--shot "P.neck,neck2/3,M.walk,0.80,L.green" --yaw -125 --pitch 9 --dist 197` gives that picture, with the box pinned.
5. Answer with the list, all at once: yes, no, later. Then draw.

**A recording, if he prefers to talk:** the code in the corner says what is in view. `uv run --with zxing-cpp --with pillow python tools/sheet/read.py film.mp4 --words words.srt` writes one line for each thing he looked at, with what he said. No picture is looked at. The words come from any transcriber ([playbook](../../.synaptic/knowledge/building/video-feedback-playbook.md)).

## What keeps it cheap: names

**Nothing here is an obligation.** No mob needs a sheet, a file or a rename; no check asks for one, and nothing of it goes into the game. A mob with bad names gets its page all the same, with those names on it. Good names are chosen when a body is being drawn anyway, and old bodies are not touched for this.

A code is a name, never a number in a list, so a note still points right after the model changes: `P.` part, `M.` move, `L.` look, `U.` variant, `F.` number, `D.` to talk about. They come from the files:

| If the files happen to have | the sheet gives |
|---|---|
| Bones in words, side as `L` or `R`, copies numbered: `neck2`, `lidL`, `clawRa1` | parts are joined and named by themselves. A name it does not know shows as it is; the word goes in `words.json`, once for every mob |
| Clips with a short key in the entity: `walk`, `warn`, `sleep` | the move has its name |
| Textures with a key that says the coat: `a_rust` | the coat has its name |
| Variants shown by `query.property(...) == n` in the render controller | each set can be chosen |

- **Do not split a bone only to name a part:** bones cost in the game, names here do not. Two things in one bone (skin and feathers of a neck) are told apart by the box, which every note carries, or by a file for that animal.
- **`--with FILE.json`**, only when an animal deserves its own sheet: any of `name`, `parts`, `moves`, `coats`, `claws`, `sections`, `marks`, `views` takes the place of the automatic one. A part: `{"code": "P14", "name": "Neck feathers", "of": ["neck\\d:4-20"]}` (bone, and which boxes). A move: `{"code": "M2", "clip": "walk", "name": "Walk", "mark": "game"}`. Every box must have a part; it stops and says which one has none. **Codes he has already used are never given to something else.**

## What it cannot do

No sounds, particles, scripts or controllers: it plays the clips, one at a time. Clips with formulas are left out and named. Bodies of the base game are not here. One body at a time: `--body`. It shows what the files say; **the game was never beside it.**

`python3 tools/sheet/check.py` (numpy, node): every corner of every mob against the reader of `live.py`, written apart. 2026-12-31: 180 mobs, 2,199 moments, none over 0.01 units away; with a fault put in on purpose it complains. Paint is not compared; eleven odd ones were opened and looked at. Tried on a WebKit the size of a phone: notes, copy, reopen. The recording code was read in every picture of two test films, one of 720 and one of 1280 points wide. **Not tried: a real phone, his private page, a real recording with this code.**
