//! OVERSHOOT-1 predictor in Rust: the "walk" that alternates an exact evolve step and a read step, once per tick,
//! with the tick rules of `conformance/baryo/OVERSHOOT1_PREREG.md` (the washout clock, the Hubble tick, unit-z ticks, the
//! equal-count `ln z` clock and the equal-count source clock). A port of `conformance/baryo/overshoot1/predict.py`,
//! `predict_v2.py` and `fresh_predictions.py` (the earlier, cross-checked form); no ODE integration of the flavour block and
//! nothing fitted. Model: `conformance/baryo/t5/lepto.py`, `Delta-eps = 0`; state `y = (A, B, X) = (N_pp, N_qq, N_pq)` in the
//! (p, perp) basis. std only.
use crate::bessel_k_scaled;

pub const Z0: f64 = 1e-2;
pub const Z1: f64 = 60.0;
pub const NZ: usize = 8000;

/// `n` points geometrically spaced from `a` to `b`, both endpoints exact (numpy `geomspace`).
pub fn geomspace(a: f64, b: f64, n: usize) -> Vec<f64> {
    if n == 1 {
        return vec![a];
    }
    let (la, lb): (f64, f64) = (a.ln(), b.ln());
    let mut v: Vec<f64> = (0..n).map(|i| (la + (lb - la) * (i as f64) / ((n - 1) as f64)).exp()).collect();
    v[0] = a;
    v[n - 1] = b;
    v
}

/// The kappa grid of the study: 121 points, 20 per decade, `10^(-2)` to `10^4`.
pub fn kgrid() -> Vec<f64> {
    geomspace(1e-2, 1e4, 121)
}

/// numpy `interp(x, xp, fp)` for increasing `xp`, constant outside.
pub fn interp(x: f64, xp: &[f64], fp: &[f64]) -> f64 {
    let n = xp.len();
    if x <= xp[0] {
        return fp[0];
    }
    if x >= xp[n - 1] {
        return fp[n - 1];
    }
    let j = xp.partition_point(|&v| v <= x) - 1;
    let t = (x - xp[j]) / (xp[j + 1] - xp[j]);
    fp[j] + t * (fp[j + 1] - fp[j])
}

fn trapz(f: &[f64], x: &[f64]) -> f64 {
    let mut s = 0.0;
    for i in 0..x.len() - 1 {
        s += 0.5 * (f[i] + f[i + 1]) * (x[i + 1] - x[i]);
    }
    s
}

/// The source `g = D (N_N - N_eq)` and the washout rate `W` on the geometric grid, for one `K`.
pub struct Source {
    pub z: Vec<f64>,
    pub g: Vec<f64>,
    pub w: Vec<f64>,
    /// `wc[i] = Int_{Z0}^{z[i]} W dz` (trapezoid), `wc[0] = 0`.
    pub wc: Vec<f64>,
}

fn cumtrapz(f: &[f64], x: &[f64]) -> Vec<f64> {
    let mut c = vec![0.0; x.len()];
    for i in 1..x.len() {
        c[i] = c[i - 1] + 0.5 * (f[i] + f[i - 1]) * (x[i] - x[i - 1]);
    }
    c
}

/// `g`, `W` for decay parameter `k` (the T5 `K`): the exponential integrator of `dx/dz = -D x + z^2 K1/2` on the grid's
/// midpoints, as `predict.py::source`.
pub fn source(k: f64) -> Source {
    let z = geomspace(Z0, Z1, NZ);
    let k1: Vec<f64> = z.iter().map(|&v| bessel_k_scaled(1, v)).collect();
    let k2: Vec<f64> = z.iter().map(|&v| bessel_k_scaled(2, v)).collect();
    let w: Vec<f64> = (0..NZ).map(|i| 0.25 * k * z[i].powi(3) * k1[i] * (-z[i]).exp()).collect();
    let mut x = vec![0.0; NZ];
    for i in 0..NZ - 1 {
        let zm = (z[i + 1] * z[i]).sqrt();
        let h = z[i + 1] - z[i];
        let (k1m, k2m) = (bessel_k_scaled(1, zm), bessel_k_scaled(2, zm));
        let dm = k * zm * k1m / k2m;
        let fm = 0.5 * zm * zm * k1m * (-zm).exp();
        let e = (-dm * h).exp();
        x[i + 1] = x[i] * e + fm * (1.0 - e) / dm;
    }
    let g: Vec<f64> = (0..NZ).map(|i| k * z[i] * k1[i] / k2[i] * x[i]).collect();
    let wc = cumtrapz(&w, &z);
    Source { z, g, w, wc }
}

