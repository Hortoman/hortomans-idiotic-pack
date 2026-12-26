---
description: "Reusable piece: wings that open, fold and beat, from the birds, and the mantis preview"
type: pattern
status: active
updated: "2026-12-26"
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
