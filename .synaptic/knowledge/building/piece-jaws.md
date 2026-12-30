---
description: "Reusable piece: jaws that chew, from the solifuge"
type: pattern
status: active
updated: "2026-12-26"
tags: [building, mobs]
---

# Piece: jaws

For teeth and biting mouths: [mouths](mob-mouths.md).

From the solifuge: `design/arthropods.py` (`solifuge`) for the model, `scripts/mounts.js` (`chew`) for the bite.

- Two jaws, each its own bone with a moving finger, that open and close in turns; a dark wet mouth behind. The jaws are what scares: make them big for the head.
- One bite per closing, 3 damage every half second, so what you see and what hurts happen together.
- Animate moving parts by position and small turns. Remember the turn direction in [Bedrock traps](bedrock-traps.md).
