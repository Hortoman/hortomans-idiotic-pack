# TODO and questions (the owner answers here, I read it first every session)

How this works: every pending feature, task and question lives here. Write your answer under **Your answer:** (you can edit this file on GitHub from the phone) and I read it at the start of the next session, so nobody needs to scroll through chat. Done items move to the bottom.

## THE PLAN (agreed 2026-12-22: ONE big task at a time)
**NOW: 1. MARS** (cube planet; rebuilt in 2.10.0, waiting for your test; then materials and the alien fortress together). If a new idea comes up while it is open, it goes in the list below and waits.
Then: **2. The mob-design process** (not just scanning a picture: reasoning a creature into existence, e.g. the frilled reptile with limbs at angles; I will ask you questions first).
Then: **3. The test world** (items in chests, creatures in rooms, every feature easy to reach).
Then: **4. Small changes**, all at once, when you say "do everything you can".
Then: **5. POLISH** (everything consistent and finished, nothing unexplained or half-open, organised by type). New content only after that.
A build and a git push arrive after each big one so you can test while saying "continue".

**Mars, when the first build is in your hands:** we flesh it out together. REMIND HIM: **glasses**.

### Small changes waiting for step 4 (only noted)
(Sent 2026-12-22 23:35, noted only.)
* Lasers: despawn once they lose speed (they now linger in water).
* Gun aliens: a small **1% chance** the gun jams, the alien goes bright red, beeps, then explodes.
* Health bars: gun aliens are meant to HAVE one (fix it); tree lurkers lost theirs when the laser bars were removed (give it back). Lasers have none.
* Health bars, old bug: before a mob is first damaged the bar shows the wrong HP, not its real HP.
* Lurkers must spawn in the exact block that triggered them, not at a distance (the rock troll surface bug below is probably the same thing).
* Sound: use the audio of https://www.instagram.com/share/G7CHwS-hl for the "event starting" warning and for the skull picture when a lurker spawns. I do not expect to reach Instagram from here: attach the video when we get to it.
* Rock troll ambush while mining underground appears on the surface.
* Lurker launch height: docs say "10 blocks" in places, nobody measured it.
* Concepts list still calls finished events "alpha".
* Menu Crafting accepts any potion for the regeneration potion, the real recipe only a water bottle.
* Manifest description only mentions the QoL tools.
* Old notes contradict the code (idiot meter reset at 250, ant hitboxes, gun alien "keeps its distance", queen "tantrum"): for the polish phase.

## Waiting on you
1. **Test 2.10.0 (Mars rebuilt)**, best in a NEW world: Beta > Mars (test) > Go to Mars. Canyon to the south? Then "Jump to an edge" and walk off.
   Your answer / results:
1b. **Test 2.8.1**: (a) War of the Worlds: is the beam visible now, and do the aliens ride down it? (b) Hang a painting near a floor and next to a corner: straight, nothing clipping, no health bar?
   Your answer / results:
2. **Kippa** (rebuilt in 2.6.0): if the icon or the clothing behaviour is still wrong, one screenshot of Settings > Creator > Content Log GUI.
   Your answer:
3. **Foreskin Painting**: wall placement is by script and the hitbox is 1 block (a limit of Bedrock entities). Fine, or do you want only certain sizes?
   Your answer:

## Questions I need decided
6. **Skull picture** (now wanted on lurker spawn, with the Instagram audio; step 4): which moments exactly (lurker spawn, bad Baal endings), and send a picture I may keep in the repo (the Shutterstock one is watermarked and stays out).
   Your answer:
7. **PORNHUB event**: you said I will build it in the end. It stays parked until you send me the spec: what happens, what it looks like, how rude.
   Your answer:
8. **Idiots**: one per idiot level, 2 in-game days of life, gang up at 10. Too many / too few / fine?
   Your answer:
9. **Atheist observance act** (still undecided from the religion project).
   Your answer:

