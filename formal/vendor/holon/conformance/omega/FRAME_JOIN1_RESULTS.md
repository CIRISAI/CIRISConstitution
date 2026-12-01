# FRAME_JOIN1_RESULTS: the joining relation and the lightest neutrino, measured

Stake `FRAME_JOIN1_STAKE.md` (98cae98), committed alone before any code or run. Code: `engine/crates/holon-closure/src/frame.rs` (joining, lightest mass, sums, washout strength), `engine/crates/holon-baryo/src/two_sector.rs` (`TauLadder`, `kappa_of_n`, `fixed_points`), example `frame_join`. One run through `grace-sched` (job 014035-ed9cba, 36 s, 0.02 GB). The run's full output is `FRAME_JOIN1_RUN.txt` (its row headers were stripped by a log filter; the rows are in the order of the table below). Tests: 7 new closure tests and 7 new walk tests pass, the banked suites (`frame` 15, `const_tau` 6, `frame_coeff` 8, `two_sector` 7, lib 15) are unchanged and pass. Arithmetic on the two-flavour toy's walk.

## The measured number

**At the staked inputs the walk gives `n* = 1.686e4` frames per Hubble time (origin of matter at `T = M = 1.88e16` GeV), the relation turns that into `N_pred = 1.979e61`, and `N_pred / N_meas = 1.929`. J1 is MET, 3.6 % inside the upper edge of the band `[1/2, 2]`.** The lightest neutrino the run implies is `2.24 / sqrt(1.929) = 1.61` meV. J1w is MET: across the reader's range the ratio runs from `0.80` (tan beta 55) to `4.45` (tan beta 45), straddling 1. J2 is MET: `2.2404` meV from the engine function at `N_meas`, and with the frame's spectrum the normal-ordering sum is `61.36` meV, below the DESI DR2 plus CMB bound `64.2` meV, while the inverted-ordering sum is `101.26` meV, above it.

## Rows

`r = N_pred/N_meas`; reader `kappa` solved with `M = T*`; direct re-run of the walk at the solved `kappa` agrees with the interpolated one to `2e-5` or better in every row (limit 1 %). All rows: supersymmetric content (`g*` 228.75, `d` 8.92e-3, joining constant 3.336e65), `A_phys` positive (lepton = ER gives matter), `n* >= 30` so the asymptotic coefficient applies.

| row | K | y_tau | c | n* | kappa | T* (GeV) | r | band |
|---|---|---|---|---|---|---|---|---|
| **primary, tan beta 50** | 2.864 | 0.535 | 4.83e-3 | 1.686e4 | 0.0358 | 1.88e16 | **1.929** | MET |
| J1w, tan beta 45 | 2.864 | 0.421 | 4.83e-3 | 7.31e3 | 0.0146 | 2.85e16 | 4.450 | MISS-HIGH |
| J1w, tan beta 55 | 2.864 | 0.732 | 4.83e-3 | 4.055e4 | 0.1040 | 1.21e16 | 0.802 | MET |
| secondary, m2 | 11.43 | 0.535 | 4.83e-3 | 1.129e4 | 0.0293 | 2.29e16 | 2.879 | MISS-HIGH |
| secondary, 2c | 2.864 | 0.535 | 9.66e-3 | 4.361e4 | 0.1152 | 1.17e16 | 0.745 | MET |
| plant P-2x, self-consistent | 2.864 | 0.535 | 4.83e-3 | 5.695e4 | 0.0658 | 1.02e16 | 0.571 | (plant) |
| secondary, Standard Model content and reader (`y = 0.0100`, K = 2.096) | 2.096 | 0.0100 | 4.83e-3 | no root | | | | NO-ROOT |

With the joining coefficient as printed (`4.883e65`, Standard Model `g*`) the same `n*` give `r = 2.823` (primary), `6.514` (tan beta 45), `1.174` (tan beta 55), `4.215` (m2), `1.091` (2c). The walk's full range at K = 2.864: the maximum over kappa (at `kappa* = 0.555`) is `|A_phys| = 5.49e-3`, so `n* <= 8.03e4` and `N_pred >= 4.16e60` (`r >= 0.405`): an upper bound on `n*`, not a value (M-OPTIMUM-AS-VALUE); `n*` falls and `r` rises without limit as the reader gets weaker. The K = 64 row was not run (above 46).

## The plants

- **P-v**: `v = 246` GeV gives `r = 0.4827` (the primary divided by `3.9952`), outside `[1/2, 2]`: fired. It lands 3.5 % below the lower edge, as the primary sits 3.6 % below the upper one: the primary is within the band by the margin the plant needs.
- **P-2x**: at fixed kappa the banked normalisation is exactly `2.000000000000` times `A_phys`, so `n` doubles and `N_pred` halves. At the self-consistent kappa the factor is `3.38` (`n*` goes from `1.686e4` to `5.695e4`, `r` from 1.929 to 0.571), because kappa rises with `n`.
- **P-same**: ER with ER, RE with RE and Sym with Sym give `A_phys = 0` exactly; the joining function refuses `n* = 0`.
- **P-J2**: lightest mass 20 meV gives a normal-ordering sum of `95.76` meV, above 64.2: reads MISS, fired.
- **P-ident**: `N = 4 N_meas` gives `1.1202` meV, within `1.120 +- 0.005`.

## What each outcome says

J1 MET: the frame's matter excess, on its own fixed-duration walk at the supersymmetric tau reader, with the heavy-neutrino washout set by the lightest neutrino and nothing maximised, gives a final horizon `1.93` times the measured one: inside a factor 2, at the upper edge of it. J1w MET: the reader's own range (tan beta 45 to 55) brackets the measured horizon, from 0.80 times to 4.45 times it. J2 MET: the engine's lightest mass at the measured horizon is 2.24 meV (an identity of the function), and normal ordering with that mass sums to 61.4 meV, under the DESI DR2 plus CMB LambdaCDM bound of 64.2 meV, where inverted ordering (101.3 meV) is over it.

Where the number is soft, in the stake's own words: the band is narrower than the propagated input uncertainty (factor 1.6 at one sigma), the supersymmetric `c` is unretrieved (the `2c` row gives 0.745), and `r = 1.93` moves by a factor 2.3 across tan beta 45 to 55 alone; the `4.883e65` coefficient gives 2.82.

The inverted-ordering sum uses the PDG convention, `m2^2 = m3^2 + |Dm^2_32|` and `m1^2 = m2^2 - Dm^2_21`, which gives `101.26` meV from the same inputs (`7.49e-5`, `2.484e-3`). The run log prints `102.765`, from the earlier assignment of the splitting to `m1` in `neutrino_masses_mev`. Either sum is above `64.2` meV.
