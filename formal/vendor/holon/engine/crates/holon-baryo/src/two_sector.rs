//! The TWO-SECTOR WALK: leptons and antileptons as two separate flavour density matrices, with NO CP asymmetry in the decay (epsilon = 0)
//! and the same washout and reader acting on both. The ONLY difference between the sectors is the order of the two steps inside a frame:
//! the lepton sector takes each frame as evolve-then-read (`Order::ER`), the antilepton sector as read-then-evolve (`Order::RE`), the
//! time-reversed order. The observable is the net asymmetry, lepton minus antilepton, traced over flavour, per decaying heavy neutrino.
//! Measured in the two-flavour leptogenesis model's walk (`walk.rs`), on frames of fixed duration in `const_tau` (`conformance/baryo/overshoot1/CONST_TAU_WALK.md`). std only.
//!
//! # Derivation from the model's own equations
//!
//! `conformance/baryo/t5/lepto.py` carries one real symmetric matrix `N`, the lepton-minus-antilepton asymmetry in the flavour basis:
//!
//! ```text
//!   dN/dz = E D (N_N - N_eq) - (W/2){P, N} - kappa [I_tau,[I_tau, N]],     E = |p><p| eps1  (deps = 0)
//! ```
//!
//! It is the difference of two sector equations. The heavy neutrino decays into leptons with branching fraction (1 + eps)/2 and into
//! antileptons with (1 - eps)/2, so the sector sources are (1 +- eps)/2 times `g = D (N_N - N_eq)` (flavour-projected by `P = |p><p|`) and
//! their difference is `eps g P`: the single-matrix source is epsilon times the decay rate. Each sector is washed out by the inverse decays on its
//! own EXCESS over its equilibrium `N^eq` (a constant matrix, the leptons being in equilibrium) and read at the same rate:
//!
//! ```text
//!   dN_s/dz = g_s P - (W/2){P, N_s - N^eq} - kappa [I_tau,[I_tau, N_s - N^eq]],      s = lepton, antilepton
//! ```
//!
//! The equilibrium has no coherence, so the reader acts on the excess `n_s = N_s - N^eq` alone, and with equal `N^eq` the difference of the two
//! sectors returns the single-matrix equation. Here `eps = 0` and `g_s = g`, "the decay rate itself into each sector": the source into each
//! sector is `g P` with unit weight (not 1/2: the sector has the whole rate, as the single matrix at unit epsilon has it), so each sector's
//! excess satisfies exactly the single-matrix equation at unit epsilon. Nothing but the order inside a frame then distinguishes the sectors.
//!
//! The frame is the walk's: `n` frames per Hubble time, `edges_geo(n, 0.0)`; per frame EVOLVE (source and washout act: `A -> A_eq +
//! (A - A_eq) exp(-Om) + S`, `X -> X exp(-Om/2)`, `B` untouched, the exact solution over the frame) and READ (coherence damped by
//! `exp(-kappa dz)`, trace unchanged). State per sector `(A, B, X) = (N_pp, N_qq, N_pq)` in the (p, perp) basis, absolute: `N = N^eq + n`.
//!
//! # Modelling choices (everything the vendored equations leave open)
//!
//! 1. Source into each sector: `g` (the decay rate itself), flavour projector `P`. Not `g/2`: one decay feeds ONE sector, so the physical source per sector is `g/2` over the same total decays, and the factor does NOT cancel in the net (the net per decay, `A`, `n_obs` and `T*` built from it are twice the per-decay value as coded, ratio 0.500000, CONST_TAU_WALK.md); `c`, `D`, `b` are ratios of one sector's own yield and do not move.
//!    The numbers and tests here keep this normalisation; the per-decay figure is half.
//! 2. Equilibrium `N^eq = (1/2) I` per sector (trace 1, flavour-blind: the model's `W = D N_eq/2` is the standard `W = (1/2) D N_N^eq/N_l^eq`
//!    with the lepton equilibrium taken as 1 in the units where `N_N^eq(z -> 0) = 1`; the model's own normalisation, `N_eq = z^2 K2/2`
//!    for the heavy neutrino). It drops out of the net exactly (equal in both sectors, linear equations) and enters only the absolute
//!    populations used by the positivity check.
//! 3. Both sectors start in equilibrium (excess zero) at `z0`, as the single matrix starts at `N = 0`.
//! 4. The reader acts only on coherence (tau-basis off-diagonal), as in `lepto.py`; the equilibrium is coherence-free, so it is not read.
//! 5. "Per decaying heavy neutrino": the total decays `Sigma g dz` with the washout off, computed on the same frames, so the sector yield per
//!    decay is the walk's trace over that sum. In the units of the model it is close to 1.
//! 6. Lepton = ER, antilepton = RE (the lead's assignment). The net per decay is `Tr_ER - Tr_RE = -D Tr_sym`, so where the banked
//!    coefficient `c` is positive the lepton sector lags and the net lepton asymmetry is NEGATIVE.
use crate::walk::{edges_geo, tick_data, walk, Order, Source, NZ};