/// `Int W dz` over the whole window.
pub fn wtotal(s: &Source) -> f64 {
    s.wc[NZ - 1]
}

/// The two exact limits `(Tr0, Tr_inf)`: no reader and the fully flavoured reader.
pub fn limits(s: &Source, p: f64) -> (f64, f64) {
    let tot = s.wc[NZ - 1];
    let cw: Vec<f64> = s.wc.iter().map(|&c| tot - c).collect();
    let f0: Vec<f64> = (0..NZ).map(|i| s.g[i] * (-cw[i]).exp()).collect();
    let fi: Vec<f64> = (0..NZ).map(|i| s.g[i] * (p * (-p * cw[i]).exp() + (1.0 - p) * (-(1.0 - p) * cw[i]).exp())).collect();
    (trapz(&f0, &s.z), trapz(&fi, &s.z))
}

fn unique_sorted(mut v: Vec<f64>) -> Vec<f64> {
    v.sort_by(|a, b| a.partial_cmp(b).unwrap());
    v.dedup();
    v
}

/// numpy `arange(start, stop, 1.0)`.
fn arange1(start: f64, stop: f64) -> Vec<f64> {
    let n = (stop - start).ceil().max(0.0) as usize;
    (0..n).map(|j| start + j as f64).collect()
}

/// Washout clock: edges where `Int_{Z0}^z W = m - phase` (`m = 1, 2, ...`) below the total, plus `Z0`, `Z1`.
pub fn edges_clock(s: &Source, phase: f64) -> Vec<f64> {
    let mut e: Vec<f64> = Vec::new();
    for t in arange1(1.0 - phase, s.wc[NZ - 1]) {
        if t > 0.0 {
            let v = interp(t, &s.wc, &s.z);
            if v > Z0 && v < Z1 {
                e.push(v);
            }
        }
    }
    e.push(Z0);
    e.push(Z1);
    unique_sorted(e)
}

/// Hubble tick: `n` ticks per e-fold of `z` (edges at `ln z = (k + phase)/n`), plus `Z0`, `Z1`.
pub fn edges_geo(n: f64, phase: f64) -> Vec<f64> {
    let k0 = (n * Z0.ln() - phase).ceil() as i64;
    let k1 = (n * Z1.ln() - phase).floor() as i64;
    let mut e: Vec<f64> = vec![Z0];
    for k in k0..=k1 {
        let v = ((k as f64) + phase) / n;
        let v = v.exp();
        if v > Z0 * (1.0 + 1e-12) && v < Z1 * (1.0 - 1e-12) {
            e.push(v);
        }
    }
    e.push(Z1);
    e
}

/// Unit-z ticks: an edge at every `h` in `z` from 1, plus `Z0`, `Z1`.
pub fn edges_uniform(h: f64) -> Vec<f64> {
    let mut e: Vec<f64> = vec![Z0];
    let mut x = 1.0;
    while x < Z1 {
        if x > Z0 && x < Z1 {
            e.push(x);
        }
        x += h;
    }
    e.push(Z1);
    e
}

/// The plant: the same COUNT of edges as the washout clock, uniform in `ln z` over `[Z0, Z1]`.
pub fn edges_wrong(s: &Source) -> Vec<f64> {
    geomspace(Z0, Z1, edges_clock(s, 0.0).len())
}

/// The second plant: the same count of ticks as the washout clock, edges at equal integral of the source `g`.
pub fn edges_gclock(s: &Source) -> Vec<f64> {
    let n = edges_clock(s, 0.0).len() - 1;
    let c = cumtrapz(&s.g, &s.z);
    let top = c[NZ - 1];
    let mut e: Vec<f64> = (0..=n).map(|i| interp(top * (i as f64) / (n as f64), &c, &s.z)).collect();
    e[0] = Z0;
    e[n] = Z1;
    unique_sorted(e)
}

