# 2.108.0
**A gang of skeletons with bad manners, and a fight in the zoo that never ends.** They take turns, surround you and laugh at you. Nobody has met them in the game yet: tell us what looks wrong.

## The big things
- **Evil Fucking Skeletons** · Hortoman. Five kinds that fight as a group. Watch your back. *Try:* their spawn egg, or floor one of the Tower of Babel.
- **Marrow** · Hortoman. The burnt ones. They set you on fire, and one swings a small skull that is not happy about it. *Try:* his spawn egg, or a Nether fortress.
- **Endless waves** · Hortoman. You start with a wooden sword and last as long as you can; a boss every fifth wave. *Try:* the zoo, tap the arena post, Endless waves.
- **Spooky Scary** · Hortoman. A night raid in five waves. *Try:* World & Cheats > Trigger Events > Spooky Scary.

## Smaller things
- **Eighteen scenes** · Hortoman. Left alone and looked at from a distance, they play tricks on each other.
- **Where they live** · Hortoman. Set places only, never at random in caves or at night.

## Good to know
- **Endless waves take your things away for the fight** and give them back at the end, when you leave, or when you come back. Nobody has tried this in the game: go in with things you can lose the first time.
- Places you have already explored can have them too, each place once. Abandoned camps need Minecraft 26.40 or newer.
- Each place gets them while nobody near is looking.

## Technical details
**Tested, and how**
- Mock tests: all 113 files pass. Official server: not tried, it could not be reached. In the game: nothing.

**If you work on the pack, you may run into this**
- The skeletons have no spawn rule on purpose (`bone_homes.js`); `zoo_arena.js` and `zoo_waves.js` share the post and the court.
- New pipelines in the notes: how an enemy class is made, and how it thinks.
