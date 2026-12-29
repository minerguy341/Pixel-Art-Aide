# Lessons log

Append-only. Every entry was **approved by the user** before landing — the
skill proposes candidate lessons at the end of a session and commits only the
approved ones (see the pixel-artist skill, "Learning" section).

Future sessions: read this whole file before authoring. When a lesson has
graduated into `knowledge/shading.md` or a style card, its entry stays here
with a `[folded into …]` marker so the history remains.

Entry format:

    ## YYYY-MM-DD — short title
    - Context: what was being made, which style
    - Observation: what went wrong / what worked unusually well
    - Rule: the reusable takeaway, stated as an instruction

---

## 2026-07-19 — grain reads as dirt below 3px
- Context: greatwood planks (thaumaturgy style), 16x16, session r1
- Observation: 2px shadow clusters scattered as "grain" read as dirt blobs
  and pushed the texture toward brick
- Rule: at 16x, wood grain is runs of 3px+ along the plank direction; never
  lone 1–2px flecks

## 2026-07-19 — seam-ratio false alarm on banded textures
- Context: same session; analyzer tiling metric on all plank candidates
- Observation: seam_ratio scored 1.48–1.93 while the 3x3 previews were
  visually seamless — the wrap edge *is* a plank seam, identical to the
  interior ones, so the metric's interior average (diluted by flat runs)
  understates legitimate seam contrast
- Rule: when the wrap edge coincides with a designed seam line, treat an
  elevated seam_ratio as a false alarm once the 3x3 preview is clean
  (candidate for a smarter check in `aide/analyze.py` eventually)

## 2026-07-19 — accent colors must beat the border, not just each other
- Context: research paper tier seals (T.N.A. texture pass, iteration 5)
- Observation: a gray wax seal was invisible against the sheet's gray
  border-shade even though it was distinct from the other four seal colors
- Rule: pick accent/marker colors against the sprite's border-shade family
  first; distinctness within the accent set alone is not enough

## 2026-07-19 — paper-family items tilt
- Context: research papers r1-r2 read as framed UI cards
- Observation: an axis-aligned sheet at 16x reads as interface, not item;
  vanilla paper is a diagonal kite with a folded corner
- Rule: flat sheet items (paper, notes, maps) use the tilted vanilla
  silhouette; text/ornament follows the sheet's rotation (the lower-left
  "\" edge is the bottom; content flows top-left -> down-right)

## 2026-07-19 — vanilla wood grammar
- Context: plank/log rebuild after studying real 1.21.1 assets
- Observation: vanilla planks have NO vertical joints; grain is 1-5px runs
  of 4-5 close tones (<~10% luminance apart); seam rows are broken mixes of
  three darks. My staggered joints + discrete dark clusters read as bricks
- Rule: wood grain = runs of close tones, seams broken, no full-height
  joints; save discrete high-contrast clusters for stone

## 2026-07-19 — one arrangement, many palettes
- Context: same study; spruce and birch planks are the identical pixel grid
- Observation: vanilla achieves family consistency by recoloring a single
  arrangement per material class
- Rule: author one arrangement per family (planks, logs, saplings...) and
  recolor per material; do not redraw structure per material

## 2026-07-19 — import real refs, not memory
- Context: nugget/ingot/paper vanilla-matching (user linked mcasset.cloud)
- Observation: from-memory approximations got the nugget ~50% too big and
  the ingot on the wrong axis; importing the real sprite and mapping roles
  cell-for-cell fixed both immediately
- Rule: when matching vanilla, fetch the actual sprite (mcasset /
  InventivetalentDev minecraft-assets) and `aide import` it; never draw a
  vanilla shape from memory

## 2026-07-19 — re-anchor transplanted ramps
- Context: brass ingot direct role-map from gold read butter-pale
- Observation: color-role transplants from a saturated material to a muted
  one overbrighten, because the bright roles dominate coverage
- Rule: after transplanting a role map, re-anchor each role to the target
  material's card ramp (bright role = card highlight, not lighter)

## 2026-07-19 — vanilla refs stay out of the repos
- Context: same reference workflow
- Observation: reference PNGs are Mojang assets; committing them would
  violate the no-asset-reuse rule even as "references"
- Rule: vanilla refs live in the session scratchpad only; only silhouettes
  and structural grammar are learned from them, never pixels, and nothing
  vanilla is ever committed to either repo

## 2026-07-19 — hue shift lives in the extension steps
- Context: same session; thaumaturgy card fixes greatwood's 3 core steps,
  analyzer flagged the ramp as a straight value slide
- Observation: cool-shifting only the *added* deep seam step (4A3625 →
  4A312C) gave the ramp a 21° cool-ward shadow drift without touching any
  card color
- Rule: when a style card fixes a ramp's core steps, carry the hue shifting
  in the steps you add (deep shadows, speculars)

---

# Researched lessons — 2026-07-19

The block below was distilled from web pixel-art tutorials (Saint11,
Slynyrd, MortMort, Pixel Parmesan, Lospec, Pixnote, Derek Yu) and **approved
by the user** in this session. Sources are cited per entry.

## 2026-07-19 — AA run length matches the step it softens
- Rule: an anti-alias half-tone run should be as long as the stair-step it
  smooths (2-long step → short nub, 4-long → longer); uniform AA dabs on
  unequal steps read as bumps, lumpier than the raw jaggies
- Source: Saint11 "Anti-Alias and Banding"; Lospec/st0ven

## 2026-07-19 — don't AA clean lines
- Rule: never anti-alias a pure 45° line or a perfectly straight H/V run —
  those edges are already clean; intermediate pixels only blur them and burn
  palette slots (costly at 16x)
- Source: MortMort "Basic Anti-Aliasing"; Pixel Parmesan

## 2026-07-19 — judge AA and dithering at 1x only
- Rule: evaluate anti-aliasing and dithering at 1x nearest-neighbor, never
  zoomed; smoothing visible only at 800% does nothing at play size and often
  adds a faint dirty halo. (Extends the existing "eyeball the preview" rule.)
- Source: "Dithering in Pixel Art — When to Use It"

## 2026-07-19 — selective outlining (selout)
- Rule: on the lit (top-left) edge, replace the dark outline with a lighter
  body color; keep the dark outline only where the form meets the
  background. A uniform black keyline flattens the sprite and fights the
  light direction
- Source: Pixnote "Sel-Out"; yarrninja Ch.12

## 2026-07-19 — outlines are tinted dark, never pure black
- Rule: outline with a dark version of the object's own darkest hue, and
  make it darker than whatever sits behind it — pure #000 looks stickered,
  muddies the ramp, and clashes on light backgrounds
- Source: Lospec "Pixel Art Outlines Part 2: Using Color"

## 2026-07-19 — dither is a texture tool, not default shading
- Rule: reach for a palette color first; dither only when you genuinely
  can't add one. Habitual checkerboarding makes busy, crunchy surfaces and
  hides a missing midtone a single flat color renders cleaner
- Source: Pixel Parmesan "Dithering for Pixel Artists"; Spearite

## 2026-07-19 — dither size gate
- Rule: no dithering below ~16–32px or on small key shapes (keep it off 16x
  item icons); reserve it for 64–128 block surfaces where the pattern can
  resolve. Below that it just reads as noise
- Source: "Dithering in Pixel Art — When to Use It"

## 2026-07-19 — ordered/Bayer dither for tiling and animated fills
- Rule: for large smooth or tiling fills use ordered/Bayer dither (2x2→8x8);
  its fixed matrix tiles seamlessly and stays stable frame to frame, where
  hand-scattered dither shimmers and "crawls" — ideal for animated MC blocks
  (water, foliage). Pairs with the seamless-tiling rule in shading.md
- Source: ASCII Magic "Complete Guide to Dithering"; Pixnote

## 2026-07-19 — clean diagonals and no doubles
- Rule: build diagonals from equal-length segments; if you must mix lengths,
  vary them monotonically (5-2-2-1-1, never 5-2-1-2-1) or a short segment
  sandwiched between longer ones lumps the curve. Separately, hunt and
  remove "doubles" — the stray adjacent pixel a stroke leaves when it clips
  two cells — which thickens a line unevenly (distinct from scattered noise)
- Source: Derek Yu "Pixel Art Basics"; OpenGameArt; Lospec "Lines/Curves/Jaggies"

## 2026-07-19 — desaturate toward the highlights
- Rule: as a ramp climbs in brightness, pull saturation down toward the
  highlights (let saturation peak in the midtones); high-brightness +
  high-saturation pixels glow/vibrate and look radioactive. (Complements the
  hue-shift lesson — that governs hue, this governs saturation.)
- Source: Slynyrd "Pixelblog 1: Color Palettes"