/// Per tick: `Om = Int_tick W`, `S = Int_tick g exp(-Int_{z'}^{end} W) dz'`, and the width `h`.
pub fn tick_data(s: &Source, edges: &[f64]) -> (Vec<f64>, Vec<f64>, Vec<f64>) {
    let (mut om, mut sv, mut h) = (Vec::new(), Vec::new(), Vec::new());
    for t in 0..edges.len() - 1 {
        let (a, b) = (edges[t], edges[t + 1]);
        let mut zz: Vec<f64> = vec![a];
        for &v in s.z.iter() {
            if v > a && v < b {
                zz.push(v);
            }
        }
        zz.push(b);
        let gg: Vec<f64> = zz.iter().map(|&v| interp(v, &s.z, &s.g)).collect();
        let ww: Vec<f64> = zz.iter().map(|&v| interp(v, &s.z, &s.wc)).collect();
        let last = ww[ww.len() - 1];
        let f: Vec<f64> = (0..zz.len()).map(|i| gg[i] * (-(last - ww[i])).exp()).collect();
        om.push(last - ww[0]);
        sv.push(trapz(&f, &zz));
        h.push(b - a);
    }
    (om, sv, h)
}

/// Order of the evolve (E) and read (R) steps inside a tick.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Order {
    /// Source and washout first, then half this tick's width merged with half the next one's read (the study's order).
    Sym,
    /// Read, then evolve.
    RE,
    /// Evolve, then read.
    ER,
}

/// `Tr N(z = 60)` at each `kappa`, by the walk along `edges`. `washout = false` sets every `Om` to zero, `read = false` skips the read step.
pub fn walk(s: &Source, p: f64, kappas: &[f64], edges: &[f64], order: Order, washout: bool, read: bool) -> Vec<f64> {
    let (mut om, sv, h) = tick_data(s, edges);
    if !washout {
        om = vec![0.0; om.len()];
    }
    let s2 = 2.0 * (p * (1.0 - p)).sqrt();
    let c2 = 2.0 * p - 1.0;
    let vec3 = [s2, -s2, c2];
    let m = h.len();
    kappas
        .iter()
        .map(|&kap| {
            let mut y = [0.0f64; 3];
            let rop = |y: &mut [f64; 3], hh: f64| {
                if read {
                    let c = 0.5 * s2 * (y[0] - y[1]) + c2 * y[2];
                    let f = ((-kap * hh).exp() - 1.0) * c;
                    for j in 0..3 {
                        y[j] += f * vec3[j];
                    }
                }
            };
            let eop = |y: &mut [f64; 3], k: usize| {
                y[0] = y[0] * (-om[k]).exp() + sv[k];
                y[2] *= (-0.5 * om[k]).exp();
            };
            for k in 0..m {
                match order {
                    Order::Sym => {
                        eop(&mut y, k);
                        let nxt = if k + 1 < m { h[k + 1] } else { 0.0 };
                        rop(&mut y, 0.5 * (h[k] + nxt));
                    }
                    Order::RE => {
                        rop(&mut y, h[k]);
                        eop(&mut y, k);
                    }
                    Order::ER => {
                        eop(&mut y, k);
                        rop(&mut y, h[k]);
                    }
                }
            }
            y[0] + y[1]
        })
        .collect()
}

/// The order defect at `n` frames per Hubble time (`n` ticks per e-fold of `z`, `edges_geo(n, 0)`), `washout` and `read` on:
/// `(Tr_RE, Tr_ER, Tr_sym, D)` with `D = (Tr_RE - Tr_ER) / Tr_sym`. Both one-sided orders use the same sign of the CP source.
pub fn order_defect(k: f64, p: f64, kappa: f64, n: f64) -> (f64, f64, f64, f64) {
    order_defect_with(&source(k), p, kappa, n)
}

/// As [`order_defect`] with a source already built.
pub fn order_defect_with(s: &Source, p: f64, kappa: f64, n: f64) -> (f64, f64, f64, f64) {
    let e = edges_geo(n, 0.0);
    let re = walk(s, p, &[kappa], &e, Order::RE, true, true)[0];
    let er = walk(s, p, &[kappa], &e, Order::ER, true, true)[0];
    let sym = walk(s, p, &[kappa], &e, Order::Sym, true, true)[0];
    (re, er, sym, (re - er) / sym)
}

/// The default ladder of `n`: 16 to 512 by doubling.
pub const FRAME_LADDER: [f64; 6] = [16.0, 32.0, 64.0, 128.0, 256.0, 512.0];

