# FRAME_JOIN1_STAKE: the joining relation and the lightest neutrino, measured by an engine run

Written and committed ALONE, before any new code exists and before any number in this file has been run. A statement stands when a run produced its number; the two statements below have none yet.
Arithmetic on the two-flavour toy's walk (`engine/crates/holon-baryo`); no claim about nature beyond the statements below.

## The two statements

- **The joining relation** (`conformance/omega/DERIVE_N_NOTE.md`, "The seesaw chain"; `OBJECT.md` "Where N comes from"): the final horizon count `N` and the frame count per Hubble time at the origin of matter `n*` satisfy `N x n* = 0.34549 (M_Pl/v)^4 / h` where `h = 1.66 sqrt(g*)` is the radiation-era Hubble coefficient (`17.1511` at `g* = 106.75`, giving the printed `0.0201 (M_Pl/v)^4 = 4.883e65`). Written through the mass scale it is `rho_Lambda = m^4`, `m = v^2/M*`, `M* = T*`, `N = sqrt(3/8pi) (M_Pl M*/v^2)^2`.
- **The lightest neutrino**: `m_light = rho_Lambda^(1/4) = M_Pl (3/8pi)^(1/4) / sqrt(N) = 2.24 meV` and the ordering that follows.

The measurement: the walk gives `n*` from the observed matter excess; the relation turns `n*` into `N_pred = K_join / n*`; the run reports `N_pred / N_meas`, with `N_meas = 1.026028e61` (`frame_summary`, H0 = 67.4, Omega_Lambda = 0.685, cosmology, no walk input).

## What I have seen before writing this (disclosure)