/// Per-sector equilibrium population per flavour (trace 1 over two flavours).
pub const N_EQ_PER_FLAVOUR: f64 = 0.5;

/// The frame table of one `(source, edges)`: per frame the washout `Om`, the washout-weighted source `S`, the width `h`, and the total decays
/// (the source summed with the washout off).
pub struct Ticks {
    pub om: Vec<f64>,
    pub sv: Vec<f64>,
    pub h: Vec<f64>,
    pub decays: f64,
}

impl Ticks {
    pub fn new(s: &Source, edges: &[f64]) -> Ticks {
        let (om, sv, h) = tick_data(s, edges);
        Ticks { om, sv, h, decays: decays_with(s, edges) }
    }
}

/// The total decays on these frames: the walk's source summed with the washout off.
pub fn decays_with(s: &Source, edges: &[f64]) -> f64 {
    let nowash = Source { z: s.z.clone(), g: s.g.clone(), w: s.w.clone(), wc: vec![0.0; NZ] };
    let (_, sv, _) = tick_data(&nowash, edges);
    sv.iter().sum()
}

/// One sector's end state and bookkeeping.
#[derive(Clone, Debug)]
pub struct Sector {
    /// Absolute `(A, B, X)` at the end, equilibrium included.
    pub state: [f64; 3],
    /// Trace of the excess over equilibrium at the end.
    pub excess_trace: f64,
    /// Sum of the source (washout-weighted) put in over the frames.
    pub src_trace: f64,
    /// Sum of the trace changes made by the read steps (zero: the read has no trace component).
    pub read_trace: f64,
    /// Net injection into the washed (p) channel by the source and the read steps, summed over frames, washout not applied.
    pub inj_p: f64,
    /// Smallest eigenvalue of the excess over the walk (must stay >= 0).
    pub min_excess_eig: f64,
    /// Smallest eigenvalue of the absolute population over the walk (>= 1/2 if the excess is positive semidefinite).
    pub min_abs_eig: f64,
}

fn min_eig(a: f64, b: f64, x: f64) -> f64 {
    0.5 * (a + b) - (0.25 * (a - b) * (a - b) + x * x).sqrt()
}