/// `c = lim n D(n)` from the last three rungs of a doubling `ladder` by Richardson on `D = c/n + c2/n^2`
/// (`R = 2 f(n) - f(n/2)` with `f = n D`); `c_err` is the difference of the last two Richardson values; `order` is the least-squares
/// slope of `ln |D|` against `ln n` over the last three rungs, (minus) one for a first-order defect.
/// Returns `(c, c_err, order)` with `order` reported as the positive exponent `q` in `|D| ~ n^-q`.
pub fn defect_coefficient_ladder(s: &Source, p: f64, kappa: f64, ladder: &[f64]) -> (f64, f64, f64) {
    let m = ladder.len();
    assert!(m >= 3);
    let d: Vec<f64> = ladder[m - 3..].iter().map(|&n| order_defect_with(s, p, kappa, n).3).collect();
    let f: Vec<f64> = (0..3).map(|i| ladder[m - 3 + i] * d[i]).collect();
    let r1 = 2.0 * f[1] - f[0];
    let r2 = 2.0 * f[2] - f[1];
    let x: Vec<f64> = ladder[m - 3..].iter().map(|n| n.ln()).collect();
    let y: Vec<f64> = d.iter().map(|v| v.abs().ln()).collect();
    let (mx, my) = (x.iter().sum::<f64>() / 3.0, y.iter().sum::<f64>() / 3.0);
    let slope = (0..3).map(|i| (x[i] - mx) * (y[i] - my)).sum::<f64>() / (0..3).map(|i| (x[i] - mx) * (x[i] - mx)).sum::<f64>();
    (r2, (r2 - r1).abs(), -slope)
}

/// [`defect_coefficient_ladder`] on [`FRAME_LADDER`].
pub fn defect_coefficient(k: f64, p: f64, kappa: f64) -> (f64, f64, f64) {
    defect_coefficient_ladder(&source(k), p, kappa, &FRAME_LADDER)
}


/// `(c, c_err, order)` at every `kappa` of a grid on one `ladder`, with each tick table built once per rung: the same numbers as
/// [`defect_coefficient_ladder`] called per kappa.
pub fn defect_coefficient_scan(s: &Source, p: f64, kappas: &[f64], ladder: &[f64]) -> Vec<(f64, f64, f64)> {
    let m = ladder.len();
    assert!(m >= 3);
    let mut d: Vec<Vec<f64>> = Vec::new();
    for &n in &ladder[m - 3..] {
        let e = edges_geo(n, 0.0);
        let re = walk(s, p, kappas, &e, Order::RE, true, true);
        let er = walk(s, p, kappas, &e, Order::ER, true, true);
        let sy = walk(s, p, kappas, &e, Order::Sym, true, true);
        d.push((0..kappas.len()).map(|i| (re[i] - er[i]) / sy[i]).collect());
    }
    let x: Vec<f64> = ladder[m - 3..].iter().map(|n| n.ln()).collect();
    let mx = x.iter().sum::<f64>() / 3.0;
    (0..kappas.len())
        .map(|i| {
            let f: Vec<f64> = (0..3).map(|j| ladder[m - 3 + j] * d[j][i]).collect();
            let (r1, r2) = (2.0 * f[1] - f[0], 2.0 * f[2] - f[1]);
            let y: Vec<f64> = (0..3).map(|j| d[j][i].abs().ln()).collect();
            let my = y.iter().sum::<f64>() / 3.0;
            let sl = (0..3).map(|j| (x[j] - mx) * (y[j] - my)).sum::<f64>() / (0..3).map(|j| (x[j] - mx) * (x[j] - mx)).sum::<f64>();
            (r2, (r2 - r1).abs(), -sl)
        })
        .collect()
}
/// Grid maximum plus parabolic refinement in `ln kappa`: `(kappa, value, interior)`; an edge maximum is not refined.
pub fn peak(lk: &[f64], y: &[f64]) -> (f64, f64, bool) {
    let mut i = 0;
    for j in 1..y.len() {
        if y[j] > y[i] {
            i = j;
        }
    }
    if i == 0 || i == y.len() - 1 {
        return (lk[i].exp(), y[i], false);
    }
    let (a, b, c) = (y[i - 1], y[i], y[i + 1]);
    let d = a - 2.0 * b + c;
    let off = if d != 0.0 { 0.5 * (a - c) / d } else { 0.0 };
    let h = lk[1] - lk[0];
    ((lk[i] + off * h).exp(), b - 0.25 * (a - c) * off, true)
}

