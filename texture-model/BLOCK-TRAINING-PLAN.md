# Plan: better stone, mineral and log blocks for the texture model

Written 2026-12-28 against `Generation-Model-2` (3dde304), where the model lives.
Pilot started 2026-12-28 with Minecraft and open-licensed mods added as comparison sets.

## What is wrong today

The model's items look good. Its natural blocks do not, and more training steps alone will not fix them:

- **One example per stone.** Granite, marble, slate, basalt, sandstone and limestone each have exactly 1 plain
  texture in 4,546. Each is drawn about 250 times in a full 20,000-step run.
- **They are all the same picture.** Every one comes from `rough()` in `synth2.py`: one noise function, recoloured.
  The model learned "stone = coloured noise". Its marble has no veins, its slate no layers, its granite no grains.
- **No ores drawn by people.** All 64 ore textures come from one stamp function.
- **Validation cannot see it.** The 199 held-out textures contain no plain natural stone from the table below and no
  ore (the nearest are three stone paving patterns), so `best.pt` is chosen without looking at them.
- **Log ends are half learned.** Bark is decent. The top face often comes out as vertical bark stripes with a dark
  blob instead of rings. There are only 19 end-face examples, and some of those are beams, shutters and fungus stems.

The repo already holds a better starting point: `gallery/2026-07-21-stone-practice/src/stonegen.py` draws veins,
bedding, layers, mineral grains and basalt columns from settings in `stones.json`. The model has never seen it.

## Materials and faces

| Family | Materials | What makes it recognisable |
|---|---|---|
| Igneous | granite, basalt, obsidian | interlocking grains; columns on the side, polygons on top; glassy streaks |
| Metamorphic | marble, slate, gneiss | wandering veins; thin flat layers; wavy bands |
| Sedimentary | sandstone, limestone, travertine, shale | bedding on the side but not on top; pits; laminae |
| Minerals | quartz, amethyst, malachite | facets; points; concentric bands |
| Ores in rock | iron, copper, gold, coal | the host rock stays readable; clustered deposits, not dots |
| Logs | oak, birch, pine, each as bark / core / stripped | vertical furrows or birch dashes; rings with a bark rim; fine straight grain |

Faces are scored as sets: a log's core must have a rim that matches its own bark.

## What it is compared against

| Set | Source | Answers | May be trained on? |
|---|---|---|---|
| Real materials | ambientCG, Poly Haven scans (CC0) | does it have the right features? | no, too soft at 16x16 |
| Minecraft 1.21.1 | the official client jar | how recognisable can 16x16 be? does ours fit beside it? | **never** |
| TerraFirmaCraft (EUPL-1.2) | Modrinth | granite, marble and 10 trees with every face | no |
| Terrestria, Blockus (LGPL-3.0) | Modrinth | more logs; marble | no |
| Quark (CC BY-NC-SA 3.0, non-commercial) | Modrinth | marble, logs | no |

- Biomes O' Plenty, Create, Chipped, Rechiseled and Twigs are popular but not openly licensed, so they are left out.
  Regions Unexplored (MIT) is already training data, so it cannot serve as an outside comparison.
- **Many mod logs are recoloured Minecraft logs.** 25 of 42 mod log cores match Minecraft's shading pattern (0.8 or
  higher), as do 11 of 46 other mod log and marble textures. These are removed from scoring.
- Minecraft has no marble. Its closest block, calcite, is shown for style only.
- All of these files stay in the scratchpad. `too_close.py` rejects any new training texture that comes too close to
  any of the 2,947 game and mod block textures.

## How it gets scored

Real photos judge **structure and colour family**. They are not pixel targets: a scan shrunk to 16x16 turns to mush
(contrast about 2-3, against 6-15 for pixel art). Where the two disagree, the photo decides what features appear and
Minecraft convention decides contrast and palette size.

1. **Blind naming (main score).** A fresh judge sees an unlabelled texture and picks its material from a list.
   Score = percent correct per material.
2. **Side by side.** Old model, new model and professional textures in shuffled pairs with labels hidden. Two questions:
   which looks more like the real photo, and which fits better among existing game textures?
3. **Measured traits.** Grain direction, ring strength, cluster size, colour.
4. **Craft and copying.** `aide analyze` for seams and noise, plus the model's own nearest-training-texture check.
5. **Your votes.** About 20 quick pairs. If the judges disagree with you often, their scores do not count.

Every judging batch hides real photos, Minecraft and mod textures among the model's own. Their scores show how high a
16x16 texture can realistically score, and whether the judges are paying attention.

Pilot of (3) on 38 real scans, 7 materials, where guessing scores about 14%: 47% correct. It works for bark (36/45)
and travertine (18/20). It fails for marble (3/30), sandstone (3/20) and slate (1/20). Log ends got 5/5, but those
scans sit on black backgrounds, which makes them easy. So measured traits support the judges and never replace them.

## Steps

**1. References and baseline.** Collect 5-8 hand-checked photos per material, record links, licences and traits.
Photos stay in the scratchpad, per `knowledge/reference-policy.md`. Run the full scoring on today's two checkpoints.
- ambientCG and Poly Haven (both CC0) cover granite, marble, bark, travertine, rock and 5 log ends.
- Slate needs careful picking: most search hits are paving or roof tiles.
- Basalt, obsidian, ores and crystals are in neither. Wikimedia Commons is the likely source, but it was
  rate-limiting this machine during the check.

**2. Pilot on three: marble, granite, oak log (bark + core + stripped).** Replace the noise versions with about 40
varied textures per material, from `stonegen.py` plus a few hand-drawn `.pxg` tiles. Hold some out for validation.
Every new texture passes the existing too-close-to-vanilla check before it is used.

**3. Fine-tune** from `preview/varied.pt` for 3,000 steps. Measured here at 1.04 s/step: about 50 minutes on 4 CPU
cores, plus previews.

**4. Score it.** Continue only if the pilot materials clearly beat the baseline **and** the item prompts in
`preview/samples_varied.png` are no worse. If not, the diagnosis is wrong and we stop to rethink cheaply.

**5. Expand** to the other families, one round each: draw, train, score, fix the worst two materials. Stop when blind
naming reaches 80%, or when two rounds in a row bring no gain.

**6. Full-size run on your RTX 5060** with the improved data. This is the one step only you can run.

## What subagents do

| Role | Count | Job |
|---|---|---|
| Reference scout | 1 | finds and checks photos, records licences |
| Artist | 1 per material family | draws training textures while looking at the photos |
| Judge | 2 per round, always new | blind naming and photo comparison; never sees labels or the artists' notes |

They cannot do the training itself. That is one long calculation, and several at once would only compete for the same
4 cores. Risk: judges and artists are the same kind of AI and may share blind spots, which is why photos, hidden
controls and your votes are in the scoring.

The pilot uses 4 subagents: 2 artists (stone, wood) and 2 judges. The scouting was small enough to do directly.

## Rules that still apply

- New hand-drawn textures are committed with their `.pxg` source.
- Nothing goes into `knowledge/lessons.md` or a style card without your approval.
- Scores describe previews, not how blocks look in the game.

## Pilot results (marble, granite, logs), 2026-12-28

Two blind judges each named 183 unlabelled textures and compared 35 pairs. They agreed on 156 of 183 names. Counts below
add both judges together. "Before" is `preview/varied.pt`; "after" is 3,000 more steps on the new textures (best
checkpoint, step 2,000).

| Named correctly | granite | marble | bark | cut end | stripped | all |
|---|---|---|---|---|---|---|
| Before | 3/16 | 15/16 | 8/16 | 8/16 | 3/16 | **37/80 (46%)** |
| After | 15/16 | 15/16 | 14/16 | 16/16 | 16/16 | **76/80 (95%)** |
| Minecraft | 4/4 | none | 11/12 | 12/12 | 7/12 | 34/40 |
| Open mods | 4/4 | 4/4 | 9/10 | 10/10 | 3/10 | 30/38 |
| Real photos shrunk to 16x16 | 0/6 | 1/6 | 1/6 | 6/6 | 2/6 | 10/30 |

| Side by side | like the real material | fits with game textures |
|---|---|---|
| After preferred over before | 33/40 | 31/40 |
| After preferred over Minecraft and mods | 17/20 | **2/20** |

- **Marble did not improve.** It was already named correctly, and the new version won only 3/8 and 4/8 against the old one.
- **It does not yet fit beside professional textures.** Up to 53% of its pixels have no similar neighbour, against 11-29%
  in Minecraft bark, cut ends and granite. The generator also always uses 14 colours, where Minecraft mostly uses 6-10.
- **Limits.** Small numbers, and both judges are the same kind of AI. They probably know Minecraft's textures by heart,
  which flatters its naming score. The new textures lean on more contrast than Minecraft does, which makes naming easier.
- Nothing was copied: no output passed the 0.90 near-copy line against training art. Three oak tops tripped the game-art
  check only because a pale circle on a dark square resembles a sea lantern; on rings alone the best match was 0.40.

## Round 2: more minerals, and the word "stone" broke (2026-12-28)

Not scored by blind judges yet. The gate set before judging was that "stone" must do at least as well as it did
originally, and it does not.

Test: 24 tries of the prompt "stone"; a pass is gray (channel spread under 25) and mid brightness (70-175).

| Model | Passes |
|---|---|
| Original (`preview/varied.pt`) | 19/24 |
| Pilot (granite, marble, logs) | 9/24 |
| Full run, all minerals | 6/24 |
| Labels fixed, 2,500 steps | 7/24 |
| Plain stone weighted up, 1,500 more steps | 13/24 |

- **The pilot already had this fault.** Its results above did not test "stone", so they missed it.
- **Cause:** `data.py` also trains on "material + category". `blocks.py` used the category "stone" for all new rock, and
  "log" for all four log faces, so "stone" was taught as marble and amethyst, and "oak log" as cut ends.
- **Fixed since:** each face has its own category and rock is "rock". "Oak log" gives bark again in 8 of 8 tries.
- **Not fixed:** the bare word "stone" still drifts too pale in 7 of 24. "Gray stone" passes 24/24, so the picture is
  learned and only the word is still wrong. Lower guidance does not help (10-12 of 24).
- **Lesson for the scoring:** every round must also test everyday blocks that were not redrawn.

**Next, started 2026-12-28 15:01 UTC:** retrain from the original `preview/varied.pt`, which never learned the mistake, with the
corrected labels (6,000 steps). Stripped logs were also captioned "smooth oak wood" and pulled "oak planks" towards
vertical boards, so that wording is gone. "Iron block" has no training texture of its own, so it will stay weak.

*Stopped at step 1,100: the training art itself was too harsh for Minecraft, see round 3. "Iron block" now has training textures.*

## Round 3: everything should look like Minecraft (2026-12-28)

**Goal:** textures fit Minecraft's style even when the block or item is not from Minecraft. Blind judges had already pointed
at this: they preferred professional game textures for style fit in 18 of 20 pairs, while preferring ours for realism.

Medians per texture for blocks, lightness on a 0-100 scale:

| | Minecraft | Our art before | Model output before | Our art now |
|---|---|---|---|---|
| Contrast between neighbours | 6 | 9 | 10 | 6 |
| Light-dark spread | 8 | 12 | 13 | 8 |
| Bright end | 63 | 76 | 77 | 62 |
| Colours | 9 | 7 | always 14 | not re-measured |

- **Training art:** `mcstyle.py` calms our own art to Minecraft's numbers for that kind of block, and draws the harshest mod
  textures less often. It stores overall numbers only, no Minecraft pixels.
- **Finishing:** `post.py` now uses only as many colours as needed (up to 12) and leaves about as many stray pixels as
  Minecraft does. On old model output: colours 14 to 10, stray pixels 34% to 16% (Minecraft 21%). The contrast has to come from training.
- **New subjects:** storage blocks and ores for metals and gems Minecraft does not have, and 335 item icons (books, maps,
  potions, food, plants, magic things).
- **Everyday blocks:** `blocks_basic.py` adds 140 textures for the words people type first. Dirt, sand, gravel, bricks, grass,
  leaves, snow and bookshelves had no example at all, because Minecraft's own art is kept out of training.
- **Iron ore** is now pale tan like Minecraft's, not rusty orange like the real rock.
- **Still thin:** ingots, gears, plates, jewellery and armour. An artist started on them but was stopped by a safety check, and
  nothing from it is used.

