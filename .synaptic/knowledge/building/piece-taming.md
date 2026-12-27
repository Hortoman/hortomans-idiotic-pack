---
description: "Reusable piece: ways of taming, simple and with a trick"
type: pattern
status: active
updated: "2026-12-26"
tags: [building, mobs]
---

# Piece: taming

- **Simple:** the game's own `tameable` with an item: kangaroo, birds, aliens.
- **With a trick** (`feedStep` in `scripts/mounts.js`): food thrown near it, three times, with one condition. Solifuge: stand still. Scorpion: at night with a soul lantern in hand.
- The trick should come from the real animal: scorpions glow under ultraviolet light, solifuges chase shade.
- While it eats it stops hunting, for 10 seconds; if you stop, it hunts again.
- He is told how many are left ("It eats. 1/3"). Without that nobody discovers it.
- Tamed animals never disappear.
- New idea to build with the [mantis](../../playgrounds/T2-mantis/tasks.md): wearing a head as a disguise.
