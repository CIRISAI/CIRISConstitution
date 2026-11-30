# DERIVE N: what the final horizon count follows from

*2026-11-29. Draft note, arithmetic by `awk` in double precision, nothing run in Python, no
data fetched. Read: `OBJECT.md` "The frame", `STANCE.md` statement 10,
`conformance/baryo/overshoot1/FRAME_COEFF.md`, `conformance/omega/COSMOS_*.md` (worktree
`wt-frame-mod`). The lambda function (`Λ × cell area = 3 / N²`) is not yet in that worktree;
it is taken as the lead stated it.*

## 0. The result

1. **N follows exactly from flatness and the matter the frame already counts.** In frames and
   cells the Friedmann equation with no curvature is
   `1/n² = (8π/3)(ρ_m + ρ_r) + 1/N²`. With `η = 6.1e-10`, `T0 = 2.7255 K`, the proton's
   reversal rate, a dark-to-baryon ratio of `5.36` and `n0 = 8.492e60` this gives
   **`N = 1.024e61`** (`Ω_Λ = 0.6876`), against `1.026e61` (`0.685`): `0.2 %`, no free
   choice. It is the Friedmann equation with flatness; nothing in it is new, and it uses
   `H0`.
2. **`H0` cannot be removed by any relation among `(η, T0, N)` alone.** At fixed matter per
   photon the flat universes are a one-parameter family labelled by `N`; `T0` only says where
   on the trajectory "now" is. Removing `H0` needs one statement fixing "now" against `N`.
   Exactly: `Ω_Λ(t) = tanh²(3t / 2N)`, `t` in frames since the start. Today
   `3 t0 / 2N = 1.180`.
3. **Two chains reach N with no `H0`, to order of magnitude, from quantities the frame has.**
   - *The seesaw chain.* `ρ_Λ = m⁴` with `m = v²/M*` and `M* = T*` gives
     **`N × n* = 0.0201 (M_Pl/v)⁴ = 4.88e65`**: the horizon count at the end times the
     horizon count at the origin of matter is fixed by the electroweak scale. With the
     frame's `n* = 7e3` to `3e5`: `N = 1.6e60` to `7.0e61`. Exact at `n* = 4.76e4`
     (`T* = 1.35e16` GeV), inside the frame's range. Three choices.
   - *The reader chain (Dicke).* `N × (m_p/M_Pl)² × (m_e/M_Pl) = 2.54`: the final horizon is
     `2.5` stellar-lifetime units across. Two choices (the exponents), coefficient not
     derived.
4. **`Ω_Λ = 2c` does not come out.** `c`'s maximum does not level off at `0.3425`; it passes
   through it at `K ≈ 31` to `34` and extrapolates to `0.365` to `0.385`. And `2c` is a
   constant while `(n/N)²` runs from 0 to 1: the equality can hold at one moment only, so it
   is a statement about "now", not about `N`.
5. **The photon count does not fix N.** `n0^(3/2) / N_γ = 5563`, and that number is exactly
   `(1.66 √g0)^(3/2) / (1.0203 Ω_r^(3/4))`: the Friedmann equation again.

So: N is DERIVED from the matter content, flatness and one clock reading (`H0` or the age).
The one input that remains is that clock reading, equivalently the coefficient `2.54` of the
reader chain or the point `n* = 4.76e4` of the seesaw chain.

## Constants used

`t_P = 5.391247e-44 s`, `l_P = 1.616255e-35 m`, `M_Pl = 1.2209e19 GeV`, `m_p = 0.938272 GeV`,
`m_e = 0.510999 MeV`, `1/α = 137.036`, `v = 174 GeV`, `H0 = 67.4 km/s/Mpc = 2.18429e-18 /s`,
`c/H0 = 1.37250e26 m`, `n0 = 8.49183e60`, `T0 = 2.7255 K = 2.34865e-13 GeV`,
`T0/M_Pl = 1.92371e-32`, `ζ(3) = 1.2020569`, `g* = 106.75`, `g0 = 3.3626` (photons and three
massless neutrinos), `m_p/M_Pl = 7.68508e-20` (inverse `1.30122e19`).

`N = n0 / √0.685 = 1.02602e61`; `n0/N = 0.82766`, squared `0.68503`; `π N² = 3.3071e122`;
`ρ_Λ = 3/(8π N²) = 1.1339e-123` in Planck units, `ρ_Λ^(1/4) = 2.2404 meV`.
`N t_P = 5.5314e17 s = 17.53 Gyr`.

