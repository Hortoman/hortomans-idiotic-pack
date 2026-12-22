# Features (actual features, not menus)

I keep this list up to date with every release. Images are what I can honestly make from my side: **Mob Forge renders of the models and generated icons**. I cannot take screenshots inside the game, so features without a picture say so. Everything marked *untested* has only passed mock tests; I never claim in-game behaviour as fact.

## Creatures (2.5.0 / 2.6.0, untested in game)
| Feature | Picture |
|---|---|
| **Three aliens** the size of chickens. ONLY the gun alien shoots (red lasers, 5% chance per shot to jam and explode). The dome alien and the cat alien are melee. | ![gun alien](images/model_alien_gun.png) ![dome alien](images/model_alien_dome.png) ![cat alien](images/model_alien_cat.png) |
| **Tree lurker**: 5 blocks tall, headless, hostile. Its hit launches you like an iron golem's (no slow falling). | ![tree lurker](images/model_tree_lurker.png) |
| **Laser arrows**: a bare shaft, one solid colour, no gravity, very fast, with a light block that follows them and a coloured particle trail. | ![lasers](images/lasers.png) |
| **The Idiots**: the pack logo as ONE flat picture that turns to face you. One appears every time you gain an idiot level, they follow you and laugh, and 10 or more of them gang up on you. | ![idiot](images/idiot_sprite.png) |
| **Devil's horse** (= damselfly = dragonfly = water lurker, one mob): a flying hostile from the owner's own Mob Forge model. | ![devil's horse](images/model_devils_horse.png) |
| Model comparison with the owner's reference pictures | ![comparison](images/models_vs_reference.png) |

## War of the Worlds (2.8.0, untested in game)
| Feature | Picture |
|---|---|
| **War of the Worlds** event: his purple saucer PNG floats 24 blocks up as a flat sprite that faces you, a green beam runs from it to the ground, 4 waves of aliens (cats, domes, guns) drop down the beam with slow falling. Next wave when the field is clear or after a minute; it leaves when the last wave is dead. Random start only at night; Beta/Events > Trigger now works any time. **Secret:** stand in the beam for 2 seconds and you are lifted up, blinded, made sick, and put down 25-45 blocks away (the Mars dimension will replace that later). The picture is a MOCKUP I composed from the real textures, not a game screenshot; the beam material is unverified. | ![mockup: saucer and beam](images/ufo_beam_mockup.png) |

## Rock Troll (2.7.0, untested in game)
| Feature | Picture |
|---|---|
| **Rock Troll**: squat stone-faced block mob with thumbs-up arms, 40 health, shoves like the other lurkers. Built from the owner's picture with img2mob v2 (silhouette IoU 0.91, texture partly inferred). Ambushes you while mining stone or ore. | ![troll from 4 sides](images/model_rock_troll.png) ![fit overlay: picture, render, outline](images/rock_troll_overlay.png) |

## Foreskin Painting and Foreskin Necklace (2.7.0 rebuild, untested in game)
| Feature | Picture |
|---|---|
| **Foreskin Painting**: 8 sticks + 1 foreskin. Right click a wall and a random one of 7 pictures hangs flat on it (sizes follow the picture, longest side 4 blocks). Punch the middle block to break it. It is a custom entity because add-ons cannot add vanilla painting variants. Known limits: 1-block hitbox, no check that the wall is big enough. | ![paintings](images/foreskin_paintings.png) |
| **Foreskin Necklace**: 5 foreskin + 1 string, crafts a real Totem of Undying that is retextured and renamed (so the game itself does the saving). Side effect: every totem looks like a necklace. | ![icons: painting, necklace, kippa](images/new_item_icons.png) |

## Idiot meter and HUD
- The idiot meter (top right) judges you for stupid things and talks back: "idiot you ...". Newest cases: dying to Baal, sacrificing to Baal, standing in the shit rain, fainting at the tower. *No picture: needs the game.*
- A "Next event m:ss" countdown sits under the meter (2.5.0, untested).

## Random events (one timer, flashing warning before each)
- **Chicken Jockey**, **Chocolate Rain** (it is shit; the song follows you), **Baal** (flashes, heartbeat pulse, ticking damage until you sacrifice a neutral mob; believers are saved at the last tick), **My ANTagonist** (Beta, unfinished). *No pictures yet.*

## Religion system (Beta, untested)
- Faiths with weekly days and buffs, circumcision, the Foreskin, the Foreskin Regeneration Potion, Communion, the Kaaba block and Hajj, the Dead Bat (drops from any bat kill) and Dark Pact, and the Kippa (2.6.0: ONE dyeable item built like the leather helmet; a non-Jew wearing one is told "You're not Jewish, idiot.").

| Feature | Picture |
|---|---|
| The Kippa icon (third picture; the old 16 colour icons are gone) | ![kippa icons](images/new_item_icons.png) |

## Tower of Babel
- A 192-block-wide, 38-storey tower built in one go from a buried marker, three terrain variants, six classes of populated floors, a pavilion and an outside gate. *No pictures yet.*

## Quality of life
- Tree capitator, vein miner, auto tool, auto refill, chest organiser, mob HP bars, overworld map with sonar, death trail, fill and drill tools. *No pictures yet.*