/// One walk's reading at one point.
#[derive(Clone, Debug)]
pub struct Reading {
    pub peak_over_tr0: f64,
    pub kappa_peak: f64,
    pub interior: bool,
    /// `refined peak / value at kappa = 1e4 - 1`.
    pub overshoot: f64,
    pub monotone: bool,
    pub tr0: f64,
    pub tinf: f64,
    pub edge_over_tr0: f64,
}

/// The study's reading of a walk along `edges` at `(s, p)` on the 121-point grid.
pub fn pk(s: &Source, p: f64, edges: &[f64]) -> Reading {
    let (t0, tf) = limits(s, p);
    let kg = kgrid();
    let tr = walk(s, p, &kg, edges, Order::Sym, true, true);
    let r: Vec<f64> = tr.iter().map(|&x| x / t0).collect();
    let lk: Vec<f64> = kg.iter().map(|&x| x.ln()).collect();
    let (kp, rp, inter) = peak(&lk, &r);
    let edge = r[r.len() - 1];
    let rmax = r.iter().cloned().fold(f64::MIN, f64::max);
    Reading { peak_over_tr0: rp, kappa_peak: kp, interior: inter, overshoot: rp / edge - 1.0, monotone: rmax <= edge * (1.0 + 1e-3), tr0: t0, tinf: tf, edge_over_tr0: edge }
}

/// Every walk's prediction at one point, as `fresh_predictions.py` writes it.
#[derive(Clone, Debug)]
pub struct Prediction {
    pub k: f64,
    pub p: f64,
    pub wtot: f64,
    pub ticks: usize,
    pub clock: Reading,
    pub half_shift: f64,
    pub shift_effect: f64,
    pub hubble: Reading,
    pub uniform: Reading,
    pub wrong: Reading,
    pub gclock: Reading,
    /// The walk at `kappa = 0` over `Tr0`: the read-off identity, 1.
    pub read_off: f64,
    /// The washout-off walk at `kappa = 0, 1, 100` over its value at 0: 1, 1, 1.
    pub washout_off: [f64; 3],
}

/// All predictions at `(k, p)`.
pub fn predict_point(k: f64, p: f64) -> Prediction {
    let s = source(k);
    predict_with(&s, k, p)
}

/// As [`predict_point`] with a source already built for `k`.
pub fn predict_with(s: &Source, k: f64, p: f64) -> Prediction {
    let ec = edges_clock(s, 0.0);
    let a = pk(s, p, &ec);
    let b = pk(s, p, &edges_clock(s, 0.5));
    let wo = walk(s, p, &[0.0, 1.0, 100.0], &ec, Order::Sym, false, true);
    Prediction {
        k,
        p,
        wtot: wtotal(s),
        ticks: ec.len() - 1,
        half_shift: b.peak_over_tr0,
        shift_effect: b.peak_over_tr0 / a.peak_over_tr0 - 1.0,
        hubble: pk(s, p, &edges_geo(1.0, 0.0)),
        uniform: pk(s, p, &edges_uniform(1.0)),
        wrong: pk(s, p, &edges_wrong(s)),
        gclock: pk(s, p, &edges_gclock(s)),
        read_off: walk(s, p, &[0.0], &ec, Order::Sym, true, true)[0] / a.tr0,
        washout_off: [1.0, wo[1] / wo[0], wo[2] / wo[0]],
        clock: a,
    }
}

