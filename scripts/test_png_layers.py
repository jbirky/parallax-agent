"""Test png_layers.py on PNGs drawn by matplotlib from known data.

Each case draws a plot, runs inspect, pairs the ticks it found with the
tick values matplotlib drew (standing in for Claude reading them), runs
extract and compares the data it gives with the data drawn.

  python scripts/test_png_layers.py [--keep DIR]

Needs numpy, pillow, scipy and matplotlib.
"""

import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile

import matplotlib

matplotlib.use("Agg")
matplotlib.rcdefaults()
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "plugins", "parallax", "skills", "png-data-layers", "scripts", "png_layers.py")
rng = np.random.default_rng(3)


def run(*args):
    r = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr or r.stdout)
    return r.stdout


def read_csv(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k]) if r[k] != "" else np.nan for r in rows]) for k in rows[0]} if rows else {}


def tick_pairs(found, ax, axis, fig):
    """Pair inspect's tick pixels with the values matplotlib drew there."""
    h = fig.canvas.get_width_height()[1]
    if axis == "x":
        vals = [v for v in ax.get_xticks() if ax.get_xlim()[0] <= v <= ax.get_xlim()[1]]
        px = [ax.transData.transform((v, ax.get_ylim()[0]))[0] - 0.5 for v in vals]
    else:
        vals = [v for v in ax.get_yticks() if min(ax.get_ylim()) <= v <= max(ax.get_ylim())]
        px = [h - ax.transData.transform((ax.get_xlim()[0], v))[1] - 0.5 for v in vals]
    pairs, worst = [], 0.0
    for p in found:
        j = int(np.argmin(np.abs(np.array(px) - p)))
        off = abs(px[j] - p)
        if off < 3:
            pairs.append({"pixel": p, "value": float(vals[j])})
            worst = max(worst, off)
    return pairs, worst


def case(name, draw, layers, check, tmp, scale=("auto", "auto"), exclude_legend=False):
    fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=100)
    truth = draw(ax)
    fig.canvas.draw()
    png = os.path.join(tmp, f"{name}.png")
    fig.savefig(png, dpi=100)
    out = os.path.join(tmp, name)
    run("inspect", png, "--out", out)
    info = json.load(open(os.path.join(out, "inspect.json")))
    xt, xoff = tick_pairs(info["x_ticks"]["pixels"], ax, "x", fig)
    yt, yoff = tick_pairs(info["y_ticks"]["pixels"], ax, "y", fig)
    cfg = {"x": {"ticks": xt, "scale": scale[0]}, "y": {"ticks": yt, "scale": scale[1]}, "layers": layers}
    if exclude_legend and ax.get_legend():
        bb = ax.get_legend().get_window_extent()
        H = fig.canvas.get_width_height()[1]
        cfg["exclude"] = [[bb.x0 - 2, H - bb.y1 - 2, bb.x1 + 2, H - bb.y0 + 2]]
    plt.close(fig)
    json.dump(cfg, open(os.path.join(out, "config.json"), "w"))
    run("extract", png, "--config", os.path.join(out, "config.json"), "--out", out)
    summary = json.load(open(os.path.join(out, "summary.json")))
    problems = []
    if len(xt) < 3 or len(yt) < 3:
        problems.append(f"found only {len(xt)} x and {len(yt)} y ticks")
    if max(xoff, yoff) > 1.0:
        problems.append(f"ticks found {max(xoff, yoff):.2f} px from where they are")
    problems += check(truth, out, summary)
    status = "ok  " if not problems else "FAIL"
    print(f"{status} {name}: " + ("; ".join(problems) if problems else ", ".join(f'{l["name"]}={l["kind"]}/{l["rows"]}' for l in summary["layers"])))
    return not problems


def near(a, b, tol, what):
    err = np.nanmax(np.abs(np.asarray(a) - np.asarray(b)))
    return [] if err <= tol else [f"{what} off by {err:.4g} (tolerance {tol:g})"]


def kind_is(summary, name, kind):
    k = next(l["kind"] for l in summary["layers"] if l["name"] == name)
    return [] if k == kind else [f"{name} read as {k}, not {kind}"]


def line_check(truth_fn, name, tol):
    def check(truth, out, summary):
        d = read_csv(os.path.join(out, f"{name}.csv"))
        return kind_is(summary, name, "line") + near(d["y"], truth_fn(truth, d["x"]), tol, f"{name} y")
    return check


def points_check(name, tol, err=False):
    def check(truth, out, summary):
        d = read_csv(os.path.join(out, f"{name}.csv"))
        tx, ty = truth[name][:2]
        p = kind_is(summary, name, "points")
        if len(d.get("x", [])) != len(tx):
            return p + [f"{name}: {len(d.get('x', []))} points, not {len(tx)}"]
        o = np.argsort(d["x"])
        p += near(d["x"][o], np.sort(tx), tol[0], f"{name} x") + near(d["y"][o], ty[np.argsort(tx)], tol[1], f"{name} y")
        if err:
            if "y_err" not in d:
                return p + [f"{name}: no error bars found"]
            p += near(d["y_err"][o], truth[name][2][np.argsort(tx)], tol[1] * 1.5, f"{name} y_err")
        return p
    return check