**Order**
1. Run `mc1` (started 15:23 UTC): calibrated art and new blocks. "Stone" at step 1,500: 19 of 24, level with the original
   model, and "gray stone" 24 of 24. Stopped near step 1,900 to add the item icons and everyday blocks.
2. Run `mc2` (9,000 steps, started 16:08 UTC) continues from step 1,500 of `mc1` on the full set.
3. "Stone" and everyday blocks again at step 3,000; stop if clearly worse.
4. Same scoring as before, plus things Minecraft does not have. 16 of the new item names are kept out of training for this;
   "cheese wheel" and "slice of blueberry pie" also exist in mods, so those two only test recall.

### Round 3 results (run `mc2`, 9,000 steps)

"Stone" passes 24 of 24 and "gray stone" 24 of 24 (the original model: 19 of 24 for "stone").

Two fresh blind judges rated each texture 1-5 on "would this pass as a Minecraft texture?" without knowing where it came from.
Same 56 prompts for both models, fixed before the finished model was seen; most are for things Minecraft does not have.

| | Original | New | Popular mods | Minecraft |
|---|---|---|---|---|
| Mean rating | 3.02 | **3.31** | 3.54 | 4.56 |
| Rated 4 or 5 | 31% | **43%** | 58% | 94% |
| Rated 1 or 2 | 31% | **17%** | 15% | 2% |
| Recognisable as the prompt | 30/112 | **80/112** | not asked | 28/28 |

Side by side on the same prompt, the judges preferred the new model for style in 83 of 112 pairs and for showing the subject in 85.
Against Minecraft's own texture it lost all 28 pairs. The judges are AI agents, not players.

Medians, model output (same prompts) against Minecraft textures of similar subjects:

| | Colours | Neighbour contrast | Spread | Bright end | Stray pixels |
|---|---|---|---|---|---|
| Blocks: original / new / Minecraft | 14 / 7 / 8 | 8 / 6 / 8 | 11 / 9 / 9 | 68 / 63 / 66 | 39% / 14% / 29% |
| Items: original / new / Minecraft | 14 / 12 / 10 | 16 / 12 / 13 | 19 / 18 / 19 | 84 / 86 / 86 | 54% / 32% / 40% |

**What got worse:** bricks, stone bricks and pink marble lost to the original, and "golden key" comes out nearly blank.
**Still not recognisable:** cooked shrimp, cheese wheel, blueberry muffin, sushi roll, dragon egg, gears, ingots, keys.

## Round 4: bricks and stray colours (2026-12-28)

| Fault | Cause found | Fix |
|---|---|---|
| Bricks turn into stripes | every brick picture had its own joint layout, and the model averaged them | all brick walls share one grid |
| One marble in six is dark green, some bricks black | only 0.17% of practice was on the first drawing steps, which set overall colour. Its "bricks" varied in brightness by 16, the practice bricks by 3 | 10% of practice goes there (`--start`) |
| Dark pictures under plain "marble" | two of its 14 pictures were black and dark gray | only pale ones; other colours keep their own names |
| Layouts learnt too weakly | 15% dropout is heavy for a model this small | 5% |

A higher prompt strength was tried first and made bricks worse. `--fast-cpu` trains about 1.35 times faster on processors with
bfloat16 support. Run `mc3` (11,000 steps, started 19:31 UTC) continues from `mc2`.

### Round 4 results (run `mc3`, 11,000 steps)

"Stone" and "gray stone" still pass 24 of 24. Two fresh blind judges, same 56 prompts, all three models mixed together:

| | Original | Round 3 | Round 4 | Popular mods | Minecraft |
|---|---|---|---|---|---|
| Mean rating | 2.97 | 3.41 | **3.56** | 3.50 | 4.38 |
| Rated 4 or 5 | 28% | 52% | **59%** | 52% | 87% |
| Rated 1 or 2 | 29% | 18% | **12%** | 13% | 6% |

Side by side with round 3, the judges preferred round 4 for style in 68 of 112 pairs (blocks 45 of 64, items 23 of 48, so no
gain on items). It was recognisable in 78 of 112, against 68. Minecraft's own texture still wins 26 of 28 pairs.

**Practised names against new ones.** 25 of the 56 prompts were never in the practice set:

| Mean rating | Original | Round 3 | Round 4 |
|---|---|---|---|
| 14 everyday blocks (practised) | 3.29 | 3.64 | 3.82 |
| 17 other practised names | 2.59 | 3.47 | 3.50 |
| 25 never practised | 3.06 | 3.24 | 3.46 |

On the never-practised names, side by side with round 3, it is a coin flip (26 of 50).

**Correction, found in round 5:** 16 of those 25 names reuse a shape the model did practise in another colour or under a near name
("yellow tulip" for "red tulip"). They went 3.12 / 3.62 / 3.81. The 9 with a new shape went 2.94 / 2.56 / 2.83, so no gain there.

**Fixed:** bricks (both judges gave 5), stone bricks, marble. **Worse than round 3:** iron ore, gravel, "potion bottle filled with green
liquid" comes out blue. **Memorising:** the error on held-back pictures was lowest at step 3,000 (0.152) and rose to 0.170.
Six tries at one prompt now differ about half as much as the original model's. Averaging the step-3,000 and final weights did not help.

## Round 5: more variety, better ore, gravel and cobble (2026-12-28)

| Fault | Cause found | Fix |
|---|---|---|
| Tries look alike, memorising | every practice picture was always shown exactly as drawn | our own seamless natural blocks (rock, ore, earth, leaves, bark, wool) now start at a random offset on every draw |
| Iron ore has big slabs | our practice iron ore did | small flat lumps |
| Gravel and cobblestone look like a maze | our practice art had one flat dark line round every stone | gravel without outlines; cobbles with a lit top left and uneven gaps |

Run `mc4`: 3,000 steps from the end of `mc3`, tested on 40 names that are not in the practice set.

### Round 5 results

"Stone" and "gray stone" pass 24 of 24. Two fresh blind judges on the 40 names, all models mixed together:

| Mean rating (4 or 5) | Original | Round 4 | Round 5 | Minecraft |
|---|---|---|---|---|
| All 40 names | 2.79 (21%) | 3.35 (48%) | 3.41 (48%) | 4.73 (94%) |
| 10 whose drawing was practised under another name | 2.75 | 4.25 | 4.20 | |
| **30 really new** | 2.80 (22%) | 3.05 (33%) | 3.15 (33%) | |

- **Round 5 against round 4** is a tie: style 37 of 80 pairs on the new names, 11 of 28 on everyday blocks. All 28 everyday blocks were
  recognisable, against 25. Both judges preferred the new gravel and iron ore, and both preferred round 4's cobblestone.
- **Variety** rose a little for blocks (everyday 6.6 to 7.2, new names 7.5 to 8.2; original 10.3 and 13.1) and fell for items (5.9 to 5.0).
- **The error on held-back pictures** did not improve (0.172 at the end).
- **What limits it now:** a drawing it has practised comes out near Minecraft quality in any colour (4.2). A really new subject is
  recognisable in 17 of 60 tries. More steps on the same pictures will not fix that. It needs more different shapes to practise on.
- **Testing:** "not in the practice set by name" is too weak a check. Compare outlines and nearest pictures too: 17 of 160 tries on
  these names were near-copies of a practice picture.

### Better copy check (`copycheck.py`)

The old check averaged the difference over the whole square, so empty background counted as a match and moved or recoloured copies
slipped through. The new one looks at drawn pixels only and reports outline (pattern, for full blocks) and colour separately.
On 300 practice pictures copied on purpose, with noise added:

| Caught | Old | New |
|---|---|---|
| Same place | 300 | 299 |
| Moved | 8 | 300 |
| Recoloured | 28 | 264 |

On 199 held-back mod textures it flags 64 (old: 68). The pairs looked at were all the same drawing in another colour or with a small edit.

Counted again with it, on the 40 names of round 5 (160 tries): original 16, round 4 47, round 5 48 copies or recolours. The
earlier 17 for round 5 was too low. 47 of the 48 are from our own art.

**Colour families are not copies.** One shape in many colours is normal: Minecraft does it for glass, wool and carpets. So the check now has
three answers for the same drawing: *copy* (same colours), *same shape in a new colour* (same kind of thing, no warning) and *same drawing as
another thing, recoloured* (warning). "New colour" means the average colour moved by at least 9 on the CIE Lab scale, or by 20 in the part that
changed. Minecraft's own closest siblings measured (gray and black terracotta) are 9.5 apart. In 12 Minecraft families it tells 820 of 822
pairs apart; the two it does not are nearly the same colour (white and light gray dye, spruce and jungle boat). "Same kind" compares the main
word of the two names, so it can be wrong for unusual names.

| 160 tries on the 40 names | Copies | Same shape, new colour | Neither |
|---|---|---|---|
| Original | 9 | 7 | 144 |
| Round 4 | 25 | 22 | 113 |
| Round 5 | 26 | 22 | 112 |

The made-on-purpose copies give the same results as before: 299 of 300 in place, 300 moved, 264 recoloured noticed (253 as a new colour, 11 as
a copy). Of the 199 held-back mod textures, 27 are copies, 35 siblings and 2 recolours of another thing.

### Round 5: the project owner's own rating (human), 29 December 2026

Seven of the 20 new item names were rated acceptable and two were rejected, with reasons. The other 11 were not mentioned, which is not the
same as rejected. No blocks were rated.
Each judge scored one try per name, a different one for each judge, and saw two more tries for "recognisable".

| Name | Owner | Judges, 1-5 | Judges: recognisable? |
|---|---|---|---|
| Purple mushroom | acceptable | 5, 5 | yes, yes |
| Blue candle | acceptable | 5, 5 | yes, yes |
| Bunch of cherries | acceptable | 4, 5 | yes, yes |
| **Jar of pickles** | acceptable | 5, 4 | **no, no** |
| Paper lantern | acceptable | 4, 4 | yes, yes |
| Glass of orange juice | acceptable | 4, 4 | yes, yes |
| Slice of watermelon cake | acceptable | 4, 4 | yes, yes |
| **Bag of flour** | **rejected: too simple** | 5, 5 | yes, yes |
| **Magic scroll with a red seal** | **rejected: not sealed as prompted** | 4, 4 | yes, yes |
| The other 11 | not mentioned | average 2.4, none above 3 | no, except one judge for red mushroom soup |

- **Agree:** all seven accepted names got 4 or 5 from both judges, average 4.4.
- **Disagree:** three names. The judges were too generous twice: they gave the bag of flour top marks and passed the scroll although it has no
  seal. They were stricter once: the pickle jar, which they said does not show pickles.
- **What it means:** of the nine names both judges rated 4 or 5, the owner accepted seven. So a high score is a fair first filter and not
  proof. (Blind test 1 below does not support this for items.) The judges miss two things: details the prompt asks for, and drawings that are too plain. Low scores, blocks and small gaps such as
  3.35 against 3.41 are still unchecked.
- **Why these two failed.** The scroll follows the practised "royal scroll with red rods". Wax seals were only ever practised on letters, and the
  model did not carry one over. Flour was never practised, so it drew our plain seed bag, nearly all in one colour: its colour spread is 5,
  against 15 to 26 for the seven accepted items.
- **Next judging round:** ask two more questions for every picture. Which details named in the prompt are missing? Is it too plain for a
  finished Minecraft texture?
- **Limits:** nine names, and not blind. The results page showed the names, and its caption already said that mushroom, cherries, candle and
  jar work. The blind test that followed is below.

**Added to the app's preview files:** `preview/round5.pt` (`mc4`, 3,000 steps, half precision, 12 MB), at the owner's request.

### Blind test 1: the owner against the AI judges, 29 December 2026

20 textures from rounds 4 and 5, names and scores hidden, same question as the judges had. They were picked to cover the judges' whole range,
so the averages say nothing about how good a round is. Each picture had one judge's score.

| | Same score | Within 1 point | Judges' average | Owner's average |
|---|---|---|---|---|
| All 20 | 7 (3.5 by chance) | 14 (10 by chance) | 3.15 | 2.55 |
| 11 blocks | 5 | 9 | 3.45 | 3.45 |
| 9 items | 2 | 5 | 2.78 | 1.44 |

