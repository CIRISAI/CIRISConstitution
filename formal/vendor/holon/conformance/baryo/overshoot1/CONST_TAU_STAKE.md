# CONST_TAU_STAKE: the two-sector walk on a ladder of constant frames in cosmic time

Written and committed BEFORE any new code exists and before anything in this note has been run. Sources: the mathematical review
`ORDER.md` (sections 3.2 to 3.4 and "The one calculation that would change the verdict"), and numbers already on main
(`FRAME_COEFF.md` tables 1 and 4, `TWO_SECTOR_WALK.md` table 0). Arithmetic on the two-flavour toy's walk; no claim about nature.

Blinding: only washout K = 10 and K = 46, flavour mix p = 0.5, and kappa values from FRAME_COEFF's tables (the 13-point grid
`geomspace(0.05, 50, 13)` and kappa = 1). Nothing at K >= 50 is computed.

## The claim under test (from ORDER.md, as I read it)

Let `h_k` be the width in z of frame k, `delta_k = h_{k+1}/h_k - 1`, and `rho_k = d ln Tr_sym / d ln kappa_k` the response of the
symmetric yield to the read strength of frame k alone (`sum_k rho_k = d ln Tr_sym / d ln kappa`). Then to first order
`D = (Tr_RE - Tr_ER)/Tr_sym = sum_k delta_k rho_k`. Three ladders:

- banked, `edges_geo(n)`: `h = z/n`, `delta = +1/n`, so `D = c/n` with `c = d ln Tr_sym / d ln kappa`;
- uniform in z, `h = 1/n_L` (`n(z) = n_L z` frames per e-fold): `delta = 0`, no first-order bias;
- constant frame in cosmic time (radiation era, `t ~ z^2`), ticks uniform in z^2, `n(z) = n_M z^2`: `h = 1/(n_M z)`,
  `delta = -1/n(z)`, so `n_M D -> -sum_k rho_k / z_k^2 = -Int rho(z) z^-2 dz` (`rho(z)` the per-unit-z density of `rho_k`).

## The ladders (to be added to `walk.rs`)

`edges_tau(n_m, z_min, z_max)`: edges `z_k = sqrt(z_min^2 + 2k/n_m)`, `k = 0, 1, ...`, kept while `z_k < z_max (1 - 1e-12)`, then `z_max`
appended. The first frame starts at `z_min` and is full width in z^2; the last frame is truncated at `z_max` and is shorter than nominal
(between 0 and `2/n_m` in z^2). Spacing 2/n_m in z^2 gives `d ln z = 1/(n_m z^2)` per frame, i.e. `n_m z^2` frames per e-fold of z, the
walk's own definition of frames per Hubble time. With `Z0 = 0.01`, `Z1 = 60` the frame count is about `1800 n_m`.
`edges_lin(n_l, z_min, z_max)`: edges `z_min + k/n_l` below `z_max (1 - 1e-12)`, then `z_max`; first frame full, last truncated.

## Cells

`(K, p)` in {(10, 0.5), (46, 0.5)}; kappa in {0.0889, 0.1581, 0.2812, 0.5, 1.0, 5.0} (the grid values 0.08891, 0.15811, 0.28117, 0.5, 5.0
and 1.0): 12 cells. Banked `c` on main at the K = 10 cells: 0.28260, 0.31548, 0.28668, 0.19244, 0.04917 (kappa = 1, TWO_SECTOR_WALK
table 0), -0.03539; at K = 46, kappa = 1: -0.14687 (FRAME_COEFF table 4); K = 46 at the other kappa are measured here for the first time on
this ladder (banked ladder recomputed by the same code).

## S1 (identity, on the existing ladder)

`c = d ln Tr_sym / d ln kappa`. Test: `G(s) = [ln Tr_sym(kappa e^s) - ln Tr_sym(kappa e^-s)] / (2 s)` with `Tr_sym` the walk's Sym order on
`edges_geo(512, 0)`; `c` from `defect_coefficient` (ladder 16..512, as banked). Steps `s = 0.04` and `s = 0.02`; the finite difference's own
error is `E = |G(0.04) - G(0.02)| / 3` (central differences, error quadratic in s).
- MET: at every one of the 12 cells `E <= 1e-4` AND `|c - G(0.02)| <= 5e-4` (absolute; c itself is of order 0.01 to 0.35, and `c_err <= 1e-4` there).
- MISS: any cell outside; the cells and the sizes are then reported, and the identity is said to fail at first order or to need a stated extra term.

## S2 (uniform-in-z ladder)

