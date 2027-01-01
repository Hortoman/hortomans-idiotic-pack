# 2.109.0
**The zoo's museum has come to life, and its test hall now plays short scenes for you.** The animals move and you can walk right up to them. Nobody has seen it on a phone yet: tell us if it runs badly.

## The big things
- **Living museum** · Alfaro. The animals breathe and look round. No more glass except for water and living animals; six rooms are new places. *Try:* the button before a room, See It Move.
- **The book in the zoo** · Alfaro. That button opens the animal's page. Inside the zoo every page is open; outside, your own book is as you left it. *Try:* Go to Its Room, on a page.
- **A map that takes you there** · Alfaro. *Try:* in the zoo, quick wheel > Zoo Map.
- **Test hall** · Alfaro. Ten scenes, four with Hortoman's skeletons. Answer Good, Odd or Skip. *Try:* Zoo Map > Outside > Test Hall, tap the post.
- **A fairer Therizinosaurus** · Alfaro. It shoves you first; no blow kills from full health. Run uphill.

## Smaller things
- **Waypoints** · Alfaro. They show on the minimap under a roof.
- **Names** · Alfaro. 43 animals have their real names on the health bar and when they kill you.
- **Fallen logs** · Alfaro. They turn up sooner on slopes.

## Good to know
- **An old zoo makes itself again** on your next visit, in about four minutes.
- In the zoo the map takes the Creaturepedia's place in the quick wheel; the book is in the full menu.
- The health bar leaves an animal's head while it could kill somebody near it.
- Seventeen rooms have no page yet: they show a small plaque with the same buttons.
- In the skeleton scenes a second player standing in the pen can be hit too.

## Technical details
**Tested, and how**
- Mock tests: 119 of 120 files pass; `nyar_test` fails only on our ARM Mac. Official server: 210 of 210 creatures load; an old zoo rebuilt itself; all 55 rooms answer their button; the ten scenes play and give everything back; blow, pace and shove measured. In the game: nothing.
- Not proven: what 13 moving figures in one view cost a phone.

**If you work on the pack, you may run into this**
- Zoo layout 23. The figures' moves come from `make_stills.py` (`LIFE`, `SHOW`), what the button opens from `zoo_pedestal.js`, and the book's two views from `view()` in `tome.js`.
- A new scene of the test hall is one row in `lab_scenes.js`.
- `applyKnockback` gives only 0.4 of its horizontal force as speed; the test mocks now do the same.
