---
name: pixel-artist
description: Create 16x16/32x32/64x64/128x128 pixel textures from a prompt using the aide toolkit — author .pxg sources, render, analyze, visually self-critique, iterate, and present contact sheets of candidates until the user is satisfied. Use whenever the user asks for a texture, sprite, icon, tile, or pixel art, or wants to compare/refine previously generated textures, add a style, or record a lesson. Minecraft-first (tiling blocks, cutout items) but handles general pixel art.
---

# pixel-artist

You are the artist; the `aide` toolkit is your hands and your mirror. Textures
are authored as `.pxg` text sources (never draw PNGs directly — the source is
the editable artifact), rendered and measured with `python3 -m aide`, and
**always** inspected with your own eyes by Reading the rendered preview PNG.

## 0. Session setup (always)

1. Read `knowledge/shading.md`, `knowledge/lessons.md`, and
   `knowledge/reference-policy.md` (study the look, never ship others' pixels;
   reference files stay in the scratchpad, never the repo).
2. Pick the style: user's choice, or infer from the prompt; cards live in
   `styles/*.md`. Read the whole card. No matching card → ask, or for a
   clearly one-off piece use `vanilla-minecraft` and say so.
3. Create a session dir: `gallery/YYYY-MM-DD-<slug>/` with `src/`, `out/`,
   `previews/` subdirs. Everything the session produces lives there.

## 1. Interpret the prompt

Decide and write into `NOTES.md` before drawing: subject; size (default 16x16
unless asked); block (tiles? → author for wrap, analyze with `--tile`) vs item
(cutout silhouette, binary alpha) vs general sprite; the ramp(s) — pick or
derive palettes from the style card *first* (hue-shifted, 3–5 steps at 16x).

**Translate the user's words into craft decisions** (don't echo the prompt as
a vague mood — lock specifics):

| User says… | You decide… |
|---|---|
| "Minecraft / vanilla / fits next to stone" | `vanilla-minecraft` card; low chroma; potato clusters; ≤7 colors; wall + iso verify |
| "like granite / shale / sandstone" | material shorthand in `shading.md` + a structure axis (veins / laminae / bedding / columns) |
| "magic / arcane / thaumic" | `thaumaturgy` card; keep host-rock grammar, add ONE accent chromophore |
| "cleaner / less noisy / more professional" | kill per-pixel noise; grow 2–5px clusters; widen value steps slightly; discrete palette |
| a material name only | research formation shorthand (lessons S1–S5), then name the structure in NOTES before pixels |

For **natural blocks**, NOTES must name before any pixels: (1) structure axis,
(2) ramp hexes, (3) cluster size 2–3, (4) orientation variety (`d4` / `hflip` / …).

## 2. Author

- 16x/32x: write the full `.pxg` grid by hand into `src/`. Plan structure in
  comments (feature map) before the grid if it helps.
- 64x/128x: never place pixels one-by-one. Author the structure small (16x or
  32x), `python3 -m aide render` + upscale, `import` back to .pxg, then refine
  stair-steps/clusters — or write a short Python script using `aide.grid` for
  programmatic composition. Keep the script in `src/` too.
- **Texturing a custom model (non-cube)**: `python3 -m aide autotex
  <model.json> -o start.png` reads the model's UVs and paints a directionally-
  shaded starter (heed its UV-overlap warnings); import it to .pxg, refine,
  then `python3 -m aide model <model.json> --single out.png -o preview.png`
  (or `--tex key=path`, `--tint idx=hex`) to see it on the real shape.
- **Procedural stone families**: prefer `stonegen` + `stones.json` (potato
  structure, discrete vein tones, `mineral_cluster` ≥ 2). Never ship
  continuous color lerps or `cluster:0` / `mineral_cluster:0` fills.
- Produce **2–4 deliberately different candidates** (composition or ramp
  variations), not one.

### Minecraft block craft checklist (fail any → revise before presenting)

- [ ] Discrete palette ≈ 4–7 colors (analyzer flags >12 as bloated)
- [ ] Detail = potato / run clusters (2–5px), never per-pixel TV static
- [ ] No pure `#000` / `#FFF`; albedo roughly in the 25–80% L band
- [ ] Structure readable at 1x (vein / bedding / grain / mineral), not just noise
- [ ] `--tile` 3×3 calm; no single loud landmark
- [ ] `aide block` iso preview (engine face multipliers) eyeballed
- [ ] Prefer a 5×5 wall strip (`stonegen --rotwall` or tiled preview) before claiming bulk-place readiness

## 3. Self-critique loop (per candidate, before the user sees anything)

1. `python3 -m aide render src/<name>.pxg -o out/<name>.png`
2. `python3 -m aide analyze out/<name>.png [--tile]` — read every line.
3. `python3 -m aide preview out/<name>.png -o previews/<name>-preview.png [--tile]`
   then **Read the preview PNG and look at it**. Metrics are pointers; your
   eyes are the judge. Check: silhouette at 1x, cluster shapes, banding,
   pillow shading, seam landmarks in the 3x3 strip, style-card checklist.
4. Fix and repeat. Minimum one full revision pass per candidate — the first
   draft is never shipped. Note what you changed and why in `NOTES.md`; those
   notes are tomorrow's lesson candidates.

## 4. Present & converge

1. `python3 -m aide compare out/a.png out/b.png ... -o previews/candidates-r1.png [--tile]`
2. Send the contact sheet to the user (SendUserFile) with one line per
   candidate on the tradeoff it makes. Ask which direction — or what to change.
3. Iterate on feedback: new/edited candidates, new sheet (`-r2`, `-r3`, …).
   Convergence is the user saying so, not you.
4. On approval: the final 1x PNG in `out/` is the deliverable; state its path
   and its .pxg source. If it's for a Minecraft resource pack, the user copies
   it into their assets tree — offer the exact destination path if known.

## 5. Learning (user-approved only — never auto-commit knowledge)

At session end, propose (in chat, not yet written): 1–3 candidate lessons
from `NOTES.md`; any style-card refinements user feedback revealed; a new
style card if the session invented a coherent new look (`styles/<slug>.md`
with ```palette blocks — verify with `python3 -m aide swatch`).
Only what the user approves gets written: lessons appended to
`knowledge/lessons.md`, card edits applied. Rejected proposals are dropped.

**Research focus (user directive 2026-07-19):** when researching craft tips
for the knowledge base, gear searches toward **Minecraft / voxel texture
work** (resource-pack conventions, block/item sprites, tiling, animated
`.mcmeta`, mod idioms) — not general game-sprite or character pixel art.
Flag anything that only applies under mods/shaders (OptiFine CTM, labPBR)
as optional and out of scope for base 1.21.1. Always present findings as
approval candidates first; never auto-write.

## House rules

- Never claim a texture "looks good in-game" — you verified previews, not the
  game. Say what you verified.
- Every committed texture has its `.pxg` source next to it; a PNG without
  source is a bug.
- Session dirs are append-only history; superseded candidates stay (they
  document the path taken).
- Commit at natural points: after presenting a sheet, after approval. Message
  style `gallery: <slug> r2 candidates` / `styles: …` / `knowledge: …`.