## A. The coefficient as the dark-energy fraction

For exactness `c = 0.685/2 = 0.3425`.

The ten maxima (table 4 of `FRAME_COEFF.md`), `K = 8, 12, 20, 30, 46`:
`p = 0.3`: `0.2946, 0.3141, 0.3301, 0.3394, 0.3478`; `p = 0.5`: `0.3067, 0.3215, 0.3338,
0.3417, 0.3490`. Least squares, five points each:

| form | `p = 0.3` | `p = 0.5` | rms | `c` at `K = 100` | `K` where `c = 0.3425` |
|---|---|---|---|---|---|
| `a + b ln K` | `0.2369 + 0.0299 ln K` | `0.2602 + 0.0238 ln K` | `2e-3` to `3e-3` | `0.370` to `0.374` | `34.4`, `31.9` |
| `c∞ − s K^(-1/2)` | `c∞ = 0.3863` | `c∞ = 0.3790` | `6e-4` to `1.1e-3` | `0.359` to `0.361` | `34.0`, `30.8` |
| `c∞ − s K^(-3/4)` | `c∞ = 0.3666` | `c∞ = 0.3633` | `5e-4` to `7e-4` | `0.355` to `0.356` | `34.3`, `30.6` |
| `c∞ − s K^(-1)` | `c∞ = 0.3569` | `c∞ = 0.3556` | `1.2e-3` to `1.4e-3` | `0.352` | `35.2`, `30.6` |

The successive slopes in `ln K` fall (`0.037, 0.024, 0.019, 0.017` at `p = 0.5`), so the
curve is saturating, not logarithmic. Table 1 has one point beyond the fitted range:
`K = 100`, `p = 0.15`, `c = 0.3587` at `κ = 0.158` on a coarse grid, a lower bound on that
curve's maximum, and `p = 0.15` is the lowest of the three mixes at `K = 10`. That excludes
the `K^(-1)` form (`0.352` at `K = 100`).