| The judge gave | The owner gave |
|---|---|
| 1 | 1, 1 |
| 2 | 1, 1, 1, 1, 4 |
| 3 | 1, 1, 3, 3, 4 |
| 4 | 2, 3, 4, 5 |
| 5 | 2, 3, 5, 5 |

- **Low scores hold up:** 6 of the 7 textures a judge gave 1 or 2 got a 1 from the owner. The exception is iron ore (judge 2, owner 4).
- **High scores hold for blocks, not for items.** Of 5 blocks with 4 or 5, the owner gave 4 or 5 to four. Of 3 items with 4 or 5, none: red
  tulip 5 against 2, mithril pickaxe 5 against 3 ("handle too rough"), blue spell book 4 against 2. The judges put items in about the right
  order, but score them more than a point too high.
- **A 3 means nothing much:** the owner's scores for those ran from 1 to 4.
- **Gaps of one point between rounds do not hold up.** Five names were shown from both rounds, one point apart for the same judge. The owner saw
  a difference in one (coral stone, round 5 better: 3 against 5) and scored the other four the same. No pair came out reversed.
- **Edges:** the owner's note on the round 4 coral stone is measurable. Its top row has a contrast of 7 against 20 in the rows inside, so it
  shows as a stripe when tiled. The round 5 one has 16 there.
- **Limits:** 20 textures, one rater, one judge score each. Three items with high scores is very few; test 2 has more.

**How to use the judges from now on:** to throw out failures (1 or 2) and as a guide for blocks. Do not count an item as good on their word
alone; the owner decides those. Treat round averages closer than about half a point as a tie. Next time, show the judges some textures with the
owner's scores first, and ask about plain edges, rough handles, missing details and drawings that are too plain.

### Blind test 2: items only, 29 December 2026

20 items the owner had not rated before, one per name, 16 from round 4 and 4 from round 5. Twelve had a judge score of 4 or 5.

| | Same score | Within 1 point | Judges' average | Owner's average |
|---|---|---|---|---|
| This test, 20 items | 6 (4.4 by chance) | 15 (11 by chance) | 3.55 | 2.95 |
| Items in both tests, 29 | 8 (5 by chance) | 20 (14 by chance) | 3.31 | 2.48 |

| The judge gave (items, both tests) | The owner gave |
|---|---|
| 1 or 2 | 1 every time, 9 of 9 |
| 3 | 1, 1, 1, 4, 5 |
| 4 | 2, 2, 3, 3, 4, 4, 4, 4, 4, 5 |
| 5 | 2, 2, 3, 4, 5 |

- **Low scores are reliable.** Counting blocks too, 10 of the 11 textures a judge gave 1 or 2 got a 1 from the owner.
- **High scores for items are right about half the time:** 8 of 15 got 4 or 5 from the owner. That is better than the 0 of 3 in test 1 suggested, and
  still not enough to pass an item on the judges' word.
- **Tools and weapons are the weak spot.** Of five that the judges rated 4 or 5 (two swords, pickaxe, staff, hammer), the owner accepted only the
  hammer. For other items it was 7 of 10. This split was made after seeing the scores, so it is a lead and not a proof.
- **The handles are why.** The owner's notes on the pickaxe and both swords all name the handle. Compared side by side, Minecraft's wooden handle is made only
  of dark, strong browns, with no separate outline. Our practice swords and pickaxes have a pale tan handle inside a near-black outline: on the
  practice steel pickaxe it is a third brighter and less than half as colourful. Minecraft also makes a sword's guard and end knob from the
  blade's material; ours are gold or tan. The model copied what we gave it. The hammer, which got a 4, has the thin dark brown handle.
- **Subjects come across.** Without seeing names, the owner named the shrimp, crystal, pear, spool, map, jam and cheese.
- **Limits:** 20 items, one rater, one judge score each, picked to have many high judge scores.

**Handles redrawn, 29 December 2026** (practice art only; no training yet, so the model still draws the old ones)

- All 59 practice swords, pickaxes, axes and shovels in `synth2.py`: a handle three pixels wide in dark, strong browns with no separate outline. The
  guard and end knob of a sword are now made of the blade's material. The axe handle is a straight diagonal; it used to bend.
- There was a second cause: `mcstyle.py` pulls all colours of a picture towards their average, which washed the brown out. Handles are now painted after it.
- One staff called "wooden" was pale tan and is brown now. The other staffs and wands, and the tools from mods, already had fitting handles.
- Checked against 2,500 Minecraft and mod items: no tool is too close (highest 0.76, limit 0.80). Five of the old swords were over the limit.

## Round 6: new tool handles (29 December 2026)

Run `mc5`: 4,500 steps from the end of `mc4`, same settings (without `--fast-cpu`, which is slower on this machine). Only the practice tools changed, so a difference in the test can be put down to
them. They count three times as much as before (weight 0.9, was 0.3): otherwise each new tool would be practised about 24 times, against
about 180 times for each old one in the earlier rounds. The owner's scored textures (`--feedback`) are not used in this run, for the same reason.

**Test, fixed before the run is seen:** the same tool prompts and seeds for round 5 and round 6. Measure handle brightness and
colourfulness against Minecraft's, check that "stone" and the everyday blocks have not become worse, and run the copy check. Then a blind
test with the owner, tools and weapons only.

### Round 6 results (29 December 2026)

24 tool prompts, 4 tries each, same seeds. Handle = the lower left corner of pickaxes, axes and shovels, all measured by the same rule.

| Handle | Round 5 | Round 6 | Minecraft |
|---|---|---|---|
| Brightness, practised names | 83 | 62 | 58 |
| Brightness, new materials | 81 | 66 | 58 |
| Colourfulness, practised names | .63 | .69 | .72 |
| Colourfulness, new materials | .53 | .61 | .72 |
| Brown pixels, new materials | 51% | 90% | 100% |

- **Pickaxes, axes and shovels: fixed.** The dark outline round the handle is gone and the handle is brown, also for materials that were never practised.
- **Swords: partly.** Guard and pommel now match the blade, but the grip is still not reliably brown (38% brown pixels, round 5: 30%). A ruby
  sword is red all over, even when the prompt asks for a dark wooden handle.
- **Everyday blocks: no change seen.** "stone" and "gray stone" pass 24 of 24 in both rounds, and 24 everyday and modded blocks look the same.
- **Copies:** 0 of 96 too close to the 2,500 Minecraft and mod items (round 5: 1). Compared with the practice pictures each round learned
  from, 35 of 96 repeat one of our own tool drawings (round 5: 37). All are ours, from `synth2.py`. A tin shovel is nearly the silver one.
- **Ingots: worse.** Silver, iron, tin, steel, copper and mithril ingots now come out as a plate with a hole. In round 5 most were
  lumps of metal, and only gold ingots did this every time. It was already there after 1,500 of the 4,500 steps.
  Likely cause: the practice set has only one plain ingot (netherite scrap), but 31 gold casting moulds from Tinkers' Construct, one named "ingot gold cast",
  and many named after the part they make ("hammer head", "pick head", "tool handle") with no word about a mould. Next round: leave them out.

Until the ingots are fixed, round 5 stays the model in the app.

## Blind test 3: tools and weapons (30 December 2026)

The owner scored ten tools from round 5 and the same ten from round 6: `feedback/blind-3/`.

| | Round 5 | Round 6 |
|---|---|---|
| Average score | 2.4 | 2.6 |
| Pictures scored 4 or 5 | 0 of 10 | 0 of 10 |
| Handle called wrong | 6 of 10 | 3 of 10 |
| Head called wrong, tools other than swords | 7 of 7 | 7 of 7 |

- **No real gain overall.** Eight of the ten tools got the same score in both rounds; tin shovel and ruby sword gained one point.
- **The handle fix did its job, but it was not the only fault.** On tools other than swords, handle complaints fell from 4 of 7 to 1 of 7
  (the copper pickaxe). Two of round 6's three swords still have a bad grip, and the hilt of the third is called wrong.
- **Now the heads:** pickaxe head too rough, lopsided and wonky; shovel head too round; axe "more TerraFirmaCraft than vanilla"; gem on the
  staff too large; hammer head wrong. Sword blades are fine ("good blade", "blade shading looks good").

## Round 7: tool heads on vanilla's outlines, our own ingots (30 December 2026)

**What changed in the practice set**
- **Pickaxe, axe, shovel, sword:** redrawn in `synth2.py` on vanilla's outlines. The owner's rule: "Tools are fine to copy Vanilla's shapes, most mods
  do because it makes the item more identifiable." Shades and colours are ours: at most 4% of a tool's pixels are identical to one of the 2,500
  Minecraft and mod items (limit 30%). `too_close.py --shape-ok` and `synth2.py --check` now judge tools by identical pixels only.
- **Shading:** three head tones close together, then two dark rims (lighter above and left, darker below and right), and guard and end knob
  darker than the blade. Before, our heads were washed out and had one rim tone.
- **Staffs with an orb:** the orb is 5 pixels wide instead of 7.
- **31 casting moulds from Tinkers' Construct left out** (`filter.py`).
- **12 ingots of our own** (`synth2.py`): a bar seen at an angle, as Minecraft and mods draw it, but in our own shape with a stamp on top. None is too close
  to the 2,500 reference items (highest shading match .70, limit .80). Tin and mithril ingots are not drawn, so they show whether it works for new names.
- **Not changed:** hammers. We have no drawing of our own for them.

**Run `mc6`:** 4,500 steps from the end of `mc4` (round 5, because round 6 had learned the moulds more strongly), same settings as round 6.

**Test, fixed before the run is seen:** the same 24 tool prompts and seeds; handle and sword grip against Minecraft's; 12 metal prompts, 6 tries each,
counting the plates with a hole, with a close look at the tin and mithril ingots; "stone" and everyday blocks; copy check. Then a blind test with the owner.

### Round 7 results (30 December 2026)

Training: 4,500 steps in 76 minutes. Validation loss .1646 at step 3,000 and .1690 at the end. The last step is the one tested, as planned.

| | Round 5 | Round 6 | Round 7 |
|---|---|---|---|
| Plate with a hole, 12 metal prompts x 6 | 15 of 72 | 48 of 72 | 0 of 72 |
| Handle brightness, practised names (Minecraft 58) | 83 | 62 | 61 |
| Handle brightness, new materials (Minecraft 58) | 81 | 66 | 66 |
| Brown handle pixels, new materials (Minecraft 100%) | 51% | 90% | 88% |
| Brown pixels in the sword grip (Minecraft 100%) | 30% | 38% | 21% |
| "stone" and "gray stone" pass | 48 of 48 | 48 of 48 | 48 of 48 |
| Tools too close to the 2,500 Minecraft and mod items | 1 of 96 | 0 of 96 | 0 of 96 |
| Tools that repeat one of our own drawings | 37 of 96 | 35 of 96 | 46 of 96 |

- **Tool heads: changed as intended.** Pickaxe, axe, shovel and sword now have vanilla's outline, also in materials that were never practised.
  Tools are judged by identical pixels (at most 4%, limit 30%); by the old rule, which also counts shape, 49 of 96 would be too close.
- **Ingots: fixed for metals.** Silver, iron, gold, copper, steel, tin and mithril: 42 of 42 are a bar. None of 66 ingot tries is too close to a
  Minecraft or mod item (highest shading match .72, limit .80).
- **New ingot names: partly.** Mithril and zinc work and were never drawn. Tin works but looks almost like our steel ingot. "Adamantine ingot" is
  a shapeless lump, "ruby ingot" looks more like a gem. "Silver bar" is still mostly a scrap, and "silver ring" a blue lump: only the word
  "ingot" was learned.
- **Gold nugget: fixed too**, a small lump instead of a plate with a hole.
- **Less variety.** The tries of one prompt look nearly the same, and ingots repeat our 12 drawings almost pixel for pixel. All of them are ours.
- **Sword grip: worse.** Less brown than before, and a ruby sword is still red all over, even when the prompt asks for a dark wooden handle.
- **Everyday blocks and items: no change seen** in 24 blocks and 18 items other than tools, staff and ingots.
- **Still not right in any round:** hammer, hoe, sickle, spear, rake, gear, key, muffin, telescope, robot arm.

Whether round 7 replaces round 5 in the app depends on blind test 4 (`feedback/blind-4/`).

## Blind test 4: tools and ingots (31 December 2026)

The owner scored seven tools and three ingots from round 5 and the same ten from round 7, new seed, always the first try: `feedback/blind-4/`.

