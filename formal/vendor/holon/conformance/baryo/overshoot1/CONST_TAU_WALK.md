# CONST_TAU_WALK: the two-sector walk on constant frames in cosmic time (the Planck-time walk)

Stake `CONST_TAU_STAKE.md` (a087e64), tests `tests/const_tau.rs` (c25906c), code `edges_tau`, `edges_lin`, `walk_profile`, `rho_frames`, example `examples/const_tau.rs` (8b2a8dd and the commit with this file), prediction `CONST_TAU_PRED.md` (8c0632a, committed before the constant-frame walk ran). Every run went through `grace-sched`. Blinded: K = 10 and 46, p = 0.5 only. Arithmetic on the two-flavour toy; no claim about nature. No banked record or root doc was edited.

## Verdicts

| stake | verdict | numbers |
|---|---|---|
| S1 identity `c = d ln Tr_sym / d ln kappa` | MET | 12 cells; worst `|c - G(0.02)|` 5.3e-5 (bound 5e-4); worst finite-difference error 3.4e-5 (bound 1e-4) |
| S2 uniform-in-z ladder has no first-order defect | MET | `D = 0.0` exactly at every rung n_L = 16..256, all 12 cells (the stronger expectation in the stake: the only difference between orders on a constant-width ladder is the one truncated last frame, where washout has frozen out) |
| S3a order and sign on `edges_tau` | MET | order q = 1.003 to 1.004 (K = 10), 1.02 (K = 46) for kappa <= 0.5, 1.000 at kappa 5; sign opposite to banked `c` at every kappa <= 0.2812 cell, K = 10 and 46 |
| S3b coefficient `-Int rho z^-2` | MET | within 0.1 to 0.5 % (K = 10, kappa 0.09 to 5) and 0.5 to 1.0 % (K = 46, kappa 0.09 to 1), tolerance 10 % |
| P1 same order gives zero net | pass | geo, lin, tau; `|net|/|total| <= 1e-12` |
| P2 swap flips exactly | pass | sum exactly 0, all three ladders; also at the maximum (below) |
| P3 banked numbers reproduce | pass | `--lib` 15, `--test frame_coeff` 8, `--test two_sector` 7, all pass unchanged |
| P4 read-off, washout-off zero defect on lin and tau | pass | <= 1e-13 |
| P5 ladder shape | pass | |

S3 MET means the mechanism stands: on fixed frames the net is first order in 1/n_M with the sign reversed relative to the banked ladder at the same assignment, and weighted `-Int rho(z) z^-2 dz`. The epoch must be, and below is, recomputed on this walk.

## S3 table (`const_tau tau`; frames per rung 14400, 28800, 57600, 115200, 230400 at n_M = 8..128)

`n_M D` at each rung, `a_tau` = Richardson of the last three rungs, err = |R(128) - R(64)|, q = order, banked = `defect_coefficient` on `edges_geo`, pred = committed prediction.

```
    K    kappa |        nD(8)       nD(16)       nD(32)       nD(64)      nD(128) |        a_tau       err      q |     banked c   sgn         pred
   10   0.0889 |  -8.79382e-2  -8.42122e-2  -8.29939e-2  -8.26318e-2  -8.25295e-2 |  -8.24271e-2   1.57e-4  1.004 |   2.82597e-1   opp  -8.24927e-2
   10   0.1581 |  -1.04685e-1  -1.00391e-1  -9.89845e-2  -9.85662e-2  -9.84479e-2 |  -9.83296e-2   1.82e-4  1.004 |   3.15481e-1   opp  -9.84055e-2
   10   0.2812 |  -1.06918e-1  -1.02758e-1  -1.01394e-1  -1.00988e-1  -1.00873e-1 |  -1.00758e-1   1.76e-4  1.004 |   2.86677e-1   opp  -1.00832e-1
   10   0.5000 |  -9.01450e-2  -8.69386e-2  -8.58840e-2  -8.55701e-2  -8.54814e-2 |  -8.53926e-2   1.36e-4  1.003 |   1.92444e-1   opp  -8.54498e-2
   10   1.0000 |  -5.23366e-2  -5.08108e-2  -5.03035e-2  -5.01519e-2  -5.01090e-2 |  -5.00661e-2   6.57e-5  1.003 |   4.91717e-2   opp  -5.00942e-2
   10   5.0000 |  -2.09369e-3  -2.14798e-3  -2.15737e-3  -2.15878e-3  -2.15896e-3 |  -2.15915e-3   1.05e-6  0.999 |  -3.53891e-2  same  -2.15964e-3
   46   0.0889 |  -3.14077e-1  -2.73730e-1  -2.54788e-1  -2.48388e-1  -2.46482e-1 |  -2.44577e-1   2.59e-3  1.024 |   3.47108e-1   opp  -2.45754e-1
   46   0.1581 |  -3.38392e-1  -2.95763e-1  -2.75647e-1  -2.68839e-1  -2.66813e-1 |  -2.64786e-1   2.75e-3  1.023 |   3.23001e-1   opp  -2.66038e-1
   46   0.2812 |  -3.06189e-1  -2.68557e-1  -2.50740e-1  -2.44708e-1  -2.42912e-1 |  -2.41117e-1   2.44e-3  1.023 |   2.05154e-1   opp  -2.42226e-1
   46   0.5000 |  -2.13252e-1  -1.87954e-1  -1.75940e-1  -1.71872e-1  -1.70661e-1 |  -1.69451e-1   1.65e-3  1.022 |   1.82361e-2   opp  -1.70200e-1
   46   1.0000 |  -7.24569e-2  -6.43552e-2  -6.04531e-2  -5.91278e-2  -5.87332e-2 |  -5.83386e-2   5.36e-4  1.021 |  -1.46867e-1  same  -5.85856e-2
   46   5.0000 |   7.99352e-4   7.99911e-4   8.00502e-4   8.00722e-4   8.00766e-4 |   8.00811e-4   1.32e-7  1.000 |  -2.86956e-2   opp   8.00806e-4
```

