# Pre-registration: scheduled detach (A6fs), after A6fd/A6fl failed

Written 14 Dec 2026, 14:35 IST Asia/Calcutta, before any run of A6fs exists. Not changed after its first result.

## What A6fd/A6fl showed

A6fd (regulariser never moves canonical positions) nearly matches B0 in joint Chamfer (1.221 vs 1.212 cm) but keeps
only about a third of the tear cut (1.04% vs A6ft 0.25%). A6fl (regulariser only after densification) barely moves
either metric. Both failed the rule in `prereg_accuracy.md`. Conclusion already reported: tear gain and accuracy cost
share one mechanism.

## New candidate

**A6fs** = A6ft with a schedule: for iterations `< 1000` the regulariser cannot move canonical positions (as A6fd);
from iteration 1000 onward it may (as A6ft). Densification ends at 1000, so early training shapes skinning weights
without reshaping the cloud, then a short full-iso phase can still cut tears.

Flag: `--reg_detach_until 1000` plus A6ft's `--beta_lr 0 --reg_iso_tol 0.2`.

## Pass rule (same thresholds as `prereg_accuracy.md`, fixed before A6fd; reused here before A6fs)

Stage 1 on subj0–2: joint Chamfer below A6ft on 3/3; mean joint Chamfer ≤ 1.255 cm; mean tear ≤ 0.771%.

Stage 2 (only if stage 1 passes): new subjects ≥2/3 below A6ft and tear ≤ half of B0; CAPE joint Chamfer below A6ft
and tear ≤ half of B0; People-Snapshot PSNR ≥ 31.52 dB and tear ≤ half of B0.

If A6fs fails, A6ft stays final and A6fs is reported as a negative result next to A6fd/A6fl.
