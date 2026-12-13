"""The numbers printed in the report must be the ones in results/ (no GPU, no licensed data)."""
import math
import os
import re

import pytest

pd = pytest.importorskip("pandas")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANNED = ["B0", "B1", "A1", "A2", "A3", "A3n", "A4", "A6", "A7"]


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return f.read()


def runs(path, dataset):
    d = pd.read_csv(os.path.join(ROOT, "results", path))
    return d[(d.dataset == dataset) & (d.seed == 0) & d.tag.isna()]


def rows(tex, label):
    """{first word of the row: [numbers as printed]} of the table with this label; 'a / b' cells give two numbers."""
    body = tex[tex.index(r"\label{" + label + "}"):]
    body = body[:body.index(r"\end{table}")].replace(r"\fm\ ", "A6ft ")
    out = {}
    for line in re.split(r"\\\\(?:\\midrule|\\bottomrule)?", body):
        cells = line.strip().split("&")
        if len(cells) > 4 and cells[0].split()[:1] and cells[0].split()[0] in PLANNED + ["A6ft"]:
            out[cells[0].split()[0]] = re.findall(r"\d*\.\d+", " ".join(cells[1:]))
    return out


def check(printed, values, where):
    assert len(printed) == len(values), (where, printed)
    for p, v in zip(printed, values):
        half = 0.5 * 10 ** -len(p.split(".")[1])
        assert math.isclose(float(p), v, abs_tol=half * 1.001), (where, p, v)


def test_table_1_synthetic():
    t = rows(read("report", "report.tex"), "tab:main")
    cols = ["test_psnr", "test_lpips_x1000", "E4_all_chamfer", "E4_joint_chamfer", "E5_tear", "E6_twist180", "E6_radius180"]
    old = runs("synthetic_gmm/all_runs.csv", "synthetic")
    new = runs("ta/all_runs.csv", "synthetic")
    new = new[new.subject.isin(["subj0", "subj1", "subj2"])]
    for v in PLANNED + ["A6ft"]:
        d = (new if v == "A6ft" else old).query("variant == @v")
        assert sorted(d.subject) == ["subj0", "subj1", "subj2"]
        m = d[cols].mean()
        m["E5_tear"] *= 100
        check(t[v], list(m), f"Table I {v}")


def test_table_2_people_snapshot():
    t = rows(read("report", "report.tex"), "tab:real")
    cols = ["test_psnr", "test_ssim", "E5_tear", "E5_drift_median", "E6_twist180", "E6_radius180"]
    old, new = runs("real/ps_all_runs.csv", "psr"), runs("ta/all_runs.csv", "psr")
    alex = pd.read_csv(os.path.join(ROOT, "results", "ta", "ps_lpips_alex.csv")).groupby("variant").lpips_alex_3dgsa_x1000.mean()
    md = {r.split("|")[1].strip(): r for r in read("results", "real", "ps_refined_poses.md").splitlines() if r.startswith("|")}
    for v in PLANNED + ["A6ft"]:
        d = (new if v == "A6ft" else old).query("variant == @v")
        assert len(d) == 4
        m = d[cols].mean()
        m["E5_tear"] *= 100
        lp = alex[v] if v == "A6ft" else float(md[v].split("|")[6].split("/")[2])
        check(t[v], [m.iloc[0], m.iloc[1], lp, *m.iloc[2:]], f"Table II {v}")


def test_table_3_zju():
    t = rows(read("report", "zju_table.tex"), "tab:zju")
    cols = ["test_psnr", "test_ssim", "test_lpips_x1000", "np_psnr", "np_lpips_x1000", "E5_tear", "E5_drift_median"]
    d = runs("real/zju_all_runs.csv", "zju")
    for v in PLANNED:
        m = d.query("variant == @v")[cols].mean()
        m["E5_tear"] *= 100
        check(t[v], list(m), f"Table III {v}")


def test_volume_floor_of_fixed_blend():
    """Prop. 3 on the trained avatars: all 22 fixed-beta models keep the floor, all 34 learned ones fall below it."""
    from tools.volume_floor import floor
    d = pd.read_csv(os.path.join(ROOT, "results", "ta", "volume_floor.csv"))
    twist, bend = floor(0.5, math.pi), floor(0.5, math.radians(150))
    fixed, learned = d[d.variant.isin(["A6f", "A6ft"])], d[d.variant.isin(["A6", "A6-lab", "A6t"])]
    assert (len(fixed), len(learned)) == (22, 34)
    assert fixed.worst_twist.min() == pytest.approx(twist, abs=1e-5) and fixed.worst_bend.min() == pytest.approx(bend, abs=1e-5)
    assert (learned.worst_twist < twist - 0.05).all() and (learned.worst_bend < bend - 1e-3).all()


def test_readme_headline_table():
    t = {r.split("|")[1].strip(): [c.strip(" *") for c in r.split("|")[2:]] for r in read("README.md").splitlines()
         if r.startswith(("| Synthetic, 3D", "| People-Snapshot, refined"))}
    ta = runs("ta/all_runs.csv", "synthetic")
    sets = {"Synthetic, 3D ground truth": (runs("synthetic_gmm/all_runs.csv", "synthetic"), ta[ta.subject.isin(["subj0", "subj1", "subj2"])]),
            "People-Snapshot, refined poses": (runs("real/ps_all_runs.csv", "psr"), runs("ta/all_runs.csv", "psr"))}
    for name, (old, new) in sets.items():
        b0, fin = old[old.variant == "B0"], new[new.variant == "A6ft"]
        tear, ratio = re.findall(r"[\d.]+", t[name][3])
        check([tear, ratio], [100 * fin.E5_tear.mean(), b0.E5_tear.mean() / fin.E5_tear.mean()], name)
        gain = t[name][4].replace("−", "-").split()[0]
        check([gain.lstrip("+-")], [abs(fin.test_psnr.mean() - b0.test_psnr.mean())], name)
        assert (gain[0] == "-") == (fin.test_psnr.mean() < b0.test_psnr.mean())