| | Round 5 | Round 7 |
|---|---|---|
| Average score, all ten | 3.2 | 4.4 |
| Average, seven tools | 3.6 | 4.6 |
| Average, three ingots | 2.3 | 4.0 |
| Pictures scored 4 or 5 | 5 of 10 | 9 of 10 |
| Handle or hilt called wrong | 5 of 7 tools | 1 of 7 tools |
| Head or blade called wrong | 1 of 7 tools | 0 of 7 tools |

- **Round 7 is better** on 8 of the 10 prompts. Five of its seven tools got a 5: both pickaxes, the axe, the shovel and the emerald sword.
- **Worse: ruby sword with a dark wooden handle**, 4 in round 5 and 3 in round 7. That is the red grip that the measurements showed too.
- **Gold ingot: round 5's score does not count.** It got a 5, but the owner recognised it as "direct copy of Tinker's Construct mold", and it is:
  same outline 100%, same colours 82%, same pattern 98%. Without that prompt the averages are 3.0 and 4.4.
- **All three round 7 ingots are a 4 with "Odd shape".** Our own ingot shape is recognisable, but not the one Minecraft players know.
- **How far to trust it:** one judge, ten pictures a round, and the owner knew the tools had been redrawn. Round 5's tools also scored higher than in
  blind test 3 (3.6 here, 2.4 there), with another seed and partly other prompts, so compare rounds only within one test.

**Copy check fixed.** When the moulds were taken out of the practice list, the copy check stopped knowing them, so it no longer warned about that gold
ingot. The 31 moulds are now in `data/retired.jsonl`, which `copycheck.py` and `restore.py` also read. The check calls the gold ingot a copy again.

**In the app:** `preview/round7.pt` (`mc6`, 4,500 steps, half precision, 12 MB) is now the first choice. Round 5 stays in the list.

**Next:** round 8, below.

## Round 8: one stick handle, more colours, hammers (31 December 2026)

**What changed in the practice set**
- **One handle for every tool:** Minecraft's stick, same shape and the same four browns. The owner's rule: "Unless a handle is using a different material
  than sticks, its fine to use the same shape handle, and same color." Before, we had three sets of browns, and the sword grip sat one pixel too high.
- **13 more tool materials**, 28 in all, above all reds and pinks (garnet, redstone, spinel, carnelian, rose quartz). Not one of the 15 old ones was red,
  the likely reason that a ruby sword comes out with a red grip.
- **Hammers:** 27 drawings of our own, a block-shaped head on the same stick. "Steel hammer" is left out, to test a new name.
- **Captions name the handle** ("garnet sword with a wooden handle").
- 138 tools instead of 59. None is too close to the 2,500 reference items: at most 7% identical pixels, limit 30%. The four stick browns no longer
  count in that check (`too_close.py --shape-ok`, `synth2.py --check`), because the owner allows them.
- **Not changed:** ingots. All three got "Odd shape" in blind test 4. The owner's rule about vanilla's shapes is about tools, so ingots wait for an answer.

**Run `mc7`:** 3,000 steps from the end of round 7, same settings. Shorter than round 7, because more practice also makes the tries of one prompt more alike.

**Test, fixed before the run is seen:** the same 24 tool prompts and seeds as rounds 5 to 7; handle and sword grip against Minecraft's; "steel hammer" by eye,
4 tries; 12 metal prompts, 6 tries each; "stone" and everyday blocks; copy check. Round 8 replaces round 7 in the app only if the sword grips are
browner, nothing else in this list got worse, and the owner prefers it in a blind test.

### Round 8 results (31 December 2026)

3,000 steps in 49 minutes. All numbers here are what the model itself draws, before the handle step below.

| | Round 7 | Round 8 | Minecraft |
|---|---|---|---|
| Brown pixels in the sword grip | 21% | 52% | 100% |
| Colour distance of the handle to a stick (0 = the same), 16 tools | 16.2 | 11.6 | 0 |
| Handle pixels that lean to olive green, 16 tools | 8% | 19% | 0% |
| "Steel hammer" looks like a hammer, 4 tries | 0 | 4 | |
| Ingots that are a bar, 7 metals x 6 | 42 | 42 | |
| Plates with a hole, 12 metal prompts x 6 | 0 | 0 | |
| "stone" and "gray stone" pass | 48 of 48 | 48 of 48 | |
| Tools too close to the 2,500 Minecraft and mod items | 0 of 96 | 0 of 96 | |
| Tools that repeat one of our own drawings | 46 of 96 | 64 of 96 | |

- **Better:** sword grips, also on red swords, and hammers. Steel hammers were never drawn, so the shape carries over to a new material.
- **Worse:** handles lean to olive more often, "silver bar" breaks up into scraps, a lapis shovel lost its blue, and more tools repeat a practice drawing.
  So the condition "nothing else got worse" is not fully met. The blind test decides, with these losses in mind.
- **No change seen:** everyday blocks, and items other than tools and metal.
- **Still not right:** hoe, sickle, spear, rake, gear, key, muffin, telescope, robot arm.

**Exact stick handles (`handle.py`).** The model tints a handle a little towards the colour of the tool, and more practice only changes the tint. Every stick
handle is the same, so the program now sets those pixels itself, as it does for buckets: only if the picture has at least 90% of the outline of one of our
tools, and not if the prompt names another handle ("with a bone handle"), asks for a fixed number of colours, or allows only chosen colours. Tried on every
practice item: it changes our 138 tools and one other sword with the same outline. It works with round 7 too, except on its swords, which have the old grip.

Whether round 8 replaces round 7 in the app depends on blind test 5 (`feedback/blind-5/`).

## Blind test 5: tools and hammers (31 December 2026)

Eight tools from round 7, as the app was, and the same eight from round 8 with the exact stick handle. New seed, always the first try: `feedback/blind-5/`.

| | Round 7 | Round 8 with exact handles |
|---|---|---|
| Average score, all eight | 4.25 | 5.0 |
| Average without the two hammers | 4.8 | 5.0 |
| Handle or hilt called wrong | 3 of 8 | 0 of 8 |
| Handle called off center | 0 of 8 | 2 of 8 (both hammers) |

- **Round 8 is in the app now** (`preview/round8.pt`, `mc7`, 3,000 steps). It is better on three tools (both hammers, the ruby sword) and equal on five. The
  condition "nothing else got worse" was not fully met ("silver bar", lapis shovel, more repeats); the owner knew that before scoring.
- **Most of the gain is the hammers.** On the other six the rounds are close: 4.8 and 5.0.
- **Hammer handle fixed.** It met the head half a pixel off the middle, because our practice drawing did. The drawing is centered now, and `handle.py`
  centers the handle on hammers from round 8 too: it now also replaces a handle that sits one pixel off. No new training was needed.
- **How far to trust it:** one judge, eight pictures a round, almost all at the top of the scale, and the owner had seen the practice hammers. Tools of these
  five kinds are good enough now; a further test of them would tell little.

**Next:** round 9, below.

## Round 9: ingots on vanilla's outline, hoes, spears and sickles (31 December 2026)

**What changed in the practice set**
- **Ingots redrawn on vanilla's outline.** Asked whether ingots may copy vanilla's shape, the owner said: "They may, most modded ingots do." The stamp on top is
  gone. Light, shades and colors are ours. 22 metals and gems instead of 12, and each is also called a "bar", because "silver bar" came out as scraps.
- **Hoes, spears and sickles:** 27 of each. The hoe has vanilla's outline, spear and sickle are our own shapes. All on the same stick handle.
- **Hammers** with the centered handle.
- 241 tools and ingots in all. None is too close to the 2,500 reference items: at most 7% identical pixels, limit 30%. Ingots are now judged like tools,
  by identical pixels only (`too_close.py --shape-ok`, `synth2.py --check`).
- **Never drawn, to test new names:** stone hoe, iron spear, copper sickle, tin ingot, mithril ingot, besides the earlier ones (ruby sword, copper pickaxe, steel hammer).

**Run `mc8`:** 3,000 steps from the end of round 8, same settings.

**Test, fixed before the run is seen:** the same 24 tool prompts and seeds; stone hoe, iron spear and copper sickle by eye, 4 tries each; 12 metal prompts, 6 tries
each, with a close look at the outline of tin, mithril and silver bar, and at "adamantine ingot" and "ruby ingot"; "stone" and everyday blocks; copy check. Then a
blind test with the owner against round 8: ingots and the three new tools.

**Result (3,000 steps, 50 minutes; val .173 at the end, .168 at step 1,500, other practice pictures than in round 8, so not comparable)**

| Fixed test | Round 8 | Round 9 |
|---|---|---|
| Ingots with exactly vanilla's outline, 11 prompts of 6 tries | not the aim | 59 of 66; "adamantine ingot" 0 of 6, one "ruby ingot" 4 pixels off |
| "silver bar" | scraps | 6 of 6 are ingots |
| "ruby ingot" | gem-like in round 7, not retested in round 8 | 6 of 6 are ingots |
| Outline of "iron spear" against our drawing | 73 to 76% | 100% |
| Outline of "stone hoe" | 59 to 65% | 100% |
| Outline of "copper sickle" | a round lump, about 30% | 87 to 95% |
| Color of the stick on 12 tools, mean distance from the browns we drew | 10.5 | 9.3 |
| "stone" and "gray stone", right color | 48 of 48 | 48 of 48 |
| Too close to a reference item | 0 of 96 | 0 of 162 |
| Tools that repeat one of our own drawings | 64 of 96 | 81 of 96 |

Tin and mithril ingots, never practised, come out right in shape and color. Tools and everyday blocks look as before. The spear,
hoe, sickle and stick rows are measured without the exact-handle step (`handle.py`), in both rounds: the app adds that step to either one.

**Not right yet**
- **Colors of the new tools in materials they never practised:** the stone hoe is tan (about 201, 169, 116) instead of gray, the copper sickle more pink than copper,
  the iron spear a little yellow. Seven other stone tools are in the practice set, all gray, so the model did not carry that color over to a new shape.
- "adamantine ingot" is still a lump: the word is too rare.
- Slightly worse: "silver spoon" is a lump now, "cheese wheel" shows fewer cut wheels. "ruby block" gave stripes in 2 of 4.
- Unchanged: key, gear, muffin, telescope, robot arm, rake.

Whether round 9 replaces round 8 in the app depends on blind test 6 (`feedback/blind-6/`).

## Blind test 6: ingots, spear, sickle and hoes (31 December 2026)

Four ingots and four tools from round 8, and the same eight from round 9, both with the exact stick handle. New seed, always the first try: `feedback/blind-6/`.

| Owner's average | Round 8 | Round 9 |
|---|---|---|
| All 8 | 3.75 | **4.6** |
| 4 ingots | 5.0 | 5.0 |
| 4 tools | 2.5 | **4.25** |

| Name | Round 8 | Round 9 | |
|---|---|---|---|
| gold, copper, mithril and zinc ingot | 5, 5, 5, 5 | 5, 5, 5, 5 | tie |
| stone hoe | 3 | 5 | round 9 |
| emerald hoe | 3 ("Can't tell what it is") | 5 | round 9 |
| copper sickle | 1 ("Can't tell what it is") | 3 ("Very long sickle?") | round 9 |
| iron spear | 3 ("Spear?") | 4 ("Spear?") | one point, counted as a tie |

- **Round 9 wins:** better by two points on three of eight names, five ties, none lost. Expected for hoes and sickles, which round 8 had never practised.
- **Ingots are done:** both outlines get full marks. The only ingot note, "Odd shape", went to a round 8 one.
- **Still off:** both spears made the owner doubt that it is a spear, so our drawing of the head is the fault. The sickle's blade is too long. Both need redrawing.
- **What the test does not show:** the owner sees no names. The round 9 stone hoe got a 5 although it is tan and not gray.
- **No AI judges:** only blind tests 1 and 2 had judge scores to compare with. There they were too generous for tools, so they add little here.
- **How far to trust it:** one person, eight pictures a round, and the owner had seen the practice drawings.

**Blocks, checked by eye** (20 names, 6 tries each, new seed 2707, rounds 5, 8 and 9 with the same words and seeds): rounds 8 and 9 look the same, except that round 9 drew
diagonal stripes on 3 of 18 gem blocks (ruby, emerald, sapphire; the same try each time) and round 8 on none. Round 5 draws "blue glass" as planks or stripes, rounds 8 and 9 as glass.
The owner has not blind tested blocks since round 5.