/// The study's points.
pub const PRIMARY: [(f64, f64); 9] = [(3.3, 0.19), (4.6, 0.08), (6.4, 0.34), (8.2, 0.27), (11.5, 0.44), (14.0, 0.36), (17.0, 0.11), (24.0, 0.34), (38.0, 0.19)];
pub const SPREAD: [(f64, f64); 4] = [(22.0, 0.08), (22.0, 0.19), (22.0, 0.34), (22.0, 0.47)];
pub const CHECK: [(f64, f64); 2] = [(190.0, 0.26), (2300.0, 0.18)];

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn geomspace_has_exact_endpoints_and_constant_ratio() {
        let v = geomspace(1e-2, 60.0, 8000);
        assert_eq!(v[0], 1e-2);
        assert_eq!(v[7999], 60.0);
        let r0 = v[1] / v[0];
        assert!((v[5000] / v[4999] - r0).abs() < 1e-12);
        let k = kgrid();
        assert_eq!(k.len(), 121);
        assert!((k[20] / 1e-1 - 1.0).abs() < 1e-14);
    }

    #[test]
    fn interp_matches_numpy_cases() {
        let xp = [0.0, 1.0, 3.0];
        let fp = [0.0, 10.0, 30.0];
        assert_eq!(interp(-1.0, &xp, &fp), 0.0);
        assert_eq!(interp(0.5, &xp, &fp), 5.0);
        assert_eq!(interp(2.0, &xp, &fp), 20.0);
        assert_eq!(interp(1.0, &xp, &fp), 10.0);
        assert_eq!(interp(9.0, &xp, &fp), 30.0);
    }

    #[test]
    fn peak_finder_recovers_an_exact_parabola_and_leaves_edges() {
        let lk: Vec<f64> = (0..21).map(|i| -1.0 + 0.1 * (i as f64)).collect();
        let y: Vec<f64> = lk.iter().map(|&x| 3.0 - (x - 0.037) * (x - 0.037)).collect();
        let (kp, v, inter) = peak(&lk, &y);
        assert!(inter);
        assert!((kp.ln() - 0.037).abs() < 1e-12);
        assert!((v - 3.0).abs() < 1e-12);
        let up: Vec<f64> = lk.iter().map(|&x| x).collect();
        let (kp2, v2, inter2) = peak(&lk, &up);
        assert!(!inter2);
        assert_eq!(v2, 1.0);
        assert!((kp2 - 1.0f64.exp()).abs() < 1e-12);
    }

    #[test]
    fn hubble_and_unit_z_edges_have_the_documented_form() {
        let g = edges_geo(1.0, 0.0);
        assert_eq!(g[0], Z0);
        assert_eq!(*g.last().unwrap(), Z1);
        assert!(g.iter().any(|&x| (x - 1.0).abs() < 1e-12), "an edge at z = 1");
        assert!((g[2] / g[1] - std::f64::consts::E).abs() < 1e-12);
        let u = edges_uniform(1.0);
        assert_eq!(u.len(), 61); // 0.01, 1, 2, ..., 59, 60
        assert_eq!(u[1], 1.0);
    }

    #[test]
    fn washout_clock_counts_ceil_wtot_ticks_and_plants_have_equal_count() {
        let s = source(10.0);
        let w = wtotal(&s);
        let ec = edges_clock(&s, 0.0);
        assert_eq!(ec.len() - 1, w.ceil() as usize);
        assert_eq!(ec.len() - 1, 12); // the draft: 12 ticks at K = 10
        assert_eq!(edges_wrong(&s).len(), ec.len());
        assert_eq!(edges_gclock(&s).len(), ec.len());
        // each interior tick but the last carries one unit of washout
        let (om, _, h) = tick_data(&s, &ec);
        for t in 0..om.len() - 1 {
            assert!((om[t] - 1.0).abs() < 1e-6, "tick {} carries {}", t, om[t]);
        }
        assert!(om[om.len() - 1] <= 1.0 + 1e-9);
        assert!(h.iter().all(|&x| x > 0.0));
    }

    #[test]
    fn read_off_and_washout_off_identities() {
        let s = source(10.0);
        let ec = edges_clock(&s, 0.0);
        let (t0, _) = limits(&s, 0.3);
        let tr0 = walk(&s, 0.3, &[0.0], &ec, Order::Sym, true, true)[0];
        assert!((tr0 / t0 - 1.0).abs() < 1e-6, "read-off: {}", tr0 / t0 - 1.0);
        let wo = walk(&s, 0.3, &[0.0, 1.0, 100.0], &ec, Order::Sym, false, true);
        assert!((wo[1] / wo[0] - 1.0).abs() < 1e-12);
        assert!((wo[2] / wo[0] - 1.0).abs() < 1e-12);
    }

    #[test]
    fn reader_off_orders_agree_and_strong_reader_tends_to_the_flavoured_limit_with_many_ticks() {
        let s = source(10.0);
        let ec = edges_geo(16.0, 0.0);
        let a = walk(&s, 0.3, &[0.0], &ec, Order::RE, true, true)[0];
        let b = walk(&s, 0.3, &[0.0], &ec, Order::ER, true, true)[0];
        assert!((a / b - 1.0).abs() < 1e-3);
        let (t0, tf) = limits(&s, 0.3);
        let big = walk(&s, 0.3, &[1e4], &ec, Order::Sym, true, true)[0];
        assert!((big / tf - 1.0).abs() < 0.05, "flavoured limit {} vs {}", big / t0, tf / t0);
    }

    #[test]
    fn the_prediction_at_a_banked_point_is_near_the_banked_peak() {
        // retrodiction on T5's banked curve (K = 10, p = 0.5): banked Tr_peak/Tr0 = 2.7336, the walk 2.812 (+2.9 %, draft table)
        let pr = predict_point(10.0, 0.5);
        assert_eq!(pr.ticks, 12);
        assert!((pr.clock.peak_over_tr0 / 2.7336 - 1.0).abs() < 0.035);
        assert!((pr.read_off - 1.0).abs() < 1e-6);
    }

    /// The Rust walk against the committed Python prediction table (`fresh_predictions.json`), every predicted number, 1e-9 relative.
    #[test]
    fn rust_walk_reproduces_the_frozen_python_prediction_table() {
        let path = concat!(env!("CARGO_MANIFEST_DIR"), "/../../../conformance/baryo/overshoot1/fresh_predictions.json");
        let text = match std::fs::read_to_string(path) {
            Ok(t) => t,
            Err(_) => return, // the record is not vendored where this crate is built
        };
        let j = crate::json::parse(&text).unwrap();
        let rows = j.get("fresh").unwrap().arr().unwrap();
        assert_eq!(rows.len(), 15);
        let mut worst: f64 = 0.0;
        let mut flat_worst: f64 = 0.0;
        for row in rows {
            let (k, p) = (row.n("K"), row.n("p"));
            let pr = predict_point(k, p);
            let mut chk = |name: &str, a: f64, b: f64| {
                // relative, except for quantities that are differences of order-one numbers and vanish on monotone curves (overshoot, shift_effect): absolute 1e-9
                let floor = if name.ends_with("overshoot") || name == "shift_effect" { 1.0 } else { 1e-300 };
                let e = if a == b { 0.0 } else { (a - b).abs() / b.abs().max(a.abs()).max(floor) };
                if e > worst {
                    worst = e;
                }
                assert!(e <= 1e-9, "K={} p={} {}: rust {:e} python {:e} rel {:e}", k, p, name, a, b, e);
            };
            chk("Wtot", pr.wtot, row.n("Wtot"));
            assert_eq!(pr.ticks as f64, row.n("ticks"));
            for (nm, r) in [("clock", &pr.clock), ("hubble", &pr.hubble), ("uniform", &pr.uniform), ("wrong", &pr.wrong), ("gclock", &pr.gclock)] {
                let q = row.get(nm).unwrap();
                chk(&format!("{}.peak_over_Tr0", nm), r.peak_over_tr0, q.n("peak_over_Tr0"));
                // kappa_peak is staked only where the curve has an overshoot of 1 % or more (a curved top); on a flat plateau the vertex of the
                // parabola moves under 1e-15 changes in the curve, so there the position is compared and reported, not required.
                if q.n("overshoot") >= 0.01 {
                    chk(&format!("{}.kappa_peak", nm), r.kappa_peak, q.n("kappa_peak"));
                } else {
                    let e = (r.kappa_peak / q.n("kappa_peak") - 1.0).abs();
                    if e > flat_worst {
                        flat_worst = e;
                    }
                }
                chk(&format!("{}.overshoot", nm), r.overshoot, q.n("overshoot"));
                chk(&format!("{}.Tr0", nm), r.tr0, q.n("Tr0"));
                chk(&format!("{}.Tinf", nm), r.tinf, q.n("Tinf"));
                chk(&format!("{}.edge_over_Tr0", nm), r.edge_over_tr0, q.n("edge_over_Tr0"));
                assert_eq!(r.monotone, q.get("monotone").unwrap().bool().unwrap(), "K={} p={} {}.monotone", k, p, nm);
                assert_eq!(r.interior, q.get("interior").unwrap().bool().unwrap(), "K={} p={} {}.interior", k, p, nm);
            }
            chk("half_shift", pr.half_shift, row.n("half_shift"));
            chk("shift_effect", pr.shift_effect, row.n("shift_effect"));
            // identities are 1 to within rounding; compare their departures from 1 with an absolute 1e-12
            assert!((pr.read_off - row.n("read_off")).abs() < 1e-9);
            let wo = row.get("washout_off").unwrap().arr().unwrap();
            for i in 0..3 {
                assert!((pr.washout_off[i] - wo[i].num().unwrap()).abs() < 1e-12);
            }
        }
        eprintln!("rust walk vs python table: worst relative difference {:e} over 15 points (every number, kappa_peak where the top is curved); kappa_peak on flat tops differs by up to {:e}", worst, flat_worst);
    }
}