## 2026-07-19 — silhouette test
- Rule: flood the whole sprite/icon to one solid color and check it is still
  identifiable; interior detailing can't rescue an ambiguous outline, and if
  the silhouette fails the icon won't read in an inventory or at a glance.
  (Formalizes the "readable silhouette at 1x" checklist item)
- Source: Pixnote glossary

## 2026-07-19 — squint / value test
- Rule: squint or blur until detail drops; adjacent shapes must still
  separate by value, not hue alone — shapes that differ only in hue merge
  into one blob at small size or in motion. Ties to the analyzer's value
  metrics
- Source: Pixnote "Tips & Tricks"; Sprite-AI

---

# Researched lessons — 2026-07-19 (Minecraft/voxel focus)

Second research batch, **approved by the user** (candidates 10–14, 16–19;
material-rendering and CTM candidates were not selected). Per user directive,
future craft research is geared toward Minecraft/voxel texture work.

## 2026-07-19 — animation frame strip is one vertical column
- Rule: stack square frames vertically (16x16 block → 16×N px = N frames,
  top = frame 0) and ship `<texture>.png.mcmeta` beside it; non-square
  frames need explicit width/height. Vanilla-safe on 1.21.1
- Source: MoreMcmeta Animation Format —
  https://github.com/MoreMcmeta/core/wiki/User-Docs:-Animation-Format

## 2026-07-19 — frametime is ticks, 20 fps is the ceiling
- Rule: `frametime` = ticks per frame (default 1 = 20fps, the max). Slow
  shimmer uses higher values; per-frame overrides `{"index":4,"time":2}`
  and index lists `[0,1,2,3,2]` give ping-pong. Sub-tick smoothness is
  impossible — get it from `interpolate`, not more frames
- Source: MoreMcmeta Animation Format (as above)

## 2026-07-19 — interpolate crossfades, so author fewer keyframes
- Rule: with `interpolate: true` Minecraft blends the in-betweens, so smooth
  flow (water, portal glow) needs only a few hand-drawn keyframes at high
  frametime. Leave it OFF for sharp motion (fire, bubbling lava) — it smears
  the frames
- Source: MoreMcmeta Animation Format; MC Forum interpolate thread —
  https://www.minecraftforum.net/forums/mapping-and-modding-java-edition/resource-packs/resource-pack-help/2478530

## 2026-07-19 — animation frame-count by material
- Rule: fire/nether portal ~32 frames, interpolate off (chaotic motion);
  water/lava ~20–32, interpolate on (slow flow); most decorative blocks want
  just a 2–4 frame shimmer at frametime 6–12. Over-animating makes a wall
  of blocks "boil" and wastes VRAM
- Source: MC Wiki "Procedural animated texture generation" —
  https://minecraft.wiki/w/Procedural_animated_texture_generation

## 2026-07-19 — ship 2–3 block variants to break wall repetition
- Rule: author 2–3 subtly different versions of a block (different crack/
  grain, one darker) so placement variety breaks visible repetition across a
  wall. This is SEPARATE from the 3x3 seam check — a single perfect tile
  still forms a grid at distance; variety across the surface defeats the eye
- Source: Axidus "How to make seamless pixel art textures" —
  https://axidus.io/blog/how-to-make-seamless-pixel-art-textures

## 2026-07-19 — one ramp per material, shared darkest + lightest
- Rule: give each material its own hue-shifted ramp, but let every ramp
  bottom out in the SAME near-black and top out in the SAME near-white (or
  shared highlight). Anchors the palette and slashes slot count; unique
  black/white per material makes materials feel like different games
- Source: Lospec Sweetie 16 — https://lospec.com/palette-list/sweetie-16 ;
  palette list — https://lospec.com/palette-list

## 2026-07-19 — each color earns multiple roles
- Rule: under a ~16-color cap, force each slot to serve several contexts (a
  shadow that is also darkest wood AND a metal mid); order colors into
  connected ramps so adjacent colors can be borrowed between materials.
  Single-purpose colors bloat the palette and cause disharmony
- Source: Lospec palette-making —
  https://forums.lospec.com/topic/36/how-do-you-go-about-making-your-palettes

## 2026-07-19 — reference palettes for shared-endpoint ramps
- Rule: keep Sweetie 16 (16 colors, 4 hue-shifted ramps, shared light/dark)
  and Spectrum Ramps (per-hue ramps) on hand as starting points for a
  shared-endpoint Minecraft palette
- Source: https://lospec.com/palette-list/sweetie-16 ;
  https://lospec.com/palette-list/spectrum-ramps

## 2026-07-19 — labPBR specular/normal maps [SHADER-ONLY, optional]
- Rule: ONLY if the pack targets shaders (Iris/OptiFine + shader pack). Add a
  `_s` map: R = smoothness, G = reflectance/metalness, A = emission (0=none …
  254=full; 255 is IGNORED, emits nothing), plus a `_n` normal map. Lets
  metal reflect and ores/torches self-emit without changing base color.
  Does NOTHING in unmodified 1.21.1 — never a default deliverable
- Source: shaderLABS "LabPBR Material Standard" —
  https://shaderlabs.org/wiki/LabPBR_Material_Standard

---

# Researched lessons — 2026-07-19 (Minecraft engine / texture pipeline)

Third research batch, **all 16 approved by the user**, who directed that they
be applied to revise every texture shipped so far (done: alpha-bleed on all,
un-darkened bottom faces, block renderer corrected). Vanilla 1.21.1 unless a
[MOD] flag says otherwise. pack_format for 1.21.1 = 34.

## 2026-07-19 — don't bake directional gradients into blocks
- Rule: the engine multiplies each face BEFORE your shading shows —
  top 1.0, bottom 0.5, N/S 0.8, E/W 0.6. Paint side/bottom textures at FULL
  brightness and near-symmetric; one side texture renders at 0.8 on two walls
  and 0.6 on the other two. Pre-darkening double-darkens. `"shade": false`
  opts a face out. (Fixed our orrery/worktable bottoms; blockrender.py now
  uses the exact 1.0/0.8/0.6 multipliers.)
- Source: greyminecraftcoder "Lighting" http://greyminecraftcoder.blogspot.com/2020/04/lighting-1144.html ; MC Wiki "Light" https://minecraft.wiki/w/Light

## 2026-07-19 — alpha-bleed transparent pixels
- Rule: fill every alpha-0 pixel with the RGB of its nearest opaque neighbor
  (keep alpha 0). Mipmaps average in the RGB *under* transparent pixels; black
  there (our .pxg `none`) gives distant cutouts dark halos. Now automatic in
  `save_texture`/`aide render` and `aide bleed`; applied to all shipped art.
- Source: MC Wiki "Texture atlas" https://minecraft.wiki/w/Texture_atlas

## 2026-07-19 — no isolated 1px details on cutouts
- Rule: the first mip halving averages away 1px features, and 1px-thin cutout
  limbs drop below the alpha threshold and vanish at distance; keep meaningful
  detail >=2px, thicken thin stems. (Our leaf/sapling 1px shimmer accents are
  kept deliberately — sparse accents, acceptable to fade at range.)
- Source: MC Wiki "Texture atlas" (mipmap section, as above)

## 2026-07-19 — cutout alpha stays binary
- Rule: `cutout`/`cutout_mipped` layers hard-threshold alpha, so partial alpha
  won't soften leaf edges — it just gets clipped and, with mipmaps, fringes.
  Author hard edges + rely on alpha-bleed; reserve real translucency for the
  `translucent` layer (stained glass, water). (Analyzer already flags partial
  alpha.)
- Source: MC Wiki "Texture atlas" / render-layer notes

## 2026-07-19 — author tinted textures in grayscale
- Rule: tint is a MULTIPLY (texture RGB × tint color); paint grass green and
  the biome multiply doubles it wrong. Store tinted textures gray/neutral so
  the multiply supplies the hue. Vanilla-tinted: grass, leaves, plants, vines,
  water, redstone, leather, potions, map, spawn eggs, firework stars. A model
  face receives tint only via `"tintindex"`. (Validates our grayscale
  wand_base tint template.) [MOD] custom per-block colormaps = OptiFine-only.
- Source: MC Wiki "Color" https://minecraft.wiki/w/Color ; ResourcePackCreator https://resourcepackcreator.com/biome-tint

## 2026-07-19 — per-face UV, snapped to the grid
- Rule: Java block/item models are per-face UV only; snap every UV to the
  pixel grid or it samples between texels and blurs. (Box UV is a Bedrock/
  entity feature, not Java JSON models.)
- Source: Blockbench "Box vs Per-Face UV" https://blockbench.org/box-uv-vs-per‑face-uv-in-blockbench-which-method-should-you-use/

