---
description: "Faiths, calendar, conversions and penalties, with the rules that must not break"
type: knowledge
status: active
updated: "2026-12-26"
tags: [game, religion]
---

# Religion

Satire where **every faith is treated alike**. Complete since 2.1.29: no new features, only fixes from his tests. The switch is in Options and has been on by default since 2.20.0. Buffs and numbers: `FEATURES.md`, "Religion".

## Rules that must not break

- Everyone starts atheist and uncircumcised. Jewish or Muslim always means circumcised: restoring the foreskin makes them atheist.
- `faith.js` is the only file that writes faith and circumcision. The names `qol:faith` and `qol:circ` never change.
- Penalties only: food is never blocked. Creative is exempt.
- Only Jewish players have the Sabbath, and only with the switch on.
- Babies are never sheared. Adult humanoids can be (2.20.0). Mobs never grow it back by themselves; a splash potion does it.
- A Satanist leaves only by entering another religion. **A Christian has no way out yet: he will decide it. Do not invent one, do not ask.**
- The atheist observance act **will not exist** (2026-12-18).

## How you change

| To | How |
|---|---|
| Christian | eat Communion (potion + bread) |
| Jewish | circumcised, wear the kippah on a sunlit Saturday |
| Muslim | circumcised, Kaaba block within 10 blocks of Mecca (overworld) |
| Satanist | eat the Dark Pact (dead bat + foreskin) |
| Atheist | a Jew or Muslim who eats a foreskin or drinks the potion |

Repeating your own act on your own day gives an extra buff. A non-Jew wearing the kippah is told "You're not Jewish, idiot." and gets 10 points.

**Calendar** (day 0 = Sunday): Sunday Christian, Monday Fuck You Day, Tuesday Dimensional Shift, Wednesday Science Day, Thursday Double Monster, Friday Jumu'ah, Saturday Sabbath, Saturday night Black Sabbath.

**Details he fixed:** recipes work in any arrangement of the slots, only the ingredients count. Satanists: vegetables, bread and fish are punished; raw and rotten meat are fine but give no golden hearts. Eating the Dark Pact as a Satanist wastes it. Permanent diet rules punish a quarter of what the Friday one does.
**Accepted or dropped by him:** two golden hearts are fine; no Tyson clip; no wine, a potion instead; one kippah you dye instead of one per colour.
**Tested in game:** crafting works (2026-12-20; the cause of the long failure was never proven, probably a duplicated item). Kippah icon and wearing: rebuilt in 2.6.0, not confirmed.

Original, with contracts and every requirement: [RELIGION](../../references/raw/2026-12-26/docs/RELIGION.md)
