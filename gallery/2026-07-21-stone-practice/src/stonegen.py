#!/usr/bin/env python3
"""Data-driven stone generator. All tunable values live in `stones.json`; this file is the fixed
engine. Tweak stones by editing the JSON, or override any value on the CLI without touching code:

  python3 stonegen.py                       # render every stone in stones.json
  python3 stonegen.py --only marble,granite # subset
  python3 stonegen.py --set shale.laminae.density=0.4 --set marble.seed=7
  python3 stonegen.py --specs other.json    # a different spec file

Spec schema (per stone): ramp=[shadow,base,highlight] hex; structure=potato|speckle|foliation|flat;
busy_lo/busy_hi (speckle/foliation thresholds); optional minerals[], veins[], laminae/bedding
(rows,color,density,wavy), flecks[]/pits[] (x,y,color), cleavage (rows,color,density), desc.

Craft invariants (vanilla-fit):
- Discrete palette only — never continuous lerps (those explode color count).
- Cluster / potato blobs, never per-pixel TV static (cluster=0 is debug-only).
- Mineral grains grow as 2–4px potatoes, not sparkle.
"""
import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SESS = HERE.parent
sys.path.insert(0, str(SESS.parent.parent))
import make_stones as MS  # noqa: E402  (reuse blank/h2/row/sheet/tile3/render helpers)

N, h2, blank = MS.N, MS.h2, MS.blank


def hexc(s):
    s = str(s).lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def lerp(c1, c2, t):
    return (int(c1[0] + (c2[0] - c1[0]) * t), int(c1[1] + (c2[1] - c1[1]) * t),
            int(c1[2] + (c2[2] - c1[2]) * t), 255)