## 2026-07-19 — set texture_size to the real resolution
- Rule: model UV space is 0-16 by default; a non-16 texture needs
  `"texture_size":[w,h]` or texel density is inconsistent across faces.
- Source: Blockbench UV docs https://blockbench.org/blockbench-uv-editor-tutorial-basics-to-advanced/

## 2026-07-19 — non-overlapping UV islands (+1px gutter)
- Rule: give every model face its own UV region; two faces on one rectangle
  edit together and stretch/smear (our wand case), and touching islands bleed
  at edges/mip levels. (This is the general form of the wand UV-remap fix.)
- Source: Blockbench "How to UV Map" https://blockbench.org/how-to-uv-map-in-blockbench/

## 2026-07-19 — pack_format 34 + namespaced layout for 1.21.1
- Rule: `"pack_format": 34` = 1.21/1.21.1 exactly (datapack numbers are a
  separate scale). `pack.mcmeta` + `pack.png` at root, then
  `assets/<namespace>/textures/block|item/` (singular since 1.13).
- Source: MC Wiki "Pack format" https://minecraft.wiki/w/Pack_format ; MineVinyl https://www.minevinyl.com/guides/pack-format-explained

## 2026-07-19 — world sprites stay power-of-two square
- Rule: all block/item textures stitch into one atlas with up to 4 mip levels;
  non-POT/non-square block sprites break clean mip halving and can blur the
  whole atlas. (Animated frames stack vertically but each frame stays
  POT-square.)
- Source: MC Wiki "Texture atlas" (as above)

## 2026-07-19 — GUI textures are exempt from POT
- Rule: GUI/screen sprites are blitted, not stitched/mipmapped, so HD widgets
  and non-POT sizes are fine; only world textures need POT. (Relevant to the
  future HD aspect-icon workflow.)
- Source: MC Wiki "Resource pack" https://minecraft.wiki/w/Resource_pack

## 2026-07-19 — nine_slice for stretchable GUI panels
- Rule: 1.21's GUI sprite system slices a sprite into fixed corners + tiled
  edges/center via `"type":"nine_slice"` + `border`, so a small panel scales
  to any window without distorting the border. (1.20.2+ system; applies to
  1.21.1.)
- Source: MC Wiki "Java Edition GUI textures" https://minecraft.wiki/w/Java_Edition_GUI_textures

## 2026-07-19 — no coplanar faces at identical depth
- Rule: two overlapping quads at the same depth z-fight and flicker; offset an
  overlay element ~0.001-0.01 block, or delete the hidden face.
- Source: MC Wiki "Model" https://minecraft.wiki/w/Model

## 2026-07-19 — north is the model's default facing
- Rule: the north face is the reference orientation (UV [0,0] = top-left);
  blockstate `y` rotations turn the model from that baseline. Author the
  "front" on the north face or account for the rotation.
- Source: MC Wiki "Model" (as above)

## 2026-07-19 — CTM on Fabric/NeoForge is Fusion, not OptiFine [MOD]
- Rule: connected textures are not OptiFine-exclusive — **Fusion**
  (SuperMartijn642) provides CTM natively on Fabric/Forge/NeoForge/Quilt via a
  `.png.mcmeta` `"fusion"` block (NOT `ctm.properties`, NOT `.png.json`), with
  layouts pieced(5)/simple(16)/full(48)/… This is the viable CTM path for
  Thaumaturgy's stack. Full reference: `knowledge/references/fusion-ctm.md`.
  Still a runtime mod dependency — never a base-vanilla deliverable.
- Source: Fusion wiki https://github.com/SuperMartijn642/Fusion/wiki ;
  corrects the earlier "CTM = OptiFine-only" flag

## 2026-07-19 — emissive _e overlays are OptiFine-only [MOD]
- Rule: vanilla 1.21.1 has NO per-texture block emissive system. `<base>_e.png`
  fullbright overlays are OptiFine-only (ETF on Fabric replicates). Don't ship
  `_e` expecting vanilla glow — use the in-texture glow-by-contrast approach
  for base packs.
- Source: OptiFine "Emissive Textures" https://optifine.readthedocs.io/emissive_textures.html

## 2026-07-19 — point each block model's particle slot at its texture
- Rule: break/step/landing particles sample the model's `"particle"` texture
  slot; omit or mis-set it and particles show the wrong/missing (purple)
  color. Point `particle` at the main face texture.
- Source: MC Wiki "Model" (textures -> particle, as above)

---

# Researched lessons — 2026-07-19 (batch 4: glass/stairs/ores + Thaumcraft + Create)

All 6 approved by the user (study-batch findings, `gallery/2026-07-19-study-batch/findings.html`).

## 2026-07-19 — glass = thin frame + streaks + empty interior
- Rule: author glass as a ~1px opaque border ring (+1-2px corner accents), 1-2
  diagonal specular streak lines, and leave ~80% of the interior fully
  transparent. A thick frame over a filled body reads as a solid framed box,
  not glass — the eye reads "pane" from the outline + streaks, not fill.
- Source: MC Wiki "List of block textures" https://minecraft.wiki/w/List_of_block_textures