def both(*checks):
    return lambda t, o, s: sum((c(t, o, s) for c in checks), [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", help="write the cases here and keep them")
    a = ap.parse_args()
    tmp = a.keep or tempfile.mkdtemp()
    os.makedirs(tmp, exist_ok=True)
    ok = True

    # 1. a model line and scattered data, with a legend
    def d1(ax):
        x = np.linspace(0, 10, 200)
        xs = np.sort(rng.uniform(0.5, 9.5, 14))
        ys = np.sin(xs) + rng.normal(0, 0.15, xs.size)
        ax.plot(x, np.sin(x), color="tab:red", label="model")
        ax.plot(xs, ys, "o", color="tab:blue", label="data")
        ax.legend(loc="upper right")
        return {"data": (xs, ys)}
    ok &= case("line_scatter", d1, [{"name": "model", "color": "#d62728"}, {"name": "data", "color": "#1f77b4"}],
               both(line_check(lambda t, x: np.sin(x), "model", 0.04), points_check("data", (0.06, 0.04))), tmp, exclude_legend=True)

    # 2. error bars
    def d2(ax):
        xs = np.arange(1, 9, dtype=float)
        ys = 2 + 0.5 * xs + rng.normal(0, 0.3, xs.size)
        es = rng.uniform(0.3, 0.9, xs.size)
        ax.errorbar(xs, ys, yerr=es, fmt="s", color="tab:green", capsize=3)
        return {"obs": (xs, ys, es)}
    ok &= case("errorbars", d2, [{"name": "obs", "color": "#2ca02c"}], points_check("obs", (0.05, 0.05), err=True), tmp)

    # 3. bars
    def d3(ax):
        xs = np.arange(6)
        ys = np.array([3, 7, 2, 5, 9, 4.5])
        ax.bar(xs, ys, color="tab:orange")
        return {"bars": (xs, ys)}
    def c3(t, out, s):
        d = read_csv(os.path.join(out, "bars.csv"))
        return kind_is(s, "bars", "bars") + near(d["x"], t["bars"][0], 0.03, "bar x") + near(d["y"], t["bars"][1], 0.06, "bar height")
    ok &= case("bars", d3, [{"name": "bars", "color": "#ff7f0e"}], c3, tmp)

    # 4. a log axis
    def d4(ax):
        x = np.linspace(1, 10, 300)
        ax.semilogy(x, np.exp(x / 1.5), color="tab:purple")
        return {}
    def c4(t, out, s):
        d = read_csv(os.path.join(out, "growth.csv"))
        cal = s["calibration"]["y"]["scale"]
        return ([] if cal == "log" else [f"y read as {cal}"]) + kind_is(s, "growth", "line") + near(np.log10(d["y"]), np.log10(np.exp(d["x"] / 1.5)), 0.015, "log10 y")
    ok &= case("log_y", d4, [{"name": "growth", "color": "#9467bd"}], c4, tmp)

    # 5. a shaded band around a line
    def d5(ax):
        x = np.linspace(0, 6, 300)
        ax.fill_between(x, np.cos(x) - 0.3, np.cos(x) + 0.3, color="#9ecae1")
        ax.plot(x, np.cos(x), color="#08519c")
        return {}
    def c5(t, out, s):
        d = read_csv(os.path.join(out, "band.csv"))
        inner = (d["x"] > 0.2) & (d["x"] < 5.8)
        return kind_is(s, "band", "band") + near(d["y_hi"][inner], np.cos(d["x"][inner]) + 0.3, 0.05, "band top") + near(d["y_lo"][inner], np.cos(d["x"][inner]) - 0.3, 0.05, "band bottom")
    ok &= case("band", d5, [{"name": "band", "color": "#9ecae1"}, {"name": "mean", "color": "#08519c", "kind": "line"}],
               both(c5, line_check(lambda t, x: np.cos(x), "mean", 0.05)), tmp)

    # 6. only the left and bottom spines
    def d6(ax):
        x = np.linspace(-2, 2, 200)
        ax.plot(x, x ** 2, color="tab:brown")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        return {}
    ok &= case("despined", d6, [{"name": "parabola", "color": "#8c564b"}], line_check(lambda t, x: x ** 2, "parabola", 0.05), tmp)

    # 7. ggplot: a gray panel, white grid lines, no dark spines
    def d7(ax):
        x = np.linspace(0, 5, 100)
        xs = np.arange(0.5, 5, 0.5)
        ys = 2 * np.exp(-xs / 2) + rng.normal(0, 0.08, xs.size)
        ax.plot(x, 2 * np.exp(-x / 2), color="#348abd")
        ax.errorbar(xs, ys, yerr=0.1 + 0 * xs, fmt="o", color="#e24a34")
        return {"counts": (xs, ys, 0.1 + 0 * xs)}
    with plt.style.context("ggplot"):
        ok &= case("ggplot", d7, [{"name": "decay", "color": "#348abd", "kind": "line"}, {"name": "counts", "color": "#e24a34"}],
                   both(line_check(lambda t, x: 2 * np.exp(-x / 2), "decay", 0.03), points_check("counts", (0.03, 0.02), err=True)), tmp)

    print(f"\ncases in {tmp}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