- The banked net-versus-kappa table at K = 10 and 46 (`CONST_TAU_WALK.md`), and that the walk's maximum-rate range `n* = 2.55e4` to `5.56e4` contains `4.76e4`. The maximum over kappa is NOT used here (M-OPTIMUM-AS-VALUE).
- `SUSY.md` and `READER.md` (scratch notes): the reader's coefficient and the tau Yukawa values below come from them; `SUSY.md` reports excess `0.2` to `1.0` of the observed at K = 46, tan beta = 50, M near 1e16 GeV.
- Before this stake I did a hand estimate from table (b) rows: with the supersymmetric content below, at K = 10 the fixed point is near `n* = 1.2e4` (ratio about `2.7`), at K = 46 near `5e3` (ratio about `6.5`). No K below 8 is banked, so the primary row (K about 2.9) is not covered by that estimate. I therefore expect `N_pred/N_meas` above 2 and a MISS-HIGH is a live outcome; the verdict regions below were placed before the primary row is run.
- Nothing at washout K above 46 is computed or read (the `baryo/two-sector-k60` stake is another agent's blind stake). `phase_baryo_check.log` is not opened.

## Inputs fixed by rule, each with source and reason (top to bottom, before the values are run)

**R1. Content follows the reader.** The reader the RESULT block predicts is a supersymmetric tau Yukawa (tan beta 45 to 55, Yukawa unification). Every quantity that depends on the particle content is therefore taken at the supersymmetric value, for the reader, the Hubble coefficient, the conversion factor, the washout normalisation and the joining coefficient together. The Standard Model values are printed beside and run as a labelled secondary row. Reason: a mixed set (supersymmetric reader, Standard Model expansion rate) is inconsistent; kappa is a ratio of the reader's rate to H.

| quantity | Standard Model | supersymmetric (used) | source |
|---|---|---|---|
| `g*` | 106.75 | 228.75 | standard; `SUSY.md` row 4 |
| `h = 1.66 sqrt(g*)` | 17.1511 | 25.1067 | `frame.rs` `HUBBLE_COEFF` |
| conversion `d` (excess per unit of net per decay per frame count) | 9.6e-3 | 8.92e-3 (N and sneutrino both decay; equilibrium abundance `135 zeta(3)/(4 pi^4 g*) = 1.8207e-3` times `(8/23)(7.04)`) | `SUSY.md` row 8; the sphaleron factor `8/23` is memory for the MSSM |
| `m*` (equilibrium neutrino mass) | 1.069 meV (`1.07`) | 0.7825 meV `x sin^2 beta` (width doubles into lepton+Higgs and slepton+Higgsino) | derived in `SUSY.md` row 9: `K = m~ M_Pl / (4 pi h v^2 sin^2 beta)`; checked here: `4 pi (25.1067)(174^2) = 9.552e6`, `M_Pl / 9.552e6 = 1.278e12 GeV^-1`, so `m* = 0.782 meV` |
| joining constant `K_join = 0.34549 (M_Pl/v)^4 / h` | 4.883e65 | 3.336e65 | arithmetic: `0.34549 / 25.1067 = 0.013761`, `(M_Pl/v)^4 = 2.4239e67` |

`M_Planck = 1.220890e19` GeV (`frame.rs`). `v = 174` GeV: the seesaw Dirac mass is `y v_EW/sqrt 2 = y x 174`, with `v_EW = 246`; in the supersymmetric case `v_u = 174 sin beta` (`sin^2 beta = 0.9996`), which moves `v^4` by `0.08 %` and is carried through `K` only. Flavour mix `p = 0.5` (banked). One decay feeds one sector (`CONST_TAU_WALK.md`): `A_phys = A_banked/2`, `A = lim n_M x (net per decay)`, ER for leptons, RE for antileptons, on the fixed-duration ladder `edges_tau`, Richardson on `n_M = 32, 64, 128`. The excess is `eta = d |A_phys| / n_M`, `n_M` the frames per Hubble time at `z = 1` (`T = M`).

**R2. The washout strength K, from the frame's own neutrino spectrum.** `K = m~/m*`. The frame's spectrum: normal ordering, lightest `m1 = 2.24` meV (from `N_meas` through `rho_Lambda^(1/4)`, no walk input), measured splittings from NuFIT 6.0 (arXiv:2410.05380, normal ordering, with Super-Kamiokande atmospheric data): `Delta m^2_21 = 7.49e-5 eV^2`, `Delta m^2_31 = 2.513e-3 eV^2` (read from secondary quotations of that paper in a web search on 2026-11-29; the paper's own table was not opened, and IO uses `|Delta m^2| = 2.484e-3`, not verified). Then `m2 = 8.94` meV, `m3 = 50.18` meV, `m1 + m2 + m3 = 61.36` meV. Candidates and the K each gives (supersymmetric `m*`):

| `m~` | value | K |
|---|---|---|
| m1 (the lightest) | 2.24 meV | 2.864 |
| m2 (solar scale) | 8.94 meV | 11.43 |
| m3 (atmospheric scale) | 50.18 meV | 64.2 (above 46: NOT RUN, reserved by the blind rule; with the Standard Model `m*` it is 46.9, also above) |

The primary is **m~ = m1, K = 2.864.** The rule: the joining relation itself is `m = v^2/M*`, a seesaw mass with a unit Dirac Yukawa `lambda = m_D/v = 1`, and it identifies that mass with the lightest state (`DERIVE_N_NOTE.md`: "2.24 meV would be the lightest state"). The washout of the heavy neutrino that sets `M*` is then `m~ = lambda^2 v^2/M* = m1`, so the statement under test fixes m~ = m1; taking m~ = m2 or m3 would assert a different seesaw mass than the one the relation reads off. The m2 row (K = 11.43) is run as a labelled secondary row, fixed now. The m3 row is not run. No row is chosen after a read.

**R3. The reader's rate kappa, solved self-consistently, not maximised.** `kappa(M) = Gamma_tau/(H z) = c y_tau^2 M_Pl/(h M)`, constant in z. With `M = T* = M_Pl/sqrt(h n_M)` this is `kappa = c y_tau^2 sqrt(n_M/h)`. Values: `c = 4.83e-3` (Garbrecht, Glowna, Schwaller, arXiv:1303.5498, the Standard Model coefficient; the supersymmetric coefficient is not retrieved and is expected to be larger by 1 to 3, so `2c` is a secondary row), `y_tau = 0.535` at tan beta = 50 (one-loop MSSM running from `M_Z` by `SUSY.md`, `0.543` at 1e14 and `0.535` at 1e16 GeV; `0.421` at tan beta 45, `0.732` at 55, the range); uncertainty of that running 10 to 20 %. Then `kappa = 2.76e-4 sqrt(n_M)` at tan beta = 50. **Fixed point:** `n_M = (d/eta_obs) |A_phys(K, kappa(n_M))|`, `eta_obs = 6.1e-10`; the engine solves it by evaluating `A_phys` on a kappa grid (41 points, `1e-3` to `1`, log spaced), interpolating in `ln kappa`, bisecting on `f(n) = n - (d/eta_obs)|A|`, and then re-running the walk directly at the solved kappa as the check (the direct value must agree with the interpolated one within `1 %`, else the run is not read). If there is more than one root all are reported and the primary is the largest (the stable iteration). No root means no `n*`: J1 is then MISS and says so.

## Statements, regions, one verdict per outcome

`r = N_pred/N_meas = K_join / (n* N_meas)` at the primary inputs (tan beta 50, K = 2.864, supersymmetric content, `c`, `d = 8.92e-3`, `v = 174`).

**J1.** MET: `r` in `[1/2, 2]` (cell edges `0.5` and `2.0`). MISS-LOW: `r < 0.5`. MISS-HIGH: `r > 2`. NO-ROOT: no fixed point. Exactly one of the four.

The band: propagated from the inputs not scanned (fixed by rule, with their stated uncertainty), through the walk's local scaling `A ~ kappa^0.85` (table (b), K = 10 and 46, `kappa` 0.03 to 0.1), which makes `n* ~ (c y^2)^1.48 d^1.74`: the running of `y_tau` (+-15 %, `y^2` +-30 %) moves `n*` by `1.3^1.48 = 1.47`; the conversion `d` (+-15 %) by `1.15^1.74 = 1.28`; in quadrature `1.6`, so `+-1 sigma` is a factor 1.6 and a factor 2 is `1.5 sigma`. Not in the band, and stated: the supersymmetric `c` (one-sided, 1 to 3 times, `n*` up to `3^1.48 = 5`), and the 1.5-power exponent itself at K = 2.9, which is unmeasured. The band is also the widest the `v = 246` plant allows (`3.995 > 2 x 2` is the discrimination condition: a band wider than a factor 4 end to end cannot be failed by a factor-4 plant). So a MISS between 2 and about 5 is a miss of the staked band by the stated reader and is not by itself a miss of the frame's relation with `c` unknown; the number is reported as a number.

**J1w (the reader's range).** Run the same fixed point at tan beta 45 (`y = 0.421`) and 55 (`y = 0.732`). MET: `r(45)` and `r(55)` straddle 1 (one at or above 1 and one at or below 1; `r` is monotone in `y`). MISS: both above 1 or both below 1.

**J2.** (a) Identity: `m_light(N_meas) = M_Pl (3/8pi)^(1/4) / sqrt(N_meas)` lies in `[2.235, 2.245]` meV (the digits printed `2.24`). This is an identity check of the engine function and is said to be one. The run's own value `m_light(N_pred) = 2.24 meV x sqrt(N_meas/N_pred) = 2.24 / sqrt(r)` is reported with it and is not a stake. (b) Ordering: with `m1 = 2.24` meV and the NuFIT 6.0 splittings above, the normal-ordering sum `S_NO` and the inverted-ordering sum `S_IO` against the cosmological bound `Sigma m_nu < 0.0642 eV` (95 %, LambdaCDM, DESI DR2 BAO with CMB, DESI Collaboration, arXiv:2503.14744; `0.0642` as printed in its abstract; in w0waCDM the same paper gives `0.163 eV`, which would not separate the orderings, and the statement is conditional on LambdaCDM). MET: (a) holds AND `S_NO < 64.2` meV AND `S_IO > 64.2` meV. MISS: any of the three fails. Expected `S_NO = 61.4` meV (the brief's `61.6` is the same sum with rounded splittings), `S_IO = 102.8` meV.

**Plants (all must hold or the run is not read).**
- **P-v:** the relation with `v = 246` GeV in place of 174. `N_pred` falls by `(246/174)^4 = 3.995` at every `n*`; the run reports `r/3.995`. It must land outside `[1/2, 2]`: it does for every `r < 1.9976`, and for `r >= 1.9976` the plant does not discriminate and is reported as a failed plant. Computed in the engine test as a factor `3.9952 +- 1e-4`.
- **P-2x:** the full-source normalisation (banked `A`, twice `A_phys`). At fixed kappa the solved `n_M` doubles exactly, so `N_pred` halves: factor `2.000 +- 1e-9`. At self-consistent kappa the measured factor is reported (no stake: kappa moves with `M`).
- **P-same:** the same order in both sectors (ER, ER and RE, RE) gives `|net|/|total| <= 1e-12`, so `A = 0`, no fixed point, and the engine's joining function refuses (`n* = 0` is not a frame count). Plant lands at NO-ROOT, outside MET.
- **P-J2:** the same ordering test with `m1 = 20` meV (what a frame `N` smaller by `(2.24/20)^2` would need): `S_NO = 94.4` meV, above 64.2, so J2(b) must read MISS on it.
- **P-ident:** `m_light(N)` at `N = 4 N_meas` must equal half the staked 2.24 meV, `1.120 +- 0.005` meV.

## Outcomes in plain words

- J1 MET: the frame's matter excess, run on its own walk at the physical reader, the heavy neutrino mass set by the lightest neutrino and nothing maximised, gives the final horizon within a factor 2 of the measured one.
- J1 MISS-HIGH / MISS-LOW: it gives a horizon that many times too large / too small: reported as that number; the relation is not withdrawn on this by itself because the supersymmetric `c` is unknown.
- J1 NO-ROOT: at this reader the walk cannot make the observed excess at any epoch.
- J1w MET: the reader's own range (tan beta 45 to 55) brackets the measured horizon.
- J2 MET: the frame's lightest neutrino is `2.24` meV by the engine's function, and the ordering it implies is normal with a sum under the cosmological bound while inverted ordering is above it, in LambdaCDM.

## Order of work

1. This stake, alone. 2. Failing tests in `engine/crates/holon-closure/tests/frame_join.rs` and `engine/crates/holon-baryo/tests/frame_join.rs`. 3. Functions in `holon-closure/src/frame.rs` (joining, lightest mass, ordered sums) and `holon-baryo/src/two_sector.rs`, example `frame_join`. `walk.rs` and `lib.rs` are not edited. 4. Runs through the scheduler only. 5. `FRAME_JOIN1_RESULTS.md`.
