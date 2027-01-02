# Minecraft texture generator
Text prompt in, true 16x16 / 32x32 / 64x64 pixel art out.

## Try the small preview model first (no training, works without a GPU)
After the two `pip` lines below: `python app.py preview`, then open http://localhost:7860. That uses the best model for each kind: round 13 for items, round 8 for blocks.
You can also pick one version for everything, under "More options" in the app or with its file name: `python app.py preview/round13.pt`.
Each is about a fifth of the size of the full model, 16x16 only, and was trained on a CPU. Ten versions, same size, each with a sample sheet in `preview/`:
- `round13.pt`: the newest, best for items. Knows thousands more subjects, learned from about 66,000 free sprites (`atlas.py`), and wands with caps, bands and tips where the prompt puts them. In a blind test the project owner gave it 4.0 out of 5 on average against 3.0 for round 12: 3.2 against 1.0 on five things round 12 could not draw (clay vase, copper sickle, guitar, teapot, jellyfish), and 4.8 against 5.0 on five it could. Not right yet: many of the new subjects have the right rough shape but are hard to recognize (teapot, jellyfish, telescope). "ruby dust" often turns into a wand and "cobalt boots" into other boots, and odd mixes such as "pumpkin sword" fail more often than in round 12.
- `round12.pt`: before the many new subjects. Learned where symmetry belongs: crowns, hearts, bells, skulls, butterflies, coins, wheels, clocks, donuts and snowflakes come out even, leaves and feathers stay uneven. Plainer unique armor, and iron or steel armor with a colored trim. In a blind test the project owner gave its 14 pictures 4.3 out of 5 on average, and 4.67 against 4.17 for round 11 on the six names both drew. The words "round" and "symmetrical" in a prompt usually help. Not right yet: "copper sickle" mostly fails (round 11 can draw it), the teeth of keys run together, and shapes it was never shown, such as a vase.
- `round11.pt`: before the symmetry practice. Boots, chestplates, leggings, bricks, string, dust and shards have vanilla's shapes, and there is unique armor: dragon scale, knight, horned and wizard. In a blind test the project owner gave its 14 pictures 4.4 out of 5 on average, and 4.67 against 3.67 for round 10 on the six names both drew. Not right yet: the unique armor is a little busy, copper wire looks like a crate, and a horned iron helmet comes out cream instead of gray. "tin dust" comes out as a near copy of Mekanism's picture, so watch the copy warning.
- `round10.pt`: before the redrawn shapes. Draws armor and crafting ingredients (sticks, single bricks, nuggets, gears, plates, dusts), which round 9 could not. In a blind test the project owner gave its 16 pictures 3.9 out of 5 on average, and 4.25 against 2.5 for round 9 on the four names both drew. Tools and ingots look the same as in round 9. Not right yet: the shapes of boots, chestplates, bricks, string, dust and shards. "copper wire" and "sulfur dust" come out as near copies of pictures from Create: New Age and Mekanism, so watch the copy warning.
- `round9.pt`: before armor and ingredients. In a blind test of four ingots and four tools the project owner gave it 4.6 out of 5 on average, against 3.75 for round 8. Ingots have vanilla's shape, and hoes, spears and sickles work. Not right yet: the spear's head, a sickle blade that is too long, and the colors of those new tools in materials it never practised. Gem blocks sometimes come out striped.
- `round8.pt`: used for blocks. In a blind test of eight tools, hammers included, the project owner gave every one of its pictures 5 out of 5; round 7 averaged 4.25. Everyday blocks look the same. It repeats our own practice drawings even more often, and a few things came out better in round 7 ("silver bar", a lapis shovel).
- `round7.pt`: before the hammers. In a blind test of ten tools and ingots the project owner gave it 4.4 out of 5 on average, against 3.2 for round 5. Tools have vanilla's shapes, and ingots of most metals work, also ones it never practised. Everyday blocks look the same as in round 5. It repeats our own practice drawings more often than round 5, so tries of one prompt look alike. Its sample sheet leaves out the same shield prompt as round 5's, for the same reason.
- `round5.pt`: before the new tools and ingots. Asked for a gold ingot or gold nugget, it draws a casting mould from Tinkers' Construct. Best for everyday blocks and for things it has practised. It repeats practised drawings often, so watch the copy warning. Really new subjects are often not recognisable. Its sample sheet leaves out "iron shield with a red stripe", because all 8 tries copied a shield from the Spartan Shields mod.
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

