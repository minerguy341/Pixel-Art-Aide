# Blind test 7: armor and crafting ingredients

20 pictures: 16 names drawn by round 10, and four of those names drawn by round 9 too, with the same words and the same seed, in mixed order. Half of the 16
names are in the practice set, the other half are materials that were never practised for that item. The seed is new (2807) and the names were chosen before
any picture with it was seen. Always the first try, nothing picked by hand. The project owner scores them 1 to 5 without seeing names or rounds. Same question
as before: would this pass as a Minecraft texture?

What it should answer: are armor and ingredients good enough for round 10 to replace round 9 for items in the app, and which drawings need another go?

**Not fully blind.** The owner has seen some of the practice drawings, and the four pairs are easy to tell apart. They only show the size of the change; the scores
of the 16 round 10 pictures are what counts.

**Copy check:** 19 of the 20 pass the strict check with the shape counted. The exception shares no pixel with any reference: a round lump that is shaded like a round shield (0.82, limit 0.80).

`key.b64` is the answer key, encoded only so that nobody reads it by accident before the scores are in. To read it: `base64 -d key.b64`.

Scored on 31 December 2026. `scores.jsonl` has the owner's scores and notes. The findings are in `../../BLOCK-TRAINING-PLAN.md`, under "Blind test 7".
