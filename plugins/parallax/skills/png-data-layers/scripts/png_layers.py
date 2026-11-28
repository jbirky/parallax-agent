# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy", "pillow", "scipy"]
# ///
"""Pull data layers out of a PNG (or JPEG) of a plot.

Three steps, each rerunnable on its own:

  inspect IMG --out DIR
      Finds the plot frame and its tick marks, lists the colors drawn inside
      it, and writes pictures to read the ticks and legend from:
      inspect.json, annotated.png, xaxis.png, yaxis.png, palette.png.

  extract IMG --config CONFIG.json --out DIR
      Calibrates the axes from tick values, splits the drawing into one layer
      per color, works out each layer's data, and writes, per layer,
      <name>.csv and <name>.png (that layer alone on a transparent ground,
      the full figure's size), base.png (the figure without its layers),
      calibration.json, summary.json and overlay.png (the data drawn back
      over the figure, to check by eye).

The config (JSON):
  {
    "frame":  [left, top, right, bottom],         # optional; pixels, else inspect's
    "x": {"ticks": [{"pixel": 112, "value": 0}, ...], "scale": "auto"},
    "y": {"ticks": [{"pixel": 380, "value": 0.1}, ...], "scale": "log"},
    "exclude": [[x0, y0, x1, y1], ...],           # legend, inset text: pixels
    "layers": [
      {"name": "data", "color": "#1f77b4", "kind": "auto"},
      {"name": "model", "color": "#d62728", "kind": "line", "tolerance": 40}
    ]
  }
kind is auto, line, points, bars or band; scale is auto, linear or log.
"""

import argparse
import csv
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

DARK = 110          # gray level under which a pixel is ink (spines, ticks, text)
BG_DIST = 28        # RGB distance from the background over which a pixel is drawn


# ---------------------------------------------------------------- reading

def load(path):
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        white = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(white, im)
    return np.asarray(im.convert("RGB")).astype(np.float64)


def background(rgb):
    q = (rgb // 8).astype(np.int64)
    keys = q[..., 0] * 1024 + q[..., 1] * 32 + q[..., 2]
    vals, counts = np.unique(keys, return_counts=True)
    k = vals[counts.argmax()]
    sel = keys == k
    return rgb[sel].mean(axis=0)


def gray(rgb):
    return rgb @ np.array([0.299, 0.587, 0.114])


def runs(mask1d):
    """Start and end (inclusive) of each run of True."""
    m = np.concatenate([[False], mask1d, [False]]).astype(np.int8)
    d = np.diff(m)
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def longest_run(mask1d):
    best = (0, -1)
    for a, b in runs(mask1d):
        if b - a > best[1] - best[0]:
            best = (a, b)
    return best


def font(size):
    try:
        from PIL import ImageFont
        return ImageFont.load_default(size=size)
    except Exception:
        return None


def hexcolor(c):
    return "#%02x%02x%02x" % tuple(int(round(v)) for v in np.clip(c, 0, 255))


def parse_hex(s):
    s = s.lstrip("#")
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64)


# ---------------------------------------------------------------- the frame

def find_frame(ink):
    """The plot frame from its spines: the lowest long horizontal line and the
    leftmost long vertical line (works with or without top and right spines)."""
    h, w = ink.shape
    rows = [(y,) + longest_run(ink[y]) for y in range(h)]
    cols = [(x,) + longest_run(ink[:, x]) for x in range(w)]
    hl = [r for r in rows if r[2] - r[1] + 1 >= 0.3 * w]
    vl = [c for c in cols if c[2] - c[1] + 1 >= 0.3 * h]
    if not hl or not vl:
        return None
    bottom = max(hl, key=lambda r: r[0])
    left = min(vl, key=lambda c: c[0])
    # spine thickness: the run of neighboring rows/cols that are lines too
    hy = {r[0] for r in hl}
    vx = {c[0] for c in vl}
    b_in = bottom[0]
    while b_in - 1 in hy:
        b_in -= 1
    l_in = left[0]
    while l_in + 1 in vx:
        l_in += 1
    right = bottom[2]
    top = left[1]
    # a top or right spine, if there is one: the line nearest those edges
    tops = [r for r in hl if r[0] < b_in - 0.3 * h and abs(r[2] - right) <= 3]
    rights = [c for c in vl if c[0] > l_in + 0.3 * w and abs(c[2] - bottom[0]) <= 3]
    t_in = min(tops, key=lambda r: r[0])[0] if tops else top
    if tops:
        while t_in + 1 in hy:
            t_in += 1
    r_in = max(rights, key=lambda c: c[0])[0] if rights else right
    if rights:
        while r_in - 1 in vx:
            r_in -= 1
    return {
        "outer": [int(left[0]), int(min(top, t_in)), int(right), int(bottom[0])],
        "inner": [int(l_in + 1), int(t_in + 1 if tops else top), int(r_in - 1 if rights else right), int(b_in - 1)],
        "spines": {"top": bool(tops), "right": bool(rights)},
    }