## Open it as a window (Windows)
Run `..\.venv\Scripts\pythonw.exe window.py`, or make a shortcut to that with this folder as "Start in". It uses Edge (or Chrome) for the window, starts with your newest trained model, and quits when you close it. If it fails to start, see `.window/log.txt`.

## Score results and steer the model
Every result on the web page has 1-5 scores for shape and colour, a "What it shows" box and a notes box. They save as you go, into `feedback/`.
- "What it shows": details the picture has that you did not ask for, e.g. prompt `lighter`, shows `lid closed`. In training this becomes part of the description, so the model can learn to do it on request.
- Notes: your own remarks. Kept, but not used in training.
- Textures scored 4 or 5 for both shape and colour can be trained on (not near-copies, or buckets, potions and other Mojang items). Lower scores are only kept as a record.

Once you have a few dozen good ones:
```
python train.py --sizes 16 --init runs/v1/best.pt --feedback feedback --out runs/v1-tuned --steps 2000 --lr 5e-5
```
Use a new `--out` name each time: with an old one, training resumes that run instead.

## Training textures
The mod textures are not in this repository. `python restore.py` downloads them from the original mods (exact versions, checked by hash) into `data/images/`, which git ignores. Only this project's own CC0 art is committed. You do not need this step to use the preview model.

## Choose the colours
In the window, set Colours to "Only my colours" (nothing else is used) or "Mine + generated" (yours, plus more from the model up to the limit). "Pick from screen" takes a colour from anywhere on the screen. On the command line: `--colors ff8800 331100 --only-colors`. For Mojang's items this only applies to the fluid.

## Buckets, potions and tipped arrows
"bucket of X" (or "X bucket") uses Mojang's own bucket, and the model only makes the fluid. The same goes for potions ("blue potion", "splash potion of healing", "lingering poison potion"), "bottle of X", and tipped arrows ("arrow of poison"). Known effects get the game's usual colour unless you name one. The item is read from your installed Minecraft (Java 1.13 or newer) each time and is not included here or trained on. If it is not found, set `MINECRAFT_JAR` to a file like `.minecraft/versions/1.20.1/1.20.1.jar`.
Thick fluids (lava, honey, slime, oil...) get the drips from Mojang's lava bucket; others get the water bucket's shape. The finished images contain Mojang's pixels, so check Mojang's usage rules before publishing them.