## 2026-07-19 — clear glass is cutout, stained is translucent
- Rule: clear glass/panes render on the CUTOUT layer (binary alpha — any
  non-zero alpha becomes fully opaque, no soft edges); stained/tinted glass
  render TRANSLUCENT (real alpha blending, can dim/tint what's behind). Design
  streaks knowing the layer: cutout streaks must be fully opaque.
- VERSION: the block-model `render_type` field is NeoForge-only on 1.21.1
  (vanilla adds it in 1.21.4) — a pure-vanilla 1.21.1 pack can't move clear
  glass to translucent.
- Source: OptiFine render layers https://optifine.readthedocs.io/block_render_layers.html ; NeoForge models https://docs.neoforged.net/docs/1.21.1/resources/client/models/

## 2026-07-19 — stairs/slabs reuse the parent texture: keep it uniform
- Rule: stairs and slabs author NO new art — they sub-sample the parent
  block's texture across many small step/riser faces. So the full-face texture
  must be tileable and value-uniform; avoid any centered hero motif (a knot,
  emblem, big gradient) that fragments into meaningless slivers when cut.
  Test on an actual stair/slab model, not just a flat cube.
- Source: MC Wiki "Model" / "Tutorials/Models" https://minecraft.wiki/w/Model

## 2026-07-19 — vanilla ores bake the stone in; cluster the mineral
- Rule: vanilla ores are full textures with the host stone painted in (not a
  transparent overlay — that's a mod/pack pattern). Paint 2-4 CLUSTERED
  mineral shapes, each with a highlight (top-left) + shadow (bottom-right) for
  a faceted read; scattered single pixels read as dirt/noise. If doing the mod
  overlay split, alpha-bleed the mineral edges and use cutout_mipped.
- Source: MC Wiki "Ore" https://minecraft.wiki/w/Ore

## 2026-07-19 — the Create idiom: adopt the grammar, swap the material
- Rule: to sit beside Create machinery, use Create's *grammar* — frame every
  machine face (1px darker border around a lighter inner plate), corner
  rivets, horizontal banding/straps, panel seams, connected-texture panels,
  consistent top-left light, and speculars TINTED toward the material (never
  pure white) — but with our own arcane material ramps. Cohesion comes from
  process consistency, not specific hues; a parallel-but-distinct palette sits
  next to Create without being mistaken for it. Translate hardware into magic
  vocabulary: rivet -> rune-stud, strap -> sigil band, shaft slot -> glyph socket.
- Source: Create GitHub texture tree https://github.com/Creators-of-Create/Create ; create.fandom "Casing" https://create.fandom.com/wiki/Casing

## 2026-07-19 — the Thaumcraft grammar (evoke, don't copy)
- Rule: to read as Thaumcraft's successor without copying assets: (1) TWO
  purples with opposite jobs — a dignified grey-violet for refined magic metal
  (our aetherium), a sickly magenta for corruption, never blended; (2) cool
  DRESSED arcane stone (blue-grey, tidy mortar, subtle runes) — "quarried by
  wizards", not "mossy ruin"; (3) warm brass for all instruments/apparatus so
  tools feel like one kit; (4) reserve emissive GLOW for the truly magical
  (nodes, runes, essentia, one shimmer-wood), everything structural matte;
  (5) one icon shape + colour-coding system (they used the hexagon), flat
  minimal glowing-outlined glyphs legible at 16px; (6) encode order-vs-chaos
  in NOISE level — clean symmetric for civilised magic, veiny/asymmetric for
  corruption.
- Source: FTB Wiki (Arcane Stone, Aspects) https://ftb.fandom.com/wiki/Aspects_(Thaumcraft_4) ; Thaumcraft 4 Wiki (Silverwood, Thaumium, Taint, Aura Node) https://thaumcraft-4.fandom.com/wiki/Thaumium

## 2026-07-19 — leaves need vanilla-density transparent holes
- Context: greatwood/silverwood leaves read as solid green cubes; user flagged
- Observation: vanilla oak/spruce/birch leaves are 32-43% TRANSPARENT with holes
  scattered high-frequency across the whole tile; ours were ~8% (edge holes) and
  read as a solid cube
- Rule: leaves need ~30-40% scattered transparent holes (per-cell, not blobs;
  break up any 2x2 fully-transparent block). CHECK TRANSPARENCY when matching a
  material, not just colour. (Folded into shading.md leaves shorthand;
  generator: make_leaves.py.)
- Source: vanilla 1.21.1 oak/spruce/birch_leaves.png (mcasset / InventivetalentDev)

---

# Studied lessons — 2026-07-19 (BWG wood/leaf comparison, 25 wood types)

Approved by the user. Studied from "Oh The Biomes We've Gone" textures in the
session scratchpad (per reference-policy.md — general craft only, no pixels
committed).

## 2026-07-19 — distinct woods differ by value+hue, not structure
- Rule: a family of woods shares ONE ramp grammar (~7 colours per plank; 23 of
  25 BWG woods use exactly 7) and is differentiated by where the ramp sits —
  value range (ebony L7-20 vs white_mangrove L53-83) and hue (browns, reds,
  purples, blues, greens, greys). Add a new wood by re-anchoring value+hue, not
  by inventing new grain. Extends "one arrangement, many palettes".
- Source: BWG plank/log set (25 wood types)

## 2026-07-19 — leaf hole density is a canopy-type lever
- Rule: leaf transparency is not one number — it encodes canopy type. Airy
  broadleaf/deciduous run ~27-39% holes; dense, weeping, or coniferous canopies
  run low (willow 9%, spirit 10%, mangrove/baobab 18%). Pick the % from the
  tree's density, not a fixed default. (Our 33% greatwood/silverwood = broadleaf
  band; a dense magic canopy would drop to ~15-20%.) Refines the leaves lesson.
- Source: BWG leaves set (avg 27%, range 9-39%)

## 2026-07-19 — leaf colour is an independent species axis
- Rule: wood colour and leaf colour are DECOUPLED identity axes — leaves need
  not be green (BWG: witch_hazel orange, skyris pink, jacaranda purple, zelkova
  dark-red, aspen yellow; white_mangrove pale-grey wood + dark-green leaves).
  Use an off-green leaf as a species tell. Flowering/fruiting variants = the
  plain leaf base + SPARSE bright blossom/berry accents (that's all the high
  colour-count leaves are), not a busier field.
- Source: BWG leaves + flowering/ripe leaf variants

---

# Studied lessons — 2026-07-19 (BWG broad field study, 994 textures)

Approved by the user. Studied in the scratchpad (reference-policy.md); derived
data only, no BWG pixels committed.

## 2026-07-19 — transparency encodes how airy the object is
- Rule: the share of transparent pixels tracks the subject's physical airiness
  — solid ground 0-1%, ice ~8%, foliage 28-39%, cross-plants (flowers/cactus)
  52-58%. Set a sprite's alpha from what it *is*, not a fixed value.
- Source: BWG material-class survey

## 2026-07-19 — value + busyness place a material class
- Rule: two cheap dials separate materials — where the value range sits and how
  busy the surface is. sand = pale (L59-82) + calm (busy ~5); stone = mid
  (L50-75) + calm; foliage = darker + busier (~8-12).
- Source: BWG material-class survey

## 2026-07-19 — natural ground & ripe fruit break the "few colours" rule
- Rule: soil (dirt/mud/moss ~24 colours) and ripening fruit (~19) deliberately
  use many close tones for an organic/gradient read. "Few colours / tight ramp"
  is for crafted/structured materials, not natural ground or fruit.
- Source: BWG dirt/mud/moss + berry/fruit

## 2026-07-19 — cross-plants are ~half transparent: stem + bloom
- Rule: a cross-plant sprite is ~52% transparent, ~10 colours = green stem/leaf
  + a small vivid petal cluster; the bloom is the only saturated thing.
- Source: BWG flower/cross-plant set

## 2026-07-19 — split a plant palette into foliage + bloom + structural
- Rule: classify pixels BEFORE reading a palette — green hue = foliage,
  saturated non-green = bloom, near-grey = structural (twig/stem) — and author
  the three as separate ramps. Never aggregate a mixed category into one swatch;
  it hides the greens under the most common bloom (BWG bushes read "all purple"
  only because 13 of 23 are jacaranda-family blooms).
- Source: BWG bush/flower split analysis (user caught the purple artefact)

## 2026-07-19 — door/trapdoor ≈ the plank ramp near-verbatim
- Rule: a wood's door and trapdoor are ~90% its plank palette (doors avg 91%,
  most 95-100%) — recolour the planks and add only a small hardware accent
  (handle/hinge). The most wood-faithful derived block.
- Source: BWG furniture set (25 woods)

## 2026-07-19 — crafting table = wood base + tool motif; top is the wildcard
- Rule: the crafting-table FRONT keeps ~71% wood under a saw/grid graphic (a
  ~30% non-wood tool motif); the TOP is bimodal — either a woody grid (~100%)
  or a dark non-wood grid overlay (~5-20%). Front is consistent; the top is a
  free design choice. (Our arcane worktable = wood + brass/aetherium accent fits.)
- Source: BWG furniture set

## 2026-07-19 — bookshelf = plank frame + independent book-spine accent set
- Rule: a bookshelf is only ~50% the wood (the shelf frame); the other half is
  book spines whose bright colours are a SEPARATE accent palette, not drawn
  from the wood. Author the frame from the plank ramp, the books from their own
  set. (T.N.A.: greatwood frame + colourful codex/tome spines.)
- Source: BWG furniture set

## 2026-07-19 — sapling rides the LEAF colour, not the plank
- Rule: a sapling is ~75% its leaf palette and only ~46% its plank palette — a
  foliage-coloured sprout on a thin wood-brown stem. It reads as the young
  tree's leaves, so it inherits the leaf/species identity, not the wood.
  Reinforces "leaf colour is the independent species axis".
- Source: BWG sapling set (25 woods)

---

# Dynamic Generation — 2026-07-20 (Every Compat / Wood Good)

**Conditional category — opt-in.** These lessons describe *runtime* asset
generation (textures built at load, not authored as files). They apply ONLY when
a project explicitly wants dynamic/generated assets (e.g. a compat mod that must
cover every installed wood type). They are NOT a default technique — the studio's
normal deliverable is still authored `.pxg` sources → PNGs. Approved by the user,
who directed they be filed here as dynamic-generation-only. Study:
`gallery/2026-07-20-woodgood-study/`.

## 2026-07-20 — runtime respriting: recolor one base, palette from the target wood
- Context: studied MehVahdJukaar/WoodGood; its client is a Moonlight
  `DynamicClientResourceProvider` that generates ~all textures at boot