def find_panel(rgb):
    """For plots without dark spines (ggplot, seaborn): the plot panel as the
    box of the largest region of one fill color unlike the figure's edge."""
    h, w = rgb.shape[:2]
    edge = np.concatenate([rgb[:2].reshape(-1, 3), rgb[-2:].reshape(-1, 3), rgb[:, :2].reshape(-1, 3), rgb[:, -2:].reshape(-1, 3)])
    edge_c = background(edge[None])
    center = rgb[h // 4:3 * h // 4, w // 4:3 * w // 4]
    panel_c = background(center)
    if np.linalg.norm(panel_c - edge_c) < BG_DIST / 2:
        return None
    same = np.linalg.norm(rgb - panel_c, axis=2) < 8

    def span(frac):
        # the longest stretch of rows (or columns) mostly in the panel's
        # color, bridging grid lines a few pixels wide
        full = frac > 0.5 * frac.max()
        merged = []
        for a, b in runs(full):
            if merged and a - merged[-1][1] <= 5:
                merged[-1][1] = b
            else:
                merged.append([a, b])
        return max(merged, key=lambda r: r[1] - r[0]) if merged else (0, -1)

    t, b = span(same.mean(axis=1))
    l, r = span(same[t:b + 1].mean(axis=0))
    if (b - t) < 0.3 * h or (r - l) < 0.3 * w:
        return None
    return {"outer": [int(l), int(t), int(r), int(b)], "inner": [int(l), int(t), int(r), int(b)],
            "spines": {"top": False, "right": False}, "from": "panel fill"}


def frame_of(rgb, ink):
    return find_frame(ink) or find_panel(rgb)


def inner_background(rgb, frame):
    il, it, ir, ib = frame
    inside = rgb[it + 1:ib, il + 1:ir]
    return background(inside) if inside.size else background(rgb)


def find_ticks(ink, frame, axis, depth=14):
    """Tick marks along the bottom (x) or left (y) spine, outside or inside."""
    L, T, R, B = frame["outer"]
    il, it, ir, ib = frame["inner"]
    found = []
    if axis == "x":
        bands = [ink[B + 1:B + 1 + depth, :], ink[max(ib - depth + 1, 0):ib + 1, :]]
        span = (il, ir)
    else:
        bands = [ink[:, max(L - depth, 0):L].T, ink[:, il:il + depth].T]
        span = (it, ib)
    for side, band in zip(("out", "in"), bands):
        if band.size == 0:
            continue
        # a tick: a short stroke touching the spine, solid for at least 3 px
        nearest = band if side == "out" else band[::-1]
        if axis == "y":
            nearest = band[::-1] if side == "out" else band
        solid = np.zeros(nearest.shape[1], dtype=int)
        for i in range(nearest.shape[1]):
            col = nearest[:, i]
            # up to 3 px off the edge (a hidden spine), then solid
            g0 = 0
            while g0 < 3 and g0 < len(col) and not col[g0]:
                g0 += 1
            n = g0
            while n < len(col) and col[n]:
                n += 1
            solid[i] = n - g0 if n > g0 else 0
            if n >= len(col):
                solid[i] = depth  # runs on: not a tick (a spine, or text)
        is_tick = (solid >= 3) & (solid < depth - 3)
        ticks = []
        for a, b in runs(is_tick):
            c = (a + b) / 2
            if b - a <= 4 and span[0] - 2 <= c <= span[1] + 2:
                ticks.append(round(float(c), 1))
        if len(ticks) >= 2:
            found.append((side, ticks))
    if not found:
        return "none", []
    side, ticks = max(found, key=lambda f: len(f[1]))
    return side, ticks


# ---------------------------------------------------------------- colors

def palette(rgb, bg, region, max_colors=10):
    """The colors drawn in region (a mask), most pixels first, anti-aliased
    blends folded into the color they fade from."""
    px = rgb[region]
    if len(px) == 0:
        return []
    far = np.linalg.norm(px - bg, axis=1) > BG_DIST
    px = px[far]
    if len(px) == 0:
        return []
    q = (px // 12).astype(np.int64)
    keys = q[:, 0] * 10000 + q[:, 1] * 100 + q[:, 2]
    vals, inv, counts = np.unique(keys, return_inverse=True, return_counts=True)
    order = np.argsort(-counts)
    centers = []
    for k in order[:200]:
        c = px[inv == k].mean(axis=0)
        n = int(counts[k])
        for cc in centers:
            if np.linalg.norm(cc["rgb"] - c) < 40:
                cc["n"] += n
                break
        else:
            centers.append({"rgb": c, "n": n})
    # drop blends: a center lying on the segment from the background to a
    # bigger center
    # rank by pixels times how far from the background: JPEG ringing and
    # anti-aliasing make many faint colors near it
    for c in centers:
        c["score"] = c["n"] * min(float(np.linalg.norm(c["rgb"] - bg)), 150) / 150
    keep = []
    for c in sorted(centers, key=lambda c: -c["score"]):
        blend = False
        for k in keep:
            t, perp = project(c["rgb"][None], bg, k["rgb"])
            if 0.15 < t[0] < 0.9 and perp[0] < 18:
                blend = True
                break
        if not blend:
            keep.append(c)
    top = keep[0]["score"] if keep else 1
    keep = [c for c in keep if c["score"] >= 0.02 * top]
    total = sum(c["n"] for c in keep)
    out = []
    for c in keep[:max_colors]:
        g = gray(c["rgb"][None])[0]
        sat = float(np.ptp(c["rgb"]))
        out.append({
            "color": hexcolor(c["rgb"]),
            "pixels": c["n"],
            "share": round(c["n"] / total, 3),
            "note": "ink (black or gray: maybe text, a grid or a black series)" if sat < 30 else "",
        })
    return out


def project(px, bg, c):
    """Where each pixel sits on the line from the background to color c:
    t (0 at the background, 1 at c) and its distance off that line."""
    d = c - bg
    dd = float(d @ d) or 1.0
    t = ((px - bg) @ d) / dd
    perp = np.linalg.norm(px - (bg + t[:, None] * d), axis=1)
    return t, perp


# ---------------------------------------------------------------- calibration

def calibrate(ticks, scale):
    """Fit value = f(pixel) from tick pairs; log when asked, or in auto mode
    when every value is positive and log fits better."""
    p = np.array([t["pixel"] for t in ticks], dtype=float)
    v = np.array([t["value"] for t in ticks], dtype=float)
    if len(p) < 2:
        raise SystemExit("each axis needs at least two ticks with values")
    fits = {}
    for kind in ("linear", "log"):
        if scale not in ("auto", kind):
            continue
        if kind == "log" and np.any(v <= 0):
            continue
        y = v if kind == "linear" else np.log10(v)
        a, b = np.polyfit(p, y, 1)
        pred_px = (y - b) / a
        fits[kind] = {"a": float(a), "b": float(b), "scale": kind,
                      "residual_px": float(np.max(np.abs(pred_px - p)))}
    if not fits:
        raise SystemExit(f"no {scale} fit possible (log needs positive values)")
    best = min(fits.values(), key=lambda f: f["residual_px"])
    best["ticks"] = ticks
    return best


def to_value(cal, px):
    y = cal["a"] * np.asarray(px, dtype=float) + cal["b"]
    return 10 ** y if cal["scale"] == "log" else y


def to_pixel(cal, val):
    val = np.asarray(val, dtype=float)
    y = np.log10(val) if cal["scale"] == "log" else val
    return (y - cal["b"]) / cal["a"]


# ---------------------------------------------------------------- layers

def layer_masks(rgb, bg, region, layers, default_tol=45):
    """One mask per layer color, and each pixel's opacity t for that layer.
    A pixel goes to the layer whose color line (from the background) it lies
    nearest, if near enough."""
    h, w = rgb.shape[:2]
    flat = rgb.reshape(-1, 3)
    best = np.full(h * w, np.inf)
    owner = np.full(h * w, -1)
    alphas = []
    reg = region.reshape(-1)
    for i, L in enumerate(layers):
        c = parse_hex(L["color"])
        tol = L.get("tolerance", default_tol)
        t, perp = project(flat, bg, c)
        # beyond c (t > 1) counts its distance from c itself
        dist = np.where(t > 1, np.linalg.norm(flat - c, axis=1), perp)
        ok = reg & (t > 0.35) & (t < 1.6) & (dist < tol)
        better = ok & (dist < best)
        best[better] = dist[better]
        owner[better] = i
        alphas.append(np.clip(t, 0, 1).reshape(h, w))
    owner = owner.reshape(h, w)
    return [(owner == i) for i in range(len(layers))], alphas


def classify(mask):
    lab, n = ndi.label(mask, structure=np.ones((3, 3)))
    if n == 0:
        return "empty"
    sizes = ndi.sum(mask, lab, range(1, n + 1))
    objs = ndi.find_objects(lab)
    h, w = mask.shape
    # bars: solid rectangles sharing a bottom edge
    rect = []
    for s, sl in zip(sizes, objs):
        bh, bw = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        rect.append((s / (bh * bw), bh, bw, sl[0].stop))
    big = [r for r, s in zip(rect, sizes) if s >= 20]
    if len(big) >= 2 and all(r[0] > 0.85 and r[2] >= 3 and r[1] >= 3 for r in big):
        bottoms = [r[3] for r in big]
        if np.ptp(bottoms) <= 3 or len(set(bottoms)) <= 2:
            return "bars"
    cols = mask.any(axis=0)
    xspan = cols.sum()
    thick = [b - a + 1 for x in np.flatnonzero(cols) for a, b in runs(mask[:, x])]
    med_thick = float(np.median(thick)) if thick else 0
    if n >= 4:
        filled = ndi.binary_fill_holes(mask)
        lab2, n2 = ndi.label(filled, structure=np.ones((3, 3)))
        s2 = ndi.sum(filled, lab2, range(1, n2 + 1))
        med = np.median(s2)
        objs2 = ndi.find_objects(lab2)
        compact = [max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) < 0.06 * max(h, w) for sl in objs2]
        if np.mean(compact) > 0.7 and med >= 6:
            return "points"
    if med_thick > 10 and xspan > 0.2 * w:
        return "band"
    if n >= 4 and xspan < 0.5 * mask.sum() ** 0.5 * 4:
        return "points"
    return "line"


def extract_line(mask, alpha):
    xs, ys = [], []
    prev = None
    cols = mask.any(axis=0)
    # a line's caps reach half its width past its ends: trim them off each
    # stretch of columns (each dash, for a dashed line)
    widths = [min(b - a + 1 for a, b in runs(mask[:, x])) for x in np.flatnonzero(cols)]
    cap = int(np.median(widths) // 2) if widths else 0
    keep = np.zeros_like(cols)
    for a, b in runs(cols):
        if b - a + 1 > 4 * cap + 2:
            keep[a + cap:b - cap + 1] = True
        else:
            keep[a:b + 1] = True
    for x in np.flatnonzero(keep):
        rr = runs(mask[:, x])
        if prev is None:
            a, b = max(rr, key=lambda r: r[1] - r[0])
        else:
            a, b = min(rr, key=lambda r: abs((r[0] + r[1]) / 2 - prev))
        rows = np.arange(a, b + 1)
        wts = alpha[a:b + 1, x] + 1e-6
        y = float((rows * wts).sum() / wts.sum())
        xs.append(float(x))
        ys.append(y)
        prev = y
    return {"x_px": xs, "y_px": ys}


def extract_points(mask, alpha):
    filled = ndi.binary_fill_holes(mask)
    # marker cores: an opening takes off thin strokes (error bars, lines)
    dt = ndi.distance_transform_edt(filled)
    lab0, n0 = ndi.label(filled, structure=np.ones((3, 3)))
    if n0 == 0:
        return {"x_px": [], "y_px": []}
    peak = ndi.maximum(dt, lab0, range(1, n0 + 1))
    r = max(1.0, float(np.median(peak)) * 0.6)
    k = int(math.ceil(r))
    yy, xx = np.mgrid[-k:k + 1, -k:k + 1]
    disk = (xx ** 2 + yy ** 2) <= r * r
    cores = ndi.binary_opening(filled, structure=disk) if k >= 2 else filled
    if cores.sum() < 0.3 * filled.sum() * 0.5:
        cores = filled
    lab, n = ndi.label(cores, structure=np.ones((3, 3)))
    sizes = ndi.sum(cores, lab, range(1, n + 1))
    med = float(np.median(sizes)) if n else 0
    pts = []
    for i in range(1, n + 1):
        s = sizes[i - 1]
        if s < 0.25 * med:
            continue
        yi, xi = np.nonzero(lab == i)
        m = int(round(s / med)) if med else 1
        if m >= 2 and m <= 12:
            pts.extend(split_blob(xi, yi, m))
        else:
            pts.append((xi.mean(), yi.mean()))
    out = {"x_px": [], "y_px": [], "y_lo_px": [], "y_hi_px": [], "x_lo_px": [], "x_hi_px": []}
    has_err = False
    half = r / 0.6
    for x, y in sorted(pts):
        xi, yi = int(round(x)), int(round(y))
        up, down, lt, rt = stroke(mask, xi, yi, 0, -1), stroke(mask, xi, yi, 0, 1), stroke(mask, xi, yi, -1, 0), stroke(mask, xi, yi, 1, 0)
        out["x_px"].append(float(x))
        out["y_px"].append(float(y))
        out["y_lo_px"].append(float(y + down) if down > half + 2 else None)
        out["y_hi_px"].append(float(y - up) if up > half + 2 else None)
        out["x_lo_px"].append(float(x - lt) if lt > half + 2 else None)
        out["x_hi_px"].append(float(x + rt) if rt > half + 2 else None)
        has_err |= any(v is not None for v in (out["y_lo_px"][-1], out["y_hi_px"][-1], out["x_lo_px"][-1], out["x_hi_px"][-1]))
    if not has_err:
        for k in ("y_lo_px", "y_hi_px", "x_lo_px", "x_hi_px"):
            del out[k]
    return out


def stroke(mask, x, y, dx, dy, gap=1):
    """How far ink goes from (x, y) in one direction, bridging 1-px gaps."""
    h, w = mask.shape
    n, miss, last = 0, 0, 0
    while True:
        n += 1
        xx, yy = x + dx * n, y + dy * n
        if not (0 <= xx < w and 0 <= yy < h):
            break
        if mask[yy, xx]:
            last, miss = n, 0
        else:
            miss += 1
            if miss > gap:
                break
    return last


def split_blob(xi, yi, m, iters=20):
    pts = np.stack([xi, yi], axis=1).astype(float)
    # start from points spread along the blob's long axis
    c = pts.mean(axis=0)
    u, s, vt = np.linalg.svd(pts - c, full_matrices=False)
    proj = (pts - c) @ vt[0]
    cent = np.array([pts[np.argmin(np.abs(proj - q))] for q in np.quantile(proj, np.linspace(0.1, 0.9, m))])
    for _ in range(iters):
        lab = np.argmin(((pts[:, None] - cent[None]) ** 2).sum(-1), axis=1)
        cent = np.array([pts[lab == j].mean(axis=0) if np.any(lab == j) else cent[j] for j in range(m)])
    return [tuple(p) for p in cent]


def extract_bars(mask):
    lab, n = ndi.label(mask, structure=np.ones((3, 3)))
    objs = ndi.find_objects(lab)
    sizes = ndi.sum(mask, lab, range(1, n + 1))
    bars = [(sl, s) for sl, s in zip(objs, sizes) if s >= 12]
    bottoms = [sl[0].stop - 1 for sl, _ in bars]
    tops = [sl[0].start for sl, _ in bars]
    # the baseline: the edge most bars share
    vals, counts = np.unique(bottoms + tops, return_counts=True)
    base = float(vals[counts.argmax()])
    out = {"x_px": [], "y_px": [], "x_left_px": [], "x_right_px": [], "base_px": base}
    for sl, _ in sorted(bars, key=lambda b: b[0][1].start):
        t, b = sl[0].start, sl[0].stop - 1
        far = t if abs(t - base) > abs(b - base) else b
        out["x_px"].append((sl[1].start + sl[1].stop - 1) / 2)
        out["y_px"].append(float(far))
        out["x_left_px"].append(float(sl[1].start))
        out["x_right_px"].append(float(sl[1].stop - 1))
    return out


def extract_band(mask):
    out = {"x_px": [], "y_lo_px": [], "y_hi_px": []}
    for x in np.flatnonzero(mask.any(axis=0)):
        # a line drawn over the band splits it: bridge gaps of a few pixels
        merged = []
        for a, b in runs(mask[:, x]):
            if merged and a - merged[-1][1] <= 8:
                merged[-1][1] = b
            else:
                merged.append([a, b])
        a, b = max(merged, key=lambda r: r[1] - r[0])
        out["x_px"].append(float(x))
        out["y_lo_px"].append(float(b))
        out["y_hi_px"].append(float(a))
    return out


# ---------------------------------------------------------------- commands

def cmd_inspect(args):
    rgb = load(args.image)
    h, w = rgb.shape[:2]
    bg = background(rgb)
    g = gray(rgb)
    ink = g < min(DARK, gray(bg[None])[0] - 60)
    frame = frame_of(rgb, ink)
    if frame:
        bg = inner_background(rgb, frame["inner"])
    os.makedirs(args.out, exist_ok=True)
    info = {"image": os.path.abspath(args.image), "size": [w, h], "background": hexcolor(bg)}
    if frame is None:
        info["frame"] = None
        info["problem"] = "No plot frame found (no long dark axis lines). Give frame in the config by hand."
        region = np.ones((h, w), bool)
    else:
        xs, xt = find_ticks(ink, frame, "x")
        ys, yt = find_ticks(ink, frame, "y")
        info["frame"] = frame
        info["x_ticks"] = {"side": xs, "pixels": xt}
        info["y_ticks"] = {"side": ys, "pixels": yt}
        il, it, ir, ib = frame["inner"]
        region = np.zeros((h, w), bool)
        region[it + 1:ib, il + 1:ir] = True
    info["colors"] = palette(rgb, bg, region)
    with open(os.path.join(args.out, "inspect.json"), "w") as f:
        json.dump(info, f, indent=1)

    im = Image.fromarray(rgb.astype(np.uint8))
    scale = max(1, int(math.ceil(1200 / max(w, h))))
    big = im.resize((w * scale, h * scale), Image.NEAREST)
    d = ImageDraw.Draw(big)
    F = font(18)
    if frame:
        L, T, R, B = [v * scale for v in frame["inner"]]
        d.rectangle([L, T, R, B], outline=(255, 0, 255), width=1)
        for i, p in enumerate(info["x_ticks"]["pixels"]):
            x = p * scale
            d.line([x, B, x, B + 14 * scale // 2], fill=(255, 0, 255))
            d.text((x - 5, T - 24), str(i), fill=(255, 0, 255), font=F)
        for i, p in enumerate(info["y_ticks"]["pixels"]):
            y = p * scale
            d.line([L - 10, y, L, y], fill=(255, 0, 255))
            d.text((R + 6, y - 10), str(i), fill=(255, 0, 255), font=F)
        # the axes' tick labels, zoomed, to read the values from
        Lp, Tp, Rp, Bp = frame["outer"]
        xa = im.crop((max(Lp - 30, 0), Bp, min(Rp + 30, w), min(Bp + 60, h)))
        ya = im.crop((0, max(Tp - 15, 0), Lp + 2, min(Bp + 15, h)))
        for crop, name in ((xa, "xaxis.png"), (ya, "yaxis.png")):
            z = max(2, int(600 / max(crop.size)))
            crop.resize((crop.size[0] * z, crop.size[1] * z), Image.LANCZOS).save(os.path.join(args.out, name))
    big.save(os.path.join(args.out, "annotated.png"))
    sw = Image.new("RGB", (620, 32 * max(1, len(info["colors"]))), (255, 255, 255))
    d = ImageDraw.Draw(sw)
    for i, c in enumerate(info["colors"]):
        d.rectangle([4, 4 + 32 * i, 60, 28 + 32 * i], fill=c["color"], outline=(0, 0, 0))
        d.text((70, 10 + 32 * i), f'{c["color"]}  {c["share"] * 100:.0f}%  {c["note"]}', fill=(0, 0, 0), font=font(15))
    sw.save(os.path.join(args.out, "palette.png"))

    print(json.dumps(info, indent=1))
    print(f"\nWrote inspect.json, annotated.png (frame in magenta, ticks numbered), xaxis.png, yaxis.png and palette.png to {args.out}")


def cmd_extract(args):
    with open(args.config) as f:
        cfg = json.load(f)
    rgb = load(args.image)
    h, w = rgb.shape[:2]
    bg = parse_hex(cfg["background"]) if cfg.get("background") else background(rgb)
    g = gray(rgb)
    ink = g < min(DARK, gray(bg[None])[0] - 60)
    if cfg.get("frame"):
        il, it, ir, ib = cfg["frame"]
    else:
        fr = frame_of(rgb, ink)
        if fr is None:
            raise SystemExit("no plot frame found: give frame [left, top, right, bottom] in the config")
        il, it, ir, ib = fr["inner"]
    if not cfg.get("background"):
        bg = inner_background(rgb, (il, it, ir, ib))
    region = np.zeros((h, w), bool)
    region[it + 1:ib, il + 1:ir] = True
    for x0, y0, x1, y1 in cfg.get("exclude", []):
        region[int(y0):int(y1) + 1, int(x0):int(x1) + 1] = False

    calx = calibrate(cfg["x"]["ticks"], cfg["x"].get("scale", "auto"))
    caly = calibrate(cfg["y"]["ticks"], cfg["y"].get("scale", "auto"))
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "calibration.json"), "w") as f:
        json.dump({"x": calx, "y": caly, "frame": [il, it, ir, ib]}, f, indent=1)

    layers = cfg["layers"]
    masks, alphas = layer_masks(rgb, bg, region, layers)
    summary = {"calibration": {
        "x": {"scale": calx["scale"], "worst_tick_off_px": round(calx["residual_px"], 2)},
        "y": {"scale": caly["scale"], "worst_tick_off_px": round(caly["residual_px"], 2)}},
        "layers": []}
    warnings = []
    for ax, cal in (("x", calx), ("y", caly)):
        if cal["residual_px"] > 1.5:
            warnings.append(f"{ax} ticks fit {cal['scale']} only to {cal['residual_px']:.1f} px: a tick value or pixel is likely wrong, or the scale")

    rgba = np.dstack([rgb, np.full((h, w), 255.0)]).astype(np.uint8)
    taken = np.zeros((h, w), bool)
    results = []
    for L, mask, alpha in zip(layers, masks, alphas):
        name = L["name"]
        kind = L.get("kind", "auto")
        if kind == "auto":
            kind = classify(mask)
        n_px = int(mask.sum())
        if kind == "empty" or n_px == 0:
            warnings.append(f'layer {name}: no pixels of {L["color"]} found; check its color against palette.png or raise its tolerance')
            results.append((L, kind, {}, mask))
            continue
        if kind == "line":
            px = extract_line(mask, alpha)
        elif kind == "points":
            px = extract_points(mask, alpha)
        elif kind == "bars":
            px = extract_bars(mask)
        elif kind == "band":
            px = extract_band(mask)
        else:
            raise SystemExit(f"unknown kind {kind}")
        results.append((L, kind, px, mask))
        taken |= ndi.binary_dilation(mask, iterations=1) & region

        # the data, in the axes' units
        cols, data = data_columns(kind, px, calx, caly)
        with open(os.path.join(args.out, f"{name}.csv"), "w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(cols)
            for row in zip(*[data[c] for c in cols]):
                wr.writerow(["" if v is None or (isinstance(v, float) and math.isnan(v)) else f"{v:.6g}" for v in row])
        # the layer alone, the figure's size, on a transparent ground
        lay = np.zeros((h, w, 4), np.uint8)
        dil = ndi.binary_dilation(mask, iterations=1) & region
        lay[..., :3] = rgb.astype(np.uint8)
        a = np.where(mask, 255, np.where(dil, (alpha * 255).astype(int), 0))
        lay[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
        Image.fromarray(lay, "RGBA").save(os.path.join(args.out, f"{name}.png"))
        entry = {"name": name, "kind": kind, "pixels": n_px, "rows": len(data[cols[0]]), "csv": f"{name}.csv", "png": f"{name}.png", "columns": cols}
        if kind == "points" and "y_lo" in data:
            entry["error_bars"] = True
        summary["layers"].append(entry)

    base = rgba.copy()
    base[taken, :3] = bg.astype(np.uint8)
    Image.fromarray(base, "RGBA").save(os.path.join(args.out, "base.png"))
    overlay(rgb, results, calx, caly, (il, it, ir, ib), os.path.join(args.out, "overlay.png"))
    summary["warnings"] = warnings
    with open(os.path.join(args.out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))
    print(f"\nWrote the layers' CSVs and PNGs, base.png, overlay.png, calibration.json and summary.json to {args.out}. Look at overlay.png before using the data.")


def data_columns(kind, px, calx, caly):
    X = lambda v: [None if p is None else float(to_value(calx, p)) for p in v]
    Y = lambda v: [None if p is None else float(to_value(caly, p)) for p in v]
    if kind == "line":
        return ["x", "y"], {"x": X(px["x_px"]), "y": Y(px["y_px"])}
    if kind == "points":
        d = {"x": X(px["x_px"]), "y": Y(px["y_px"])}
        cols = ["x", "y"]
        if "y_lo_px" in px:
            d["y_lo"], d["y_hi"] = Y(px["y_lo_px"]), Y(px["y_hi_px"])
            d["x_lo"], d["x_hi"] = X(px["x_lo_px"]), X(px["x_hi_px"])
            # symmetric errors, where both ends are found, for Graph's xErr/yErr
            d["y_err"] = [None if lo is None or hi is None else abs(hi - lo) / 2 for lo, hi in zip(d["y_lo"], d["y_hi"])]
            d["x_err"] = [None if lo is None or hi is None else abs(hi - lo) / 2 for lo, hi in zip(d["x_lo"], d["x_hi"])]
            cols += [c for c in ("y_err", "y_lo", "y_hi", "x_err", "x_lo", "x_hi") if any(v is not None for v in d[c])]
        return cols, d
    if kind == "bars":
        n = len(px["x_px"])
        return ["x", "y", "x_left", "x_right"], {"x": X(px["x_px"]), "y": Y(px["y_px"]),
                                                 "x_left": X(px["x_left_px"]), "x_right": X(px["x_right_px"]),
                                                 "base": Y([px["base_px"]] * n)}
    if kind == "band":
        return ["x", "y_lo", "y_hi"], {"x": X(px["x_px"]), "y_lo": Y(px["y_lo_px"]), "y_hi": Y(px["y_hi_px"])}
    return ["x"], {"x": []}


def overlay(rgb, results, calx, caly, frame, path):
    h, w = rgb.shape[:2]
    scale = max(1, int(math.ceil(1400 / max(w, h))))
    faded = (rgb * 0.45 + 255 * 0.55).astype(np.uint8)
    im = Image.fromarray(faded).resize((w * scale, h * scale), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    F = font(16)
    S = lambda v: v * scale
    il, it, ir, ib = frame
    # the calibration: the tick values put back where the fit says they are
    for t in calx["ticks"]:
        x = S(float(to_pixel(calx, t["value"])))
        d.line([x, S(ib), x, S(ib) + 6 * scale], fill=(0, 160, 0), width=2)
        d.text((x + 2, S(ib) + 6 * scale), f'{t["value"]:g}', fill=(0, 120, 0), font=F)
    for t in caly["ticks"]:
        y = S(float(to_pixel(caly, t["value"])))
        d.line([S(il) - 6 * scale, y, S(il), y], fill=(0, 160, 0), width=2)
        d.text((S(il) + 4, y - 6), f'{t["value"]:g}', fill=(0, 120, 0), font=F)
    marks = [(0, 0, 0), (230, 0, 160), (0, 90, 255), (255, 120, 0), (0, 170, 120), (140, 60, 220)]
    for i, (L, kind, px, _) in enumerate(results):
        col = marks[i % len(marks)]
        if not px:
            continue
        if kind == "line":
            pts = list(zip(px["x_px"], px["y_px"]))
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                if x1 - x0 <= 2:
                    d.line([S(x0), S(y0), S(x1), S(y1)], fill=col, width=max(1, scale // 2))
        elif kind == "points":
            r = 3 * scale
            for j, (x, y) in enumerate(zip(px["x_px"], px["y_px"])):
                d.line([S(x) - r, S(y), S(x) + r, S(y)], fill=col, width=2)
                d.line([S(x), S(y) - r, S(x), S(y) + r], fill=col, width=2)
                if "y_lo_px" in px:
                    lo, hi = px["y_lo_px"][j], px["y_hi_px"][j]
                    for e in (lo, hi):
                        if e is not None:
                            d.line([S(x) - r, S(e), S(x) + r, S(e)], fill=col, width=2)
        elif kind == "bars":
            for x0, x1, y in zip(px["x_left_px"], px["x_right_px"], px["y_px"]):
                d.rectangle([S(x0), S(min(y, px["base_px"])), S(x1), S(max(y, px["base_px"]))], outline=col, width=2)
        elif kind == "band":
            for key in ("y_lo_px", "y_hi_px"):
                pts = list(zip(px["x_px"], px[key]))
                for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                    if x1 - x0 <= 2:
                        d.line([S(x0), S(y0), S(x1), S(y1)], fill=col, width=max(1, scale // 2))
        d.text((S(ir) - 220, S(it) + 8 + 22 * i), f'{L["name"]} ({kind})', fill=col, font=F)
    im.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("inspect", help="find the frame, ticks and colors")
    a.add_argument("image")
    a.add_argument("--out", required=True)
    b = sub.add_parser("extract", help="calibrate, split into layers, extract data")
    b.add_argument("image")
    b.add_argument("--config", required=True)
    b.add_argument("--out", required=True)
    args = ap.parse_args()
    {"inspect": cmd_inspect, "extract": cmd_extract}[args.cmd](args)


if __name__ == "__main__":
    main()
