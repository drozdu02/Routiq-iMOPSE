"""Wizualizacja wyników MOSP (3 cele) z katalogu out/<eksperyment>/run_*/results.csv.

Użycie (z katalogu iMOPSE-mosp):
    venv/bin/python scripts/mosp_nsga2_visualizer.py out/nsga2_P01_P21
    venv/bin/python scripts/mosp_nsga2_visualizer.py out/nsga2_P01_P21 --show

Wyniki trafiają do <eksperyment>/plots/:
    pareto_2d.png       - rzuty par celów: rozwiązania ze wszystkich runów + scalony front
    pareto_3d.png       - front w 3D
    parallel.png        - współrzędne równoległe scalonego frontu (znormalizowane)
    runs_summary.png    - HV i rozmiar frontu dla każdego runu
    merged_front.csv    - scalony front niezdominowany
    runs_summary.csv    - metryki per run
"""
import argparse
import re
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

OBJ_NAMES = ["Długość trasy [m]", "Dawka PM2.5 [µg]", "Koszt niebezpieczeństwa"]

BLUE = "#257de0"     # scalony front
GREY = "#b4b4b4"     # wszystkie rozwiązania z runów
INK = "#191919"
INK2 = "#666666"


def load_runs(exp_dir: Path) -> pd.DataFrame:
    frames = []
    run_dirs = sorted(exp_dir.glob("run_*"), key=lambda p: int(re.sub(r"\D", "", p.name) or 0))
    for run_dir in run_dirs:
        f = run_dir / "results.csv"
        if not f.is_file():
            print(f"Brak pliku: {f}")
            continue
        df = pd.read_csv(f, sep=";", header=None).iloc[:, :3]
        df.columns = ["f1", "f2", "f3"]
        df["run"] = int(re.sub(r"\D", "", run_dir.name))
        frames.append(df)
    if not frames:
        raise SystemExit(f"Nie znaleziono run_*/results.csv w {exp_dir}")
    return pd.concat(frames, ignore_index=True)


def non_dominated_mask(pts: np.ndarray) -> np.ndarray:
    """Minimalizacja wszystkich celów."""
    n = len(pts)
    mask = np.ones(n, dtype=bool)
    for i in range(n):
        if not mask[i]:
            continue
        dominated_by = np.all(pts <= pts[i], axis=1) & np.any(pts < pts[i], axis=1)
        if dominated_by.any():
            mask[i] = False
    return mask


def hv_2d(pts: np.ndarray, ref: np.ndarray) -> float:
    pts = pts[np.all(pts < ref, axis=1)]
    if len(pts) == 0:
        return 0.0
    pts = pts[np.argsort(pts[:, 0])]
    area, best_y = 0.0, ref[1]
    for i, (x, y) in enumerate(pts):
        best_y = min(best_y, y)
        next_x = pts[i + 1, 0] if i + 1 < len(pts) else ref[0]
        area += (next_x - x) * (ref[1] - best_y)
    return area


def hv_3d(pts: np.ndarray, ref: np.ndarray) -> float:
    """Dokładny hiperwolumen 3D metodą cięcia po pierwszym celu."""
    pts = pts[np.all(pts < ref, axis=1)]
    if len(pts) == 0:
        return 0.0
    pts = pts[np.argsort(pts[:, 0])]
    vol = 0.0
    for i in range(len(pts)):
        next_x = pts[i + 1, 0] if i + 1 < len(pts) else ref[0]
        width = next_x - pts[i, 0]
        if width > 0:
            vol += width * hv_2d(pts[: i + 1, 1:], ref[1:])
    return vol