**Decision:** "Round 9 for items", said the owner, so the app now uses round 9 for items and round 8 for blocks (`PAIR` in `app.py`, `python app.py preview`).

## Round 10: armor and crafting ingredients (31 December 2026)

Asked for by the owner: "Now we need to try armor and crafting ingredients, like sticks, individual bricks, etc." Round 9 fails nearly all of these: a helmet is a gem, a
chestplate a block, a stick a flower stem, a brick a wall. The practice set had no armor, stick, single brick or gear of ours.

**New practice art (`crafting.py`, 340 pictures, 25 shapes, all hand placed)**
- **Armor:** helmet, chestplate, leggings and boots in 28 metals and gems, the same four in chainmail, and cap, tunic, pants and boots in 8 leathers.
- **Ingredients:** stick (10), single brick (10), nugget (19), gear (23), plate (21), rod (16), dust (21), wire (8), string (5), leather (8), paper (4), coal and other fuel (4),
  flint (4), soft balls (7), shards (13), raw ore (10), circuit board (4).
- **Outlines are our own.** The owner has allowed vanilla's outlines for tools and ingots only, so these are held to the strict check, shape included. 339 of 340 pass (closest 0.77,
  limit 0.80; at most 5% identical pixels). The exception is "stick", which uses the four browns of Minecraft's stick, as the owner allowed for handles; without those it shares no pixel.
- **Minecraft style check (`mcstyle.fit`, 1.25 is as calm as a typical Minecraft texture):** averages 0.8 to 1.25 per shape. Wire and string first scored 0.2 and were redrawn calmer.
- **Never drawn, to test new names:** ruby helmet, copper and emerald chestplate, mithril leggings, cobalt and tin boots, blue brick, tin and lead nugget, copper gear, copper plate,
  copper rod, copper wire, ruby and tin dust, quartz shard.
- Tools and ingots are not touched in this round. The spear's head and the sickle's blade still need redrawing.

**Run `mc9`:** 4,000 steps from the end of round 9, same settings. More steps than before, because there are 25 new shapes instead of 3.

**Test, fixed before the run is seen**
- 42 armor and ingredient prompts (11 of them never practised), 4 tries each, against round 9: is it the right thing, in the right color?
- To see that nothing is lost: the 24 tool prompts, the 11 ingot prompts, everyday items and blocks, "stone".
- Copy check as before.
- Then a blind test for the owner: 20 pictures, 16 names from round 10 (half never practised) and 4 of them from round 9 too, first try only.

**Result (4,000 steps, 75 minutes; val .169 at the end, with other practice pictures than round 9, so not comparable)**

| Fixed test | Round 9 | Round 10 |
|---|---|---|
| Outline within 95% of our drawing, 29 practised prompts of 4 tries | 0 of 116 | 112 of 116; the other four are "sulfur dust" |
| The same for 11 prompts in materials we never drew for that item | 0 of 44 | 44 of 44 |
| Ingots with exactly vanilla's outline, 11 prompts of 6 tries | 59 of 66 | 60 of 66; "adamantine ingot" still 0 of 6 |
| "stone" and "gray stone", right color | 48 of 48 | 48 of 48 |
| Diagonal stripes on gem blocks | 3 of 18 | 0 of 18 |
| Too close to a reference item: armor and ingredients (shape counts) | not checked | 0 of 168 |
| Too close to a reference item: tools and ingots (identical pixels only) | 0 of 162 | 0 of 162 |

- **New materials work:** ruby helmet, copper chestplate, mithril leggings, cobalt boots, blue brick and copper gear have the right shape and color, by eye, without a practice picture.
- **Tools, blocks and everyday items look as before,** by eye. "lapis shovel" is bluer and "bronze gear" is a gear now. One of four "steel sword" tries has an odd orange grip.
- **Little variety:** four tries of one name are nearly the same picture, and nearly the same as our drawing. The model has one shape per thing, because we drew one shape per thing.

**Two names copy a mod's picture.** The strict check above compares with vanilla and the reference mods, not with the practice set. Against the practice set, "copper
wire" (4 of 4 tries) is Create: New Age's wire spool, and "sulfur dust" is Mekanism's dust (2 of 4 count as copies, the other two are close to it too). Both mods
allow reuse with credit and both are in `data/CREDITS.md`, but the model should not hand out others' pictures as new ones. Round 9 already did this with both names,
4 of 4 tries each. The app marks such pictures as copies. The cause: "copper wire" has only that one item picture to learn from, and "sulfur dust" has two,
Mekanism's and ours. "copper wire" was left undrawn on purpose, which was a poor pick for a held-back name. To do: draw our own and take those two out of practice.

**Still wrong:** adamantine ingot, stone hoe (tan), copper sickle (pinkish), spear head, key, muffin, wizard hat, telescope, robot arm, rake.

Whether round 10 replaces round 9 for items depends on blind test 7, below. Until then the app stays as it is.

## Blind test 7: armor and crafting ingredients (31 December 2026)

16 names from round 10, half of them in materials never practised for that item, and four of those names from round 9 too. New seed, always the first try: `feedback/blind-7/`.

| Owner's average | Round 9 | Round 10 |
|---|---|---|
| The four names in both rounds | 2.5 | **4.25** |
| All 16 | not tested | 3.94 |
| 7 armor pieces | not tested | 4.14 |
| 9 ingredients | not tested | 3.78 |

| Score | Round 10 |
|---|---|
| 5 | gold leggings, mithril leggings ("Odd shape"), leather cap, stick, iron plate, silver nugget, copper gear |
| 4 | ruby helmet, copper chestplate ("Odd shape") |
| 3 | iron chestplate and cobalt boots ("Odd shape"), brick and blue brick ("Rough edges"), ruby dust ("Odd shape", "Can't tell what it is"), quartz shard ("Can't tell what it is") |
| 2 | string ("Odd shape") |

- **Round 10 against round 9:** better by two points or more on two of four names (stick 5 to 3, copper gear 5 to 1), two ties (ruby helmet 4 to 3, brick 3 to 3). The owner
  could not tell what any of the four round 9 pictures was, and could tell all four from round 10.
- **New materials are not the problem.** Drawn with the same outline, practised and new materials score alike: leggings 5 and 5, bricks 3 and 3, chestplates 3 and 4, helmets 5 and 4.
  The score follows our drawing of the shape, so the next round needs better drawings, not more training on these.
- **What the notes point to.** "Odd shape" is on 6 of the 16. Next to Minecraft's own icons (compared in the scratchpad only), ours differ like this:

| Item | Ours | Minecraft's |
|---|---|---|
| Boots | 13 rows high, one boot taller than the other | 10 rows, both the same |
| Chestplate | a T-shirt with hanging sleeves and a belt | broad shoulders, short sleeves, narrowing to the waist, no belt |
| Brick | seen straight on, speckled top | tilted, plain faces |
| String | thick closed loops, 123 pixels | a thin loose thread, 75 pixels |
| Dust | a flat-bottomed triangle, like a tent | a round heap |
| Shard | a smooth leaf | straight edges and a blunt, broken end |
| Colors per picture | 10 to 12 (our drawings have 4 to 7; the rest is added when a picture is generated) | 3 to 9 |

- **How far to trust it:** one person, one picture per name, and the owner had seen some of the practice drawings. "Rough edges" on the bricks is read here as the speckled top; that is a guess.
  Coal, flint, leather, paper, wire, rods and circuit boards were not in the test.

**Owner's answer on shapes** (passed on from another chat): armor and ingredients may use vanilla's shapes, and new shapes are allowed for unique armors.

**Proposed for round 11, not started:**
1. Redraw boots, chestplate, leggings, brick, string and dust on vanilla's outlines, with our own colors and shading, plainer (about 7 colors), and a shard with straight edges.
2. Keep helmet, leather cap, plate, nugget, stick and gear as they are.
3. A few unique armor sets with outlines of their own.
4. Our own copper wire and sulfur dust in place of the two mod pictures. Still open from before: the spear's head, a shorter sickle, a gray stone hoe.

**Decision (1 January 2027):** asked whether to switch the app to round 10 for items and to start the redrawing, the owner said "Do both". The app now uses round 10 for items and
round 8 for blocks (`PAIR` in `app.py`, `python app.py preview`).

## Round 11: redrawn armor and ingredients (1 January 2027)

**Training started on the owner's word ("Train round 11").** The drawings are all in `crafting.py`, 379 pictures now: 163 redrawn, 39 new, 177 as before.

- **Redrawn on vanilla's outlines:** chestplate, leggings, boots, leather tunic, pants and boots, brick, string, dust and shard. Exactly vanilla's outline, with our own shading and colors.
- **Unique armor, outlines of our own:** dragon scale (horned helmet, spiked chestplate, leggings, clawed boots, 5 colors), knight helmet with a plume (4), horned helmet (4),
  wizard hat and robe (5 colors each). "wizard hat" has failed in every round so far.
- **Kept:** helmet, leather cap, plate, nugget, stick, gear and the ingredients that were not in blind test 7.
- **Mod pictures the model copies:** six taken out of practice and moved to `data/retired.jsonl`, so the app's copy check still knows them. Copper wire (an item and a block, Create: New Age) and
  sulfur dust (Mekanism), as agreed with the owner. Also raw lead, which round 10 copied in 5 of 6 tries, and uranium nugget and raw uranium, which lean on Mekanism's. Our own drawings of all
  five items are in the set.
- **Copy check:** 0 of 379 too close to the reference items by identical pixels (shape allowed). Against the 1,632 mod items in the practice files, no picture shares more than 2% of its
  pixels, except the plain stick (35%, the four allowed stick browns).
- **Minecraft style check:** vanilla's own string scores 0.2 and its iron boots 0.56, so a low score on thin shapes is normal. Ours average 0.5 and 0.7 now. In round 10 the string was made
  calmer until it scored well, which is part of why it looked wrong.
- **Weight:** the 379 pictures have 402 of 6,730 in all, against 376 before. No other practice picture changed.
- **Not in this round:** the spear's head, the shorter sickle and the gray stone hoe. The app's handle step (`handle.py`) uses the spear and sickle templates, so they have to change together with a
  new model.
- **Colors:** the drawings were already plain. The extra colors come from the last step (`post.py`, `auto`, up to 12 colors). Fewer colors there is worth a separate test; it needs no training.

**Run `mc10`:** 3,000 steps from the end of round 10, same settings, in the cloud.

**Test, fixed beforehand**
- The same 42 armor and ingredient prompts as in round 10, plus 8 unique armor prompts: dragon scale helmet, purple dragon scale chestplate (never drawn), dragon scale boots, knight helmet, copper knight helmet
  (never drawn), horned iron helmet, wizard hat, white wizard robe (never drawn). 4 tries each.
- Do the redrawn shapes have the new outlines, or does the model mix old and new?
- Copper wire, sulfur dust, raw lead, raw uranium and uranium nugget: no more mod pictures.
- Nothing lost: 24 tool prompts, 11 ingot prompts, everyday items, blocks, "stone". Copy check as before.
- Then a blind test for the owner, names and seed (2909) chosen before the run ended: gold chestplate, tin boots, brick, string, redstone dust and amethyst shard from rounds 10 and 11, and from
  round 11 only dragon scale helmet, purple dragon scale chestplate, knight helmet, horned iron helmet, wizard hat, white wizard robe, copper wire and blue brick. First try only, 20 pictures.

**Result (3,000 steps, 48 minutes; val .167 at the end, with other practice pictures than round 10, so not comparable)**

| Fixed test | Round 10 | Round 11 |
|---|---|---|
| Redrawn shapes with at least 95% of the new outline, 19 prompts of 4 tries; and copper wire | not the aim | 73 of 76; 4 of 4 |
| Shapes that were kept, 22 prompts | 88 of 88 | 86 of 88 |
| Unique armor, 8 prompts | none | 30 of 32 |
| Mod pictures given out as copies for copper wire, sulfur dust, raw lead, raw uranium and uranium nugget, 6 tries each | 12 of 30 | 0 of 30 |
| Ingots with exactly vanilla's outline, 11 prompts of 6 tries | 60 of 66 | 60 of 66; "adamantine ingot" still 0 of 6 |
| "stone" and "gray stone", right color | 48 of 48 | 48 of 48 |
| Too close to a reference item, identical pixels only: armor and ingredients, tools, ingots | 0 of 362 | 0 of 362 |