## Files
- `data/dataset.jsonl`: one line per texture: name, purpose, materials, recipe, visible parts and why they are there, colours, captions, author, license.
- `data/CREDITS.md`, `data/licenses/`: credits. Ship these with anything you publish.
- `data/rejected.json`: every rejected texture and the reason.
- `materials.py`: what each material is and how it looks; adds that to the descriptions during training.
- `model.py`, `data.py`, `train.py`, `post.py`: the model. `generate.py`, `app.py`, `page.html`, `window.py`, `bucket.py`, `handle.py`: using it (`handle.py` gives tools an exact stick handle, unless the prompt names another one). `feedback.py`: your scores.
- `fetch.py`, `extract.py`, `filter.py`, `caption.py`, `synth.py`, `synth2.py`, `synth3.py`, `blocks.py`, `items.py`, `mcstyle.py` (run in that order): how the data was built. `filter.py` needs similarity scores against Mojang's textures, which are deliberately not included.
- `crafting.py`: armor (helmet, chestplate, leggings, boots) and crafting ingredients (stick, brick, nugget, gear, plate, dust, wire and more), drawn like the tools in `synth2.py`. Most follow vanilla's outlines; dragon scale, knight, horned and wizard armor have outlines of their own.
- `shapes.py`: 97 things that are symmetrical on purpose (crown, heart, bell, shield, skull, hourglass, butterfly, star, ring, coin, wheel, saw blade, snowflake, flower head), and even shapes with one uneven part where that is right (clock hands, compass needle, pizza toppings, key teeth). Only half or a quarter is drawn and the rest is copied, so nothing can be off center.
- `wands.py`: 125 wands and staffs with caps, bands and gem tips, and descriptions that say where each part is. `variants.py`: the tools, armor and ingredients above in 20 more materials (ice, honey, netherite ...), so that an unusual material keeps the right shape.
- `things.py`: 144 common things drawn by hand (teapot, guitar, jellyfish, umbrella, cat face, donut seen at an angle ...), plain and with few colors, most in 2 to 5 color versions: 432 pictures. Each is a small map of letters in the script. `atlas.py` leaves out the sprites of the same names.
- `atlas.py`: picks and prepares about 66,000 sprites of 5,900 subjects from [Pixel Art Atlas](https://huggingface.co/datasets/Angais/pixel-art-atlas-1.4m) (CC0, AI-made), for `train.py --more`. The sprites are not in this repository. The script makes the same selection again from the download.
- `symmetry.py`: measures which symmetry an item has. Training uses it for captions ("symmetrical, left and right sides match", "round symmetry, the same from every side", "uneven, natural shape") and for `train.py --symmetry`, which makes it count more when matching sides do not match.
- `synth3.py`: glass, leather, cloth, metal and crystal blocks in many colours, so the model can tell a material by its pattern.
- `mcstyle.py`: calms our own art to the contrast Minecraft uses for that kind of block or item, and makes harsher mod textures train less often. It only holds overall numbers, no Minecraft pixels. Our own tools and ingots skip that step: `synth2.py` paints them in Minecraft's own contrast already (`synth2.py --tools` redraws only those).
- `items_misc.py`, `items.py`: 335 hand-placed item icons (books, maps, potions, food, plants, magic things) and the step that adds them. 16 are kept out of training as tests.
- `blocks_basic.py`: everyday blocks (dirt, sand, bricks, cobblestone, leaves, grass, planks, wool, bookshelf, furnace...).
- `blocks_modded.py`: metal and gem storage blocks and modded ores (tin, silver, ruby, uranium...).
- `blocks_stone.py` (granite, marble), `blocks_wood.py` (logs: bark, cut end, stripped), `blocks_layered.py` (sandstone, limestone, travertine, shale), `blocks_dark.py` (basalt, obsidian, slate, gneiss), `blocks_ores.py` (quartz, amethyst, malachite, ores), `data/blocks_src/*.pxg`: original art. `blocks.py` adds it to the dataset and holds some out for validation.
- `copycheck.py`: is a result a copy of a practice picture? It compares only the drawn pixels and reports outline (or pattern, for a full block) and colour separately, so moved copies are caught too. The same shape in a clearly different colour is fine within a family (cyan and jade bricks), as Minecraft does with wool and glass; it is only pointed out when the practice picture shows another kind of thing. `app.py` shows the practice picture beside each result with the differing pixels in orange. `python copycheck.py my.png [--block]` checks one file. It also knows the pictures in `data/retired.jsonl`: no longer practised, but older models learned them and can still copy them.
- `too_close.py`: checks a texture against game and mod art that you supply yourself. That art is never stored here.
- `BLOCK-TRAINING-PLAN.md`: how natural blocks are being improved and scored.

## Limits
- About 1,950 textures are original art drawn by code for this project (CC0), because few openly licensed mods include plain bricks, planks, ores or basic tools.
- Lists of licenses come from what mod authors declare. The vanilla filter is a similarity cutoff, not a legal check.
- Few 32x32 (187) and 64x64 (48) textures exist in the set, so expect those sizes to be weak.
