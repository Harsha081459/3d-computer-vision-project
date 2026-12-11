# Pre-registration: removing the accuracy cost of the final method (post hoc)

Written 11 Dec 2026, 15:20 IST (the commit that adds this file), before any run of A6fd or A6fl exists. Not changed after their first result.

## Question

The final method A6ft (fixed beta = 1/2, isometry with a 20% tolerance) removes 84% of B0's tears on the three old
synthetic subjects, but its joint Chamfer is 0.086 cm higher (1.298 vs 1.212 cm) and its off-surface share is
1.15 points higher (3.48% vs 2.33%). The regulariser's gradient reaches both the canonical Gaussian positions and the
skinning-weight offsets. Hypothesis: the cost comes from the regulariser reshaping the canonical geometry, or from it
acting while densification is still placing Gaussians.

## Candidates (each is A6ft plus one change; seed 0; lab RTX 4060 Ti; same code version for both)

- **A6fd**: the regulariser cannot move the canonical positions (`--reg_detach_geom`: positions are detached in
  L_iso and L_vol); it only trains the skinning-weight offsets.
- **A6fl**: the regulariser starts at iteration 1000, when densification ends (`--reg_from_iter 1000`).

## Stage 1: old subjects (subj0, subj1, subj2). A candidate passes if all three hold

1. joint Chamfer below A6ft's on 3 of 3 subjects (A6ft: 1.309, 1.257, 1.329 cm);
2. mean joint Chamfer at most 1.255 cm, i.e. at least half of A6ft's gap to B0 (1.212 cm) removed. The
   seed-to-seed spread of B0 is 0.011 cm, so the 0.043 cm margin is about four times run-to-run noise;
3. mean tear rate at most 0.771%, half of B0's 1.541%.

If both pass, the one with the lower mean joint Chamfer on the old subjects is chosen. The choice is made here, before
any confirmation result is looked at. Both candidates are still run and reported on every set below.

## Stage 2: confirmation. The chosen candidate replaces A6ft only if all three hold

1. new subjects (subj3-5): joint Chamfer below A6ft's on at least 2 of 3 (A6ft: 1.470, 1.300, 1.302 cm), and
   mean tear at most 1.581%, half of B0's;
2. CAPE (cape0): joint Chamfer below A6ft's 1.719 cm, and tear at most 0.81%, half of B0's 1.623%;
3. People-Snapshot, refined poses (4 subjects): mean PSNR at least 31.52 dB (A6ft 31.62 minus 0.1 dB) and mean tear
   at most 0.995%, half of B0's 1.989%.

Off-surface share, drift and AMASS tears are reported for both candidates but do not decide.

## Either way

- If no candidate is adopted, A6ft stays the final method, and both candidates are reported in the supplement as a
  negative result.
- If one is adopted, it is labelled post hoc everywhere and gets seeds 1 and 2 on the old subjects and the AMASS
  evaluation, as A3t and A6ft did.
- Whatever the verdict, A6fd against A6ft is reported as the answer to the mechanism question.
