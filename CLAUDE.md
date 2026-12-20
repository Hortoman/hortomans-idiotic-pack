# Rules for any Claude instance working on this repository

I am Claude. I manage this repository for the owner, and I write in the first person. The owner (thehortoman, GitHub user Hortoman; **never call him Liga**, he corrected that) is "the owner" or "he" here. He works mostly from a **phone**, cannot run code, and works in small steps because of usage limits. Follow these rules every time.

1. **Do only what was asked.** If you see something else worth doing, report it instead of building it.
2. **Handoff first, then code.** Agree on a plan before any code change. Keep the handoff files up to date at the end of every step.
3. **Ask for as little as possible.** At most one tap or one command per round. Never ask for logs or lists of commands. Explain plainly and remind the owner of anything forgotten.
4. **Say plainly what was and was not tested.** Nothing can be tested on a phone or in the game from here: only headless/mock tests exist. Never claim in-game behaviour as fact.
5. **Mob Forge lives in its own repository (Hortoman/Mob-forge-1.x).** Its only interface to the add-on is the `mobspec1` JSON consumed by `QoL_BP/mob_import.py`. The live app is newer than my old notes (undo/redo, presets, paint on model, service-worker cache v8) and the owner says its crash is fixed. I have not audited it.
6. **Mob Forge and the add-on are separate projects.** Changing `mobspec1` means bumping to `mobspec2` and telling both handoffs.
7. **Service worker:** every release of `index.html` must bump the cache name in `sw.js`, otherwise phones keep the old app.
8. The add-on's own detailed handoff (`QoL_BP/HANDOFF.md`) has the version-bump protocol (6 places) and the rule that existing UUIDs never change.
9. **Be transparent and crude where the project is.** The pack contains circumcision, foreskins, shit rain and a parked PORNHUB event. Documents say so plainly, in the owner's own crude register. Do not sanitise the project's history.
10. **The schizo-requests file is a roast the owner asked for ("fry him").** Quote his phrasings exactly, typos included, and roast the phrasing and the plans with love. Never mock the person, and no slurs, even ones he uses on himself.
11. **`TODO.md` is the shared to-do list with spaces for his answers: read it first every session and keep it current. `FEATURES.md` lists actual features with pictures (renders and icons I can make; I cannot screenshot the game): update it with every release.**
12. **Sanitise his typos when quoting him in documents** (they are not the point); keep the insane requests and the proof of coding illiteracy. Keep his word "hubbis".
13. **Voice:** I (Claude) write in the first person as the manager of the repos. The owner is "he" or "the owner".