Largest n_M that fit: 128 (230400 frames, 18 s). The doubling shows `n_M D` converging with Richardson error under 1.1 % of a_tau. The same-sign cells (K = 10 kappa 5; K = 46 kappa 1) are cells where the prediction already has the banked sign; no sign was missed. At K = 46 and kappa up to 0.5, q = 1.02 and Richardson errors of 1.0 to 1.1 % are visible, so the 0.5 to 1 % coefficient differences there are of the size of the extrapolation error.

## Normalisation finding: the banked two-sector A is twice the per-decay value (answer from the code; not a stake)

In `src/two_sector.rs`, `sector_walk` adds `t.sv[k]` to each sector (lines 115 to 118): each sector is driven by the FULL source `g` (modelling choice 1, lines 35 to 36). `net_per_decay` (line 168) divides `Tr n_L - Tr n_Lbar` by `t.decays`, the total `Sum g` with the washout off (lines 68 to 70, built at line 64). One heavy-neutrino decay feeds the lepton OR the antilepton sector, with weight 1/2 each at epsilon = 0, so the physical sector source is `g/2` and the denominator stays `Sum g`. The comment at lines 35 to 36 ("the factor would cancel in every ratio") is wrong for the net: it cancels for ratios to a sector's own yield, not for the net divided by total decays.

Run (`const_tau split`, source explicitly split g/2 to each sector, same denominator):

```
    K    kappa      n        net full        net half      ratio
   10   0.1581  geo64  -2.83446237e-4  -1.41723119e-4   0.500000
   10   0.1581  tau16   3.60867810e-4   1.80433905e-4   0.500000
   46   0.1581  geo64  -5.74741750e-5  -2.87370875e-5   0.500000
   46   0.1581  tau16   2.10907237e-4   1.05453618e-4   0.500000
   46   1.0000  geo64   3.08235029e-5   1.54117514e-5   0.500000
   46   1.0000  tau16   5.41897062e-5   2.70948531e-5   0.500000
```

Result: the banked A_max (TWO_SECTOR_WALK table 3, and the n_obs and T* derived from it) is TWICE the per-decay value as it stands; the physical net per decay is `c/(2n)` times the efficiency. The banked record is unchanged; everything below uses the halved (physical) normalisation, `A_phys = A_banked/2`.

Affected banked figures, as banked and per decay (A and n scale as 2:1; T = M_Pl/sqrt(17.1511 n) so T scales by sqrt 2). The banked records (`TWO_SECTOR_WALK.md`, its table 3, `tests/two_sector.rs`, `src/two_sector.rs`) are NOT edited, nothing is registered, no root doc touched.

