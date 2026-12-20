# Rules for any Claude instance working on this repository

The owner (Liga, GitHub user Hortoman) works mostly from a **phone**, cannot run code, and works in small steps because of usage limits. Follow these rules every time.

1. **Do only what was asked.** If you see something else worth doing, report it instead of building it.
2. **Handoff first, then code.** Agree on a plan before any code change. Keep the handoff files up to date at the end of every step.
3. **Ask for as little as possible.** At most one tap or one command per round. Never ask for logs or lists of commands. Explain plainly and remind Liga of anything forgotten.
4. **Say plainly what was and was not tested.** Nothing can be tested on a phone or in the game from here: only headless/mock tests exist. Never claim in-game behaviour as fact.
5. **Mob Forge lives in its own repository (Hortoman/Mob-forge-1.x).** Its only interface to this pack is the `mobspec1` JSON consumed by `QoL_BP/mob_import.py`.
6. **Mob Forge and the add-on are separate projects.** Their only interface is `mobspec1`; changing it means bumping to `mobspec2` and telling both handoffs.
7. **Service worker:** every release of `index.html` must bump the cache name in `sw.js`, otherwise phones keep the old app.
8. The add-on's own detailed handoff (`HANDOFF.md`, in the add-on pack) has the version-bump protocol (6 places) and the rule that existing UUIDs never change.
9. The wild-requests file is affectionate. Keep it kind: quote his phrasings, never mock the person.
