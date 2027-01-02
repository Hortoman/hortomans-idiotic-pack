---
description: "Reusable piece: wings that open, fold and beat, from the birds, and the mantis preview"
type: pattern
status: active
updated: "2027-01-02"
tags: [building, mobs]
---

# Piece: wings

From the birds: `design/birds.py` for the model, `make_birds.py` for showing and hiding.

- Each wing is two bones, `wing` and `tip`. The tip arrives a little late: that is what makes it look alive.
- Open and folded wings are **different parts**, shown or hidden by state. Folding one single wing looks wrong.
- Character lives in the rhythm: the frigatebird beats a few times and glides, the pelican beats slowly and steadily.
- The mantis has thin veined wings ready in `design/arthropods2.py` (`wing`), only in the preview.
- Turns about Y and Z are inverted in the game: [Bedrock traps](bedrock-traps.md).

**State:** he liked how the birds look and behave (2.23.0). The wing turns changed in 2.24.0, not confirmed.

## Two pairs of wings that carry a rider (the Black Phoenix, 2027-01-01)

`tools/ares/phoenix.py`. His eyes on the page; not in the game.

- **The second pair beats 0.42 of a beat after the first,** and one wave runs from the skull to the end of the tail. All four together looked like a toy.
- **Flight comes in bursts:** quick down, slow up, and the body rises and falls against the wings. Even speed was his first complaint.
- **Beats that follow each other are one clip that runs round and round** (`beats`, 26 ticks). Starting a clip anew for each beat shows a seam every time, however good its ends are.
- Walking on the wrists of the lower wings needs the stance of a heavy animal, not of a bird.