- **The old shapes are gone.** No try mixes the old and the new outline of boots, chestplates, leggings, bricks, string or shards.
- **Tools, ingots and blocks look as before,** by eye.
- **Misses:** one "ruby dust" in four is a shard, "copper knight helmet" (never drawn) has its plume in only two of four, and two of four "tin nugget" tries are another shape.
- **Slightly worse:** two of six "cooked shrimp" are gray and look raw.
- **A new copy:** "tin dust" now comes out as Mekanism's picture in 5 of 6 tries, which round 10 did not do. We never drew it, to test new names. "lead nugget" still leans on Mekanism's. Both need our own drawing
  next time: a name that has a mod picture is a poor pick for holding back. Until then the app's copy check marks them.
- **Still wrong:** adamantine ingot, stone hoe, copper sickle, spear head, key, muffin, telescope, robot arm, rake.

Blind test 8 is in `feedback/blind-8/`. The app stays on round 10 for items and round 8 for blocks until the owner decides.

## Blind test 8: redrawn armor and ingredients (1 January 2027)

14 names from round 11, six of them from round 10 too. New seed, always the first try: `feedback/blind-8/`.

| Owner's average | Round 10 | Round 11 |
|---|---|---|
| The six names in both rounds | 3.67 | **4.67** |
| All 14 | not tested | 4.36 |
| 6 unique armor pieces | not tested | 4.17 |

| Name | Round 10 | Round 11 |
|---|---|---|
| string | 2 ("Can't tell what it is") | 5 |
| brick | 4 ("Colours off") | 5 |
| amethyst shard | 4 | 5 |
| redstone dust | 3 | 4 ("Too busy") |
| gold chestplate | 4 | 4 ("Too busy") |
| tin boots | 5 | 5 |

| Score | Round 11 only |
|---|---|
| 5 | wizard hat ("Too busy"), dragon scale helmet ("Too busy"), blue brick |
| 4 | horned iron helmet ("Nose guard colors off a bit"), knight helmet ("Too busy"), purple dragon scale chestplate ("Too busy") |
| 3 | white wizard robe ("Too busy"), copper wire |

- **Round 11 is better:** higher on four of six names, the same on two, lower on none. Only string is ahead by two points; a one-point gap counts as a tie in these tests.
- **The redrawing worked for brick, string and shard:** all at 5, with no notes. Nothing from round 11 was marked "Can't tell what it is" or "Odd shape".
- **Boots and chestplates gained nothing here.** Round 10's tin boots also got a 5, although its cobalt boots, the same shape, got a 3 in blind test 7. So one score can be off by about two points.
- **"Too busy" is on 7 of 14,** and on none of the six from round 10. Five of the seven are unique armor, whose drawings have more parts: horns, scales, slits, trim. The other two are the gold chestplate
  and the redstone dust, which is speckled on purpose. So our drawings have too much detail for 16 pixels.
- **The last step adds to it, but to every picture.** In the ten drawn names, neighbouring pixels differ in 60% of places in our drawings and in 69% in the generated pictures, noted or not. Cutting the noted
  pictures to 8 colors brings them from 71% to 64%. That needs no training, but it is not tried in the app, and it would not fix the drawings.
- **Colors:** the "Colours off" on a brick is round 10's. In round 11 the whole horned iron helmet came out cream instead of gray, as if the horns' bone color had spread. The owner saw it on the nose guard.
- **Copper wire (3, no note):** our block of wire reads like a crate. It needs a real coil.
- **How far to trust it:** one person, one picture per name, and the owner had seen the practice drawings.

**Proposed for round 12, not started:**
1. Plainer dragon scale, knight helmet and wizard robe, a plainer chestplate, and dust with fewer speckles.
2. Copper wire as a coil. Our own tin dust and lead nugget, so that the model stops copying Mekanism's.
3. More iron and steel pieces with horns or trim, so that gray metal stays gray.
4. Without training: at most 8 colors for items in `post.py`, compared side by side first.

**Decision:** "Use round 11 for items", said the owner. The app now uses round 11 for items and round 8 for blocks (`PAIR` in `app.py`, `python app.py preview`).

## Round 12: plainer armor, a real coil, gray metal (1 January 2027)

**Drawings done on the owner's word ("Start round 12 drawings"). Training has not started.** They are all in `crafting.py`, 415 pictures now: 88 redrawn, 36 new, 291 as before.

How often neighbouring pixels differ in color, in our drawings. Vanilla's iron, gold and diamond chestplates have 50%, its helmets 57% on average, its dusts 79%.

| Redrawn | Round 11 | Round 12 | What changed |
|---|---|---|---|
| chestplate (29) | 54% | 43% | bigger areas of one color |
| dragon scale helmet (5) | 59% | 52% | no scattered scales |
| dragon scale chestplate (5) | 72% | 56% | belly plates in place of scales |
| dragon scale leggings (5) | 62% | 56% | fewer scales |
| dragon scale boots (5) | 69% | 61% | fewer scales |
| knight helmet (4) | 53% | 48% | one visor slit, plume in two colors |
| wizard robe (5) | 64% | 49% | straight folds, no belt |
| dust (21) | 73% | 62% | fewer speckles; calmer than vanilla's on purpose, because of the "Too busy" note |
| wire (9) | 62% | 66% | a round coil with a hole, in place of a block. A new shape, not a calmer one |

- **New:** tin dust and lead nugget; horned tungsten and titanium helmets; iron and steel armor with gold, copper, blue or red trim (32 pictures), so that gray metal stays gray beside a second color.
- **Mod pictures taken out of practice:** Mekanism's tin dust and lead nugget, moved to `data/retired.jsonl`. The app's copy check still knows them.
- **Copy check:** at most 6% identical pixels against the reference icons, and 2% against the 1,632 mod items in the practice files. The plain stick is the exception (35%, the four allowed stick browns).
  The chestplate and dust keep vanilla's outline, as allowed.