def style_axes(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#cccccc")
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(True, color="#ececec", linewidth=0.8)
    ax.set_axisbelow(True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exp_dir", help="np. out/nsga2_P01_P21")
    ap.add_argument("--show", action="store_true", help="pokaż okna z wykresami")
    args = ap.parse_args()

    if not args.show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    exp_dir = Path(args.exp_dir)
    out_dir = exp_dir / "plots"
    out_dir.mkdir(exist_ok=True)
    name = exp_dir.name

    df = load_runs(exp_dir)
    obj = ["f1", "f2", "f3"]

    # scalony front niezdominowany (unikalne punkty ze wszystkich runów)
    uniq = df[obj].drop_duplicates().to_numpy()
    merged = uniq[non_dominated_mask(uniq)]
    merged = merged[np.argsort(merged[:, 0])]
    merged_df = pd.DataFrame(merged, columns=OBJ_NAMES)
    run_sets = {r: {tuple(x) for x in g[obj].to_numpy()} for r, g in df.groupby("run")}
    merged_df["found_in_runs"] = [sum(tuple(m) in s for s in run_sets.values()) for m in merged]
    merged_df.to_csv(out_dir / "merged_front.csv", sep=";", index=False)
    in_front = np.array([tuple(r) in {tuple(m) for m in merged} for r in df[obj].to_numpy()])
    dominated = df[~in_front]

    # normalizacja do HV: [min, max] po wszystkich punktach, punkt referencyjny 1.1
    lo, hi = df[obj].min().to_numpy(), df[obj].max().to_numpy()
    span = np.where(hi - lo > 0, hi - lo, 1.0)
    norm = lambda a: (a - lo) / span
    ref = np.full(3, 1.1)
    ref_vol = np.prod(ref)

    merged_set = {tuple(r) for r in merged}
    rows = []
    for run, g in df.groupby("run"):
        p = g[obj].to_numpy()
        rows.append({
            "run": run,
            "front_size": len(p),
            "HV": hv_3d(norm(p), ref) / ref_vol,
            "in_merged_front": sum(tuple(r) in merged_set for r in p),
            **{f"min_{o}": v for o, v in zip(OBJ_NAMES, p.min(axis=0))},
        })
    summary = pd.DataFrame(rows)
    summary.to_csv(out_dir / "runs_summary.csv", sep=";", index=False)
    hv_merged = hv_3d(norm(merged), ref) / ref_vol

    # --- 1. rzuty 2D ---
    pairs = [(0, 1), (0, 2), (1, 2)]
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    for ax, (i, j) in zip(axes, pairs):
        if len(dominated):
            ax.scatter(dominated[obj[i]], dominated[obj[j]], s=28, color=GREY, edgecolor="white",
                       linewidth=0.6, label="zdominowane (z pojedynczych runów)", zorder=2)
        ax.scatter(merged[:, i], merged[:, j], s=44, color=BLUE, edgecolor="white", linewidth=1.2,
                   label="scalony front", zorder=3)
        ax.set_xlabel(OBJ_NAMES[i], color=INK2)
        ax.set_ylabel(OBJ_NAMES[j], color=INK2)
        style_axes(ax)
    axes[0].legend(frameon=False, fontsize=9, labelcolor=INK2)
    fig.suptitle(f"{name}: rzuty frontu Pareto (wszystkie cele minimalizowane)", color=INK, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(out_dir / "pareto_2d.png", dpi=150)

    # --- 2. 3D ---
    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(111, projection="3d")
    if len(dominated):
        ax.scatter(dominated["f1"], dominated["f2"], dominated["f3"], s=20, color=GREY,
                   label="zdominowane (z pojedynczych runów)", depthshade=False)
    ax.scatter(merged[:, 0], merged[:, 1], merged[:, 2], s=40, color=BLUE, edgecolor="white",
               linewidth=0.8, label="scalony front", depthshade=False)
    ax.set_xlabel(OBJ_NAMES[0], color=INK2, labelpad=8)
    ax.set_ylabel(OBJ_NAMES[1], color=INK2, labelpad=8)
    ax.set_zlabel(OBJ_NAMES[2], color=INK2, labelpad=8)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.legend(frameon=False, fontsize=9, labelcolor=INK2, loc="upper left")
    ax.set_title(f"{name}: front Pareto 3D", color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(out_dir / "pareto_3d.png", dpi=150)

    # --- 3. współrzędne równoległe ---
    fig, ax = plt.subplots(figsize=(9, 5))
    mn = norm(merged)
    for row in mn:
        ax.plot(range(3), row, color=BLUE, linewidth=1.5, alpha=0.6)
    ax.set_xticks(range(3))
    ax.set_xticklabels([f"{n}\n{l:.4g} – {h:.4g}" for n, l, h in zip(OBJ_NAMES, lo, hi)], color=INK2, fontsize=9)
    ax.set_ylabel("wartość znormalizowana (0 = najlepsza)", color=INK2)
    ax.set_ylim(-0.03, 1.03)
    style_axes(ax)
    ax.grid(True, axis="x", color="#cccccc")
    ax.set_title(f"{name}: kompromisy w scalonym froncie ({len(merged)} rozwiązań)", color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(out_dir / "parallel.png", dpi=150)

    # --- 4. podsumowanie runów ---
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    x = summary["run"].astype(str)
    axes[0].bar(x, summary["HV"], color=BLUE, width=0.6)
    axes[0].axhline(hv_merged, color=INK2, linestyle="--", linewidth=1)
    axes[0].text(len(x) - 0.5, hv_merged, f"scalony front: {hv_merged:.4f}", color=INK2,
                 fontsize=9, ha="right", va="bottom")
    axes[0].set_ylim(summary["HV"].min() * 0.95, max(hv_merged, summary["HV"].max()) * 1.02)
    axes[0].set_title(f"Hiperwolumen (znorm., ref=1.1)  śr. {summary['HV'].mean():.4f} ± {summary['HV'].std():.4f}",
                      color=INK, loc="left", fontsize=11)
    axes[1].bar(x, summary["front_size"], color=BLUE, width=0.6)
    axes[1].set_title("Rozmiar frontu na run", color=INK, loc="left", fontsize=11)
    for ax in axes:
        ax.set_xlabel("run", color=INK2)
        style_axes(ax)
        ax.grid(False, axis="x")
    fig.tight_layout()
    fig.savefig(out_dir / "runs_summary.png", dpi=150)

    # --- tekstowe podsumowanie ---
    pd.set_option("display.width", 200)
    print(summary.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print(f"\nScalony front: {len(merged)} rozwiązań, HV = {hv_merged:.4f}")
    print(f"Wykresy zapisane w: {out_dir}")

    if args.show:
        plt.show()


if __name__ == "__main__":
    main()