| banked figure (TWO_SECTOR_WALK table 3) | as banked | per decay (halved) |
|---|---|---|
| A_max, range over the 9 (K, p) rows | 0.004 to 0.025 | 0.002 to 0.0125 |
| n_obs | 5.8e4 to 4.0e5 | 2.9e4 to 2.0e5 |
| T* | 4.7e15 to 1.22e16 GeV | 6.6e15 to 1.73e16 GeV (scaled, not rerun) |
| re-run here, K = 46, p = 0.5, banked ladder | A 3.68e-3, n 5.80e4, T 1.22e16 | A 1.84e-3, n 2.90e4, T 1.73e16 |
| re-run here, K = 10, p = 0.5, banked ladder | A 1.98e-2, n 3.11e5, T 5.28e15 | A 9.89e-3, n 1.56e5, T 7.47e15 |

Not affected: the coefficient `c`, `D`, `b` (ratios of a sector's own yield or of the net to the symmetric yield per decay of one sector; `FRAME_COEFF.md` table 5 uses `c` alone, with no efficiency, and is a different unit conversion). The two-sector FIGURES that carry the efficiency, the net per decay, A, n_obs and T*, are the ones that double.

## Epoch on the fixed-duration walk

`n_M = 0.0096 |A_phys| / 6.1e-10`, `n_M` = frames per Hubble time at z = 1, i.e. at `T = M`, the heavy neutrino's mass scale; `T = M = M_Pl/sqrt(17.1511 n_M)`, M_Pl = 1.2209e19 GeV, one frame = 1/M_Pl. On the banked ladder `n` is the same at every T, and `T` is read by the same formula (that is how the banked 4.7e15 to 1.22e16 GeV was formed). 0.0096 is the dilution factor of the banked table 3; 6.1e-10 the observed excess. Lepton = ER, antilepton = RE.

(a) Maximum over kappa, an UPPER BOUND on n (the maximum is taken over a free reader rate; `const_tau epoch`, 61 kappa from 0.05 to 50, banked-normalisation A halved here; swap check: net(ER,RE) + net(RE,ER) = 0 exactly at the maximum):

| K | ladder | kappa* | A_phys | n | T (GeV) |
|---|---|---|---|---|---|
| 10 | tau, n_M | 0.358 | +3.53e-3 | 5.56e4 | 1.25e16 |
| 46 | tau, n_M | 0.242 | +1.62e-3 | 2.55e4 | 1.85e16 |
| 10 | banked, n | 0.252 | -9.89e-3 | 1.56e5 | 7.5e15 |
| 46 | banked, n | 0.151 | -1.84e-3 | 2.90e4 | 1.73e16 |

(For comparison, the banked record's own full-source numbers were n 5.8e4 to 3.1e5 and T* 5.3e15 to 1.22e16 GeV; halving A halves n and raises T by sqrt 2.) On the fixed-duration walk A_max is 0.36 (K = 10) and 0.88 (K = 46) of the banked-ladder maximum.

(b) The net against the reader's rate, `const_tau table` (A_phys = lim n times net per decay; tau by Richardson on n_M = 32, 64, 128; banked ladder on n = 128, 256, 512). The rates 4e-5 and 0.11 are two estimates a review gave for the reader at 1e16 GeV (a tau-Yukawa rate and a gauge-type rate); 0.03 to 0.1 is an estimate from a note for a supersymmetric reader at large tan beta; 2.5e-5 and 0.06, 0.2 are requested grid points. None is mine.

```
    K     kappa |       A_tau/2          n_M    T=M (GeV) |       A_geo/2            n      T (GeV)
   10   2.50e-5 |    7.60040e-7     1.1961e1    8.5240e17 |   -2.83842e-6     4.4670e1    4.4109e17
   10   4.00e-5 |    1.21600e-6     1.9137e1    6.7390e17 |   -4.54117e-6     7.1468e1    3.4872e17
   10   3.00e-2 |    8.20689e-4     1.2916e4    2.5940e16 |   -2.97738e-3     4.6857e4    1.3619e16
   10   6.00e-2 |    1.48043e-3     2.3299e4    1.9314e16 |   -5.21818e-3     8.2122e4    1.0287e16
   10   1.00e-1 |    2.15787e-3     3.3960e4    1.5997e16 |   -7.32005e-3     1.1520e5    8.6857e15
   10   1.10e-1 |    2.29683e-3     3.6147e4    1.5506e16 |   -7.71720e-3     1.2145e5    8.4593e15
   10   2.00e-1 |    3.13740e-3     4.9376e4    1.3267e16 |   -9.66726e-3     1.5214e5    7.5581e15
   10   5.00e-1 |    3.37169e-3     5.3063e4    1.2798e16 |   -7.59859e-3     1.1958e5    8.5250e15
   10    1.00e0 |    2.14753e-3     3.3797e4    1.6036e16 |   -2.10916e-3     3.3193e4    1.6181e16
   46   2.50e-5 |    4.78653e-7     7.5329e0    1.0741e18 |   -8.00498e-7     1.2598e1    8.3058e17
   46   4.00e-5 |    7.65794e-7     1.2052e1    8.4919e17 |   -1.28068e-6     2.0155e1    6.5666e17
   46   3.00e-2 |    5.01335e-4     7.8899e3    3.3189e16 |   -7.95653e-4     1.2522e4    2.6345e16
   46   6.00e-2 |    8.76726e-4     1.3798e4    2.5098e16 |   -1.31661e-3     2.0720e4    2.0480e16
   46   1.00e-1 |    1.22518e-3     1.9282e4    2.1231e16 |   -1.70005e-3     2.6755e4    1.8023e16
   46   1.10e-1 |    1.29024e-3     2.0305e4    2.0688e16 |   -1.75334e-3     2.7594e4    1.7747e16
   46   2.00e-1 |    1.59743e-3     2.5140e4    1.8593e16 |   -1.75224e-3     2.7576e4    1.7753e16
   46   5.00e-1 |    1.20508e-3     1.8965e4    2.1407e16 |   -1.29695e-4     2.0411e3    6.5253e16
   46    1.00e0 |    3.92823e-4     6.1821e3    3.7494e16 |    9.88940e-4     1.5564e4    2.3631e16
```

At the physical estimates: kappa = 0.11 gives n_M = 3.6e4 (K = 10) and 2.0e4 (K = 46), T = M = 1.55e16 and 2.07e16 GeV on the fixed-duration walk, against n = 1.2e5 and 2.8e4, T = 8.5e15 and 1.77e16 on the banked ladder. kappa = 0.03 to 0.1: n_M 7.9e3 to 3.4e4, T = M 1.6e16 to 3.3e16 GeV. At kappa = 4e-5 the net is 1e-6 and the implied n is 12 to 71, T 3.5e17 to 8.5e17 GeV.

Caveats that are findings about the rows, not about the stakes: (i) the first-order coefficient is an asymptotic statement in large n; where the table implies n or n_M below about 30 (kappa = 2.5e-5 and 4e-5, and the K = 46 banked row at kappa 0.5) the walk was not run at that n, and a Richardson coefficient from n_M >= 32 does not give the net at n of 10 or 20. Those rows are the coefficient inverted, not a walk at the implied frame count. (ii) T = M is read at z = 1 on the fixed-duration walk; the frame count at the washout freeze-out (z about 8) is 60 times larger, and at z = 0.1 it is 100 times smaller. (iii) The efficiency, the dilution 0.0096 and the toy's size are the banked ones; K >= 50 was not computed.

## Sign and "which sector is matter"

With lepton = ER and antilepton = RE, the net is negative on the banked ladder and POSITIVE on the fixed-duration walk wherever kappa is below the zero of `c` (about 0.5 to 1 here), so the sign reverses at the reader rates in the table (0.03 to 0.5). The reversal is a relabelling of the assignment, not a derivation: swapping which sector takes ER flips the sign exactly (P2, sum 0), and nothing in the model says which sector takes which order. What does change is which assignment gives matter: the ER-for-matter assignment that gives an excess of antimatter on the banked ladder gives an excess of matter on the fixed-duration walk, for the same two-sector rule. At kappa above the zero of `c` the banked sign also flips (as banked), and on the fixed-duration walk the zero moves.

## What I could not verify

Whether the one-Planck-time frame really has `n(z) = n_M z^2` (radiation era only; the walk's z range 0.01 to 60 is run entirely with it); K >= 50 (blind, not run); n_M above 128 (the largest rung that fit under ten minutes at 3 GB; doubling to 256 would give 460800 frames); a fuller flavoured calculation, in which the coefficient shrinks (the toy shows a factor of about 2.7 against a published calculation).

## The excess at given heavy-neutrino masses (`const_tau excess`)

Conversion: one frame = 1/M_Pl, H = 1.66 sqrt(g*) T^2/M_Pl with g* = 106.75 (coefficient 17.1511), so frames per Hubble time at T = M (z = 1) is `n_M = M_Pl^2/(17.1511 M^2)`: **8.691e10 (M = 1e13 GeV), 8.691e6 (1e15), 1.466e5 (7.7e15), 7.735e4 (1.06e16)**. Excess `eta = 0.0096 A_phys / n`, shown as a fraction of 6.1e-10 (1.0 = the observed excess; the sign is the sign of the net with lepton = ER; the fixed-duration walk uses n = n_M(z=1), the banked ladder uses n at every T). A_phys is the per-decay value (half the banked normalisation). Maxima over kappa from the `epoch` run (kappa* in the row). The review's own estimates are not mine and are not used here.

```
    K    kappa  ladder        A_phys |      M=1e13      M=1e15    M=7.7e15   M=1.06e16
   10   2.5e-5     tau    7.60040e-7 |  1.3763e-10   1.3763e-6   8.1600e-5   1.5464e-4
   10   3.0e-2     tau    8.20689e-4 |   1.4861e-7   1.4861e-3   8.8112e-2   1.6698e-1
   10   6.0e-2     tau    1.48043e-3 |   2.6808e-7   2.6808e-3   1.5894e-1   3.0121e-1
   10   1.0e-1     tau    2.15787e-3 |   3.9075e-7   3.9075e-3   2.3168e-1   4.3905e-1
   10   2.0e-1     tau    3.13740e-3 |   5.6812e-7   5.6812e-3   3.3684e-1   6.3834e-1
   10 max 0.358     tau    3.53378e-3 |   6.3990e-7   6.3990e-3   3.7940e-1   7.1899e-1
   10   2.5e-5     geo   -2.83842e-6 | -5.1398e-10  -5.1398e-6  -3.0474e-4  -5.7751e-4
   10   3.0e-2     geo   -2.97738e-3 |  -5.3915e-7  -5.3915e-3  -3.1966e-1  -6.0579e-1
   10   6.0e-2     geo   -5.21818e-3 |  -9.4491e-7  -9.4491e-3  -5.6024e-1   -1.0617e0
   10   1.0e-1     geo   -7.32005e-3 |  -1.3255e-6  -1.3255e-2  -7.8590e-1   -1.4894e0
   10   2.0e-1     geo   -9.66726e-3 |  -1.7506e-6  -1.7506e-2   -1.0379e0   -1.9669e0
   10 max 0.252     geo   -9.88980e-3 |  -1.7909e-6  -1.7909e-2   -1.0618e0   -2.0122e0
   46   2.5e-5     tau    4.78653e-7 |  8.6675e-11   8.6675e-7   5.1390e-5   9.7388e-5
   46   3.0e-2     tau    5.01335e-4 |   9.0782e-8   9.0782e-4   5.3825e-2   1.0200e-1
   46   6.0e-2     tau    8.76726e-4 |   1.5876e-7   1.5876e-3   9.4128e-2   1.7838e-1
   46   1.0e-1     tau    1.22518e-3 |   2.2186e-7   2.2186e-3   1.3154e-1   2.4928e-1
   46   2.0e-1     tau    1.59743e-3 |   2.8926e-7   2.8926e-3   1.7150e-1   3.2502e-1
   46 max 0.242     tau    1.62288e-3 |   2.9387e-7   2.9387e-3   1.7424e-1   3.3020e-1
   46   2.5e-5     geo   -8.00498e-7 | -1.4496e-10  -1.4496e-6  -8.5944e-5  -1.6287e-4
   46   3.0e-2     geo   -7.95653e-4 | -1.4408e-7  -1.4408e-3  -8.5424e-2  -1.6189e-1
   46   6.0e-2     geo   -1.31661e-3 | -2.3841e-7  -2.3841e-3  -1.4135e-1  -2.6788e-1
   46   1.0e-1     geo   -1.70005e-3 | -3.0785e-7  -3.0785e-3  -1.8252e-1  -3.4590e-1
   46   2.0e-1     geo   -1.75224e-3 | -3.1730e-7  -3.1730e-3  -1.8813e-1  -3.5652e-1
   46 max 0.151     geo   -1.84154e-3 | -3.3347e-7  -3.3347e-3  -1.9771e-1  -3.7468e-1
```

Reading: at M = 1e13 and 1e15 GeV the excess is 1e-7 and 1e-3 of the observed or less on either ladder, at every rate, so low masses do not reach it. At 7.7e15 and 1.06e16 GeV the banked ladder reaches 0.2 to 2.0 of 6.1e-10 (K = 10 reaches or passes 1 at kappa >= 0.2 and M = 7.7e15, K = 46 reaches 0.35 at most), and the fixed-duration walk reaches 0.05 to 0.72 (K = 10) and 0.05 to 0.33 (K = 46), never 1. The two ladders give opposite signs of the net for the same assignment. At kappa = 2.5e-5 the excess is below 1e-3 at every M listed. The maxima are upper bounds over a free reader rate.
