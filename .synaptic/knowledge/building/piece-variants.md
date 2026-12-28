---
description: "Reusable piece: random colours on one body, his rule"
type: pattern
status: active
updated: "2026-12-28"
tags: [building, mobs]
---

# Piece: colour variants

**His rule (2026-12-26): colour variants are the same species, so one body.** Like the variants of the game. If the body changes, it is another animal. **Widened 2026-12-28: a species may also have different bodies**, by pieces that show or hide, or by forms: [class, tier, looks](mob-ranks.md). What follows is for colours.

- One model, one animation, one texture per colour; the entity picks one at random when it appears (`minecraft:variant`, groups `qol:v0`...).
- `make_scorpion.py` checks that all colours share the model: keep that check.
- When he likes all the colours, they all go in. He does not have to choose.
- Female and male are different: they may change size and behaviour.