/// One sector's walk along the frames of `t`, at one `kappa`, in `order`.
pub fn sector_walk(t: &Ticks, p: f64, kappa: f64, order: Order, washout: bool, read: bool) -> Sector {
    let s2 = 2.0 * (p * (1.0 - p)).sqrt();
    let c2 = 2.0 * p - 1.0;
    let vec3 = [s2, -s2, c2];
    let eq = N_EQ_PER_FLAVOUR;
    let m = t.h.len();
    let mut y = [eq, eq, 0.0f64];
    let (mut src, mut rdt, mut inj) = (0.0, 0.0, 0.0);
    let (mut mex, mut mab) = (f64::MAX, f64::MAX);
    let mut watch = |y: &[f64; 3]| {
        mex = mex.min(min_eig(y[0] - eq, y[1] - eq, y[2]));
        mab = mab.min(min_eig(y[0], y[1], y[2]));
    };
    for k in 0..m {
        let om = if washout { t.om[k] } else { 0.0 };
        let evolve = |y: &mut [f64; 3], src: &mut f64, inj: &mut f64| {
            y[0] = eq + (y[0] - eq) * (-om).exp() + t.sv[k];
            y[2] *= (-0.5 * om).exp();
            *src += t.sv[k];
            *inj += t.sv[k];
        };
        let readop = |y: &mut [f64; 3], hh: f64, rdt: &mut f64, inj: &mut f64| {
            if read {
                let c = 0.5 * s2 * (y[0] - y[1]) + c2 * y[2];
                let f = ((-kappa * hh).exp() - 1.0) * c;
                let tr0 = y[0] + y[1];
                for j in 0..3 {
                    y[j] += f * vec3[j];
                }
                *rdt += y[0] + y[1] - tr0;
                *inj += f * vec3[0];
            }
        };
        match order {
            Order::Sym => {
                evolve(&mut y, &mut src, &mut inj);
                let nxt = if k + 1 < m { t.h[k + 1] } else { 0.0 };
                readop(&mut y, 0.5 * (t.h[k] + nxt), &mut rdt, &mut inj);
            }
            Order::RE => {
                readop(&mut y, t.h[k], &mut rdt, &mut inj);
                evolve(&mut y, &mut src, &mut inj);
            }
            Order::ER => {
                evolve(&mut y, &mut src, &mut inj);
                readop(&mut y, t.h[k], &mut rdt, &mut inj);
            }
        }
        watch(&y);
    }
    Sector { state: y, excess_trace: y[0] + y[1] - 2.0 * eq, src_trace: src, read_trace: rdt, inj_p: inj, min_excess_eig: mex, min_abs_eig: mab }
}

/// The two sectors' result at one point.
#[derive(Clone, Debug)]
pub struct Net {
    pub lepton: Sector,
    pub antilepton: Sector,
    pub decays: f64,
    /// `(Tr n_lepton - Tr n_antilepton) / decays`.
    pub net_per_decay: f64,
    /// `(Tr n_lepton + Tr n_antilepton) / decays`.
    pub total_per_decay: f64,
}

/// The two-sector walk on prepared frames.
pub fn two_sector_ticks(t: &Ticks, p: f64, kappa: f64, lep: Order, antilep: Order, washout: bool, read: bool) -> Net {
    let l = sector_walk(t, p, kappa, lep, washout, read);
    let a = sector_walk(t, p, kappa, antilep, washout, read);
    let (net, tot) = ((l.excess_trace - a.excess_trace) / t.decays, (l.excess_trace + a.excess_trace) / t.decays);
    Net { lepton: l, antilepton: a, decays: t.decays, net_per_decay: net, total_per_decay: tot }
}

/// The two-sector walk along `edges`.
pub fn two_sector(s: &Source, p: f64, kappa: f64, edges: &[f64], lep: Order, antilep: Order, washout: bool, read: bool) -> Net {
    two_sector_ticks(&Ticks::new(s, edges), p, kappa, lep, antilep, washout, read)
}

/// The construction of the project's claim: leptons evolve-then-read, antileptons read-then-evolve, `n` frames per Hubble time.
pub fn net_asymmetry_with(s: &Source, p: f64, kappa: f64, n: f64) -> Net {
    two_sector(s, p, kappa, &edges_geo(n, 0.0), Order::ER, Order::RE, true, true)
}

/// The symmetric single-sector yield per decay at `kappa` on `n` frames (the walk at unit epsilon).
pub fn sym_yield_per_decay(s: &Source, t: &Ticks, edges: &[f64], p: f64, kappas: &[f64]) -> Vec<f64> {
    walk(s, p, kappas, edges, Order::Sym, true, true).iter().map(|v| v / t.decays).collect()
}

/// One kappa's reading along a doubling ladder.
#[derive(Clone, Debug)]
pub struct Bias {
    /// `b = lim n net / sym`, by Richardson on the last three rungs (`R = 2 f(n) - f(n/2)`).
    pub b: f64,
    /// `|R(n_last) - R(n_last/2)|`.
    pub b_err: f64,
    /// Positive exponent `q` in `|net| ~ n^-q`, least squares over the last three rungs.
    pub order: f64,
    /// `lim n net` (net per decay times n), Richardson as `b`.
    pub a_lim: f64,
    /// Symmetric single-sector yield per decay at the top rung.
    pub eff: f64,
    /// Final net per decay at the top rung.
    pub net_top: f64,
}

