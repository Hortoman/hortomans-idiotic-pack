---
description: "Reusable piece: random colours on one body, and where to look when the body changes too"
type: pattern
status: active
updated: "2026-12-28"
tags: [building, mobs]
---

# Piece: colour variants

**His rule (2026-12-26): colour variants are the same species, so one body.** Like the variants of the game. Since 2026-12-28 a species may also have **different bodies**, by pieces that show or hide, or by forms: [how](mob-ranks.md). This note is only for colours.

- One model, one animation, one texture per colour; the entity picks one at random when it appears (`minecraft:variant`, groups `qol:v0`...).
- `make_scorpion.py` checks that all colours share the model: keep that check.
- When he likes all the colours, they all go in. He does not have to choose.
- Female and male are different: they may change size and behaviour.
