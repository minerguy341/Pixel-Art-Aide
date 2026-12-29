# Minecraft texture generator
Text prompt in, true 16x16 / 32x32 / 64x64 pixel art out.

## Try the small preview model first (no training, works without a GPU)
After the two `pip` lines below: `python app.py preview/round5.pt`, then open http://localhost:7860.
It is about a fifth of the size of the full model, 16x16 only, and was trained on a CPU. Three versions, same size, each with a sample sheet in `preview/`:
- `round5.pt`: the newest and the closest to Minecraft's style. Best for everyday blocks and for things it has practised. It repeats practised drawings often, so watch the copy warning. Really new subjects are often not recognisable. Its sample sheet leaves out "iron shield with a red stripe", because all 8 tries copied a shield from the Spartan Shields mod.
- `varied.pt`: older, less like Minecraft, but its tries differ more from each other.
- `sharp.pt`: the older model trained for longer: sharper, more near-copies.

## Run it on your PC (RTX 5060)
```
pip install torch --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt
python restore.py
python train.py --sizes 16 --out runs/v1
python app.py runs/v1/best.pt
```
- Check the GPU is used: training prints `params on cuda`. If it says `cpu`, the wrong PyTorch build is installed.
- Stop with Ctrl+C any time; the same train command resumes from the last save (every 1,000 steps).
- Look at `runs/v1/sample_16_*.png`: rows alternate between real held-out textures and the model's version of the same prompt.
- `best.pt` has the lowest `val` (error on textures it never trained on); `last.pt` is the newest. In the preview run `best.pt` gave more variety and `last.pt` gave sharper pictures but more near-copies, so try both.
- Out of memory: add `--batch 64`.

Add larger sizes once 16x16 looks good:
```
python train.py --sizes 16 32 64 --init runs/v1/best.pt --out runs/v2 --steps 15000 --lr 1e-4
```

Command line:
```
python generate.py "mossy obsidian bricks" --type block --count 8
python generate.py "cracked obsidian" --type block --pack my_pack --replace block/stone
```

## Training textures
The mod textures are not in this repository. `python restore.py` downloads them from the original mods (exact versions, checked by hash) into `data/images/`, which git ignores. Only this project's own CC0 art is committed. You do not need this step to use the preview model.

## Buckets
"bucket of X" (or "X bucket") uses Mojang's own bucket, and the model only makes the fluid. The bucket is read from your installed Minecraft (Java 1.13 or newer) each time and is not included here or trained on. If it is not found, set `MINECRAFT_JAR` to a file like `.minecraft/versions/1.20.1/1.20.1.jar`.
Thick fluids (lava, honey, slime, oil...) get the drips from Mojang's lava bucket; others get the water bucket's shape. The finished images contain Mojang's pixels, so check Mojang's usage rules before publishing them.

## Files
- `data/dataset.jsonl`: one line per texture: name, purpose, materials, recipe, visible parts and why they are there, colours, captions, author, license.
- `data/CREDITS.md`, `data/licenses/`: credits. Ship these with anything you publish.
- `data/rejected.json`: every rejected texture and the reason.
- `model.py`, `data.py`, `train.py`, `post.py`: the model. `generate.py`, `app.py`, `bucket.py`: using it.
- `fetch.py`, `extract.py`, `filter.py`, `caption.py`, `synth.py`, `synth2.py`, `blocks.py`, `items.py`, `mcstyle.py` (run in that order): how the data was built. `filter.py` needs similarity scores against Mojang's textures, which are deliberately not included.

- `mcstyle.py`: calms our own art to the contrast Minecraft uses for that kind of block or item, and makes harsher mod textures train less often. It only holds overall numbers, no Minecraft pixels.
- `items_misc.py`, `items.py`: 335 hand-placed item icons (books, maps, potions, food, plants, magic things) and the step that adds them. 16 are kept out of training as tests.
- `blocks_basic.py`: everyday blocks (dirt, sand, bricks, cobblestone, leaves, grass, planks, wool, bookshelf, furnace...).
- `blocks_modded.py`: metal and gem storage blocks and modded ores (tin, silver, ruby, uranium...).
- `blocks_stone.py` (granite, marble), `blocks_wood.py` (logs: bark, cut end, stripped), `blocks_layered.py` (sandstone, limestone, travertine, shale), `blocks_dark.py` (basalt, obsidian, slate, gneiss), `blocks_ores.py` (quartz, amethyst, malachite, ores), `data/blocks_src/*.pxg`: original art. `blocks.py` adds it to the dataset and holds some out for validation.
- `copycheck.py`: is a result a copy of a practice picture? It compares only the drawn pixels and reports outline (or pattern, for a full block) and colour separately, so moved copies are caught too. The same shape in a clearly different colour is fine within a family (cyan and jade bricks), as Minecraft does with wool and glass; it is only pointed out when the practice picture shows another kind of thing. `app.py` shows the practice picture beside each result with the differing pixels in orange. `python copycheck.py my.png [--block]` checks one file.
- `too_close.py`: checks a texture against game and mod art that you supply yourself. That art is never stored here.
- `BLOCK-TRAINING-PLAN.md`: how natural blocks are being improved and scored.

## Limits
- About 890 textures are original art drawn by code for this project (CC0), because few openly licensed mods include plain bricks, planks, ores or basic tools.
- Lists of licenses come from what mod authors declare. The vanilla filter is a similarity cutoff, not a legal check.
- Few 32x32 (187) and 64x64 (48) textures exist in the set, so expect those sizes to be weak.
