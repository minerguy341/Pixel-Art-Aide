# Blind test 6: ingots, spear, sickle and hoes

16 pictures: four ingots and four tools, each drawn once by round 8 and once by round 9, both with the exact stick handle (`handle.py`) as in the app,
with the same words and the same seed, in mixed order. The seed is new (2606). Always the first try, nothing picked by hand. The project owner scores
them 1 to 5 without seeing names or rounds. Same question as before: would this pass as a Minecraft texture?

What it should answer: should round 9 replace round 8 in the app?

**Not fully blind.** The owner has seen the new practice drawings, so the round can sometimes be guessed. Round 8 never practised hoes and sickles, so
those pairs mostly show whether round 9 is good enough, not only that it is better.

`key.b64` is the answer key, encoded only so that nobody reads it by accident before the scores are in. To read it: `base64 -d key.b64`.

Scored on 31 December 2026. `scores.jsonl` has the owner's scores and notes. The findings are in `../../BLOCK-TRAINING-PLAN.md`, under "Blind test 6".
