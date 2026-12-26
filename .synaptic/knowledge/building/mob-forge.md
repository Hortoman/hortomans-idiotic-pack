---
description: "Mob Forge, his separate mob editor: the shared file format, what must be kept, what is parked"
type: knowledge
status: active
updated: "2026-12-26"
tags: [building, mobs]
---

# Mob Forge

A separate project with its own repository (`Hortoman/Mob-forge-1.x`): his box editor for mobs. **Parked:** he said to forget it until he brings news. Do not touch it from here.

- **The only link is the file `mobspec1`** (`*.mobspec.json`), which `QoL_BP/mob_import.py` turns into game files. Changing the format means calling it `mobspec2` and writing it down in both repositories.
- Each release of its page must change the cache name in `sw.js`, or phones keep the old one.
- He loves the original layout. The 1.2.0 redesign was rejected.
- He says its crash is fixed. I have not audited it.
- **Known faults:** its leg preset turns sideways legs the wrong way (`mob_import.py` fixes it on our side); heads may look the wrong way because of the turn direction.
- He allows: vanilla mobs loaded as in the game, and seeing their states (calm, angry). Plan V1 to V3 waits for his answers.
- Models he can open in it are published with `python3 QoL_BP/publish_models.py <its folder>`.

Original: [MOBFORGE_NOTES](../../references/raw/2026-12-26/docs/MOBFORGE_NOTES.md), file contract in [ANTS](../../references/raw/2026-12-26/docs/ANTS.md)