# ---------------------------------------------------------------- structure primitives (value-driven)
def _cluster_val(x, y, seed, cell):
    """Value noise sampled on a coarse `cell`-px grid with jittered cell edges, so light/dark
    patches read as deliberate irregular potato-shape BLOBS (vanilla) rather than per-pixel TV
    static (the noise anti-pattern in shading.md). cell 2-3 ≈ vanilla stone blotch size."""
    jx = x + int(round((h2(x, y, seed + 13) - 0.5) * (cell - 0.5)))   # nudge edges off the grid
    jy = y + int(round((h2(x, y, seed + 14) - 0.5) * (cell - 0.5)))
    return h2(jx // cell, jy // cell, seed)


def _stamp_blob(px, cx, cy, color, radius, seed, soft=True):
    """Irregular potato stamp with toroidal wrap. Soft edge = deliberate cluster, not a circle."""
    r_i = int(math.ceil(radius)) + 1
    for dy in range(-r_i, r_i + 1):
        for dx in range(-r_i, r_i + 1):
            # squash / stretch the radius a bit so blobs aren't round stamps
            sx = 0.85 + 0.35 * h2(cx, cy, seed + 2)
            sy = 0.85 + 0.35 * h2(cx, cy, seed + 3)
            d2 = (dx / sx) ** 2 + (dy / sy) ** 2
            if d2 > radius * radius:
                continue
            edge = d2 > (radius - 0.85) ** 2
            if soft and edge and h2(cx + dx, cy + dy, seed + 4) > 0.42:
                continue
            px[(cx + dx) % N, (cy + dy) % N] = color


def _shade_blob_micro(px, cx, cy, ramp, radius, seed):
    """Vanilla stone micro-form: top-left of a raised cluster gets highlight, bottom-right shadow."""
    r_i = int(math.ceil(radius))
    for dy in range(-r_i, r_i + 1):
        for dx in range(-r_i, r_i + 1):
            if dx * dx + dy * dy > radius * radius:
                continue
            x, y = (cx + dx) % N, (cy + dy) % N
            # lit side
            if dx + dy <= -1 and h2(x, y, seed + 6) < 0.55:
                px[x, y] = ramp[2]
            # shadow side
            elif dx + dy >= 1 and h2(x, y, seed + 7) < 0.55:
                px[x, y] = ramp[0]


def fill_potato(px, spec):
    """Hand-style stone base: mid fill + stamped dark/light potatoes with micro-shading.
    Closest procedural match to how vanilla stone is actually placed."""
    ramp = [hexc(c) for c in spec["ramp"]]
    seed = spec.get("seed", 1)
    n_dark = spec.get("potato_dark", 5)
    n_light = spec.get("potato_light", 4)
    radius = spec.get("potato_radius", 2.15)
    for y in range(N):
        for x in range(N):
            px[x, y] = ramp[1]
    for i in range(n_dark):
        sx = int(h2(i, 0, seed) * N) % N
        sy = int(h2(i, 1, seed + 1) * N) % N
        r = radius * (0.75 + 0.5 * h2(i, 2, seed + 2))
        _stamp_blob(px, sx, sy, ramp[0], r, seed + 10 + i)
        if spec.get("shade_blobs", True):
            _shade_blob_micro(px, sx, sy, ramp, r * 0.9, seed + 40 + i)
    for i in range(n_light):
        sx = int(h2(i, 3, seed + 3) * N) % N
        sy = int(h2(i, 4, seed + 4) * N) % N
        r = radius * (0.65 + 0.45 * h2(i, 5, seed + 5))
        _stamp_blob(px, sx, sy, ramp[2], r, seed + 20 + i, soft=True)


def fill_base(px, spec):
    ramp = [hexc(c) for c in spec["ramp"]]
    struct = spec.get("structure", "potato")
    seed = spec.get("seed", 1)
    lo = spec.get("busy_lo", 0.14)
    hi = spec.get("busy_hi", 0.12)
    cell = spec.get("cluster", 2)  # default clustered; 0 = legacy debug only
    if struct == "potato":
        fill_potato(px, spec)
        return
    for y in range(N):
        for x in range(N):
            if struct == "flat":
                g = 0.5
            elif struct == "foliation":
                # horizontally-biased grain; cluster along the grain (wide cells, 1px tall).
                g = (0.75 * _cluster_val(x, y, seed, cell) + 0.25 * h2(x, y, seed + 1)
                     if cell else 0.6 * h2(x // 2, y, seed) + 0.4 * h2(x, y, seed + 1))
            elif cell:
                g = _cluster_val(x, y, seed, cell)
            else:
                g = h2(x, y, seed)  # legacy per-pixel speckle — anti-pattern
            px[x, y] = ramp[0] if g < lo else (ramp[2] if g > 1 - hi else ramp[1])


def apply_minerals(px, spec):
    """Grow mineral grains as small potatoes (2–4px). Never per-pixel sparkle."""
    minerals = spec.get("minerals", [])
    if not minerals:
        return
    seed = spec.get("seed", 1)
    cell = spec.get("mineral_cluster", spec.get("cluster", 2))
    if cell < 1:
        cell = 2  # hard floor — mineral_cluster:0 reintroduces TV static
    # Target ~p fraction of the tile as that mineral; stamp small potatoes.
    for mi, m in enumerate(minerals):
        color = hexc(m["color"])
        p = m["p"]
        # ~each seed covers ~5 px at r≈1.5; aim for p*N*N coverage
        approx_blob = 5.0
        n_seeds = max(1, int(round(p * N * N / approx_blob)))
        for i in range(n_seeds):
            sx = int(h2(mi, i, seed + 5) * N) % N
            sy = int(h2(mi, i + 7, seed + 6) * N) % N
            r = 1.15 + 0.85 * h2(mi, i, seed + 8)  # ~1–2px radius → 2–4px grains
            _stamp_blob(px, sx, sy, color, r, seed + 60 + mi * 17 + i, soft=True)
    if spec.get("mineral_field", False):
        entries = [(hexc(m["color"]), m["p"]) for m in minerals]
        for y in range(N):
            for x in range(N):
                g = _cluster_val(x, y, seed + 5, cell)
                acc = 0.0
                for color, p in entries:
                    acc += p
                    if g < acc:
                        px[x, y] = color
                        break


def apply_bands(px, spec, key):
    """Thin broken horizontal lines (legacy laminae/bedding). Prefer `strata` for shale/slate."""
    b = spec.get(key)
    if not b:
        return
    color = hexc(b["color"])
    dens = b.get("density", 0.6)
    wavy = b.get("wavy", False)
    seed = spec.get("seed", 1)
    for ly in b["rows"]:
        for x in range(N):
            yy = (ly + (1 if (wavy and h2(x // 3, ly, seed + 7) < 0.3) else 0)) % N
            if h2(x, ly, seed + 8) < dens:
                px[x, yy] = color


def apply_strata(px, spec):
    """Deepslate-style horizontal layers: quiet body assumed; structure is the hero.

    Each row is a broken run of dark (thickness 1–2) with an optional light 'lip' on the
    row above — same grammar as vanilla deepslate, our own palette. Runs flip on/off every
    few px so bands don't read as brick courses.
    """
    s = spec.get("strata")
    if not s:
        return
    dark = hexc(s["dark"])
    light = hexc(s["light"]) if "light" in s else None
    dens = s.get("density", 0.72)
    thick = s.get("thickness", 1)
    wavy = s.get("wavy", True)
    run_len = s.get("run", 4)  # decision period for on/off runs
    seed = spec.get("seed", 1)
    for li, ly in enumerate(s["rows"]):
        for t in range(thick):
            y = (ly + t) % N
            for x in range(N):
                if h2(x // run_len, ly, seed + 8 + li) >= dens:
                    continue
                yy = (y + (1 if (wavy and h2(x // 3, ly, seed + 7) < 0.28) else 0)) % N
                px[x, yy] = dark
                if light and t == 0 and h2(x, ly, seed + 11) < 0.5:
                    px[x, (yy - 1) % N] = light


def apply_columns(px, spec):
    """Vertical striations (mirror of apply_bands) — basalt's columnar-jointing signature."""
    c = spec.get("columns")
    if not c:
        return
    color = hexc(c["color"])
    dens = c.get("density", 0.6)
    wavy = c.get("wavy", False)
    seed = spec.get("seed", 1)
    for lx in c["cols"]:
        for y in range(N):
            xx = (lx + (1 if (wavy and h2(y // 3, lx, seed + 17) < 0.3) else 0)) % N
            if h2(lx, y, seed + 18) < dens:
                px[xx, y] = color


def apply_veins(px, spec):
    for i, v in enumerate(spec.get("veins", [])):
        color, core = hexc(v["color"]), hexc(v["core"])
        bx, amp, slp = v["base_x"], v.get("amp", 2.2), v.get("slope", 1)
        sd = spec.get("seed", 1) + 20 + i
        for y in range(N):
            cx = int(round(bx + slp * y + amp * math.sin(y / 8 * 2 * math.pi))) % N
            px[cx, y] = core
            if h2(cx, y, sd) < 0.5:
                px[(cx + 1) % N, y] = color


def _anchor(name, crossings):
    """'T0' -> top edge at crossings[0], etc. Crossings must be a symmetric set (a+b=N-1)."""
    edge, idx = name[0], int(name[1])
    c = crossings[idx]
    return {"T": (c, 0), "B": (c, N - 1), "L": (0, c), "R": (N - 1, c)}[edge]


def apply_anchor_veins(px, spec):
    """Veins routed between edge anchors. DISCRETE tones only (soft / mid / core) — continuous
    lerp was exploding marble to 40+ colors, which never reads as Minecraft pixel art."""
    av = spec.get("anchor_veins")
    if not av:
        return
    crossings = av["crossings"]
    core = hexc(av["core"])
    soft = hexc(av.get("soft", av.get("color", av["core"])))
    mid = hexc(av["mid"]) if "mid" in av else lerp(soft, core, 0.45)
    amp = av.get("amp", 2.0)
    dot = av.get("dot", 1.0)
    seed = spec.get("seed", 1) + 30
    for pi, (a, b) in enumerate(av["pairs"]):
        ax, ay = _anchor(a, crossings)
        bx, by = _anchor(b, crossings)
        dx, dy = bx - ax, by - ay
        length = math.hypot(dx, dy) or 1.0
        pxu, pyu = -dy / length, dx / length
        c1 = 0.7 + 0.6 * h2(pi, 1, seed)
        c2 = 1.4 * (h2(pi, 2, seed) - 0.5)
        c3 = 0.9 * (h2(pi, 3, seed) - 0.5)
        steps = (int(length) + 1) * 3
        for t in range(steps + 1):
            f = t / steps
            sh = c1 * math.sin(f * math.pi) + c2 * math.sin(2 * f * math.pi) + c3 * math.sin(3 * f * math.pi)
            jit = 0.4 * (h2(pi, t, seed + 9) - 0.5) * math.sin(f * math.pi)
            wob = amp * (sh + jit)
            xi = int(round(ax + dx * f + pxu * wob)) % N
            yi = int(round(ay + dy * f + pyu * wob)) % N
            if 0 < f < 1 and h2(xi, yi, seed + 3) > dot:
                continue
            # discrete darkness tiers (not continuous lerp)
            roll = h2(xi, yi, seed + 4)
            tone = core if roll > 0.72 else (mid if roll > 0.38 else soft)
            px[xi, yi] = tone
            if 0 < f < 1 and h2(xi, yi, seed + 1) < 0.18:
                px[(xi + 1) % N, yi] = soft  # feather in the lightest vein tone only
    for a, b in av["pairs"]:
        for nm in (a, b):
            cx, cy = _anchor(nm, crossings)
            px[cx, cy] = mid


def apply_points(px, spec, key):
    for p in spec.get(key, []):
        px[p["x"] % N, p["y"] % N] = hexc(p["color"])


def apply_cleavage(px, spec):
    cl = spec.get("cleavage")
    if not cl:
        return
    for y in cl["rows"]:
        for x in range(N):
            if h2(x, y, spec.get("seed", 1) + 9) < cl.get("density", 0.4):
                px[x, y] = hexc(cl["color"])


def render(spec):
    im, px = blank()
    fill_base(px, spec)
    apply_strata(px, spec)
    apply_bands(px, spec, "laminae")
    apply_bands(px, spec, "bedding")
    apply_columns(px, spec)
    apply_minerals(px, spec)
    apply_veins(px, spec)
    apply_anchor_veins(px, spec)
    apply_points(px, spec, "flecks")
    apply_points(px, spec, "pits")
    apply_cleavage(px, spec)
    return im


# ---------------------------------------------------------------- CLI value overrides
def set_path(specs, path, raw):
    keys = path.split(".")
    d = specs
    for k in keys[:-1]:
        d = d[int(k)] if isinstance(d, list) else d[k]
    try:
        val = int(raw)
    except ValueError:
        try:
            val = float(raw)
        except ValueError:
            val = raw
            if val.lower() in ("true", "false"):
                val = val.lower() == "true"
    last = keys[-1]
    if isinstance(d, list):
        d[int(last)] = val
    else:
        d[last] = val


from PIL import Image, ImageDraw  # noqa: E402
# full dihedral group D4: 4 rotations + 4 flips (all preserve a symmetric crossing set)
_ROT = [None, Image.ROTATE_90, Image.ROTATE_180, Image.ROTATE_270]
_D4 = _ROT + [Image.FLIP_LEFT_RIGHT, Image.FLIP_TOP_BOTTOM, Image.TRANSPOSE, Image.TRANSVERSE]
_AXIS = [None, Image.FLIP_LEFT_RIGHT, Image.FLIP_TOP_BOTTOM, Image.ROTATE_180]  # keep axes, no 90 turn
_HFLIP = [None, Image.FLIP_LEFT_RIGHT]                                          # keep the vertical look

# orientation-variety op sets by texture directionality (see shading.md)
ORIENT = {
    "d4": [("random rotation (4-way)", _ROT), ("rotation + flip (8-way)", _D4)],
    "rot4": [("random rotation (4-way)", _ROT)],
    "axis": [("h/v flip + 180 (keeps both axes)", _AXIS)],
    "hflip": [("horizontal flip only (keeps vertical look)", _HFLIP)],
}


def rot_wall(tex, ops, side=5, scale=4):
    canvas = Image.new("RGBA", (N * side, N * side), MS.T)
    for by in range(side):
        for bx in range(side):
            t = tex
            if len(ops) > 1:
                op = ops[int(h2(bx, by, 777) * len(ops)) % len(ops)]  # deterministic per-cell
                if op is not None:
                    t = tex.transpose(op)
            canvas.alpha_composite(t, (bx * N, by * N))
    return canvas.resize((canvas.width * scale, canvas.height * scale), Image.NEAREST)


def rotwall_sheet(name, tex, orient="d4"):
    cols = [(rot_wall(tex, [None]), "fixed")]
    for label, ops in ORIENT.get(orient, ORIENT["d4"]):
        cols.append((rot_wall(tex, ops), label))
    imgs = [MS.lbl(im, lab) for im, lab in cols]
    gap, pad = 22, 16
    w = sum(i.width for i in imgs) + gap * (len(imgs) - 1) + 2 * pad
    ht = max(i.height for i in imgs) + 2 * pad + 24
    canvas = Image.new("RGBA", (w, ht), MS.BG)
    ImageDraw.Draw(canvas).text((pad, 8), f"{name} — orientation variety (op matched to directionality)", fill=MS.INK)
    x = pad
    for im in imgs:
        canvas.alpha_composite(im, (x, 30))
        x += im.width + gap
    out = MS.PREV / f"sheet-{name}-rot.png"
    canvas.save(out)
    print("wrote", out.name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--specs", default=str(SESS / "stones.json"))
    ap.add_argument("--only", default="")
    ap.add_argument("--set", dest="sets", action="append", default=[])
    ap.add_argument("--suffix", default="_gen")
    ap.add_argument("--rotwall", default="", help="also emit a fixed-vs-random-rotated wall for this stone")
    args = ap.parse_args()

    specs = json.load(open(args.specs))
    for s in args.sets:
        path, _, raw = s.partition("=")
        set_path(specs, path.strip(), raw.strip())

    if args.rotwall:
        sp = specs[args.rotwall]
        rotwall_sheet(args.rotwall, render(sp), sp.get("orient", "d4"))

    names = [n.strip() for n in args.only.split(",") if n.strip()] or list(specs)
    rows = []
    for name in names:
        spec = specs[name]
        img = render(spec)
        (MS.SRC / f"{name}{args.suffix}.pxg").write_text(MS.G.to_text(MS.G.from_image(img)))
        MS.G.save_texture(img, MS.OUT / f"{name}{args.suffix}.png")
        rows.append(MS.row(img, f"{name} - {spec.get('desc', '')}"))
    MS.sheet("STONES (data-driven from stones.json — tweak values, not code)",
             rows, MS.PREV / "sheet-stones-gen.png")
    print("rendered:", ", ".join(names))


if __name__ == "__main__":
    main()