- **Weight:** our 415 pictures have 421 of 6,318, against 386 of 6,284 before. No other practice picture changed.
- **Not drawn yet:** spear head, shorter sickle, gray stone hoe (they change together with the app's handle step).

### Symmetry (added before training)

The owner on the drawings above: "The helmet trims are off-center, can we weigh the model more to use symmetry, radial symmetry, and other points. It should learn where asymmetry and symmetry are best-used."

- **Off center, fixed:** the trim on the helmets, and the middle line of the plain helmet, leather cap and leather pants. All outlines were even already; only these markings were one pixel off.
- **Where round 11 stands:** shapes we drew come out even every time (armor, gears: 100% outline match). Things it never saw do not: crown 74%, heart 79%, clay vase 71%, blue butterfly 55%, clock 59%, snowflake 69%.
  Only 89 of about 2,650 practice items were round, and 23 of those were our gears.
- **New drawings:** `shapes.py`, 97 pictures. Mirrored, round, and even shapes with one uneven part where that is right (clock hands, compass needle, pizza toppings, key teeth). None is close to a reference or mod picture.
- **Words:** each item is measured (`symmetry.py`), and a caption says what it is: left and right match, round, along its diagonal, or uneven. A prompt can use the words too.
- **Score:** `train.py --symmetry`. The part of the error that differs between a pixel and its partner on the other side counts more. It is zero for a perfect picture, uneven details included, so nothing is forced to be even.
  Uneven items are left alone. Items only, because a block fills its whole square.

**Trial, rule fixed beforehand:** two runs of 700 steps from the end of round 11, same pictures and words, one with the score (3) and one without. The score stays if names and shapes that were never drawn get more even,
uneven things stay uneven, and nothing else gets worse. Then the full run `mc11`: 3,000 steps from the end of round 11.

**Blind test 9, fixed beforehand:** seed 3107, first try only, 20 pictures. Rounds 11 and 12: ruby helmet, knight helmet, horned iron helmet, dragon scale chestplate, copper wire, redstone dust. Round 12 only: gold trimmed
iron helmet, gold crown, brass bell, silver coin, snowflake, clock, iron key, clay vase (bell and coin never drawn in these metals, vase never drawn at all).

**Trial result:** the score stays. Same pictures and starting noise, with the score against without it: outlines of shapes never drawn +2.5 points (95% range +1.0 to +4.2), names never drawn +1.4 (+0.3 to +2.7), their markings
+4 to +5. Round shapes never drawn: no clear change. Uneven things: unchanged. Error on unseen art 0.1646 against 0.1658.

**Run `mc11` (3,000 steps, 44 minutes):** the new shapes work, but three things got worse or stayed wrong, seen in the fixed tests and before looking at any blind test picture:
- "iron helmet" got a trim nobody asked for: eight trimmed iron and steel helmets were drawn against one plain one of each metal. Plain iron and steel armor now has 8 times the practice of one trimmed piece.
- "copper sickle" became a red blob (fine in round 11). All sickles get twice the practice. Copper stays undrawn, as a test.
- "golden key" and most "iron key" tries failed. The style check scores thin shapes low (0.2), which also cut the key's practice to a fifth. Made up for with a higher weight. Gold things now also have a "golden ..." caption.

**Finishing run `mc12`:** 1,200 steps from the end of `mc11`, learning rate 2e-4, same score. This was not in the plan above; the blind test names and seed stay as they were.

**Result of round 12 (`mc12`, after the finishing run)**

| Fixed test | Round 11 | Round 12 |
|---|---|---|
| Outline match, mirrored things drawn now (crown, heart, skull ...) | 87% | 99% |
| Outline match, round things drawn now (coin, clock, donut ...) | 79% | 98% |
| Outline match, known shapes in a material never drawn (brass bell, blue butterfly ...) | 88% | 98% |
| Outline match, mirrored shapes never drawn (vase, trophy cup, turtle shell, lantern) | 81% | 90% |
| Outline match, round shapes never drawn (sunflower, shuriken, music disc, pearl) | 67% | 67% |
| Left and right match of uneven things (feather, leaf, pebble ...) | 50% | 51% |
| Armor and ingredients with at least 95% of today's outline | 189 of 200 (the coil is new) | 198 of 200 |
| Tools with the right outline | 84 of 84 | 80 of 84 (copper sickle 1 of 4, steel sword 3 of 4) |
| Mod pictures given out as copies, 16 names of 6 tries | not run on these names | 0 of 96 |
| Too close to a reference icon: armor and ingredients, tools, ingots, blind test | not run again | 0 of 376 |
| Error on unseen art | 0.167 | 0.175 |

- Keys work in 16 of 16 tries now, the plain iron helmet has no trim, and the horned iron helmet is gray.
- **Words in a prompt (`mc11`):** "round" and "symmetrical" help most names (blue pearl 72% to 91%, sunflower 49% to 81%, turtle shell 85% to 92%; "round shuriken" got worse). "Uneven" does nothing.
- **Worse:** the copper sickle, never drawn, was fine in round 11 and fails in most tries now. The error on unseen art went up in the finishing run, so more steps on the same pictures would not help.
- **Next:** draw a copper sickle and a few round shapes of other kinds (pearl, sunflower, disc), so that roundness is learned apart from the eight shapes drawn here.

## Blind test 9: symmetry and the redrawn armor (1 January 2027)

14 names from round 12, six of them from round 11 too. Seed 3107, always the first try: `feedback/blind-9/`.

| Owner's average | Round 11 | Round 12 |
|---|---|---|
| The six names in both rounds | 4.17 | **4.67** |
| All 14 | not tested | 4.29 (4.54 without the clay vase) |

| Name | Round 11 | Round 12 |
|---|---|---|
| dragon scale chestplate | 4 ("Too busy") | 5 |
| horned iron helmet | 4 | 5 |
| knight helmet | 4 | 5 |
| copper wire | 4 | 4 ("Bundle of wire?") |
| redstone dust | 4 ("Too busy") | 4 ("Too busy") |
| ruby helmet | 5 | 5 |

| Score | Round 12 only |
|---|---|
| 5 | brass bell, silver coin, snowflake, gold trimmed iron helmet |
| 4 | gold crown ("Too flat"), clock ("Colours off") |
| 3 | iron key ("Too busy", "Key?") |
| 1 | clay vase ("Can't tell what it is") |

- **Round 12 is better:** higher on three of six names, the same on three, lower on none. All three gaps are one point, which counts as a tie for a single name.
- **Plainer armor worked:** "Too busy" is on 2 of 14 round 12 pictures, and no armor. In blind test 8 it was on 7 of 14, five of them unique armor.
- **The trim is right:** the centered gold trim got a 5.
- **Symmetrical things work once the shape is known:** bell and coin got a 5 in metals never drawn. The vase, a shape never drawn, got a 1: a purple blob. Learning symmetry does not teach what a vase looks like.
- **Key:** the outline is a key, but the teeth run together at the end of the shaft. The drawing is too fine there. It needs a shorter shaft and two clear teeth.
- **Crown:** big areas with one shade each. It needs a darker inside or a second row of points behind. **Clock:** the rim came out yellow and green and two of four marks are missing. Fewer marks, and a white face.
- **Dust:** too busy again, although ours is calmer than vanilla's. Fewer, larger speckles next time.
- **Wire:** read as a bundle of wire, which is what it is.
- **How far to trust it:** one person, one picture per name, and the owner had seen the practice drawings.

**Proposed for round 13, not started:** clearer key, crown with depth, cleaner clock, calmer dust, a copper sickle, and new shapes that fail today (vase, trophy cup, pearl, sunflower, music disc).

**Decision:** "Use round 12 for items", said the owner. The app now uses round 12 for items and round 8 for blocks (`PAIR` in `app.py`, `python app.py preview`). Known drawback: the copper sickle fails in most tries.

## Test against a public model: Minecraft Item 16px (1 January 2027)

The owner asked to test [Minecraft Item 16px](https://huggingface.co/yuuki14202028/minecraft-item-16px), a Stable Diffusion 1.5 model retrained on 369,342 Minecraft mod icons. It is run as its page says (256x256, guidance 9, 30 steps, empty negative prompt) and folded to 16x16.

**For looking only.** Its practice icons carry 235 different licenses, "all rights reserved" among them, and its page says their artists did not consent. None of its pictures is committed here or used for practice (`knowledge/reference-policy.md`).

**Fixed before any picture was made:** ten names, seed 4127, the first try from both models, for a blind test.
Ours has practiced: emerald pickaxe, amethyst chestplate, donut, hourglass, iron key. Ours has never practiced: clay vase, copper sickle, teapot, jellyfish, guitar. The vase and the sickle are known failures of ours, the guitar is a weak one of theirs by its own page.

**The owner's own prompt:** "Dark Oak wooden wand, capped with gold on both ends with a golden line near the top cap." Seeds 0 to 7, all eight shown, nothing picked by hand.

| | What came out |
|---|---|
| Ours, round 12 | A clean wand 8 of 8 times, but the one it practiced: medium brown wood, green crystal. No gold caps, no line: 0 of 8 right |
| Minecraft Item 16px | Dark wood 8 of 8 times and gold in most, but no gold caps with a line: 0 of 8 right. Three are usable wands or staffs, one is a loop on a stick, one is in pieces, and three fill the whole square |
| Ours, "dark oak wand with gold caps" | Dark wood and some gold at the lower end 8 of 8 times. The tip is gold with no green in 2 of 8 |

- Ours holds a shape firmly but hardly follows a description of parts. It knows only three wands like this, all with a crystal tip. Short prompts that name the material first work better.
- **For round 13:** wands, staffs and rods with caps, bands and tips in different materials, and captions that say where each part is.

**Rule changed after the first pictures, before any score:** the public model filled the whole square in 4 of its 10 first tries (emerald pickaxe, iron key, teapot, guitar), and in 3 of the 8 wands. Its page says 10 to 15% and tells users to try another seed. The settings and text handling were checked and are right.
So a picture of either model with less than 10% empty pixels is replaced by the next seed (4128, 4129, ...) until one passes. Nothing is picked by eye. All ten of ours passed at the first try. The 4 of 10 count against the public model in the result.
Blind test 10 is ready for the owner: `feedback/blind-10/`. All four replacements passed at seed 4128. One of the ten public pictures, the amethyst chestplate, has the same outline and shading as a mod chestplate in our practice set, in other colors. That is vanilla's chestplate shape, which the owner allows.

### Blind test 10, result (1 January 2027)

| Owner's average | Ours, round 12 | Minecraft Item 16px |
|---|---|---|
| Five things ours has practiced | **5.0** | 4.0 |
| Five things ours has never practiced | 1.4 | **3.8** |
| All ten | 3.2 | 3.9 |

| Name | Ours | Public |
|---|---|---|
| emerald pickaxe | 5 | 5 |
| amethyst chestplate | 5 | 5 |
| donut | 5 | 2 ("Can't tell what it is") |
| hourglass | 5 | 5 |
| iron key | 5 | 3 ("Key with ornamentation?") |
| clay vase | 1 | 5 |
| copper sickle | 2 | 1 |
| teapot | 1 | 5 |
| jellyfish | 1 | 5 |
| guitar | 2 | 3 ("Can't tell what it is") |

All five of ours that were never practiced, and the public model's copper sickle, were marked "Can't tell what it is".

- **Ours is limited by what it has seen, not by how it draws.** Practiced things get full marks, mostly by repeating the drawings. For an unknown name it gives a round blob.
- **Breadth is what the public model has:** 369,342 practice icons against our few thousand.
- **Counted against the public model:** 4 of its 10 first tries filled the whole square and were replaced. With those scored as 1, its average would be 2.7.
- **How far to trust it:** one person, one picture per name. The same round 12 drew an iron key that got a 3 in blind test 9 and one that got a 5 here.

**Proposed for round 13, waiting for the owner:** learn many more subjects from [Pixel Art Atlas](https://huggingface.co/datasets/Angais/pixel-art-atlas-1.4m): 1.4 million 16x16 sprites, about 6,200 subjects, CC0, 0.43 GB. Samples of ten names were looked at: clear vases, sickles, teapots, jellyfish, guitars, telescopes, trophy cups and sunflowers.
- They are AI-made (Krea 2 Turbo), with hard black outlines and colors that are not Minecraft's. So: first a share of them for the shapes, then our own pictures last for the look.
- Captions are only roughly right. Pictures need a filter.
- The collection is CC0, but its page points to Krea's own terms for commercial use. Worth a read before anything is sold.
- Check afterwards: blind test 9 and 10 names again, the fixed tests, and whether practiced things still score as high.

## Round 13: many more subjects (started 1 January 2027, the owner said yes)

**What goes in**
- About 67,000 sprites of 5,970 subjects from Pixel Art Atlas (`atlas.py`, CC0, not committed: the script makes them again). Interface icons are left out, people are rare. Black outlines become a dark shade of the color beside them, as in Minecraft.
- 125 wands and staffs of ours (`wands.py`) with caps, bands and tips, and captions that say where each part is. Crowns with folds, and a copper sickle.
- Items are 85% of our own practice. Until now it was 36%, although the app takes blocks from round 8.

**How:** part 1, from round 12, 65% sprites and 35% ours. Part 2, our own pictures with a small share of sprites, for the look.

**A fault in the first 4,400 steps, fixed on the way:** `--items` counted the sprites as items of ours, so our own items got 6% of the practice and blocks 29%, where 30% and 5% were meant. The sprites' 65% was right. Found by a Cursor review while the run was going.
The run was stopped at its save at step 4,400 and goes on from there with the fixed weighting, up to step 11,000. `train.py` now prints the real shares at every start. Earlier rounds did not use `--more` and are not affected.

**Tests, fixed before training**
- Subjects kept out of both sets: saxophone, typewriter, pineapple, penguin, snail, roller skate, watering can, accordion, pretzel.
  (Corrected while round 13 was training, before any result: "anchor" was on this list, but our own set has Mekanism's "anchor upgrade" and round 12 had learned it too. Found by a Cursor review. The other nine are in neither set, and `atlas.py` now checks both.)
- "Dark oak wand with gold caps on both ends", in any version, is never drawn. Test: the owner's own prompt, word for word.
- The names of blind tests 9 and 10, the symmetry test, the outline tests for armor, tools and ingredients, the copy checks. The practiced five of blind test 10 must still look as good.
- Blind test 11, seed 5231, first try: clay vase, teapot, jellyfish, guitar, copper sickle (all failed in round 12), donut, iron key, ruby helmet, emerald pickaxe, hourglass (all good in round 12), from both rounds.

**Found on the way:** the 97 symmetrical drawings of round 12 were listed in `data/dataset.jsonl` but git ignored their folder, so a fresh copy of `main` could not train. Fixed on the branch; `python shapes.py` makes them too.

### Parts 1 and 2, and a fault found in the checks (1 January 2027)

- **Part 1:** 11,000 steps. Error on unseen art 0.143 (round 12: 0.175). **Part 2:** 3,600 steps, 80% our own pictures: 0.145.
- **New subjects took hold**, by my own look at four tries each: vase, teapot, jellyfish, trophy cup and copper sickle can be told apart now.
- **Fault:** our own shapes got lost when the material is a word our pictures never used. "Coral boots", "cobalt boots" and "ruby dust" took a sprite's shape instead of ours.
  New test, 18 of our shapes in 6 materials, 3 tries each: ours 95% of the time in round 12, 85% after part 2 ("coral" alone: 87% and 44%).
- **Tried and dropped:** blending the two models (60% round 13, 40% round 12). Our shapes came back to 95%, but jellyfish, guitar and telescope went back to blobs.
- **Repair, part 3, not in the first plan:** 2,400 more steps from the end of part 2. `variants.py` draws our shapes in 20 more materials (359 pictures, half weight).
  480 sprites of 35 things that we draw ourselves (boots, sword, ingot ...) are left out, because a second shape under the same name blurs it.
- **Fixed before part 3:** the materials malachite, aquamarine, ivory, lava, pumpkin, seashell and cactus are never drawn on these shapes, and no test picture of them was ever looked at. They are the test at the end.
  Blind test 11 keeps its names and seed.

**Result of part 3: half repaired.** Share of tries with our own shape (18 shapes, 3 tries each):

| Material word | Round 12 | After part 2 | After part 3 |
|---|---|---|---|
| The six looked at before (coral, topaz ...) | 95% | 85% | 91% |
| The seven kept out | 88% | 53% | 66% |
| of these: malachite, aquamarine, ivory | 99% | 92% | 96% |
| of these: lava, pumpkin, seashell, cactus | 79% | 23% | 44% |

- Names of minerals keep our shapes again. Everyday words still pull in the shape of a sprite: the 20 new materials were nearly all minerals, magic metals and the like. The new subjects (vase, teapot, jellyfish, trophy cup, sickle) stayed.
- **Name drawn twice, fixed:** `variants.py` had drawn "netherite dust" although Mekanism's is in the set. Found by a Cursor review. The script now skips any name that already has a 16x16 picture, and every drawing script names such cases.
  Part 3 had practiced both. No harm to see: 12 of 12 tries give Mekanism's heap, as before part 3. Older cases that stay as they are: steel nugget, bronze, steel and obsidian dust, gold and bronze coin.

**Part 4, written down before any result was seen:** 3,000 more steps. `variants.py` also draws our shapes in 84 everyday words (strawberry, paper, fire, zombie ...), seven shapes each. All of `variants.py` is 17% of our item practice.
- Kept out and never looked at: watermelon, carrot, moss, snow, ghost, thunder. They are the test at the end, next to the seven above.
- Whatever comes out, blind test 11 goes to the owner after this part. If our shapes still come out clearly less often than in round 12 (5 points or more), the owner hears that before deciding about the app.

**Everyday words, yes or no?** The owner found words like cactus and pumpkin odd for training (those two are only test words, but strawberry, zombie and the like are practiced), and chose "Finish and compare". Rule, written down before part 4 was finished:
- Both versions draw ordinary names that were never drawn, from the same noise: 18 shapes in mithril, tin, zinc, electrum, aluminum and ruby where most are undrawn, 3 tries each, and the 18 held-out names (ruby dust, cobalt boots, copper rod ...), 12 tries each.
- The everyday words stay only if our shape comes out clearly more often in one of the two (95% range above zero), not clearly less often in the other, and the practiced things and new subjects look no worse. Otherwise the version after part 3, without them, is round 13.

**Result: no everyday words.** Share of tries with our own shape:

| Names | Round 12 | Part 3 (real materials only) | Part 4 (everyday words too) |
|---|---|---|---|
| 18 shapes in six ordinary materials | 94.1% | 93.5% | 92.9% |
| 18 held-out names | 100% | 94.9% | 97.7% |

- Part 4 minus part 3: -0.6 points (95% range -2.8 to +1.2) and +2.8 (0.0 to +7.4). Not a clear gain, so by the rule round 13 is the version after part 3. The 84 words are taken out of `variants.py` and the practice set again.
- In the held-out names everything comes from two of them: cobalt boots 8 of 12 (round 12: 12, part 4: 12) and ruby dust 5 of 12 (12 and 7). The other 16 are right every time in all three.
- Six everyday words nobody had looked at (watermelon, carrot, moss, snow, ghost, thunder): round 12 86% (half of the tries), round 13 76%.

### Round 13, fixed tests (the version after part 3)

| Fixed test | Round 12 | Round 13 |
|---|---|---|
| Error on unseen art | 0.175 | **0.141** |
| Outline match, mirrored things we drew (crown, heart, skull ...) | 99.5% | 99.8% |
| Outline match, round things we drew (coin, clock, donut ...) | 98% | 98% |
| Outline match, known shapes in a material never drawn | 98% | 97% |
| Outline match, mirrored shapes we never drew (vase, trophy cup, turtle shell, lantern) | 90% | 93% |
| Outline match, round shapes we never drew (sunflower, shuriken, music disc, pearl) | 67% | 68% |
| Left and right match of uneven things | 51% | 58% |
| Armor and ingredients with at least 95% of our outline | 198 of 200 | 194 of 200 (ruby dust 0 of 4, cobalt boots 2 of 4) |
| Tools with the right outline | 80 of 84 | 79 of 84 (war axe with two blades 0 of 4, coral axe 3 of 4) |
| Copper sickle, never drawn before round 13 | 1 of 4 | 4 of 4 (drawn now) |
| Mod pictures given out as copies, 16 names of 6 tries | 0 of 96 | 0 of 96 |
| Too close to a reference icon | 0 of 376 | 0 of 372 |
| A sprite of the collection given out as a copy | not practiced | 1 of 692 (a stone pebble) |

- **Better:** it knows many more things. Vase, teapot, jellyfish, trophy cup and sickle can be told apart in four tries of four, by my own look.
- **The owner's wand prompt:** dark shaft with gold on both ends in 4 of 4 tries, and a gold line near the top. Round 12: a green crystal. We practiced wands with caps and bands, but never dark oak with gold on both ends.
- **Kept out of both sets:** the penguin is a white bird, the pretzel a round baked thing, the saxophone a curved brass-brown thing. Typewriter, accordion, roller skate and snail cannot be recognized. So it takes practice with a subject; being shown thousands of others helps only a little.
- **Worse:** ruby dust and cobalt boots, and our shapes in everyday words.
- Blind test 11 is ready for the owner: `feedback/blind-11/`. The app still uses round 12.

### Blind test 11, result (1 January 2027)

| Owner's average | Round 12 | Round 13 |
|---|---|---|
| Five names that failed in round 12 | 1.0 | **3.2** |
| Five names that were good in round 12 | 5.0 | 4.8 |
| All ten | 3.0 | **4.0** |

| Name | Round 12 | Round 13 | Round 13 learned it from |
|---|---|---|---|
| clay vase | 1 | 5 | sprites |
| copper sickle | 1 | 5 | our drawing |
| guitar | 1 | 3 ("Can't tell what it is") | sprites |
| teapot | 1 | 2 ("Odd shape", "Too busy", "Can't tell what it is") | sprites |
| jellyfish | 1 | 1 ("Odd shape", "Can't tell what it is") | sprites |
| donut | 5 ("Too busy", "Donut would look better angled") | 4 ("Too busy") | our drawing |
| iron key, hourglass, emerald pickaxe, ruby helmet | 5 each | 5 each | our drawings (ruby helmet: other materials) |

- **Round 13 is better:** higher on four of ten names, the same on five, one point lower on one (donut), which counts as a tie for a single name.
- **What we draw ourselves works, sprites alone are a gamble.** The six names with our own drawings average 4.8. The four known only from sprites average 2.75, and the public model got 5, 3, 5 and 5 for them (vase, guitar, teapot, jellyfish) in blind test 10.
- **My own look was too kind:** I had written that teapot and jellyfish can be told apart. The owner could not. My look at a sheet with the names printed on it is no test of whether something is recognizable.
- **Why the sprites fall short:** up to 14 per subject, each different in angle, parts and colors. The model learns their average: the right rough mass, with the telling parts (spout, handle, tentacles) smeared.
- **Donut:** calmer icing, and seen at an angle.
- **How far to trust it:** one person, one picture per name.

**Proposed for round 14, waiting for the owner:** draw the telling shapes ourselves. About 100 common things that only sprites taught so far (teapot, guitar, jellyfish, trophy cup, muffin, sunflower ...), plain and with few colors, a few versions each.
Also an angled, calmer donut, ruby dust and cobalt boots. Test before it counts as done: someone who does not see the name has to recognize it.

**Decision:** "Use round 13 for items, go ahead", said the owner. The app now uses round 13 for items and round 8 for blocks (`PAIR` in `app.py`, `python app.py preview`).

## Round 14: common things drawn by ourselves (1 January 2027)

**Drawings, done.** `things.py` draws 144 common things in 432 versions into `data/images/synthetic10`. Plain shapes, few colors, the telling part made clear (spout, strings, tentacles). Also an angled donut with six sprinkles in place of the old one, ruby dust and cobalt boots.
Buckets, potions and bottles of something are left out, because the app fills the game's own.

**A check that does not know the name.** CLIP (the full picture-and-text model whose text half we already use) picks a name for the picture out of a list of about 270. Tried first on 101 pictures the owner had already scored:

| Owner said | Pictures | Right name first | In the first five |
|---|---|---|---|
| "Can't tell what it is" | 22 | 0 | 4 |
| 5 | 48 | 26 | 32 |
| 4 | 20 | 4 | 11 |
| 1 to 3 | 33 | 1 | 8 |

(The 22 are also counted in the other rows.) So a right first guess is good evidence, and a wrong one is not proof of a bad picture: ingots, dust and hoes the owner gave a 5 are often missed.

| Same 144 names | Pictures | Right name first | In the first five |
|---|---|---|---|
| Our new drawings | 144 | 84% | 94% |
| Round 13 | 288 (2 tries) | 27% | 48% |
| Round 13, eight color versions never drawn | 16 | 6% | 31% |

I redrew about 20 things the check or my own look found unclear. It still misses the paint palette, telescope, mace, arrow, paintbrush, flute, hand mirror and drum. I used this check while drawing, so the 84% is no independent proof.

**Other checks on the drawings:** mirrored things are exact mirror images, none of the 432 is too close to a reference icon, none of the nine held-out words is practised. None of the 135 plain versions we practise is the same drawing as one of the 1,594 mod item pictures in our set. Nine names that a mod picture already has (umbrella, telescope, camera ...) are skipped; their color versions are ours.

**Sprites:** the 128 subjects that go by the same names (1,616 pictures) are left out of the collection, as we did for tools and armor in round 13.

**Training, the owner said "Train round 14":** go on from round 13 with the new drawings, same settings, about one to two hours here.

**Tests, fixed before training:**
1. The check above on the same names, seed 1409, two tries. Goal: right name first in at least 60% of the 144 things. The eight never drawn color versions (`HELD` in `things.py`) are counted apart.
2. All fixed tests of round 13 again. Our shapes in usual, unusual and never seen materials may not fall by more than three points; symmetry, armor, ingredients, tools and copy checks as before.
3. Blind test 12, round 13 against round 14, first try only, seed 6014: teapot, jellyfish, guitar, donut (weak in blind test 11), orange umbrella, yellow backpack (never drawn in that color), and iron key, hourglass, copper sickle, emerald pickaxe (good before).

### Part 1 (2 January 2027)

4,800 steps from round 13 in 42 minutes, without the 1,616 sprites of the same names. Error on unseen art 0.142 (round 13: 0.141).

| Fixed test | Round 13 | Round 14, part 1 |
|---|---|---|
| Right name first without being told, 144 things, 288 pictures | 27% | 53% (goal 60%) |
| The same, eight color versions never drawn, 16 pictures | 6% | 62% |
| Our shape, usual materials | 93.5% | 92.0% |
| Our shape, unusual materials (jade, topaz, coral ...) | 91.4% | 92.6% |
| Our shape, seven materials never drawn (ivory, lava, cactus ...) | 66.4% | 69.8% |
| Our shape, 18 names never drawn in round 13 (two are drawn now) | 94.9% | 99.5% |
| Armor and ingredients with our outline | 194 of 200 | 198 of 200 |
| Tools with the right outline | 79 of 84 | 79 of 84 |
| Mod pictures given out as copies | 0 of 96 | 1 of 96 (a stack of coins) |

Short of the goal, and busy things (bee, spider, ladybug, tent, light bulb) still come out dark and muddled. Found while looking for the reason:
- Six names learned from an odd mod picture, or from two kinds at once: a folded umbrella, a telescope on a stand, a lump of toast, torn music discs, and stacks of gold and bronze coins (one of these came out as a copy). These 13 pictures are retired: no longer practised, still in the copy check.
- Our four drawings under those names (umbrella, telescope, toast, music disc) are practised now.

**Part 2:** 6,000 more steps, and our common things get half as much practice again (18% of our item practice before, 24% now).

### Part 2 (2 January 2027)

54 minutes. This is the version for blind test 12; the app stays on round 13 until the owner has scored it.

| Fixed test | Round 13 | Part 1 | Part 2 |
|---|---|---|---|
| Right name first without being told, 144 things, 288 pictures | 27% | 53% | **75%** (goal 60%; our drawings themselves 84%) |
| The same, eight color versions never drawn, 16 pictures | 6% | 62% | 56% |
| Our shape, usual materials | 93.5% | 92.0% | 91.0% |
| Our shape, unusual materials | 91.4% | 92.6% | 92.0% |
| Our shape, seven materials never drawn | 66.4% | 69.8% | 68.3% |
| Our shape, 18 names never drawn in round 13 (two are drawn now) | 94.9% | 99.5% | 100% |
| Armor and ingredients with our outline | 194 of 200 | 198 of 200 | 197 of 200 |
| Tools with the right outline | 79 of 84 | 79 of 84 | 78 of 84 |
| Mod pictures given out as copies | 0 of 96 | 1 of 96 | 0 of 96 |
| Error on unseen art | 0.141 | 0.142 | 0.144 |

- **Within the limits, but not free.** Shapes in usual materials are 2.5 points lower than in round 13, and that is more than chance (95% range -5.2 to -0.3); rods and swords lose most. The limit was three points.
- **Symmetry:** mirrored shapes never drawn 97.7 (93.1), round ones never drawn 87.3 (68.3), drawn mirrored ones 100 (99.8), uneven things unchanged at 57.4 (57.6). Markings on round things we draw are less even, 61.7 (67.0).
- **Copies of mod pictures among the 304 common-things pictures:** 8 (round 13: 16). Bacon, camera, fried egg and yellow backpack still come out as the mod's own picture, because one mod picture has exactly that name. The app says so under the picture. None repeats a sprite of the collection.
  Of the 378 pictures of our shapes, one is flagged (round 13: none): a square pumpkin plate against a square hardtack biscuit, same outline, 16% the same colors.
- Three pictures (cooking pot twice, fried egg) have an outline close to a TerraFirmaCraft icon, by the strict rule.

**Things nobody drew (added after the fixed tests, so not a fixed test).** All 144 things above were practised. So also 91 other names from CLIP's list, two tries each, seed 1409:

| | Round 13, right name first | Round 14 | Round 13, in the first five | Round 14 |
|---|---|---|---|---|
| 65 names whose word is in some practice picture | 42% | 43% | 62% | 65% |
| 26 names in no practice picture (penguin, phone, car, saxophone ...) | 12% | 21% | 46% | 40% |

So the gain comes from drawing the things, and it does not spread to things that were not drawn: phone, computer, car, typewriter and binoculars are still dark lumps. With so few names, 12% against 21% can be chance.

**Blind test 12** is ready (`feedback/blind-12`). Purple vase stands in for yellow backpack, which is a mod's picture in both rounds.
