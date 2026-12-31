---
description: "Find a playable verb, its counter and the signals it can share before adding code"
type: reference
status: draft
updated: "2026-12-31"
tags: [building, mobs, mechanics]
---

# Mechanic glossary

Start with the player's decision, not a species name. **Pack** means a source path exists, not that it passed a phone test. **Study** means design only. These are lookup keys for people, not runtime tags or an instruction to create a registry in code.

## Find a verb

| Verb | Cue → player's answer | Limit or reset | Example and status |
|---|---|---|---|
| Warn | Turn and rise → leave the radius | Before escalation; damage can bypass it | [Claw giants](../game/claw-mobs.md), pack |
| Stalk | Slow approach → keep distance | Near enough, switch to pounce; leap has a cooldown | [Claw hunters](../game/claw-mobs.md), pack |
| Seize | Close contact → interrupt or escape by the specific rule | Check release on death and loss of target | [Grab and sting](piece-grab-sting.md), pack techniques; do not assume every leap grabs |
| Bond | Offer or perform the required action → earn trust | Check age and ownership first | [Taming](piece-taming.md) and [growth](../game/growth.md), pack; pup rescue, study |
| Carry | Mount or load → choose a route | Seats, clearance and dismount | [Mount](piece-mount.md), pack technique; collecting caravan, study |
| Ambush | Falling litter → look up or move away | No readable warning, no hidden attack | Thylacoleo, study |
| Harvest | Stand to reach → comb before tearing | No inventory; leaves work for a carrier | Megatherium, study |
| Excavate | Soft face → start or stop the tunnel | Stop before fluids; stabilise loose roofs | Palorchestes, study |
| Guard | Wait at a post → move the guard to move protection | Local territory, no global immunity | Whollydooleya, study |
| Block | Turn the armoured rump → approach the front | Stationary plug, not permanent terrain | Diprotodon, study |

## Find a seam

A **cue** informs the player. A **signal** is something another system can observe. A **state** belongs to one actor. A **cycle** returns a resource or opportunity to its source. A threat pose is a cue, not automatically a new global signal.

| Candidate signal | Writer → readers | Lifetime and contention | Missing partner / abuse test |
|---|---|---|---|
| Exposed or stripped trunk | Axe or sloth → climber, sharpening sloth | Existing block state; no extra marker | No sloth: axe still works. No tree: use a ledge. Never strip protected builds |
| Loose harvest | Harvester → collecting herd, player | Ordinary item until taken or gone; one pickup wins | No collector: pick it up. Race player and herd; count the stack once |
| Vacant burrow | Digger → den seeker | Recheck vacancy just before entry | No digger: scrape a small den. One reader so far: keep local |
| Ground cube | Herd → leafcutters, soil growth | A consumed cube cannot also sprout | No ants: soil loop still works. No herd: ants keep gathering leaves |
| Water edge | Existing terrain → possible Baryonyx idle | Read only; no new blocks or fish spawning | Dry land: ordinary idle. One proposed reader: no shared subsystem |

These are **study connections**, not installed integrations. See [the rules for animals that live together](mob-families.md). A new shared signal earns its place with two independent readers. Prefer a block, item or event already present. If an interaction needs both animals, say why and keep a fallback.

## Add a row only when it changes a decision

Write: **verb / status and source / trigger / visible tell / answer / cost / end / missing partner / smallest failing test**. For a world change add ownership, radius, expiry, player builds, griefing off and load budget. Link one canonical rule rather than copying its numbers.

Example experiment: a harvester drops three items. A herd passes; the player picks one up first. Ground + player + herd must still total three before expiry. Remove the herd; all three must remain obtainable. That is a useful synergy even without a new item type.