**Asymptote: `c∞ = 0.375 ± 0.010`** (the `K^(-1/2)` and `K^(-3/4)` forms; the spread between
forms is the uncertainty, the fit errors are smaller). `2 c∞ = 0.75 ± 0.02`, against `0.685`:
three widths off. `c = 0.3425` is where the curve is at `K ≈ 31` to `34`, the middle of the
range, not its limit. (`1/e = 0.3679` lies inside the asymptote's band; noted, not claimed.)

The structural point. `(n/N)²` is `0` at early times and `1` at the end; `2c` is a fixed
number. `2c = (n/N)²` therefore picks a moment, `n/N = √(2c) = 0.77` to `0.84`, which is
today. It is a coincidence condition of line B's kind and does not determine `N`. Not kept.
(`FRAME_COEFF.md` also records that `c`'s size belongs to a two-flavour toy and is not
transferable.)

## B. The coincidence as a condition

Power laws in the proton's reversal rate `r = m_p/M_Pl = 7.685e-20`:

| combination | value | reading |
|---|---|---|
| `N r` | `7.885e41` | the final horizon in proton Compton wavelengths (Dirac, Eddington) |
| `N r²` | `6.060e22` | none; equals `2.54 × M_Pl/m_e` |
| `N r³` | `4657` | none on its own; equals `2.54 × m_p/m_e` |
| `N^(1/3)` | `2.173e20` against `1/r = 1.301e19` | ratio `16.7`; `M_Pl/N^(1/3) = 56.2 MeV` |
| `N / (M_Pl/m_π)³` | `15.3` | Zel'dovich's and Weinberg's relation; `M_Pl/n0^(1/3) = 59.8 MeV`, between the electron and the pion; not order one for any named particle |
| `N` in classical electron radii | `5.885e40` against `e²/(G m_p m_e) = 2.269e39` | ratio `25.9` (Dirac) |
| **`N r² (m_e/M_Pl)`** | **`2.536`** (`2.099` with `n0`) | **Dicke's coincidence** |
| baryons in the Hubble sphere | `2.713e78` | equals `(Ω_b/2) n0 / r` by flatness; not independent |
| baryons inside radius `N` today | `4.786e78` | no order-one partner (`(M_Pl/m_p)⁴ = 2.87e76`) |

Kept: one. `N × (proton rate)² × (electron rate) = 2.54`. In time units
`(M_Pl/m_p)² × ħ/(m_e c²) = 2.181e17 s = 6.91 Gyr`, the scale of a star's burning time
(Dicke 1961; Carr and Rees 1979), and `N t_P = 17.53 Gyr`. The frame reading: the horizon
stops growing about when the stars that write the Record have burned. The reading the other
way is Weinberg's 1987 bound: the Record must be written before the horizon freezes, which
is an inequality (`N` not much below the structure-formation time), not an equality.
Free choices: the two exponents; the coefficient `2.54` is not derived. This gives `N` to a
factor `2.5` from two reversal rates alone.

## C. From the epoch forward

**The two ends are consistent.** Frames per Hubble time in a radiation era:
`n = M_Pl² / (1.66 √g T²)`. At `T* = 6e15`, `3.5e16` GeV: `n* = 2.414e5`, `7.095e3`. Today
radiation alone would give `n_rad(T0) = (1.2209e19 / 2.34865e-13)² / (1.66 × 1.8337) =
8.877e62`; radiation is `Ω_r = 4.1835e-5 / h² = 9.209e-5` of the total, so
`n0 = 8.877e62 × √9.209e-5 = 8.877e62 × 9.596e-3 = 8.519e60`, against `8.492e60` (`0.3 %`,
the rounding of `1.66`). From either `T*`:
`n0/n* = (T*/T0)² √(g*/g0) √Ω_r = 3.529e55` (at `6e15`) and `1.201e57` (at `3.5e16`), each
giving `n0 = 8.519e60`. One equation, `H² ∝ ρ`, carries `n*` to `n0`; the `1/T²` then
`1/T^(3/2)` stages are that equation's two regimes.

**What sets the end.** Baryons from `η` and `T0`:
`n_γ = 0.24359 (kT0/ħc)³ = 4.1073e8 /m³`; `n_b = 6.1e-10 × n_γ = 0.25054 /m³`;
`ρ_b = n_b m_p = 4.191e-28 kg/m³`; `Ω_b h² = ρ_b / 1.87834e-26 = 0.02231`.
Matter: `× (1 + 5.36) = 6.36` gives `Ω_m h² = 0.14189`; `h² = 0.45428`; `Ω_m = 0.31235`.
Flatness: `Ω_Λ = 1 − 0.31235 − 0.00009 = 0.68756`; `N = n0/√Ω_Λ = 8.49183e60 / 0.82919 =
1.0241e61`.

The same in frames and cells, where it is one line:

> `1/N² = 1/n0² − (8π/3)(ρ_m + ρ_r)`,
> `ρ_m = 6.36 × (m_p/M_Pl) × η × 0.24359 × (T0/M_Pl)³ = 5.1702e-124`,
> `ρ_r = (π²/30) g0 (T0/M_Pl)⁴ = 1.515e-127`,
> `1/n0² = 1.38675e-122`, `(8π/3)(ρ_m + ρ_r) = 4.33265e-123`,
> `1/N² = 9.5349e-123`, **`N = 1.0241e61`**.

Inputs: `η`, `T0`, `m_p`, the dark-to-baryon ratio `5.36`, `n0` (that is, `H0`), and
flatness. Output: `N`, `0.2 %` from `1.026e61`; `Ω_Λ = 0.6876` against `0.685`. No free
choice. Asymmetric dark matter (the project's reading; equal number excess, dark mass
`5.36 × 0.938 = 5.03 GeV` per unit) turns the ratio `5.36` into one mass; it stays an input.
Flatness is an added statement: the lambda function `Ω_Λ = (n/N)²` holds with or without it.

**Can `H0` be removed?** No, by a relation among `(η, T0, N)` alone. `ρ_m` per photon is
fixed by `(η, 5.36, m_p)`, so the history is fixed up to `N`, and `T0` is the clock.
Equivalent ways to state the missing reading:

- matter and Λ are equal at `T_Λ = T0 (0.685/0.315)^(1/3) = 3.531 K = 3.043e-13 GeV`, and
  `N² = 3 / (8π × 6.36 × 0.24359 × η × (m_p/M_Pl) × (T_Λ/M_Pl)³)`; `N` follows from `T_Λ`
  with no `H0`, and `T_Λ` is the unknown;
- `Ω_Λ(t) = tanh²(3t/2N)` (matter and Λ; exact to `Ω_r`). With `t0 = 13.79 Gyr = 8.072e60`
  frames: `3 t0 / 2N = 1.1801`, `tanh = 0.8275`, squared `0.6847`. `N` follows from the age
  and `n0`, or from the age and one number `x = 3 t0 / 2N`.

So the question "why this N" is exactly "why is now at `x = 1.18`", and line B's Dicke
relation is the only candidate found for it: `t0` is a stellar time, and `N` is `1.27` of it.

**The seesaw chain (added line).** The frame already takes the seesaw at the epoch
(`OBJECT.md` item 5: `v²/M = 0.003 eV` at `M = 1e16 GeV`). The dark-energy density is
`ρ_Λ^(1/4) = 2.240 meV`. Set `ρ_Λ = m⁴`, `m = v²/M*`, `M* = T*`:

> `3/(8π N²) = (v²/(M* M_Pl))⁴` so `N = √(3/8π) (M_Pl M* / v²)² = 0.34549 (M_Pl M*/v²)²`;
> with `M*² = M_Pl² / (17.151 n*)`:
> **`N × n* = 0.34549 (M_Pl/v)⁴ / 17.151 = 0.02014 × 2.4239e67 = 4.883e65`.**

`n* = 7.095e3` gives `N = 6.9e61`; `n* = 2.414e5` gives `N = 2.0e60`; `M = 1e16 GeV` (the
project's own figure) gives `5.62e60`. Exact at `M* = 1.351e16 GeV`, `n* = 4.759e4`, which
asks an efficiency of `0.0177` at `c = 0.3425` (`0.017` to `0.020` for `c = 0.35` to `0.30`),
inside the stated `0.003` to `0.1`. Free choices, three: the form `ρ_Λ = m⁴` with coefficient
one; `M* = T*`; and that `m` is the seesaw mass at that scale (the measured splittings give
`8.6` and `50 meV`; `2.24 meV` would be the lightest state). `N` goes as `m⁻²`, so this is a
bracket of a decade either way, not a point. That `ρ_Λ^(1/4)` sits at the neutrino mass
scale is a known coincidence (mass-varying neutrinos; Fardon, Nelson and Weiner), here as a
convergent finding. What the frame adds is the form `N n* = const`: the end count and the
origin count are reciprocal, with the electroweak scale as the constant.

## D. The Record's capacity

Photons in the Hubble sphere:
`N_γ = 0.24359 × (4π/3) × (T0 n0 / M_Pl)³ = 1.02034 × (1.92371e-32 × 8.49183e60)³ =
1.02034 × (1.63358e29)³ = 4.448e87`.
`n0^(3/2) = 2.4746e91`. **Ratio `5563`.**

It is a function of known constants. `T0² n0 / M_Pl² = √Ω_r / (1.66 √g0) = 3.1425e-3`, so

> `n0^(3/2) / N_γ = (1.66 √g0)^(3/2) / (1.02034 Ω_r^(3/4)) = 5537` (`5563` with exact
> coefficients).

In a radiation era `N_γ = 0.1921 n^(3/2)` exactly: the three-halves law is the radiation
era's own (the entropy of radiation in a horizon goes as area to the `3/4`). Today it is low
by `Ω_r^(3/4) = 9.4e-4` because radiation is `9.2e-5` of the budget. The photon count is the
Friedmann equation read with `T0`; it does not fix `N`.

`OBJECT.md` item 7's "about `1e89` to `1e90` photons" is the count in the observable
universe (radius `46.5` Gly: `1.47e89` photons, entropy `5.3e89`). In the Hubble sphere,
the sphere `n0` measures, it is `4.4e87` (entropy `1.6e88`). The line owes that distinction.

Capacity against what is written: `π N² = 3.31e122`; `(π N²)^(3/4) = 7.76e91`;
`N^(3/2) = 3.29e91`; photons `4.4e87` to `1.5e89`; all entropy with supermassive black holes
`3.1e104` (Egan and Lineweaver 2010, checked), event horizon today `2.6e122` (same paper;
consistent with the final `3.3e122`). No power of `N` lands on any written total: the
exponents needed are `1.44` (Hubble photons), `1.46` (observable photons), `1.71` (black
holes), none forced. Not kept. Gibbons and Hawking's `π N²` is the capacity; nothing found
ties it to the amount written.

## E. The project's own record

`COSMOS_TWO_PORTION.md` and its review: shape repaired, size not forced; the organised
portion a mechanism can pay for is `1e-4` to `1e-11.8` of dark energy.
`COSMOS_BASE.md`: 115 readings of "relative to the base", none forced.
`COSMOS_BOUND_FREE.md`, `COSMOS_CMB_CHANNEL.md`: what is written dilutes faster than a
constant; a matter-following share at the shape-fit size is excluded.

What the lambda function changes:

1. The size has a name. The static portion is `ρ_Λ = 3/(8π N²) = 1.134e-123` exactly, with
   `N` the final horizon. `OBJECT.md` item 6 sets `1/n0² = 1.4e-122` beside `1.1e-123`; the
   factor `12.2` between them is `8π/(3 Ω_Λ)`, now accounted for.
2. "Nothing forced the size" becomes "nothing forces `N` beyond flatness and the clock
   reading". The verdict of 2026-11-23 stands; the open quantity is one count instead of a
   share.
3. The organised share at the Landauer size is untouched, and the lambda function gives it
   no help: `(n/N)²` is the fraction a pure constant has. The DESI shape question is
   separate from `N`.
4. `COSMOS_BASE.md`'s reading `Ω_m/Ω_Λ = 0.4605` is `(N/n0)² − 1 = 0.4598`: the same number
   as `n0/N`, not a second fact.

## What N follows from

**Chain 1 (exact; Friedmann's equation with flatness).**
Inputs: `η = 6.1e-10`, `T0 = 2.7255 K`, proton rate `7.685e-20` per frame, dark-to-baryon
`5.36`, `n0 = 8.492e60` (from `H0`), curvature zero.
Steps: `ρ_m = 6.36 r η × 0.24359 (T0/M_Pl)³ = 5.170e-124`; `1/N² = 1/n0² − (8π/3)(ρ_m + ρ_r)`.
Output: `N = 1.024e61`, `Ω_Λ = 0.6876`. Against `1.026e61`, `0.685`. Free choices: none.

**Chain 2 (order of magnitude, no `H0`; the seesaw at the epoch).**
Inputs: `n*` (from `η`, `c`, the efficiency), `v = 174 GeV`, `g*`.
Steps: `M* = T*(n*)`; `m = v²/M*`; `ρ_Λ = m⁴`.
Output: `N = 4.883e65 / n*` = `1.6e60` to `7.0e61`; exact at `n* = 4.76e4`. Three choices.

**Chain 3 (order of magnitude, no `H0`; Dicke's reader condition).**
Inputs: proton and electron rates. Output: `N = k / (r² r_e)`, `k = 2.54` not derived;
`k = 1` gives `4.05e60`. Two choices.

Chains 2 and 3 are independent of each other (one uses the electroweak and unification
scales, the other the proton and electron) and of chain 1's `H0`; both bracket `1.026e61`
within a decade and neither reaches a point. They agree with chain 1 at that precision and
no better.

**What input remains.** One number: where "now" sits against the end, `3 t0 / 2N = 1.18`
(equivalently `H0` in chain 1, `k = 2.54` in chain 3, or `n* = 4.76e4` in chain 2). Chain 2
turns it into a prediction the frame can be held to: if `N n* = 0.0201 (M_Pl/v)⁴`, the epoch
is `T* = 1.35e16 GeV` and the washout efficiency is `0.017` to `0.020`, and the lightest
neutrino is `2.24 meV`.

*Web check: Egan and Lineweaver, ApJ 710, 1825 (2010), arXiv 0909.3983: `3.1e104` total,
`2.6e122` event horizon. Everything else is from constants or memory; the Dicke, Carr and
Rees, Weinberg and Fardon, Nelson and Weiner attributions are from memory.*

## CORRECTION 2026-11-29: what this note no longer supports

The derivation of `N` from the matter in the universe, the flat Friedmann equation and the Hubble constant stands. Withdrawn are the second chain's uses as a prediction: the relation `N × n* = 0.0201 (M_Pl/v)⁴` as a prediction of the epoch (`n* = 4.76e4` frames per Hubble time, `T* = 1.35e16` GeV), its placement at the grand-unification scale, and the lightest neutrino at `2.24 meV`. The relation is one equation solved for its own unknown, and the epoch it was matched to used the model's reader rate at its best value, not its physical one. The withdrawn claims are listed with their dates in `not_claimed` of `standard/registry/cosmos.frame.json`.