/// `Bias` at every kappa on one `ladder` (frame tables built once per rung).
pub fn bias_scan(s: &Source, p: f64, kappas: &[f64], ladder: &[f64]) -> Vec<Bias> {
    let m = ladder.len();
    assert!(m >= 3);
    let mut f: Vec<Vec<f64>> = Vec::new(); // n * net / sym
    let mut a: Vec<Vec<f64>> = Vec::new(); // n * net
    let mut nets: Vec<Vec<f64>> = Vec::new();
    let mut eff_top = vec![0.0; kappas.len()];
    for (ri, &n) in ladder[m - 3..].iter().enumerate() {
        let e = edges_geo(n, 0.0);
        let t = Ticks::new(s, &e);
        let sym = sym_yield_per_decay(s, &t, &e, p, kappas);
        let net: Vec<f64> = kappas.iter().map(|&k| two_sector_ticks(&t, p, k, Order::ER, Order::RE, true, true).net_per_decay).collect();
        f.push((0..kappas.len()).map(|i| n * net[i] / sym[i]).collect());
        a.push(net.iter().map(|v| n * v).collect());
        if ri == 2 {
            eff_top = sym;
        }
        nets.push(net);
    }
    let x: Vec<f64> = ladder[m - 3..].iter().map(|n| n.ln()).collect();
    let mx = x.iter().sum::<f64>() / 3.0;
    (0..kappas.len())
        .map(|i| {
            let (r1, r2) = (2.0 * f[1][i] - f[0][i], 2.0 * f[2][i] - f[1][i]);
            let (q1, q2) = (2.0 * a[1][i] - a[0][i], 2.0 * a[2][i] - a[1][i]);
            let y: Vec<f64> = (0..3).map(|j| nets[j][i].abs().ln()).collect();
            let my = y.iter().sum::<f64>() / 3.0;
            let sl = (0..3).map(|j| (x[j] - mx) * (y[j] - my)).sum::<f64>() / (0..3).map(|j| (x[j] - mx) * (x[j] - mx)).sum::<f64>();
            let _ = q1;
            Bias { b: r2, b_err: (r2 - r1).abs(), order: -sl, a_lim: q2, eff: eff_top[i], net_top: nets[2][i] }
        })
        .collect()
}

// ---- Ladders and the read-strength profile for the walk on frames of fixed duration (CONST_TAU_WALK.md). ----
// These live here, not in walk.rs: walk.rs is evidence of the frozen cosmos.frame declaration and is cited by hash.
/// Uniform-in-z ladder: edges `z_min + k/n_l` below `z_max (1 - 1e-12)`, then `z_max`. The first frame is full width, the last is truncated.
/// Frame width `1/n_l` in z, i.e. `n_l z` frames per e-fold of z: the width is constant, so `delta = 0`.
pub fn edges_lin(n_l: f64, z_min: f64, z_max: f64) -> Vec<f64> {
    let mut e = vec![z_min];
    let mut k = 1.0f64;
    loop {
        let v = z_min + k / n_l;
        if v >= z_max * (1.0 - 1e-12) {
            break;
        }
        e.push(v);
        k += 1.0;
    }
    e.push(z_max);
    e
}

/// Constant frame in cosmic time (radiation era, `t ~ z^2`): ticks uniform in z^2, edges `sqrt(z_min^2 + 2k/n_m)` below `z_max (1 - 1e-12)`,
/// then `z_max`. The first frame starts at `z_min` and is full width in z^2; the last is truncated at `z_max`. A frame spans `d ln z = 1/(n_m z^2)`:
/// `n(z) = n_m z^2` frames per e-fold of z, i.e. per Hubble time (the walk's own definition), `n_m` the rate at `z = 1`.
pub fn edges_tau(n_m: f64, z_min: f64, z_max: f64) -> Vec<f64> {
    let mut e = vec![z_min];
    let mut k = 1.0f64;
    loop {
        let v = (z_min * z_min + 2.0 * k / n_m).sqrt();
        if v >= z_max * (1.0 - 1e-12) {
            break;
        }
        e.push(v);
        k += 1.0;
    }
    e.push(z_max);
    e
}

