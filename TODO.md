# TODO and questions (the owner answers here, I read it first every session)

How this works: every pending feature, task and question lives here. Write your answer under **Your answer:** (you can edit this file on GitHub from the phone) and I read it at the start of the next session, so nobody needs to scroll through chat. Done items move to the bottom.

## Waiting on you
1. **Test 2.8.0** (War of the Worlds first: Beta/Events > War of the Worlds > Trigger now; then the older 2.7.0 items) (necklace is now a real totem; painting placed by the game; troll and lurker ambushes new) (see `QoL_BP/docs/PENDING.md`, "TEST CHECKLIST"). Tell me "im going to test, remind me what" and I list everything.
   Your answer / results:
2. **Kippa** (rebuilt in 2.6.0): if the icon or the clothing behaviour is still wrong, one screenshot of Settings > Creator > Content Log GUI.
   Your answer:
3. **Foreskin Painting**: wall placement is by script and the hitbox is 1 block (a limit of Bedrock entities). Fine, or do you want only certain sizes?
   Your answer:

## Questions I need decided
6. **Skull picture** (parked): which moments exactly (lurker spawn, bad Baal endings), and send a picture I may keep in the repo (the Shutterstock one is watermarked and stays out).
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

## Done
- 2.8.0: War of the Worlds (saucer, beam, waves, secret abduction), laser bar guard, img2sprite. Mars dimension is NEXT (not started).
- 2.7.0: bloom/misfire lasers, painting via entity_placer, necklace as totem, lurker ambushes, rock troll, img2mob v2.
- 2.6.0: painting, necklace, devil's horse (Mob Forge custom list), lasers, lurkers, flat idiot, Kippa rebuilt, img2mob kit, repo cleanup.
- 2.5.0: aliens, tree lurker, lasers, idiots, event timer in the HUD, Dead Bat drop.
- 2.4.0: meter top right, QoL menu, events out of Beta, music follows, texts, flashes.
- 2.3.x: populated Babel, one event timer, Baal heartbeat, recipes work.