## Pending features (mine to do)
11. **Model-from-picture kit**: first version done (`tools/img2mob/`, 3 views, measured accuracy in `QoL_BP/docs/REVERSE_ENGINEERING.md`). Ideas parked: half-resolution boxes (`res 0.5`), more views.
12. **Stone lurker** (the water lurker is the devil's horse now), only if the lurker test works.
    Pre-existing failing mock tests (not touched, not asked): `days_test` and `leap_events_test` expect the old menu layout.
13. Necklace plan B if the totem clone cannot save you: trigger at 'health <= 2 after a hit' (not exact) or move to a newer script API with a before-hurt event.
14. Mob Forge parked plan V1 to V3 (vanilla rest poses, state selector).
15. Black Sabbath sound; Babel tuning (mob counts, loot) after you have seen it.
16. FEATURES.md pictures from inside the game (needs your screenshots: send any and I add them).

## Mars complex (designed, not built)
`QoL_BP/docs/MARS_COMPLEX.md`: the Tomb of the Iron Pharaoh. Say "continue" and I build it.

## Glasses (later; noted 2026-12-23)
The atheist version of the kippah: same boost. Can be used to tame a gun alien (better aim, no more jam explosions). Everyone wearing glasses gets called a nerd idiot by the idiot system.
* **Recipe (his):** crafted on Earth from 2 sticks + 2 glass.

## Next after Mars, BEFORE the cave (his words, 2026-12-23; noted only)
**Humbaba, boss with an arena on top of Babel.**
* Starts as a statue; an offering gets it struck by lightning and it wakes.
* Phase 1 "Humbaba of the wild": big green guy; head = two tilted cubes rotating in opposite directions (moving viscera).
* Phase 2: freezes, takes another bolt, completely skinned, enraged.
* Phase 3: another bolt; the skinned body is now a wither's body, white and red like a freshly peeled corpse; the head is the flat horrifying skull from his image. Boss music: the song he will provide ("the flesh and power it holds from death").
* Fight: from melee to wither-like, shooting four netherite-sword projectiles that follow it; once four exist, he and the swords swoop at the player like phantoms. Swords have small HP; killing them hurts the boss too.
* Drop: a broken hilt. Hilt + chain + netherite ingot = **Gilgamesh chainsword**: trident-like (swing or throw), joined to the player by a visible leash; use again after throwing = lunge to the weapon; if it already hit the ground, it flies back to you instead.
**Ant nests, same stage:** natural structures instead of block-generated; "My ANTagonist" starts when you find a nest. Fix it for good and leave it.

### Humbaba notes (2026-12-23 09:31)
* Names: **Immortal Humbaba**, **Flayed Humbaba**, **Demon Humbaba**. Model pointers: `images/refs_humbaba_phase1_2.jpg` (his sheet; the phase 3 skull is left out of the repo). Phase 3: draw my own head so the skull really pops.
* Music: phase 1 "Raining Blood" (time the song, lightning and spawn together); phase 2 "Blood and Thunder" starting after its first 1:30; phase 3 "Repulsive in Its Splendid Beauty" (Crowbar). He has to attach the audio.

### Later demons (`images/refs_later_demons.jpg`)
* "Madness" and "The Void"; the fourth is **Nyarlathotep**, on Mars; the final one is the **Demiurge**, tied to the allegory of the cave.

## Saved for later (tell him when he asks "what is there to make")
* **The allegory of the cave** (his new idea, 2026-12-22; no details yet).

## Done
- 2.10.0: Mars rebuilt from real altitude data, sheer edges, orange sky. Untested in game.
- 2.9.0: Mars first build (cube planet, travel both ways, abduction ends there). Untested in game.
- 2.8.1: beam rebuilt, aliens ride the beam down, paintings placed clear of blocks with yaw re-asserted and no health bar, FEATURES.md rewritten with real numbers. From your 2.8.0 test: abduction works.
- 2.8.0: War of the Worlds (saucer, beam, waves, secret abduction), laser bar guard, img2sprite. Mars dimension is NEXT (not started).
- 2.7.0: bloom/misfire lasers, painting via entity_placer, necklace as totem, lurker ambushes, rock troll, img2mob v2.
- 2.6.0: painting, necklace, devil's horse (Mob Forge custom list), lasers, lurkers, flat idiot, Kippa rebuilt, img2mob kit, repo cleanup.
- 2.5.0: aliens, tree lurker, lasers, idiots, event timer in the HUD, Dead Bat drop.
- 2.4.0: meter top right, QoL menu, events out of Beta, music follows, texts, flashes.
- 2.3.x: populated Babel, one event timer, Baal heartbeat, recipes work.