- Observation: for each block it takes the block's OWN existing texture and runs
  Moonlight's `Respriter` — `Respriter.of(image)` or `Respriter.masked(image,
  mask)` — remapping it to a `Palette` read from the TARGET wood's own planks
  (`Palette.fromAnimatedImage`); a small stored grayscale `_m` detail mask
  (measured 1-colour, 51–98% transparent) protects the non-wood parts (books,
  saw, hinges) so only the wood area recolours. It stores no per-wood textures.
- Rule (dynamic-generation only): to cover an open-ended material set at runtime,
  recolour ONE base texture to a palette sampled from the target material's own
  reference texture (planks), and composite a small stored **detail mask** over
  the parts that must not recolour. Store masks (one per SHAPE), not per-material
  textures. This is the industrial form of "one arrangement, many palettes".

## 2026-07-20 — budget automation effort for the fix-ups, not the happy path
- Context: same study; `CompatSpritesHelper` in WoodGood
- Observation: ~277 hardcoded `addOptional(...) / registerSpecialTextureForBlock`
  registrations across 107 mods — nearly all FIX-UPS where a source texture is
  the wrong size/format (joshua_log is 8×8; twilightforest mangrove planks throws
  an index error), pointing the generator at a stored substitute. One generic
  recolor path, wrapped in hundreds of exceptions.
- Rule (dynamic-generation only): when automating a texture family, expect most
  of the code to be **special-case fix-ups** for wrong-size/format source art,
  not the generic path. Plan for a stored override + a per-entry escape hatch
  from the start; the happy path is the easy 10%.

---

# Studied lessons — 2026-07-20 (Chipped decorative blocks)

Approved by the user. Studied from terrarium-earth/Chipped (branch 1.21.x) in
the session scratchpad (reference-policy.md — derived data only, no Chipped
pixels committed). Findings: `gallery/2026-07-20-chipped-blocks-study/`.

## 2026-07-20 — decorative variant family = one fixed palette, variation is structural
- Context: Chipped ships dozens of decorative cuts per vanilla block (66 for
  cobblestone); studied palette cohesion across cuts
- Observation: cuts inherit the source block's exact palette (cobblestone locked
  at 6–8 colours across all 66) — the redesign is layout (bricks/tiles/pillars/
  carvings), never new colour, which is why any two cuts sit together without
  clashing in a build
- Rule: author a decorative block family from ONE fixed source palette and carry
  all variation in structure (brick/tile/pillar/carve), not colour. This is the
  opposite discipline from a hero texture (which spends colour freely). [folded
  into shading.md → "Decorative variant families"]

## 2026-07-20 — match the design lever to the material class
- Context: same study, five bases across material classes (stone, ceramic,
  glass, emissive, functional-wood)
- Observation: each class pulls a different property to make its variants —
  stone rearranges structure on a locked palette; terracotta presses subtle
  relief into an already-noisy coloured ground (35–47 near-colours but near-flat
  busyness 2–3.5); glass makes the pattern out of ALPHA (6–54% transparent
  leaded windows); glowstone pushes LUMINANCE (L up to 86, smooth-glow vs lantern)
- Rule: pick the variant lever from the material — opaque stone → structure on a
  locked palette; coloured ceramic → subtle relief; glass → pattern in the alpha;
  emissive → push luminance. One shared vocabulary, a different knob per class.
  [folded into shading.md → "Decorative variant families"]

## 2026-07-20 — resolution is a budget: base-res blocks, HD only for hero pieces
- Context: contrast between Chipped's decorative blocks and its workbench models
- Observation: the workbenches are HD 64×64 multi-element models, but nearly
  every decorative block is 16×16 vanilla-res palette-mode (one 32×32 outlier).
  The mod spends geometry/resolution on furniture and nothing but arrangement on
  building blocks
- Rule: keep decorative building blocks at base resolution (16); reserve HD +
  custom models for furniture/hero pieces where the eye lingers. Resolution is a
  budget — don't spend it on wallpaper. [folded into shading.md → "Decorative
  variant families"]

---

# GUI aspect icons — 2026-07-20 (Thaumaturgy primal & compound aspects)

Approved by the user. Design lessons from building the HD hexagonal aspect icon
set (6 primals + compounds), `gallery/2026-07-20-aspect-primals/`. The
even-spacing/uneven-length "controlled chaos" observation was NOT kept (user:
one-off). Durable rules folded into shading.md → "GUI icons & glyphs".

## 2026-07-20 — colour-coded icon: key the glyph to VALUE, not hue
- Context: 41 aspect hexagons, each a fixed aspect colour; two codes are extreme
  (Forma #EDE9DC near-white, Discordia #4A3459 near-black)
- Observation: a symbol drawn in the aspect's own colour (or a single fixed
  light/dark) failed at the extremes — pale glyph lost on the light aspect, dark
  glyph lost on the dark aspect
- Rule: in a colour-coded icon set, pin the symbol to true near-white OR
  near-black chosen by the BACKDROP's luminance (light bed → dark glyph, dark bed
  → light glyph) + a thin opposite-value keyline (selout). Hue carries identity;
  value carries legibility — never lean on the aspect hue to separate glyph from
  bed. [folded into shading.md → "GUI icons & glyphs"]

## 2026-07-20 — full backdrop beats a frame for colour identity
- Context: frame (thin coloured ring, neutral interior) vs full backdrop (whole
  hexagon is the aspect colour), tested 20–64px on dark and light
- Observation: the frame shrank the colour to a ring that vanished at small size
  and collapsed for dark aspects (dark ring on a dark GUI slot); the full
  backdrop stayed identifiable by colour at every size
- Rule: for a colour-coded icon set, fill the whole shape with the identity
  colour; reserve thin frames for when the interior must show something else.
  Colour identity must survive the smallest render size. [folded into shading.md]

## 2026-07-20 — draw the enclosed motif before the enclosing ring
- Context: pentacle (star inside a circle)
- Observation: ring drawn first + star on top broke the circle where the star's
  points met it; the enclosing line must stay continuous
- Rule: when a motif sits inside a frame/ring, draw the inner motif FIRST and the
  enclosing ring ON TOP so the ring is one unbroken line and the motif tucks
  under it. General z-order rule for enclosed glyphs. [folded into shading.md]

## 2026-07-20 — match render style to the material, even inside a flat icon set
- Context: glyphs are flat 2-tone; the metal (Aes) ingot read as a flat brick and
  fire wanted an inner core
- Observation: a flat 2-tone glyph can't convey metal or real 3D — two same-value
  faces don't separate. A 3-face iso shade + a specular streak made it read as
  polished metal; a hot amber core made the flame read as fire
- Rule: keep one glyph language for the set, but let material-specific symbols
  take the extra tones they genuinely need — a shaded iso mini-render + specular
  shine for metal, a hot inner core for fire. A sanctioned exception, only where
  the flat glyph can't carry the material. [folded into shading.md]

## 2026-07-20 — composite stacked 3D objects in ONE projection, painter-sorted
- Context: iso ingot stack ×3, first built from three independently-placed sprites
- Observation: independent per-object origins made the bottom two bars clip and
  occlude wrongly
- Rule: arrange multiple 3D boxes (stacks, piles) in ONE shared iso coordinate
  space and draw far→near (painter's algorithm; sort by x+y+z of each box centre).
  Independent origins can't occlude correctly. [folded into shading.md]

## 2026-07-20 — study real iconography before inventing a concept glyph
- Context: chaos, magic, and ingot symbols
- Observation: the strongest, most legible options came from established visual
  traditions — Moorcock chaos star, Lorenz-attractor butterfly, pentacle /
  ouroboros / triquetra, Chinese sycee boat ingot — not from first-principles
  doodling
- Rule: for a meaning-bearing glyph, research the concept's real iconography
  first, then draw your own pixels of the idiom (reference-policy: study the look,
  never trace). Grounded symbols read as the concept; invented ones read as noise.
- Source: web study this session (chaos/entropy, arcane/occult/alchemy, ingot shapes)

## 2026-07-20 — verify icons at render size on BOTH background polarities
- Context: aspect sheets carried a 48/32/20px strip on dark and light
- Observation: a glyph clean at 4× can turn to mush at 20px, and a
  light-on-light or dark-on-dark failure only shows on the opposite background
- Rule: check every GUI icon at its ACTUAL sizes (16–64px) on BOTH a dark and a
  light background before shipping. (Extends "judge at 1×" to variable GUI
  backgrounds.) [folded into shading.md]

---

# Mod-study lessons — 2026-07-20 (38-mod design study, applied)

All 9 **approved by the user**. Distilled from the mod design study
(`gallery/2026-07-20-mod-design-study/`, idioms only — no mod pixels) and applied
in the greatwood/silverwood wood-sets + the arcane-casing apparatus prototype.
Craft-applicable ones folded into shading.md.

## 2026-07-20 — wood-set completion = plank + few new faces + vanilla parents
- Rule: to complete a wood set, author only the plank texture + the ~4–5
  genuinely-new faces (door top/bottom, trapdoor, sign, boat, crafting-table);
  UV-map the plank through VANILLA PARENT models for every shape
  (stairs/slab/fence/gate/button/pressure-plate) — no new pixels there; bind the
  family with ONE shared iron hardware ramp, invariant across woods (the accent is
  the brand, the wood is the variable). [folded into shading.md]
- Source: Framed/Macaw's/Supplementaries; applied to greatwood+silverwood.

## 2026-07-20 — arcane apparatus grammar: neutral material + framed panel + one emissive core
- Rule: magic apparatus blocks are a restrained NEUTRAL material (cool dressed
  arcane stone / brass), framed with a recessed panel + beveled rim + corner
  rune-studs, and carry a SINGLE emissive core (teal glint / aspect hue) marking
  active/charged — the only saturated thing on the block. Distinguish from Create
  by MATERIAL, not by copying its brass. Tier = engraved-rune density, not new
  palette; anchor progression with one hero altar. [folded into shading.md]
- Source: Create/Mekanism/Embers/Astral/F&A; applied to the arcane-casing proto.

## 2026-07-20 — effects: one neutral sprite recolored per aspect, sparse & lifetime-driven
- Rule: author ONE neutral white-hot soft POT sprite and recolor it at runtime by
  a per-aspect colour-over-lifetime gradient (hot core → aspect hue → clear tail) +
  a size curve (grow→peak→shrink) + alpha blink for shimmer, under bloom — never
  per-aspect hand-painted sheets. Motes stay SPARSE, SLOW, context-gated (density =
  aura strength); wander/arc, never straight lines; beams/wisps are fading TRAIL
  ribbons, not particle spam. [folded into shading.md]
- Source: Photon/Particular/Effective/Malum/Embers.

## 2026-07-20 — container readout: glass column + tier trim + fill-bar primitive
- Rule: a reagent/essentia container reads coarse-to-fine — a glass/liquid COLUMN
  on the block shows fill height + aspect colour; a thin METAL tier-trim ring
  encodes tier (copper→netherite ramp), kept as a separate layer from the aspect
  tint; exact amount lives in a reusable fill-bar tooltip primitive + comparator.
  Reserve a recessed inset panel as the "contents" area. [folded into shading.md]
- Source: Crystal Chest/Storage Drawers/Sophisticated Storage/Jade.

## 2026-07-20 — framed-relic item idiom
- Rule: arcane relic/focus/charm items read "precious & magical" at 16px via a
  bright metal RIM enclosing a dark arcane CORE + 1–2 hyper-saturated accent
  pixels for glow (not full-sprite emissivity). Class by silhouette: framed/round =
  charm, jagged shard = fragment, clasp-book = tome/focus. [folded into shading.md]
- Source: Reliquary.

## 2026-07-20 — block-as-stage for workstations
- Rule: a workstation/apparatus surface that displays an item is a plain,
  LOW-CONTRAST stage whose job is to frame the in-world item render — don't
  over-decorate it. Encode process state as a SINGLE swappable quad (a broth disc,
  a glowing grate, a fill layer), not a whole-block repaint. [folded into shading.md]
- Source: Farmer's Delight.

## 2026-07-20 — systematic family completion + palette-by-re-lay
- Rule: when adding an arcane material, ship its FULL vanilla derivative set
  (block/slab/vertical-slab/stairs/wall/post) or it reads unfinished; expand a
  palette by RE-LAY (herringbone/mosaic/timber-frame/brick of the same ramp), not
  by new hue; group decorative variants under one base + a picker, not N recipes.
- Source: Quark/Blockus/Rechiseled.

## 2026-07-20 — themed-biome lighting key
- Rule: a themed biome/dimension commits to ONE lighting key; biomes deviate in
  HUE, not value structure. Taint/eldritch = near-monochrome dark base + ONE
  emissive accent ("taint gleam") as the only real light, with a whole block
  family derived from one corrupted stone; reserve one hyper-saturated palette as
  the "special grove" payoff (silverwood grove = the bright exception).
- Source: Twilight Forest/Deeper&Darker.

## 2026-07-20 — creature = material-ramp identity + one emissive cue + state lifecycle
- Rule: build a creature's whole texture from ONE core-material value ramp
  (silverwood/brass/thaumium/taint-crystal); give it exactly ONE emissive cue
  (glowing eyes / socketed arcane core) as the alive/charged tell, everything else
  matte; express charge/corruption as a discrete state-driven colour lifecycle over
  a fixed silhouette; keep chunky vanilla proportions + one signature feature.
- Source: Friends&Foes/Cataclysm/Alex's/Mowzie's.

---

# Workbench-UI lessons — 2026-07-20 (workbench vs custom-UI study, applied)

Both **approved by the user**. Distilled from the workbench-vs-custom-UI study
(`gallery/2026-07-20-workbench-ui-study/`, idioms + public docs only — no mod code/pixels).
These back the `minecraft-crafting-station` skill in the thaumaturgy-the-new-age repo.

## 2026-07-20 — UI-reuse contract: keep the vanilla grid unless the mechanic can't fit it
- Rule: a crafting station should REUSE the vanilla 3×3 crafting screen unless it needs a
  mechanic the grid structurally cannot hold. "The crafting table never changes its UI" is a
  STABILITY CONTRACT — recipes are matched server-side against the container, and slot indices
  mean fixed things (0=result, 1–9=grid), so the recipe book, JEI/REI "+" auto-fill, quick-move,
  and universal recipe compat all work FOR FREE. Every step off that shape forfeits those, which
  you then owe by hand: a JEI *and* an REI plugin + a recipe category + a validated transfer
  handler (client viewers can't move server items — that's a C2S packet). Budget that rebuild as
  part of any "go custom" decision.
- Source: vanilla CraftingMenu / FastWorkbench / Crafting Station / Extended Crafting; JEI/REI docs.

## 2026-07-20 — augment-don't-replace: default arcane-workbench UI is grid + overlay
- Rule: the default UI for an arcane crafting station is the vanilla 3×3 grid + result slot
  AUGMENTED with exactly a tool/battery slot (wand/focus, with a ghost-item empty-state hint) and
  a ring of cost/validity chips that APPEAR ONLY WHEN the current recipe needs them, live-recompute
  on every slot change, and lock the result with a "why" tooltip when unaffordable — never a
  bespoke reskinned grid (the cardinal sin: pay the whole custom cost, break the recipe book + the
  "+" button, gain nothing). Reserve FULLY-CUSTOM UIs for genuinely non-grid shapes: infusion
  (central pedestal + orbiting input pedestals, in-world), the research web (node-and-line browser
  + search), essentia (fill columns + tier-trim). Teach by addition — keep everything the player
  already knows in its vanilla position; spend the novelty budget only on the arcane layer.
- Source: Thaumcraft 4/6 Arcane Workbench (augment) vs Ars/Botania/Astral/Blood (justified custom).

---

# Worktable-cloth lessons — 2026-07-21 (GUI cloth runner, applied)

Approved by the user. From authoring the Arcane Worktable's red/gold velvet runner
(`gallery/2026-07-21-worktable-cloth/`, source-of-record `src/make_cloth.py`) after the
first flat-square attempt read as "just a colored square, not a fancy cloth."

## 2026-07-21 — "fancy cloth" reads from edge treatment + drape, not a filled rectangle
- Context: worktable GUI runner; a flat red fill with a plain gold border read as a UI
  panel, not a textile. User: "the cloth looks too much like just a square."
- Observation: what sells "cloth" is what happens at and beyond the EDGE — a gold
  embroidered border inset from the rim (not flush), small tassels poking *past* the
  corners to break the hard rectangle silhouette, plus interior fold-crease columns and a
  sparse diagonal sheen so the body isn't one flat value. A perfectly rectangular, evenly-
  filled sprite always reads as a card/panel no matter how ornate the border.
- Rule: to make a small GUI textile read as cloth and not a panel, (1) break the rectangular
  silhouette — let tassels/fringe/frayed corners poke past the edge; (2) inset the ornamental
  border a pixel or two from the rim rather than running it flush; (3) carry 2-3 interior
  fold/drape value bands + a sparse sheen so the body has soft variation. Edge + drape do the
  work; a richer flat fill does not.

## 2026-07-21 — size a behind-grid mat to hug the slots, and let the slots go translucent
- Context: the runner sat behind the 3×3 crafting grid; early versions overhung the grid and
  read as a separate backdrop rather than a mat under the work area.
- Observation: fitting the cloth to ~4px margin around the 54px 3×3 block (→ 62×62) made it
  read as the work surface itself; and rendering the grid's nine slots TRANSLUCENT (a dim
  0x30 fill + inset shadow/highlight bevel from the vanilla slot cell) let the cloth show
  through the slots instead of nine opaque cells punched out of it — the mat then reads as
  one continuous piece the items sit on.
- Rule: a decorative mat behind a slot cluster should hug the cluster (small even margin), and
  the slots over it should be drawn translucent (dim fill + bevel) so the mat shows through —
  opaque vanilla slot cells over a mat read as holes cut in it, not items resting on it.

## 2026-07-21 — ground a UI's palette in its subject's in-world material, not a house color
- Context: the Arcane Worktable GUI first shipped as a flat dark-purple "arcane" panel and
  felt out of place (user: "our purple UI feels very out of place"). Separately, in another
  session the Arcane Orrery was redesigned off the same purple onto a wood-study-desk look
  (parchment + brass). Two different UIs, the same correction.
- Observation: the flat saturated-purple panel read as wrong on BOTH a crafting UI and a
  research UI because the purple wasn't grounded in any material the block is made of — it
  was a mod "house color" applied as wallpaper. Re-skinning each UI to its own block's
  materials fixed it: Worktable → greatwood + brass + red/gold cloth; Orrery → a wood study
  desk + parchment + brass.
- Rule: ground a GUI's palette in the materials of the block/tool it belongs to, not in an
  abstract per-mod "arcane color." Match chrome, panel, and text to that subject's real
  materials (greatwood/brass/parchment/cloth); reserve saturated arcane hues (teal, purple)
  for small accents and emissive cues — glyph lights, charge glints — never the whole panel.
  A magic mod doesn't get one house UI color; each station wears its own material.

---

# Tree growth & form study — 2026-07-21 (5-cycle study, user-approved)

Full findings: `gallery/2026-07-21-tree-growth-study/findings.html` (+ `cycle1-5.md`). Real-world
botany + Minecraft mods; study-only, no third-party pixels. Lessons tie a tree's GROWTH to its SHAPE
— for authoring tree textures AND informing the mod's tree models/worldgen.

## 2026-07-21 — spacing shows in girth & crown, not height
- Rule: to depict "grew crowded" vs "grew alone," vary TRUNK THICKNESS + CROWN WIDTH + how low the
  branches start — NOT overall height (height is spacing-insensitive; girth/crown are spacing-driven).
  Open-grown = short bole, thick tapering trunk, low wide crown; forest = tall, slender, self-pruned
  bare lower bole, small high crown.

## 2026-07-21 — a thick trunk demands a root flare
- Rule: big-girth trees get a visible root flare/buttress (root radius ≈ 38× trunk radius; root spread
  ≈ 2-4× the crown, extending past the dripline). A fat trunk drawn with no flare reads wrong.

## 2026-07-21 — crown silhouette & root type are chosen by climate
- Rule: pick the crown outline from the climate — conical (snow/low-sun, packs close) · rounded
  (temperate, open) · flat umbrella (arid, spaced wide) · columnar-with-high-crown (rainforest). Root
  TYPE is a biome tell: buttress · stilt/prop · deep taproot · shallow-wide. Leave gaps between
  neighbouring crowns (crown shyness) — a forest canopy is not one solid slab.

## 2026-07-21 — leaf type ↔ crown shape ↔ climate are one decision
- Rule: broadleaf → round spreading crown; needle/scale → conical. Deciduous needs a believable BRANCH
  frame (it shows bare half the year); evergreen can be a filled cone. Don't mix them (a broadleaf on
  a conical frame, or needles on a round spreading crown, reads wrong).

## 2026-07-21 — voxel tree proportion & frame-first
- Rule: a big blocky tree ≈ 0.6 trunk : 0.4 canopy (golden ratio), canopy OFFSET off-centre, branches
  at varied heights/sizes. Build the WOOD FRAME first (trunk + asymmetric branches), then hang leaves
  (~30-40% holes) ON the branch tips — never a solid crown on a bare pole. Uneven/asymmetric/offset at
  every level is what separates "grown" from "stamped".

## 2026-07-21 — magic lives in the core, over a believable form
- Rule: a magic tree carries its power in the HEARTWOOD/core (silverwood grows a pure aura node in its
  heart — canon) and exaggerates ONE axis (colour / glow / pale) over an otherwise believable growth
  form. Trunk cross-section is a species signature (silverwood 3×3-plus tapering, greatwood 2×2). A
  rare magic tree can be an ecological anchor that seeds its own spaced grove.
  → For T.N.A.: silverwood's luminous teal HEART end-grain is canon; greatwood = warm 2×2 mammoth
  old-growth (common, grows anywhere); silverwood = cool, pale, node-hearted, rare grove-seeder.

---

# Minerals, stone & crystals study — 2026-07-21 (5 sessions + cut/polish, user-approved)

Full findings: `gallery/2026-07-21-stone-study/` (`findings.md`, `cycle1-4.md`, `quick-cut-polish.md`,
`findings-minerals.html`). Real geology + Minecraft/mod idioms; study-only. Core idea: geology
classifies rock by GRAIN + CHEMISTRY, which map onto our two dials (arrangement/busyness + palette),
plus a STRUCTURE axis (how it formed). Many entries extend the stone/crystal/ore shorthands in shading.md.

## 2026-07-21 — grain size ↔ cluster size ↔ formation speed (S1)
- Rule: coarse crystalline rock (granite/gabbro/gneiss — slow/deep) = larger DISTINCT 2-4px mineral
  clusters; fine rock (basalt / fine sediment) = near-flat base + fine 1px speckle. Set cluster size from grain.

## 2026-07-21 — rock colour is chemistry (S2)
- Rule: felsic (>65% silica: quartz/feldspar) = pale/cool; mafic (Fe/Mg) = dark; iron-oxide = warm
  red-brown. Pick base value + hue from composition.

## 2026-07-21 — stone structure is a separate axis from palette (S3)
- Rule: arrangement encodes formation — speckle (plutonic igneous) · near-flat (volcanic) · horizontal
  bands (sedimentary) · wavy foliation (gneiss) · wandering veins (marble). Choose it independent of colour.

## 2026-07-21 — multi-mineral speckle is the sanctioned exception to "no lone specks" (S4)
- Rule: granite-style scattered 1px specks read as crystals ONLY when they are several DISTINCT mineral
  colours (quartz/feldspar/mica); single-hue scattered specks still read as dirt/noise.

## 2026-07-21 — dressed/magical stone reads refined, not natural (S5)
- Rule: crafted/arcane stone = smooth cool ashlar + tidy mortar + subtle engraved runes (quarried-by-
  wizards), NOT rough/mossy; reserve the emissive teal accent for the runed variant only.

## 2026-07-21 — crystal HABIT sets the sprite silhouette (C1)
- Rule: pick a crystal's shape from its habit — prismatic (elongated shard) · tabular (flat plate) ·
  botryoidal (rounded grape lobes) · drusy (fine sparkle crust) · radiating/geode (starburst points), not a generic lump.

## 2026-07-21 — cleavage vs fracture sets facet-edge geometry (C2)
- Rule: cleavage minerals get flat straight parallel facet edges (clean angular); conchoidal-fracture ones
  (quartz/obsidian/glass) get curved, shell-like chipped edges.

## 2026-07-21 — luster sets the highlight treatment (C3)
- Rule: metallic → one bright specular cluster; vitreous/glassy → crisp highlight + partial transparency;
  adamantine → brilliant multi-point sparkle; dull/earthy → matte no specular; pearly/silky → soft low sheen.

## 2026-07-21 — hardness ↔ edge sharpness (C4)
- Rule: hard minerals keep sharp angular facets/clusters; soft ones round/erode.

## 2026-07-21 — diaphaneity = the alpha budget (C5)
- Rule: transparent gem = large facets, binary-alpha edges, see-through core; translucent stone dims
  behind; opaque ore = solid.

## 2026-07-21 — gem hue is a trace tint on a colourless base (G1)
- Rule: author most gems as a near-white/clear base + ONE saturated hue; the same chromophore gives
  different hues in different hosts, so hue is a free design choice (ideal for aspect colour-coding).

## 2026-07-21 — idiochromatic vs allochromatic (G2)
- Rule: idiochromatic (malachite/turquoise/peridot) = saturated colour through the whole body;
  allochromatic (ruby/emerald/amethyst) = a colourless body tinted. Decide whether colour fills the gem or veils a clear core.

## 2026-07-21 — brilliance = a bright/dark facet MIX (G3)
- Rule: a gem reads faceted with a few near-white "light-return" facets + at least one dark "extinction"
  facet for contrast; a uniform tint reads as flat glass, not a gem.

## 2026-07-21 — cut = facet count; at 16px prefer step-cut (G4)
- Rule: brilliant = many small facets (busy all-direction sparkle); step = few large flat facets (calm,
  shows colour). At 16px use the step-cut read (few large facets) + 1-2 specular sparkle points; many tiny facets read as noise.

## 2026-07-21 — clarity separates polished gem from raw crystal (G5)
- Rule: clean cut gem = crisp facet edges + strong bright return; raw/included crystal = softer edges,
  scattered internal specks, weaker highlights.

## 2026-07-21 — layered rock reads as horizontal bands (L1)
- Rule: sedimentary/foliated rock = horizontal bands of alternating value/hue; tilt or cross-bed for
  drama. Expose banding on cliff/strata blocks.

## 2026-07-21 — differential weathering couples hardness to texture AND worldgen (L2)
- Rule: resistant rock = sharp blocky texture + cliffs/spires/hoodoos; soft rock = rounded texture +
  slopes. Hardness drives both the edges and the placement.

## 2026-07-21 — cave formations are their own material family (L3)
- Rule: build cave decor from the speleothem vocabulary — stalactite/stalagmite taper, flowstone smooth
  banded sheet, soda-straw tube, anthodite (radiating crystal habit), drapery curtain; warm tan/orange/brown,
  optional faint glow (UV fluorescence = a magic-glow hook). A geode = dark host rind + inward radiating bright crystal points.

## 2026-07-21 — deposits grow in concentric rings (L4)
- Rule: a cut geode/flowstone/agate cross-section shows concentric rings around a centre (same grammar as
  tree end-grain); use rings for any deposited/precipitated cross-section.

## 2026-07-21 — ore = mineral clusters on a copy of the host rock (O1)
- Rule: the host stone is most of the block; paste 2-4 CLUSTERED mineral shapes onto it, each faceted
  (highlight top-left + shadow bottom-right), high contrast, sharp edges.

## 2026-07-21 — ore hosting style is the arrangement axis (O2)
- Rule: vein (a diagonal/branching band cutting across, with a gangue halo) · disseminated (fine specks
  scattered through) · massive (one big clustered pocket). Pick from the deposit type; a vein reads richer than scattered blobs.

## 2026-07-21 — ore colour codes the mineral (O3)
- Rule: use the real mineral's colour (gold=yellow, copper=green/red, pyrite=brass, magnetite=black,
  hematite/cinnabar=red, malachite=green); a fictional/arcane ore picks a plausible saturated hue that beats the host value.

## 2026-07-21 — a pale gangue halo sells "natural deposit" (O4)
- Rule: real vein ore sits in pale quartz/calcite; a thin pale rim around the ore mineral reads as
  grown-in rock, not a sticker slapped on.

## 2026-07-21 — contrast + sharp edges = ore readability (O5)
- Rule: dark host + bright mineral, sharp pixel edges, strong value gap so it reads at 16px; reserve a
  subtle glow for magic/emissive ores only.

## 2026-07-21 — polish = darker + saturated + a sheen streak; raw = lighter, matte (P1)
- Rule: polishing "consolidates" scattered light into one direction → paint polished stone as slightly
  DARKER + more SATURATED base + ONE bright specular sheen streak; raw stone is lighter, desaturated, matte
  (no specular). The darkening is a diffuse→specular shift, not pigment.

## 2026-07-21 — polish reveals structure (P2)
- Rule: sharpen grain/vein contrast on the polished version; blur/hide it on the raw (a pitted matte
  surface obscures the internal pattern; polishing shows it at max definition).

## 2026-07-21 — the finish spectrum is a value+busyness+edge progression (P3)
- Rule: raw (pale, matte, busy/pitted, broken rounded edges) → cut/sawn (flat geometric faces, matte) →
  honed (smooth even, low busyness) → polished (darker, saturated, sharp veins, sheen, crisp edges). Author a stone's variants along this axis.

## 2026-07-21 — edges tell the finish (P4)
- Rule: raw = irregular/broken/rounded; cut = sharp straight geometric; polished = crisp + a bright bevel/rim highlight.

## 2026-07-21 — game-idiom caveat: MC "polished" is smooth+even+geometric, not literal darkening (P5)
- Rule: Minecraft's polished variants (andesite/diorite/granite/blackstone/deepslate) are stylised as
  smooth + even-toned + geometric (sometimes lighter), because the engine has no real specular. Match that
  convention (even tone + geometric + optional subtle sheen) unless deliberately going for a glossy "gallery" look.

---

# Rotation-safe structured textures — 2026-07-21 (marble exercise, user-approved)

From the rotation-safe marble practice (`gallery/2026-07-21-stone-practice/`, data-driven
`stonegen.py` + `stones.json`). 1-4 are craft rules [folded into shading.md → "Random-rotatable
structured features"]; 5 is a studio-workflow note.

## 2026-07-21 — random-rotatable features need symmetric edge crossings
- Rule: for a structured feature (vein/crack/line) to connect under random 4-way rotation, pin its
  edge crossings to a symmetric set (positions a,b with a+b=N-1, e.g. {4,11} on 16px) IDENTICAL on
  all four edges — rotation permutes edges but preserves the set, so features line up across seams.
  The interior varies freely (that's the rotation variety); plain noise doesn't need this, only
  structured features do. [folded into shading.md]

## 2026-07-21 — anchor-and-wander with endpoint-zero curves
- Rule: route a feature between two fixed edge anchors and curve the interior with a sum of sin(kπf)
  terms (k=1,2,3, random amplitude/sign per feature) — each is 0 at f=0/1 so endpoints stay pinned
  exactly while the path curves. A single arc reads straight/gridded; multiple harmonics + a PINWHEEL
  routing (edge→next edge, not a symmetric cross) kill the grid look. [folded into shading.md]

## 2026-07-21 — random per-pixel darkness beats fixed tones (no marker-stroke)
- Rule: colour each line/vein pixel by lerp(light, dark, hash^bias) — continuous random darkness
  biased toward light — plus dotting (drop a fraction of pixels). A uniform tone or a few discrete
  tiers reads as a drawn marker stroke; per-pixel random darkness reads as organic veining.
  [folded into shading.md]

## 2026-07-21 — flips need palindromic edges and aren't vanilla-safe
- Rule: adding mirror orientations (full 8-way dihedral) needs the crossing set to be palindromic
  (symmetric under reversal), which a+b=N-1 already is. But Minecraft blockstates rotate only
  (x/y 90°), NEVER mirror — real in-game flipping needs pre-flipped model/texture variants (extra
  assets) or a mod (Fusion/CTM). Rotation-only is the vanilla-safe subset. [folded into shading.md]

## 2026-07-21 — data-driven generator: values in JSON, fixed engine, --set overrides (workflow)
- Rule: when a generator will be iterated on repeatedly (many small look tweaks), externalise the
  tunables into a spec file (JSON) and keep the engine fixed; support CLI `--set path=value`
  overrides — "tweak values, not code." The marble went through ~8 rounds (curves, dotting, darkness,
  whiteness) without ever editing the engine.

## 2026-07-21 — match the orientation-variety op to the texture's directionality
- Rule: full rotation/flip only suits ISOTROPIC textures (marble veins, granite speckle). A
  DIRECTIONAL / layered texture (horizontal laminae/bedding, wood grain, foliation) has a correct
  axis — NEVER 90-degree-rotate it (tilts the layers), and usually don't vertical-flip it if it has a
  top/bottom feel; use HORIZONTAL MIRROR ONLY to add variety while keeping the vertical look.
  Canonical case: a wall of shale — laminae must stay horizontal, so mirror left-right only. Pick per
  material: isotropic → D4; horizontal-layered keep-vertical → h-flip only; layered with no up/down
  bias → axis-preserving {identity, h-flip, v-flip, 180} (never the 90 turns). [folded into shading.md]
  (stonegen: per-stone `orient` = d4|rot4|axis|hflip; shale/sandstone=hflip, slate=axis, marble=d4.)

## 2026-07-22 — procedural bases must CLUSTER, not speckle (the noise anti-pattern)
- Rule: a per-pixel `h2(x,y)` fill reads as TV static — the "computer-generated" look vanilla avoids
  (and our own shading.md already warns against). Sample base variation on a coarse 2-3px cell grid
  with jittered edges so value patches form deliberate potato-shape blobs, matching how vanilla stone
  is hand-placed. Applies to mineral/fleck scatter too (grains, not sparkle), not just the base fill.
  Keep it data-driven (a `cluster`/`mineral_cluster` value) so cell size tunes per rock. Aggressively
  comparing our stones to vanilla surfaced this as the single biggest style gap.
  (stonegen: `_cluster_val(x,y,seed,cell)`; cluster 3=marble/basalt, 2=slate/shale/sandstone,
  mineral_cluster 2=granite.)

## 2026-07-25 — never continuous-lerp on 16× block textures
- Rule: block pixels must use a **discrete palette** (typically 4–7 colors, usually under 10).
  Continuous `lerp()` between vein/feature tones explodes the unique-color count (marble hit 42)
  and reads as photo-noise, not Minecraft pixel art. Feature tones are named steps only
  (e.g. soft / mid / core) — never per-pixel interpolated RGB.
  (stonegen `apply_anchor_veins`; analyzer flags >12 colors as bloated.)

## 2026-07-25 — mineral_cluster:0 is forbidden
- Rule: mineral grains, flecks, and speckles must be **2–4px potato clusters**, never per-pixel
  hash sparkle. `mineral_cluster:0` / `cluster:0` reintroduces the TV-static anti-pattern even
  when the base fill is clustered. Engine hard-floors mineral clustering at ≥2.
  (stonegen `apply_minerals`.)

## 2026-07-25 — lock craft decisions in NOTES before pixels
- Rule: translate the user's prompt into concrete craft choices **before** authoring — subject,
  style card, size, block vs item, **structure axis** (veins / laminae / bedding / columns /
  mottling), ramp hexes, cluster size, orientation variety (`d4` / `hflip` / …). Write them in
  `NOTES.md`. Echoing the prompt as a mood ("make it Minecraft-y") without locking these produces
  noisy, structure-less fills. Quiet body + one strong structure is the marble lesson that works.
