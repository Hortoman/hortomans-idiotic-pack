# T31: zoo racetrack

**Goal:** race up to four animals on the zoo's track and time a lap. · **Owner:** him (design), me (building) · **Row:** T31

## His words (2026-12-29)

"Im looking to add two features to the zoo. The racetrack will be able to tell you how long you take on a lap and spawn up to four animals to run a race against each other by interacting with a block near its start/finish line. The mobs spawn when start race is selected and will run the lap at their set speed after a 3s countdown, waiting in place when done until the race is rerun or new racers are chosen."

His answers (2026-12-29): own lap: "Cross the line". Racers, his words: "Swimmers behave as if they were in water" (so swimmers may race too, swimming along the track with their swim moves and speed; fliers not mentioned: my choice, they fly low at their own speed).

The track: `zoo_land.js`, south-east, x 34..122, z 34..80, 6 wide, start line at x 50.

- 2026-12-29, he tested 2.60.0 on Hard: the anomalocaris never appeared (our message wrongly blamed Peaceful); the mantis vanished mid race. 2.63.0: racers are put back, zoo building leaves them alone (my guess at the cause), the real spawn error is shown. **Anomalocaris cause not known yet.**

## Tasks

- [x] T31.1 His answers (2026-12-29)
- [x] T31.2 Track with a lap line in the zoo's existing race track corner; own lap timer (2.58.0, `tests/race_test.mjs`)
- [x] T31.3 Race block: choose up to four, start, 3 s countdown, each runs one lap at its own speed, waits; rerun or choose again (2.58.0, mock test)
- [ ] T31.4 He tests it in the game

My choices (2026-12-29): speed = the animal's movement value x 30 blocks a second; every lane counts the same length; look previews cannot race; racers have resistance and weakness so nobody is hurt.