/// The Sym walk with a multiplier `mult[k]` on the read strength of the read that follows evolve `k` (width `(h_k + h_{k+1})/2`) on prepared frame tables.
fn profile_ticks(om: &[f64], sv: &[f64], h: &[f64], p: f64, kap: f64, mult: &[f64]) -> f64 {
    let s2 = 2.0 * (p * (1.0 - p)).sqrt();
    let c2 = 2.0 * p - 1.0;
    let vec3 = [s2, -s2, c2];
    let m = h.len();
    let mut y = [0.0f64; 3];
    for k in 0..m {
        y[0] = y[0] * (-om[k]).exp() + sv[k];
        y[2] *= (-0.5 * om[k]).exp();
        let nxt = if k + 1 < m { h[k + 1] } else { 0.0 };
        let c = 0.5 * s2 * (y[0] - y[1]) + c2 * y[2];
        let f = ((-kap * mult[k] * 0.5 * (h[k] + nxt)).exp() - 1.0) * c;
        for j in 0..3 {
            y[j] += f * vec3[j];
        }
    }
    y[0] + y[1]
}

/// `Tr N(z = 60)` of the Sym walk along `edges` with the read after frame `k` scaled by `mult[k]`. All multipliers 1 is `walk(.., Order::Sym, true, true)`.
pub fn walk_profile(s: &Source, p: f64, kappa: f64, edges: &[f64], mult: &[f64]) -> f64 {
    let (om, sv, h) = tick_data(s, edges);
    assert_eq!(mult.len(), h.len());
    profile_ticks(&om, &sv, &h, p, kappa, mult)
}

/// The per-frame response `rho_k = d ln Tr_sym / d ln kappa_k` of the symmetric yield to the read strength of read `k` alone (central difference,
/// multiplier `e^{+-0.01}`). `sum_k rho_k` is `d ln Tr_sym / d ln kappa`. The read `k` sits at the end of frame `k`, at `edges[k + 1]`.
pub fn rho_frames(s: &Source, p: f64, kappa: f64, edges: &[f64]) -> Vec<f64> {
    let (om, sv, h) = tick_data(s, edges);
    let m = h.len();
    let eps = 0.01f64;
    let mut mult = vec![1.0f64; m];
    (0..m)
        .map(|k| {
            mult[k] = eps.exp();
            let a = profile_ticks(&om, &sv, &h, p, kappa, &mult);
            mult[k] = (-eps).exp();
            let b = profile_ticks(&om, &sv, &h, p, kappa, &mult);
            mult[k] = 1.0;
            (a.ln() - b.ln()) / (2.0 * eps)
        })
        .collect()
}


// ---- FRAME-JOIN-1 (`conformance/omega/FRAME_JOIN1_STAKE.md`): A_phys on the fixed-duration ladder, kappa(n), the fixed point. ----
use crate::walk::{Z0, Z1};

/// One decay feeds one sector (`CONST_TAU_WALK.md`, "Normalisation finding"): the physical sector source is `g/2`, so `A_phys = SOURCE_SHARE x A_banked`.
pub const SOURCE_SHARE: f64 = 0.5;

/// The frame tables of the fixed-duration ladder `edges_tau(n_M)` at one `K`, for the rungs of a Richardson extrapolation.
pub struct TauLadder {
    pub rungs: Vec<(f64, Ticks)>,
}

impl TauLadder {
    /// Build the frame tables for `ladder` (ascending `n_M`; the stake uses 32, 64, 128).
    pub fn new(s: &Source, ladder: &[f64]) -> TauLadder {
        assert!(ladder.len() >= 2);
        TauLadder { rungs: ladder.iter().map(|&n| (n, Ticks::new(s, &edges_tau(n, Z0, Z1)))).collect() }
    }

