"""Worst single Gaussian in the joint sweeps against the floor of Prop. 3 (report, Sec. IV).

Reads E6 of every <root>/<dataset>/<run>/eval_motion.json and writes one row per run: the smallest |det M| any joint-region
Gaussian reaches in the twist sweeps (0-180 deg) and in the bend sweeps (0-150 deg).

    python tools/volume_floor.py --output output --out results/ta/volume_floor.csv
"""
import argparse
import csv
import glob
import json
import math
import os


def floor(beta, theta):
    """Smallest det M over the weights, two bones at angle theta (Prop. 3, reached at w = 1/2)."""
    return ((1 - beta) * math.cos(theta / 2) + beta) ** 2


def run_min(e6, kind):
    return min(row["region_min"] for name, rows in e6.items() if name.endswith(kind) for row in rows)


def collect(roots):
    out = {}
    for root in roots:
        for f in sorted(glob.glob(os.path.join(root, "*", "*", "eval_motion.json"))):
            run = os.path.basename(os.path.dirname(f))
            ds = os.path.basename(os.path.dirname(os.path.dirname(f)))
            with open(f) as fh:
                e6 = json.load(fh).get("E6")
            if e6 and ds in ("synthetic", "ps", "psr", "zju"):
                out.setdefault((ds, run), (run_min(e6, "twist"), run_min(e6, "bend")))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", nargs="+", default=["output"])
    ap.add_argument("--out", default="results/ta/volume_floor.csv")
    a = ap.parse_args()
    rows = collect(a.output)
    with open(a.out, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["dataset", "variant", "run", "worst_twist", "worst_bend"])
        for (ds, run), (t, b) in sorted(rows.items()):
            w.writerow([ds, run.split("_")[0], run, f"{t:.6f}", f"{b:.6f}"])
    by = {}
    for (_, run), v in rows.items():
        by.setdefault(run.split("_")[0], []).append(v)
    for v, x in sorted(by.items()):
        print(f"{v:8s} {len(x):3d} runs  worst twist {min(t for t, _ in x):.4f}  worst bend {min(b for _, b in x):.4f}")
    print(f"floor at beta = 1/2: twist {floor(0.5, math.pi):.4f}, bend {floor(0.5, math.radians(150)):.4f}")


if __name__ == "__main__":
    main()
