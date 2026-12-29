# Quality pass 2026-07-25 — Minecraft-fit craft upgrades

## Diagnosis (why outputs felt unprofessional)

1. **Continuous vein lerps** → marble exploded to **42 colors**. Vanilla blocks
   stay ~4–7 discrete colors; lerps read as photo-noise, not pixel art.
2. **`mineral_cluster: 0` on granite** reintroduced per-pixel mineral sparkle
   (the exact anti-pattern `lessons.md` already banned).
3. **Value-noise "clusters"** were better than TV static but still lacked
   deliberate potato stamps + structure-first grammar.
4. **Agent skill** echoed prompts as mood instead of locking craft decisions
   (structure axis, ramp, cluster size, orientation) before pixels.
5. **Verification gap**: flat upscales only — no bulk wall preview in the
   toolkit loop (`aide wall` added).

## What changed

| Layer | Change |
|---|---|
| `stonegen.py` | New `structure: potato` (stamp blobs); minerals grow as 2–4px potatoes; veins use **discrete** soft/mid/core tones only; `mineral_cluster` hard-floored ≥2 |
| `stones.json` | Retuned ramps + potato params; granite minerals restored; marble veins stronger on quieter body |
| `aide/analyze.py` | Flags palette >12 colors as bloated |
| `aide wall` | 5×5 bulk-place preview (+ optional 4-way rotate) |
| `pixel-artist` skill | Prompt→craft translation table + Minecraft block checklist |
| `vanilla-minecraft` style | Explicit ban on continuous lerps / per-pixel fills |

## Verified (previews/metrics only — not in-game)

- Marble **42 → 6** colors; all stones **3–6** colors.
- Before/after: `previews/before-after.png`
- Iso lineup: `previews/iso-lineup-after.png`
- Walls: `previews/wall-*.png`

## Still needs Jacob's eye

In-game wall at real scale/lighting. Shale/basalt seam_ratio ≈1.6 — watch
edges when tiled. Granite identity (warm vs tuff-grey) remains a design call.