    /// `lim n_M x (net per decay)` with the banked (full-source) normalisation, `R = 2 f(n) - f(n/2)` on the last two rungs.
    pub fn a_banked(&self, p: f64, kappa: f64, lep: Order, antilep: Order) -> f64 {
        let m = self.rungs.len();
        let f = |i: usize| {
            let (n, t) = &self.rungs[i];
            n * two_sector_ticks(t, p, kappa, lep, antilep, true, true).net_per_decay
        };
        2.0 * f(m - 1) - f(m - 2)
    }

    /// `A_phys`: one decay feeds one sector, half the banked value.
    pub fn a_phys(&self, p: f64, kappa: f64, lep: Order, antilep: Order) -> f64 {
        SOURCE_SHARE * self.a_banked(p, kappa, lep, antilep)
    }
}

/// The reader's rate over the expansion rate at `T = M`, constant in z: `kappa = c y^2 M_Pl/(h M)` with `M = M_Pl/sqrt(h n_M)`, so
/// `kappa = c y^2 sqrt(n_M/h)`.
pub fn kappa_of_n(c: f64, y_tau: f64, h: f64, n_m: f64) -> f64 {
    c * y_tau * y_tau * (n_m / h).sqrt()
}

/// Natural-in-`x` cubic interpolation by Catmull-Rom on a uniform grid `x`, exact on cubics in the interior; linear-extended ends are not provided: `t` must lie inside.
pub fn interp_cubic(x: &[f64], y: &[f64], t: f64) -> f64 {
    let n = x.len();
    assert!(n >= 4 && t >= x[0] && t <= x[n - 1]);
    let mut j = x.partition_point(|&v| v <= t);
    j = j.clamp(1, n - 1) - 1; // t in [x[j], x[j+1]]
    let h = x[j + 1] - x[j];
    let u = (t - x[j]) / h;
    // end-point derivatives by one-sided three-point differences, interior by central: a cubic Hermite spline, exact on cubics
    let der = |i: usize| -> f64 {
        if i == 0 {
            (-3.0 * y[0] + 4.0 * y[1] - y[2]) / (x[2] - x[0])
        } else if i == n - 1 {
            (3.0 * y[n - 1] - 4.0 * y[n - 2] + y[n - 3]) / (x[n - 1] - x[n - 3])
        } else {
            (y[i + 1] - y[i - 1]) / (x[i + 1] - x[i - 1])
        }
    };
    let (m0, m1) = (der(j) * h, der(j + 1) * h);
    let (u2, u3) = (u * u, u * u * u);
    (2.0 * u3 - 3.0 * u2 + 1.0) * y[j] + (u3 - 2.0 * u2 + u) * m0 + (-2.0 * u3 + 3.0 * u2) * y[j + 1] + (u3 - u2) * m1
}

/// All roots of `f(n) = n - rhs(n)` for `n` in `[lo, hi]`: a sign scan on `npts` log-spaced points, each bracket bisected to relative `1e-12`.
pub fn fixed_points(rhs: &dyn Fn(f64) -> f64, lo: f64, hi: f64, npts: usize) -> Vec<f64> {
    let g = geomspace_pub(lo, hi, npts);
    let f = |n: f64| n - rhs(n);
    let mut roots = Vec::new();
    for w in g.windows(2) {
        let (mut a, mut b) = (w[0], w[1]);
        let (fa, fb) = (f(a), f(b));
        if fa == 0.0 {
            roots.push(a);
        } else if fa * fb < 0.0 {
            let mut fa = fa;
            for _ in 0..200 {
                let m = (a * b).sqrt();
                let fm = f(m);
                if fa * fm <= 0.0 {
                    b = m;
                } else {
                    a = m;
                    fa = fm;
                }
                if (b / a - 1.0).abs() < 1e-12 {
                    break;
                }
            }
            roots.push((a * b).sqrt());
        }
    }
    roots
}

fn geomspace_pub(a: f64, b: f64, n: usize) -> Vec<f64> {
    crate::walk::geomspace(a, b, n)
}