`D(n_L) = (Tr_RE - Tr_ER)/Tr_sym` on `edges_lin(n_L, Z0, Z1)`, `n_L` = 16, 32, 64, 128, 256 (doubling).
- MET at every one of the 12 cells: (i) `|n_L D| <= 1e-3` at `n_L = 256` (the banked ladder's `n D` is `c`, 0.05 to 0.35 here); and (ii) the
  residual falls at least as fast as 1/n^2: the least-squares slope of `ln|D|` on `ln n_L` over the last three rungs is at most -1.8, OR
  `|D| <= 1e-12` at all five rungs (round-off floor, where an order is undefined).
- MISS: any cell outside either part.
- Plain prediction, stronger than the note's: at EXACTLY constant frame width the two orders differ only by a one-index shift of the read
  widths (`RE` reads `h_{k+1}` where `ER` reads `h_k`; the first read acts on a zero state and the last on a trace the read cannot change),
  so the only surviving difference is the one truncated last frame at z = 60, where the washout has frozen out (`rho` ~ 0). I therefore
  expect `|D|` at or near round-off at every rung, not merely 1/n^2. The staked bound is the note's; the expectation is stated so a
  surprise is visible.

## S3 (constant-frame ladder: `edges_tau`, ticks uniform in z^2)

`n_M` ladder: 8, 16, 32, 64, 128 (doubling four times; the largest that fits the scheduler limit is reported, never a raised limit; fewer
rungs only if a job is refused, and then said). `D(n_M)`, order `q` (`|D| ~ n_M^-q`, last three rungs) and `a_tau = lim n_M D` by Richardson on the last
three rungs, exactly as banked.

Decision on the predicted coefficient: I CAN compute `rho_k` BEFORE the constant-frame walk runs, but not with the existing `walk` alone (it takes one
`kappa`); it needs one new function `walk_profile` (the Sym walk with a per-frame multiplier on the read strength, `rho_k` by a central difference of
`ln Tr` at multiplier 1 +- 0.01 on a fine reference ladder `edges_geo(512, 0)`, then `n_M D_pred = -sum_k rho_k / z_k^2` with `z_k` the frame's
end edge). Its cross-check is `sum_k rho_k = c` (S1). The numbers `a_pred` at the 12 cells will be committed in their own commit
(`CONST_TAU_PRED.md`) AFTER `walk_profile` is tested and BEFORE the first constant-frame walk is run. The staked coefficient is that committed
number. (The prediction uses only the symmetric walk on the banked ladder; it never sees the constant-frame edges.)

- S3a (order and sign), at each cell where `|a_pred| >= 0.02`:
  - MET: measured order `q` within 0.05 of 1 at the cells with kappa <= 0.5 (within 0.15 at kappa = 1 and 5, where the banked ladder also drifts), AND
    `sign(a_tau) = sign(a_pred)` at every such cell, AND at the kappa <= 0.2812 cells (banked `c > 0`) `a_tau` has the sign OPPOSITE to the banked `c`
    for the same assignment (K = 46 included; if the banked `c` at a K = 46 cell is not positive when recomputed, that cell is reported and excluded from this last clause only).
  - MISS in order: `q` outside that band at a cell where the walk has converged (the doubling shows `a_tau` stable to its `c_err`): the c/n statement does not carry
    over to fixed frames.
  - MISS in sign: `a_tau` and `a_pred` differ in sign, or `a_tau` equals the banked `c` in sign at a kappa <= 0.2812 cell.
- S3b (coefficient): MET if `|a_tau - a_pred| <= 0.10 |a_pred|` at every cell with `|a_pred| >= 0.02`, and `<= 2e-3` absolute at the others. MISS otherwise
  (cells reported). The prediction is first order in the local frame-width gradient; a miss would mean the displaced-train derivation is right in order and
  sign but wrong in weighting.
- What each outcome means. S3a MET: the mechanism stands (the net is first order in 1/n_M with reversed sign at the same assignment) and the epoch
  must be recomputed on the constant-frame walk; the recomputation is reported in `CONST_TAU_WALK.md` with the constant-frame `A_tau`. S3a MISS in order
  (not first order in 1/n_M): the c/n statement does not carry over to fixed frames, and the banked epoch band has no constant-frame counterpart in this model.
  S3a MISS in sign only: first order survives but the sign/weighting is not the `-1/n(z)` one; the epoch must still be recomputed and the derivation of the sign reopened.
  S3b MISS with S3a MET: sign and order right, coefficient not `-Int rho z^-2` (the weighting is off), reported with the measured ratio.

## Plants (all must hold or the run is not read)

P1. Same order in both sectors gives zero net on every ladder (geo, lin, tau): worst `|net|/|total|` <= 1e-12 for ER-ER, RE-RE, Sym-Sym at every rung.
P2. Swapping the assignment flips the sign exactly: the net for (ER, RE) plus the net for (RE, ER) is exactly 0, on every ladder and rung.
P3. The banked ladder's numbers still reproduce: `cargo test --release -p holon-baryo --test frame_coeff --test two_sector` unchanged and passing, and
    `holon-baryo`'s unit tests (the frozen Python table) unchanged and passing.
P4. Read off, and washout off, give zero defect (<= 1e-13 relative) on the tau and lin ladders, as on the banked one.
P5. `edges_tau`/`edges_lin` shape: first edge `Z0`, last `Z1`, strictly increasing, interior spacing in z^2 (resp. z) constant to 1e-12, frame count within 1 of the formula.

## Consequence to be computed (and how)

With `A_tau = lim n_M * (net per decay)` from the two-sector walk on the tau ladder, maximised over a 61-point kappa grid (0.05 to 50) at each (K, p) as the banked
TABLE 3 did (magnitude, sign printed), `n_M = 0.0096 |A_tau| / 6.1e-10`. `n_M` is frames per Hubble time at z = 1, i.e. at `T = M`, the heavy neutrino's mass scale,
and `T = M = M_Pl / sqrt(17.1511 n_M)` for a frame of one Planck time (`tau = 1/M_Pl`). Reported next to the banked 5.8e4 to 4.0e5 and 4.7e15 to 1.22e16 GeV (those
used one constant `n`, with `T*` read at the same formula). If the sign reverses, the report says whether that is a relabelling of the assignment (lepton = RE,
antilepton = ER gives the same magnitude with the net sign flipped, P2) or not.

## Order of work, so the record shows it

1. This stake. 2. Tests (`tests/const_tau.rs`) committed failing. 3. `edges_tau`, `edges_lin`, `walk_profile`, example. 4. Run S1, S2, plants (P3 first). 5. Run `walk_profile`,
commit `CONST_TAU_PRED.md`. 6. Run the constant-frame walk. 7. `CONST_TAU_WALK.md`.
