# Plan: better stone, mineral and log blocks for the texture model

Written 2026-12-28 against `Generation-Model-2` (3dde304), where the model lives.
Nothing below has been started except the baseline check.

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

## How it gets scored

Real photos judge **structure and colour family**. They are not pixel targets: a scan shrunk to 16x16 turns to mush
(contrast about 2-3, against 6-15 for pixel art). Where the two disagree, the photo decides what features appear and
Minecraft convention decides contrast and palette size.

1. **Blind naming (main score).** A fresh judge sees an unlabelled texture and picks its material from a list.
   Score = percent correct per material.
2. **Closer-to-the-photo.** Old model against new model beside a real photo, order shuffled, labels hidden.
3. **Measured traits.** Grain direction, ring strength, cluster size, colour.
4. **Craft and copying.** `aide analyze` for seams and noise, plus the model's own nearest-training-texture check.
5. **Your votes.** About 20 quick pairs. If the judges disagree with you often, their scores do not count.

Every judging batch includes hidden controls: real photos, and textures with deliberately wrong labels.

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

The pilot uses 5 subagents: 1 scout, 2 artists (stone, wood), 2 judges.

## Rules that still apply

- New hand-drawn textures are committed with their `.pxg` source.
- Nothing goes into `knowledge/lessons.md` or a style card without your approval.
- Scores describe previews, not how blocks look in the game.
