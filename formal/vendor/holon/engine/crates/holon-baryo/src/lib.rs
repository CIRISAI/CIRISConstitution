//! UNBUILT as of 2026-11-23: written under a no-build day; the first cargo test is the first time this compiled.
//!
//! # holon-baryo — an independent integrator for the vendored T5 record
//!
//! `conformance/baryo/t5/` holds a record vendored from the sibling seed (its `PROVENANCE.md`
//! says from where and with which hashes). That record integrates the literature's own
//! two-flavour density-matrix equation for leptogenesis and asks where, in the reading rate
//! `kappa`, the final asymmetry crosses from its unflavoured to its fully flavoured value.
//! Its verdict, which this crate does not change: the framework does NOT solve the
//! matter/antimatter asymmetry and adds nothing to its size.
//!
//! This crate is the referee's second instrument for `conformance/baryo/BARYO_REPRO0_PREREG_DRAFT.md`:
//! the same equations, integrated by a method that differs in kind from the record's, so
//! that agreement between the two means something. It proves nothing about baryogenesis.
//! It can only say whether T5's arithmetic reproduces, passes and kills alike.
//!
//! ## The model, exactly as `conformance/baryo/t5/lepto.py` integrates it
//!
//! ```text
//!   dN_N/dz = -D (N_N - N_eq)
//!   dN/dz   =  E D (N_N - N_eq) - (W/2) {P, N} - kappa * offdiag(N)
//!   z in [1e-2, 60],  N_eq = z^2 K2(z)/2,  D = K z K1(z)/K2(z),  W = K z^3 K1(z)/4
//!   P = |p><p|, p = (cos th, sin th);  E = R [[eps1, deps],[deps, 0]] R^T, R = [[C,-S],[S,C]]
//!   start: N_N = N_eq(1e-2), N = 0.   read: Tr N at z = 60.
//! ```
//!
//! `N` is real symmetric, `[[a, c],[c, b]]`. This crate carries `s = sqrt(2) c` in place of
//! `c`, which makes the washout and the reading a symmetric matrix on `(a, b, s)`; nothing
//! in the integrator relies on that symmetry, it only keeps the entries tidy.
//!
//! ## The integrator, and why it is not the record's
//!
//! The record uses SciPy's Radau: an implicit Runge–Kutta collocation method with adaptive
//! steps, controlled by a per-step tolerance. This crate uses none of that. The whole system
//! is LINEAR in its state once a constant `1` is carried along, `dx/dz = G(z) x`. In
//! `t = ln z` it reads `dx/dt = z G(z) x`, and one step of size `dt` is
//!
//! ```text
//!   x  <-  exp( dt * z_mid * G(z_mid) ) x,     z_mid = the step's geometric middle
//! ```
//!
//! the exponential midpoint rule: a matrix exponential per step (scaling and squaring with a
//! Taylor polynomial, written here, no library), on a FIXED uniform grid in `ln z`. The rule
//! is symmetric, so its error runs in even powers of `dt`; three grids of `n`, `2n` and `4n`
//! steps give two Richardson values and their difference is the error estimate. There is no
//! per-step error control and no Newton iteration. A reading stiff in `kappa` is handled
//! exactly within a step, because `kappa` does not depend on `z`.
//!
//! The modified Bessel functions are computed here from their integral representation by
//! the trapezoid rule, which converges geometrically for this integrand; the record takes
//! them from SciPy.
//!
//! Zero dependencies, `std` only, no `unsafe`.

#![forbid(unsafe_code)]

/// OVERSHOOT-1: a minimal JSON reader, the walk predictor and the scorer (the Rust of record for that campaign).
pub mod json;
pub mod two_sector;
pub mod walk;
pub mod walk_score;

/// Where the integration starts (`lepto.py`: `Z0`).
pub const Z0: f64 = 1e-2;
/// Where it ends and the trace is read (`lepto.py`: `Z1`).
pub const Z1: f64 = 60.0;

/// Storage size of every state vector and matrix. A run uses the first `n <= DIM` entries.
pub const DIM: usize = 12;
/// A dense square matrix; only the leading `n` by `n` block is used.
pub type Mat = [[f64; DIM]; DIM];
/// A state vector; only the leading `n` entries are used.
pub type Vek = [f64; DIM];

/// Index of the heavy neutrino's abundance `N_N`.
pub const I_NN: usize = 0;
/// Index of `a = N_tau,tau` (or of the single asymmetry in the unflavoured system).
pub const I_A: usize = 1;
/// Index of `b = N_perp,perp`.
pub const I_B: usize = 2;
/// Index of `s = sqrt(2) * N_tau,perp`.
pub const I_S: usize = 3;
/// Index of the constant `1` that carries the inhomogeneous terms.
pub const I_ONE: usize = 4;
/// Extra slots: the tangent `d/d kappa` of `(a, b, s)`, or the antisymmetric part for one plant.
pub const I_X5: usize = 5;
pub const I_X6: usize = 6;
pub const I_X7: usize = 7;

// ---------------------------------------------------------------------------------------
// Bessel functions
// ---------------------------------------------------------------------------------------

/// `exp(z) * K_nu(z)` for integer `nu >= 0` and `z > 0`.
///
/// From `K_nu(z) = integral_0^inf exp(-z cosh t) cosh(nu t) dt`, by the trapezoid rule with
/// step 0.05. The integrand is analytic in a strip around the real axis and decays doubly
/// exponentially, so the rule's error falls geometrically in `1/step`; at this step it is
/// far below a rounding error for every `z` in `[1e-2, 60]`.
pub fn bessel_k_scaled(nu: u32, z: f64) -> f64 {
    let h: f64 = 0.05;
    let nuf: f64 = nu as f64;
    // t = 0: the integrand is 1, with the trapezoid's half weight.
    let mut sum: f64 = 0.5;
    let mut i: u32 = 1;
    loop {
        let t: f64 = h * (i as f64);
        let expo: f64 = -z * (t.cosh() - 1.0);
        let term: f64 = expo.exp() * (nuf * t).cosh();
        sum += term;
        // Past expo = -30 the integrand is beyond its peak and falling; stop when a term no
        // longer registers, or when exp() has underflowed outright.
        if expo < -745.0 {
            break;
        }
        if expo < -30.0 && term < 1e-30 * sum {
            break;
        }
        if i > 200_000 {
            break;
        }
        i += 1;
    }
    sum * h
}

/// `N_eq(z) = z^2 K2(z) / 2`.
pub fn n_eq(z: f64) -> f64 {
    0.5 * z * z * (-z).exp() * bessel_k_scaled(2, z)
}

/// `D(z)/K = z K1(z)/K2(z)`.
pub fn d_unit(z: f64) -> f64 {
    z * bessel_k_scaled(1, z) / bessel_k_scaled(2, z)
}

/// `W(z)/K = z^3 K1(z)/4`.
pub fn w_unit(z: f64) -> f64 {
    0.25 * z * z * z * (-z).exp() * bessel_k_scaled(1, z)
}

// ---------------------------------------------------------------------------------------
// Small dense linear algebra
// ---------------------------------------------------------------------------------------

pub fn mat_zero() -> Mat {
    [[0.0; DIM]; DIM]
}

pub fn mat_identity(n: usize) -> Mat {
    let mut m: Mat = mat_zero();
    for i in 0..n {
        m[i][i] = 1.0;
    }
    m
}

pub fn mat_mul(a: &Mat, b: &Mat, n: usize) -> Mat {
    let mut c: Mat = mat_zero();
    for i in 0..n {
        for k in 0..n {
            let aik: f64 = a[i][k];
            if aik != 0.0 {
                for j in 0..n {
                    c[i][j] += aik * b[k][j];
                }
            }
        }
    }
    c
}

pub fn mat_vec(a: &Mat, v: &Vek, n: usize) -> Vek {
    let mut out: Vek = [0.0; DIM];
    for i in 0..n {
        let mut acc: f64 = 0.0;
        for j in 0..n {
            acc += a[i][j] * v[j];
        }
        out[i] = acc;
    }
    out
}

/// The largest absolute column sum of the leading `n` by `n` block.
pub fn mat_norm1(a: &Mat, n: usize) -> f64 {
    let mut best: f64 = 0.0;
    for j in 0..n {
        let mut col: f64 = 0.0;
        for i in 0..n {
            col += a[i][j].abs();
        }
        if col > best {
            best = col;
        }
    }
    best
}

/// Degree of the Taylor polynomial in [`expm`]. With the scaled norm at most 1/4 the
/// remainder is below `0.25^13 / 13! = 2.4e-18` of the leading term.
pub const TAYLOR_DEGREE: u32 = 12;

/// The matrix exponential of the leading `n` by `n` block, by scaling and squaring, carried as
/// `Y = exp(A) - I` so that a slow, nearly neutral entry is never added to a 1.
///
/// The matrix is halved until its 1-norm is at most 1/4, `Y = x + x^2/2 + ... + x^12/12!` is
/// evaluated by Horner's rule WITHOUT the identity, and each squaring is `Y <- 2Y + Y*Y`
/// (since `(I+Y)^2 - I`); the result is `I + Y`. Written as `r = I + ...; r = r*r` instead, every
/// squaring adds rounding of about `2e-16` to entries of size 1, and a slow entry of size
/// `1e-7` in a matrix of norm `2.6e6` (twenty-three squarings) came out wrong in the tenth
/// digit (the reviewer's finding of 2026-11-29; the known-answer test is
/// `tests/instrument.rs::expm_stiff_nearly_neutral_matches_closed_form`). A row of zeros in the
/// input (the constant `1`'s row) stays `e_i^T` exactly: its `Y` row is zero throughout.
pub fn expm(a: &Mat, n: usize) -> Mat {
    let norm: f64 = mat_norm1(a, n);
    let mut squarings: u32 = 0;
    let mut scale: f64 = 1.0;
    while norm * scale > 0.25 && squarings < 1000 {
        scale *= 0.5;
        squarings += 1;
    }
    let mut x: Mat = mat_zero();
    for i in 0..n {
        for j in 0..n {
            x[i][j] = a[i][j] * scale;
        }
    }
    // Horner without the identity: Y = x (I + x/2 (I + x/3 (... (I + x/12)))).
    // Start from t = I + x/12, then t <- I + x t / k for k = 11 down to 2, and Y = x t.
    let mut t: Mat = mat_identity(n);
    for i in 0..n {
        for j in 0..n {
            t[i][j] += x[i][j] / (TAYLOR_DEGREE as f64);
        }
    }
    let mut k: u32 = TAYLOR_DEGREE - 1;
    while k >= 2 {
        let xt: Mat = mat_mul(&x, &t, n);
        let inv: f64 = 1.0 / (k as f64);
        t = mat_identity(n);
        for i in 0..n {
            for j in 0..n {
                t[i][j] += xt[i][j] * inv;
            }
        }
        k -= 1;
    }
    let mut y: Mat = mat_mul(&x, &t, n);
    let mut done: u32 = 0;
    while done < squarings {
        let yy: Mat = mat_mul(&y, &y, n);
        for i in 0..n {
            for j in 0..n {
                y[i][j] = 2.0 * y[i][j] + yy[i][j];
            }
        }
        done += 1;
    }
    for i in 0..n {
        y[i][i] += 1.0;
    }
    y
}

// ---------------------------------------------------------------------------------------
// The grid in ln z, with the Bessel-dependent coefficients computed once
// ---------------------------------------------------------------------------------------

/// The `K`-independent coefficients at one value of `z`.
#[derive(Clone, Copy, Debug)]
pub struct Coef {
    pub z: f64,
    /// `N_eq(z)`.
    pub n_eq: f64,
    /// `D(z)/K`.
    pub d_unit: f64,
    /// `W(z)/K`.
    pub w_unit: f64,
}

pub fn coef_at(z: f64) -> Coef {
    Coef { z, n_eq: n_eq(z), d_unit: d_unit(z), w_unit: w_unit(z) }
}

/// Which time-stepping rule a [`Grid`] is built for.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Method {
    /// The exponential midpoint rule (second order; one matrix exponential per step).
    Midpoint,
    /// The three-stage Gauss-Legendre collocation rule (order six, A-stable, symmetric), fixed
    /// step in `ln z`, the linear stage equations solved exactly by LU. No error control and no
    /// Newton iteration.
    Gauss3,
}

/// A uniform grid of `n` steps in `ln z`: its `n + 1` nodes and, for [`Method::Midpoint`], the
/// `n` geometric middles, or, for [`Method::Gauss3`], the three Gauss points of every step.
#[derive(Clone, Debug)]
pub struct Grid {
    pub method: Method,
    pub n: usize,
    pub dt: f64,
    pub nodes: Vec<Coef>,
    pub mids: Vec<Coef>,
    pub stages: Vec<[Coef; 3]>,
}

/// The Gauss-Legendre abscissae on `[0, 1]`: `1/2 - sqrt(15)/10`, `1/2`, `1/2 + sqrt(15)/10`.
pub const GL_C: [f64; 3] = [0.112_701_665_379_258_31, 0.5, 0.887_298_334_620_741_7];

fn grid_nodes(n: usize) -> (f64, f64, f64, Vec<Coef>) {
    let t0: f64 = Z0.ln();
    let t1: f64 = Z1.ln();
    let dt: f64 = (t1 - t0) / (n as f64);
    let mut nodes: Vec<Coef> = Vec::with_capacity(n + 1);
    for i in 0..(n + 1) {
        let z: f64 = if i == 0 {
            Z0
        } else if i == n {
            Z1
        } else {
            (t0 + dt * (i as f64)).exp()
        };
        nodes.push(coef_at(z));
    }
    (t0, t1, dt, nodes)
}

pub fn make_grid(n: usize) -> Grid {
    let (t0, _t1, dt, nodes) = grid_nodes(n);
    let mut mids: Vec<Coef> = Vec::with_capacity(n);
    for i in 0..n {
        let z: f64 = (t0 + dt * ((i as f64) + 0.5)).exp();
        mids.push(coef_at(z));
    }
    Grid { method: Method::Midpoint, n, dt, nodes, mids, stages: Vec::new() }
}

/// A grid of `n` steps for the three-stage Gauss-Legendre rule.
pub fn make_grid_gauss(n: usize) -> Grid {
    let (t0, _t1, dt, nodes) = grid_nodes(n);
    let mut stages: Vec<[Coef; 3]> = Vec::with_capacity(n);
    for i in 0..n {
        let ti: f64 = t0 + dt * (i as f64);
        stages.push([
            coef_at((ti + GL_C[0] * dt).exp()),
            coef_at((ti + GL_C[1] * dt).exp()),
            coef_at((ti + GL_C[2] * dt).exp()),
        ]);
    }
    Grid { method: Method::Gauss3, n, dt, nodes, mids: Vec::new(), stages }
}

/// Three nested grids of `n0`, `2 n0` and `4 n0` steps.
#[derive(Clone, Debug)]
pub struct Grids {
    pub g1: Grid,
    pub g2: Grid,
    pub g4: Grid,
}

pub fn make_grids(n0: usize) -> Grids {
    Grids { g1: make_grid(n0), g2: make_grid(2 * n0), g4: make_grid(4 * n0) }
}

/// Three nested Gauss-Legendre grids of `n0`, `2 n0` and `4 n0` steps.
pub fn make_grids_gauss(n0: usize) -> Grids {
    Grids { g1: make_grid_gauss(n0), g2: make_grid_gauss(2 * n0), g4: make_grid_gauss(4 * n0) }
}

// ---------------------------------------------------------------------------------------
// The model
// ---------------------------------------------------------------------------------------

/// Which set of equations is integrated.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum System {
    /// The two-flavour density matrix (`lepto.py`: `rhs_factory`).
    Density,
    /// The single unflavoured Boltzmann equation (`lepto.py`: `unflavoured`).
    Unflavoured,
    /// The two decoupled flavoured Boltzmann equations (`lepto.py`: `flavoured`).
    Flavoured,
}

/// A deliberate defect. `None` is the model. The first four after it are the record's own
/// plants; the rest are this crate's.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Plant {
    None,
    /// The record's `double`: the reading rate applied twice.
    Double,
    /// The record's `W-scaled`: `kappa * W / K` in place of `kappa`.
    WScaled,
    /// The record's `K-scaled`: `kappa * 10 / K` in place of `kappa`.
    KScaled,
    /// The record's `PNP`: the washout `W P N P` in place of `(W/2){P, N}`.
    Pnp,
    /// `+kappa offdiag(N)`: the reading's sign reversed.
    SignFlip,
    /// `-kappa [I_tau, N]` in place of the double commutator. `N` stops being symmetric; its
    /// antisymmetric part is carried in slot 5.
    SingleCommutator,
    /// `W {P, N}`: the anticommutator's half left out.
    WashoutNoHalf,
    /// `(W/4){P, N}`: the half applied twice.
    WashoutQuarter,
    /// `E01 = 0`: the CP matrix's off-diagonal entry, the source of the flavour coherence, set
    /// to zero. Sector: the coherence `s`, whose only source it is (nonzero for 0 < p < 1).
    E01Zero,
    /// The washout multiplied by `1 + 1e-5`: a plant near the comparison's tolerance (the
    /// density-matrix system only).
    WashoutUp,
    /// `W = 0` in the asymmetry's equations (the record's G3 patches `Wz` to zero; `D` is untouched).
    NoWashout,
}

/// One point of the model.
#[derive(Clone, Copy, Debug)]
pub struct Model {
    pub system: System,
    pub k: f64,
    pub theta: f64,
    pub kappa: f64,
    pub eps1: f64,
    pub deps: f64,
    pub plant: Plant,
    /// Also carry `d/d kappa` of `(a, b, s)` in slots 5 to 7. Only for `System::Density`,
    /// and not with `Plant::SingleCommutator`.
    pub tangent: bool,
}

/// The density-matrix model at `p_tau = p`, with `eps1 = 1`, no phantom term and no plant.
pub fn density(k: f64, p: f64, kappa: f64) -> Model {
    Model {
        system: System::Density,
        k,
        theta: theta_of_p(p),
        kappa,
        eps1: 1.0,
        deps: 0.0,
        plant: Plant::None,
        tangent: false,
    }
}

/// `theta = arccos(sqrt(p))`, as every script of the record computes it.
pub fn theta_of_p(p: f64) -> f64 {
    p.sqrt().acos()
}

/// The entries `(E00, E11, E01)` of the CP matrix in the tau basis (`lepto.py`: `Emat`).
pub fn e_entries(theta: f64, eps1: f64, deps: f64) -> (f64, f64, f64) {
    let c: f64 = theta.cos();
    let s: f64 = theta.sin();
    let e00: f64 = eps1 * c * c - 2.0 * deps * c * s;
    let e11: f64 = eps1 * s * s + 2.0 * deps * c * s;
    let e01: f64 = eps1 * c * s + deps * (c * c - s * s);
    (e00, e11, e01)
}

/// How many leading entries a model uses.
pub fn dimension(m: &Model) -> usize {
    if m.tangent {
        8
    } else if m.plant == Plant::SingleCommutator {
        6
    } else {
        5
    }
}

/// The factor by which a plant multiplies `kappa` at this `z` (1 for the model itself).
fn kappa_factor(m: &Model, co: &Coef) -> f64 {
    match m.plant {
        Plant::Double => 2.0,
        Plant::WScaled => co.w_unit,
        Plant::KScaled => 10.0 / m.k,
        Plant::SignFlip => -1.0,
        _ => 1.0,
    }
}

/// The factor on the washout term (1 for the model itself).
fn washout_factor(m: &Model) -> f64 {
    match m.plant {
        Plant::WashoutNoHalf => 2.0,
        Plant::WashoutQuarter => 0.5,
        Plant::NoWashout => 0.0,
        Plant::WashoutUp => 1.0 + 1e-5,
        _ => 1.0,
    }
}

/// The generator `G(z)` of `dx/dz = G(z) x` at one point of the grid.
pub fn generator(m: &Model, co: &Coef) -> Mat {
    let mut g: Mat = mat_zero();
    let d: f64 = m.k * co.d_unit;
    let w_full: f64 = m.k * co.w_unit;
    let neq: f64 = co.n_eq;
    let c: f64 = m.theta.cos();
    let s: f64 = m.theta.sin();
    let (e00, e11, mut e01) = e_entries(m.theta, m.eps1, m.deps);
    if m.plant == Plant::E01Zero {
        e01 = 0.0;
    }
    let root2: f64 = std::f64::consts::SQRT_2;

    // dN_N/dz = -D N_N + D N_eq * 1
    g[I_NN][I_NN] = -d;
    g[I_NN][I_ONE] = d * neq;

    match m.system {
        System::Unflavoured => {
            // dN_L/dz = eps1 D (N_N - N_eq) - W N_L
            g[I_A][I_NN] = m.eps1 * d;
            g[I_A][I_ONE] = -m.eps1 * d * neq;
            g[I_A][I_A] = -w_full;
        }
        System::Flavoured => {
            // da/dz = E00 D (N_N - N_eq) - p W a ;  db/dz = E11 D (N_N - N_eq) - (1 - p) W b
            let p: f64 = c * c;
            g[I_A][I_NN] = e00 * d;
            g[I_A][I_ONE] = -e00 * d * neq;
            g[I_A][I_A] = -p * w_full;
            g[I_B][I_NN] = e11 * d;
            g[I_B][I_ONE] = -e11 * d * neq;
            g[I_B][I_B] = -(1.0 - p) * w_full;
        }
        System::Density => {
            // The source E D (N_N - N_eq), with s = sqrt(2) c.
            g[I_A][I_NN] = e00 * d;
            g[I_A][I_ONE] = -e00 * d * neq;
            g[I_B][I_NN] = e11 * d;
            g[I_B][I_ONE] = -e11 * d * neq;
            g[I_S][I_NN] = root2 * e01 * d;
            g[I_S][I_ONE] = -root2 * e01 * d * neq;

            // The washout block on (a, b, s).
            let w: f64 = w_full * washout_factor(m);
            let mut blk: [[f64; 3]; 3] = [[0.0; 3]; 3];
            if m.plant == Plant::Pnp {
                // W P N P = W (p^T N p) P, and p^T N p = C^2 a + S^2 b + sqrt(2) C S s.
                let v: [f64; 3] = [c * c, s * s, root2 * c * s];
                for i in 0..3 {
                    for j in 0..3 {
                        blk[i][j] = -w * v[i] * v[j];
                    }
                }
            } else {
                // (W/2){P, N}:  a: W (C^2 a + C S c);  b: W (S^2 b + C S c);
                //               c: (W/2)(c + C S (a + b)).
                let cs: f64 = c * s / root2;
                blk[0][0] = -w * c * c;
                blk[0][2] = -w * cs;
                blk[1][1] = -w * s * s;
                blk[1][2] = -w * cs;
                blk[2][0] = -w * cs;
                blk[2][1] = -w * cs;
                blk[2][2] = -0.5 * w;
            }
            let fac: f64 = kappa_factor(m, co);
            let kap: f64 = m.kappa * fac;

            let idx: [usize; 3] = [I_A, I_B, I_S];
            for i in 0..3 {
                for j in 0..3 {
                    g[idx[i]][idx[j]] += blk[i][j];
                }
            }

            if m.plant == Plant::SingleCommutator {
                // -kappa [I_tau, N] on N = [[a, c + d],[c - d, b]]: dc/dz gets -kappa d and
                // dd/dz gets -kappa c; the washout on the antisymmetric part d is -(W/2) d.
                // Slot 5 holds sqrt(2) d.
                g[I_S][I_X5] += -m.kappa;
                g[I_X5][I_S] += -m.kappa;
                g[I_X5][I_X5] += -0.5 * w;
            } else {
                // -kappa offdiag(N): the off-diagonal entry is damped at the rate kappa.
                g[I_S][I_S] += -kap;
            }

            if m.tangent {
                // d/dz of (a', b', s') = d/d kappa of (a, b, s): the same block, plus the
                // explicit derivative of -kap * s, which is -fac * s.
                let tdx: [usize; 3] = [I_X5, I_X6, I_X7];
                for i in 0..3 {
                    for j in 0..3 {
                        g[tdx[i]][tdx[j]] += blk[i][j];
                    }
                }
                g[I_X7][I_X7] += -kap;
                g[I_X7][I_S] += -fac;
            }
        }
    }
    g
}

/// What one integration returns.
#[derive(Clone, Debug)]
pub struct Run {
    /// The state at `z = Z1`.
    pub x: Vek,
    /// `s` at every node of the grid, if asked for (else empty).
    pub s_nodes: Vec<f64>,
}

/// Integrate one model on one grid, by the rule the grid was built for.
pub fn integrate(m: &Model, grid: &Grid, keep_s: bool) -> Run {
    assert!(
        !(m.tangent && m.system != System::Density),
        "the tangent is defined for the density-matrix system only"
    );
    assert!(
        !(m.tangent && m.plant == Plant::SingleCommutator),
        "slot 5 cannot hold both the tangent and the antisymmetric part"
    );
    let n: usize = dimension(m);
    let mut x0: Vek = [0.0; DIM];
    x0[I_NN] = grid.nodes[0].n_eq;
    x0[I_ONE] = 1.0;
    match grid.method {
        Method::Midpoint => integrate_midpoint(m, grid, keep_s),
        Method::Gauss3 => {
            let mut s_nodes: Vec<f64> = Vec::new();
            let x: Vek = gauss_propagate(n, x0, grid, |co: &Coef| generator(m, co), if keep_s { Some(I_S) } else { None }, &mut s_nodes);
            Run { x, s_nodes }
        }
    }
}

/// The exponential midpoint rule.
fn integrate_midpoint(m: &Model, grid: &Grid, keep_s: bool) -> Run {
    let n: usize = dimension(m);
    let mut x: Vek = [0.0; DIM];
    x[I_NN] = grid.nodes[0].n_eq;
    x[I_ONE] = 1.0;
    let mut s_nodes: Vec<f64> = Vec::new();
    if keep_s {
        s_nodes.reserve(grid.n + 1);
        s_nodes.push(x[I_S]);
    }
    for i in 0..grid.n {
        let co: &Coef = &grid.mids[i];
        let mut g: Mat = generator(m, co);
        let scale: f64 = grid.dt * co.z;
        for r in 0..n {
            for c in 0..n {
                g[r][c] *= scale;
            }
        }
        let e: Mat = expm(&g, n);
        x = mat_vec(&e, &x, n);
        if keep_s {
            s_nodes.push(x[I_S]);
        }
    }
    Run { x, s_nodes }
}

/// Largest stage system: three stages of the largest state (`DIM`).
const STAGE_MAX: usize = 3 * DIM;

/// The solution of the dense system `a x = b` of order `m` by Gaussian elimination with partial
/// pivoting; `b` is overwritten by `x`.
fn solve_dense(a: &mut [[f64; STAGE_MAX]; STAGE_MAX], b: &mut [f64; STAGE_MAX], m: usize) {
    for c in 0..m {
        let mut p: usize = c;
        for r in (c + 1)..m {
            if a[r][c].abs() > a[p][c].abs() {
                p = r;
            }
        }
        if p != c {
            a.swap(c, p);
            b.swap(c, p);
        }
        let d: f64 = a[c][c];
        for r in (c + 1)..m {
            let f: f64 = a[r][c] / d;
            if f != 0.0 {
                for k in c..m {
                    let v: f64 = a[c][k];
                    a[r][k] -= f * v;
                }
                let v: f64 = b[c];
                b[r] -= f * v;
            }
        }
    }
    for c in (0..m).rev() {
        let mut acc: f64 = b[c];
        for k in (c + 1)..m {
            acc -= a[c][k] * b[k];
        }
        b[c] = acc / a[c][c];
    }
}

/// Advance `dx/dz = G(z) x` of dimension `n` over a Gauss grid, in `t = ln z` (so the system
/// matrix is `z G(z)`), by the three-stage Gauss-Legendre rule: the stage derivatives `k_i`
/// solve `k_i - h sum_j a_ij F_i k_j = F_i x_n` (linear, solved exactly), and
/// `x_{n+1} = x_n + h sum_i b_i k_i`. If `record` is `Some(j)`, `x[j]` at every node is pushed
/// onto `out`.
pub fn gauss_propagate<F: Fn(&Coef) -> Mat>(
    n: usize,
    x0: Vek,
    grid: &Grid,
    gen: F,
    record: Option<usize>,
    out: &mut Vec<f64>,
) -> Vek {
    assert!(grid.method == Method::Gauss3, "a Gauss grid is needed");
    let s15: f64 = 15f64.sqrt();
    let a: [[f64; 3]; 3] = [
        [5.0 / 36.0, 2.0 / 9.0 - s15 / 15.0, 5.0 / 36.0 - s15 / 30.0],
        [5.0 / 36.0 + s15 / 24.0, 2.0 / 9.0, 5.0 / 36.0 - s15 / 24.0],
        [5.0 / 36.0 + s15 / 30.0, 2.0 / 9.0 + s15 / 15.0, 5.0 / 36.0],
    ];
    let bw: [f64; 3] = [5.0 / 18.0, 4.0 / 9.0, 5.0 / 18.0];
    let h: f64 = grid.dt;
    let m: usize = 3 * n;
    let mut x: Vek = x0;
    if let Some(j) = record {
        out.reserve(grid.n + 1);
        out.push(x[j]);
    }
    for i in 0..grid.n {
        let mut f: [Mat; 3] = [mat_zero(), mat_zero(), mat_zero()];
        for q in 0..3 {
            let co: &Coef = &grid.stages[i][q];
            let mut g: Mat = gen(co);
            for r in 0..n {
                for c in 0..n {
                    g[r][c] *= co.z;
                }
            }
            f[q] = g;
        }
        let mut mat: [[f64; STAGE_MAX]; STAGE_MAX] = [[0.0; STAGE_MAX]; STAGE_MAX];
        let mut rhs: [f64; STAGE_MAX] = [0.0; STAGE_MAX];
        for qi in 0..3 {
            for r in 0..n {
                let mut acc: f64 = 0.0;
                for c in 0..n {
                    acc += f[qi][r][c] * x[c];
                }
                rhs[qi * n + r] = acc;
                mat[qi * n + r][qi * n + r] += 1.0;
                for qj in 0..3 {
                    let coef: f64 = h * a[qi][qj];
                    for c in 0..n {
                        mat[qi * n + r][qj * n + c] -= coef * f[qi][r][c];
                    }
                }
            }
        }
        solve_dense(&mut mat, &mut rhs, m);
        for r in 0..n {
            let mut acc: f64 = 0.0;
            for q in 0..3 {
                acc += bw[q] * rhs[q * n + r];
            }
            x[r] += h * acc;
        }
        if let Some(j) = record {
            out.push(x[j]);
        }
    }
    x
}

/// `Tr N` of a final state (for the unflavoured system slot `b` is zero, so this is `N_L`).
pub fn trace_of(x: &Vek) -> f64 {
    x[I_A] + x[I_B]
}

/// `d Tr N / d kappa` of a final state integrated with `tangent = true`.
pub fn trace_tangent_of(x: &Vek) -> f64 {
    x[I_X5] + x[I_X6]
}

// ---------------------------------------------------------------------------------------
// Richardson over three grids
// ---------------------------------------------------------------------------------------

/// A value with its error estimate.
#[derive(Clone, Copy, Debug)]
pub struct Converged {
    /// The value extrapolated from all three grids.
    pub value: f64,
    /// `|r2 - r1|`, the difference of the two fourth-order values: an estimate of the error
    /// of the coarser of them, and so a cautious one for `value`.
    pub estimate: f64,
    /// The three raw values on `n0`, `2 n0`, `4 n0` steps.
    pub raw: [f64; 3],
}

/// Combine readings on `n`, `2n`, `4n` steps of a method whose error runs in even powers.
pub fn richardson3(t1: f64, t2: f64, t4: f64) -> Converged {
    let r1: f64 = (4.0 * t2 - t1) / 3.0;
    let r2: f64 = (4.0 * t4 - t2) / 3.0;
    let value: f64 = (16.0 * r2 - r1) / 15.0;
    Converged { value, estimate: (r2 - r1).abs(), raw: [t1, t2, t4] }
}

/// Combine the three readings of a [`Grids`] by the rule its grids were built for. For the
/// exponential midpoint rule, the two Richardson values ([`richardson3`]). For the Gauss rule
/// (order six) no extrapolation is made: the value is the reading on the finest grid, and the
/// estimate is `|t4 - t2|`, which bounds the error of `t2` and so is cautious for `t4`.
pub fn combine3(method: Method, t1: f64, t2: f64, t4: f64) -> Converged {
    match method {
        Method::Midpoint => richardson3(t1, t2, t4),
        Method::Gauss3 => Converged { value: t4, estimate: (t4 - t2).abs(), raw: [t1, t2, t4] },
    }
}

/// `Tr N` at `z = Z1`, with its error estimate.
pub fn trace_final(m: &Model, grids: &Grids) -> Converged {
    let t1: f64 = trace_of(&integrate(m, &grids.g1, false).x);
    let t2: f64 = trace_of(&integrate(m, &grids.g2, false).x);
    let t4: f64 = trace_of(&integrate(m, &grids.g4, false).x);
    combine3(grids.g1.method, t1, t2, t4)
}

/// `d Tr N / d kappa` at the model's own `kappa`, from the tangent equations (no difference
/// quotient), with its error estimate.
pub fn trace_slope(m: &Model, grids: &Grids) -> Converged {
    let mut mt: Model = *m;
    mt.tangent = true;
    let t1: f64 = trace_tangent_of(&integrate(&mt, &grids.g1, false).x);
    let t2: f64 = trace_tangent_of(&integrate(&mt, &grids.g2, false).x);
    let t4: f64 = trace_tangent_of(&integrate(&mt, &grids.g4, false).x);
    combine3(grids.g1.method, t1, t2, t4)
}

/// The record's own difference quotient for the slope at `kappa = 0`
/// (`run_arms.py`: `(4 (T(h) - T0) - (T(2h) - T0)) / (2h)`), on ONE grid so that the grid's
/// error, which is smooth in `kappa`, cancels in the differences.
pub fn slope_by_differences(m: &Model, grid: &Grid, h: f64) -> f64 {
    let mut m0: Model = *m;
    m0.kappa = 0.0;
    let mut m1: Model = *m;
    m1.kappa = h;
    let mut m2: Model = *m;
    m2.kappa = 2.0 * h;
    let t0: f64 = trace_of(&integrate(&m0, grid, false).x);
    let t1: f64 = trace_of(&integrate(&m1, grid, false).x);
    let t2: f64 = trace_of(&integrate(&m2, grid, false).x);
    (4.0 * (t1 - t0) - (t2 - t0)) / (2.0 * h)
}

// ---------------------------------------------------------------------------------------
// The first-order slope from the kappa = 0 trajectory alone (lepto.py: first_order_slope)
// ---------------------------------------------------------------------------------------

/// `S1 = integral_{Z0}^{Z1} s(z) (1 - exp(-integral_z^{Z1} W)) dz` on one grid, where
/// `s(z) = 2 C S c(z)` is what the reading writes into the protected population per unit
/// `kappa` along the `kappa = 0` trajectory. Both integrals are trapezoids in `t = ln z`.
pub fn first_order_slope_on(m: &Model, grid: &Grid) -> f64 {
    if grid.method == Method::Gauss3 {
        return first_order_slope_gauss(m, grid);
    }
    let mut m0: Model = *m;
    m0.kappa = 0.0;
    m0.tangent = false;
    let run: Run = integrate(&m0, grid, true);
    let n: usize = grid.n;
    let c: f64 = m.theta.cos();
    let s: f64 = m.theta.sin();
    let root2: f64 = std::f64::consts::SQRT_2;
    // tail[i] = integral from node i to the last node of W(z) dz = of W(z) z dt.
    let mut tail: Vec<f64> = vec![0.0; n + 1];
    let mut i: usize = n;
    while i > 0 {
        let lo: &Coef = &grid.nodes[i - 1];
        let hi: &Coef = &grid.nodes[i];
        let w_lo: f64 = m.k * lo.w_unit * lo.z;
        let w_hi: f64 = m.k * hi.w_unit * hi.z;
        tail[i - 1] = tail[i] + 0.5 * (w_lo + w_hi) * grid.dt;
        i -= 1;
    }
    let mut acc: f64 = 0.0;
    for j in 0..(n + 1) {
        let co: &Coef = &grid.nodes[j];
        // c = s_var / sqrt(2); the written rate is 2 C S c = sqrt(2) C S s_var.
        let written: f64 = root2 * c * s * run.s_nodes[j];
        let integrand: f64 = written * (1.0 - (-tail[j]).exp()) * co.z;
        let weight: f64 = if j == 0 || j == n { 0.5 } else { 1.0 };
        acc += weight * integrand;
    }
    acc * grid.dt
}

/// `S1` on a Gauss grid, with no quadrature after the fact (AMENDMENT 1 form).
///
/// `S1 = d Tr N(Z1) / d kappa` at `kappa = 0` is `integral w(z) x_s(z) (1 - v(z)) dz`, where
/// `w = sqrt(2) C S` is the rate at which the reading writes `x_s = s` into the protected
/// population and `v(z) = exp(-integral_z^{Z1} W)` is the survival of what the washout acts on.
/// Run 1 carried `v` itself (and `y = v x`), which starts at `v(Z0) = exp(-1.18 K)` (zero in
/// double precision at `K = 1000`). Here `v` is never formed. Split the integral as `I1 - R`
/// with `I1 = integral w x_s dz` and `R(z) = integral_{Z0}^{z} w x_s(zeta) exp(-integral_zeta^z W) dzeta`,
/// so `R(Z1) = integral w x_s v dz`. `R` is the first-order change of the washed (parallel)
/// population: it obeys the tangent equation `R' = w x_s - W R`, `R(Z0) = 0`, which only decays.
/// So the system is the five-entry `kappa = 0` density system plus `I1' = w x_s` and
/// `R' = w x_s - W R`, seven entries, advanced by the same Gauss rule; `S1 = I1 - R` at `Z1`.
pub fn first_order_slope_gauss(m: &Model, grid: &Grid) -> f64 {
    let mut m0: Model = *m;
    m0.kappa = 0.0;
    m0.tangent = false;
    let c: f64 = m.theta.cos();
    let s: f64 = m.theta.sin();
    let wr: f64 = std::f64::consts::SQRT_2 * c * s;
    let mut x0: Vek = [0.0; DIM];
    x0[I_NN] = grid.nodes[0].n_eq;
    x0[I_ONE] = 1.0;
    let mut sink: Vec<f64> = Vec::new();
    let x: Vek = gauss_propagate(
        7,
        x0,
        grid,
        |co: &Coef| {
            let g: Mat = generator(&m0, co);
            let w: f64 = m0.k * co.w_unit;
            let mut big: Mat = mat_zero();
            for j in 0..5 {
                for k in 0..5 {
                    big[j][k] = g[j][k];
                }
            }
            big[5][I_S] = wr;
            big[6][I_S] = wr;
            big[6][6] = -w;
            big
        },
        None,
        &mut sink,
    );
    x[5] - x[6]
}

/// `S1` with its error estimate.
pub fn first_order_slope(m: &Model, grids: &Grids) -> Converged {
    let t1: f64 = first_order_slope_on(m, &grids.g1);
    let t2: f64 = first_order_slope_on(m, &grids.g2);
    let t4: f64 = first_order_slope_on(m, &grids.g4);
    combine3(grids.g1.method, t1, t2, t4)
}

// ---------------------------------------------------------------------------------------
// The scan over kappa and the extraction of the crossover (crossover.py)
// ---------------------------------------------------------------------------------------

/// Number of points of the record's `kappa` grid.
pub const KAPPA_POINTS: usize = 61;

/// `geomspace(1e-4, 1e4, 61)`.
pub fn kappa_grid() -> Vec<f64> {
    let mut g: Vec<f64> = Vec::with_capacity(KAPPA_POINTS);
    for i in 0..KAPPA_POINTS {
        let e: f64 = -4.0 + 8.0 * (i as f64) / ((KAPPA_POINTS - 1) as f64);
        g.push(10f64.powf(e));
    }
    g
}

/// The `kappa` the record uses for "infinity" (`crossover.py`: 1e7, or 1e9 under the
/// `W-scaled` plant).
pub fn kappa_infinity(plant: Plant) -> f64 {
    if plant == Plant::WScaled {
        1e9
    } else {
        1e7
    }
}

/// One curve `f(kappa) = (Tr(kappa) - Tr(0)) / (Tr(inf) - Tr(0))` on the record's grid.
#[derive(Clone, Debug)]
pub struct Curve {
    pub tr0: Converged,
    pub tr_inf: Converged,
    pub tr: Vec<Converged>,
    pub f: Vec<f64>,
    /// The largest error estimate over every trace of the curve, relative to `|Tr(0)|`.
    pub worst_relative_estimate: f64,
}

/// Integrate a curve. `base.kappa` is ignored.
pub fn fcurve(base: &Model, grids: &Grids) -> Curve {
    let kg: Vec<f64> = kappa_grid();
    let mut m0: Model = *base;
    m0.kappa = 0.0;
    let tr0: Converged = trace_final(&m0, grids);
    let mut mi: Model = *base;
    mi.kappa = kappa_infinity(base.plant);
    let tr_inf: Converged = trace_final(&mi, grids);
    let mut tr: Vec<Converged> = Vec::with_capacity(kg.len());
    let mut f: Vec<f64> = Vec::with_capacity(kg.len());
    let scale: f64 = tr0.value.abs();
    let mut worst: f64 = tr0.estimate.max(tr_inf.estimate) / scale;
    for kappa in kg.iter() {
        let mut mk: Model = *base;
        mk.kappa = *kappa;
        let t: Converged = trace_final(&mk, grids);
        if t.estimate / scale > worst {
            worst = t.estimate / scale;
        }
        f.push((t.value - tr0.value) / (tr_inf.value - tr0.value));
        tr.push(t);
    }
    Curve { tr0, tr_inf, tr, f, worst_relative_estimate: worst }
}

/// What [`find_root`] found, with how it stopped.
#[derive(Clone, Copy, Debug)]
pub struct Root {
    /// The last point evaluated.
    pub x: f64,
    /// `g` there.
    pub g: f64,
    /// How many times `g` was evaluated.
    pub evals: u32,
    /// True if the bracket closed to `xtol` or `|g|` fell to `gtol`; false if the count of
    /// evaluations ran out first. A caller must not read `x` as a zero when this is false.
    pub converged: bool,
}

/// A zero of `g` between `a` and `b`, given `ga = g(a)` and `gb = g(b)` of opposite sign, by
/// the Illinois variant of false position. Stops when the bracket is narrower than `xtol`,
/// when `|g|` falls to `gtol`, or after 200 evaluations; the result says which.
pub fn find_root<F: FnMut(f64) -> f64>(
    mut g: F,
    a_in: f64,
    b_in: f64,
    ga_in: f64,
    gb_in: f64,
    xtol: f64,
    gtol: f64,
) -> Root {
    let mut a: f64 = a_in;
    let mut b: f64 = b_in;
    let mut ga: f64 = ga_in;
    let mut gb: f64 = gb_in;
    let mut last_side: i32 = 0;
    let mut x: f64 = if ga.abs() < gb.abs() { a } else { b };
    let mut gx: f64 = if ga.abs() < gb.abs() { ga } else { gb };
    let mut evals: u32 = 0;
    let mut converged: bool = false;
    if !((ga > 0.0) != (gb > 0.0)) {
        // Not a bracket: nothing to find.
        return Root { x, g: gx, evals, converged };
    }
    while evals < 200 {
        if (b - a).abs() <= xtol {
            converged = true;
            break;
        }
        let mut c: f64 = (a * gb - b * ga) / (gb - ga);
        let lo: f64 = if a < b { a } else { b };
        let hi: f64 = if a < b { b } else { a };
        if !(c > lo && c < hi) {
            c = 0.5 * (a + b);
        }
        let gc: f64 = g(c);
        evals += 1;
        x = c;
        gx = gc;
        if gc.abs() <= gtol {
            converged = true;
            break;
        }
        if (gc > 0.0) == (gb > 0.0) {
            // c takes b's place; if b's side moved twice running, halve the other value.
            b = c;
            gb = gc;
            if last_side == 1 {
                ga *= 0.5;
            }
            last_side = 1;
        } else {
            a = c;
            ga = gc;
            if last_side == -1 {
                gb *= 0.5;
            }
            last_side = -1;
        }
    }
    Root { x, g: gx, evals, converged }
}

/// The `kappa` at which `f` first reaches `level`, as `crossover.py`'s `kappa_at` defines it:
/// the first grid index with `f >= level` brackets it from above, the index before from
/// below, and the zero is found in `ln kappa`. Returns `None` if `f` never reaches the level,
/// if it reaches it at the grid's first point (where the record's own code would misindex),
/// or if the search for the zero ran out of evaluations.
pub fn kappa_at(level: f64, base: &Model, curve: &Curve, grids: &Grids) -> Option<f64> {
    let kg: Vec<f64> = kappa_grid();
    let mut first: Option<usize> = None;
    for i in 0..curve.f.len() {
        if curve.f[i] >= level {
            first = Some(i);
            break;
        }
    }
    let i: usize = match first {
        Some(i) => i,
        None => return None,
    };
    if i == 0 {
        return None;
    }
    let t0: f64 = curve.tr0.value;
    let ti: f64 = curve.tr_inf.value;
    let la: f64 = kg[i - 1].ln();
    let lb: f64 = kg[i].ln();
    let ga: f64 = curve.f[i - 1] - level;
    let gb: f64 = curve.f[i] - level;
    let base_copy: Model = *base;
    let g = |lk: f64| -> f64 {
        let mut mk: Model = base_copy;
        mk.kappa = lk.exp();
        let t: Converged = trace_final(&mk, grids);
        (t.value - t0) / (ti - t0) - level
    };
    let root: Root = find_root(g, la, lb, ga, gb, 1e-9, 1e-11);
    if !root.converged {
        return None;
    }
    Some(root.x.exp())
}

/// What `crossover.py`'s `monotone_check` returns.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct MonotoneCheck {
    pub min_step: f64,
    pub fmin: f64,
    pub fmax: f64,
    pub monotone: bool,
    pub in_range: bool,
}

/// The record's monotone check: the smallest step of `f` along the grid is at least `-tol`,
/// and `f` stays within `[-0.01, 1.01]`. The record's `tol` is 1e-6.
pub fn monotone_check(f: &[f64], tol: f64) -> MonotoneCheck {
    let mut min_step: f64 = f64::INFINITY;
    let mut fmin: f64 = f64::INFINITY;
    let mut fmax: f64 = f64::NEG_INFINITY;
    for i in 0..f.len() {
        if f[i] < fmin {
            fmin = f[i];
        }
        if f[i] > fmax {
            fmax = f[i];
        }
        if i > 0 {
            let step: f64 = f[i] - f[i - 1];
            if step < min_step {
                min_step = step;
            }
        }
    }
    MonotoneCheck {
        min_step,
        fmin,
        fmax,
        monotone: min_step >= -tol,
        in_range: fmin >= -0.01 && fmax <= 1.01,
    }
}

/// The index of the largest entry (the first, if several are equal).
pub fn argmax(f: &[f64]) -> usize {
    let mut best: usize = 0;
    for i in 1..f.len() {
        if f[i] > f[best] {
            best = i;
        }
    }
    best
}

/// The least-squares slope of `y` against `x` (what `numpy.polyfit(x, y, 1)[0]` returns).
pub fn fit_slope(x: &[f64], y: &[f64]) -> f64 {
    let n: f64 = x.len() as f64;
    let mut sx: f64 = 0.0;
    let mut sy: f64 = 0.0;
    for i in 0..x.len() {
        sx += x[i];
        sy += y[i];
    }
    let mx: f64 = sx / n;
    let my: f64 = sy / n;
    let mut sxx: f64 = 0.0;
    let mut sxy: f64 = 0.0;
    for i in 0..x.len() {
        sxx += (x[i] - mx) * (x[i] - mx);
        sxy += (x[i] - mx) * (y[i] - my);
    }
    sxy / sxx
}

// ---------------------------------------------------------------------------------------
// The advance predictions (predict.py), from the two limits and the kappa = 0 trajectory
// ---------------------------------------------------------------------------------------

/// What `predict.py` writes for one `(p, K)`.
#[derive(Clone, Copy, Debug)]
pub struct Prediction {
    pub tr0: Converged,
    pub tr_inf: Converged,
    pub s1: Converged,
    pub kappa0: f64,
    pub kappa_half_pred: f64,
    pub kappa90_pred: f64,
    pub bdr_edge: f64,
}

/// `z_B(pK) = 2 + 4 (pK)^0.13 exp(-2.5/(pK))` and the edge `2 W(z_B, K)` (`predict.py`).
pub fn bdr_edge(p: f64, k: f64) -> f64 {
    let pk: f64 = p * k;
    let zb: f64 = 2.0 + 4.0 * pk.powf(0.13) * (-2.5 / pk).exp();
    2.0 * k * w_unit(zb)
}

/// The record's analytic anchor for the unflavoured efficiency (`gauge.py`, G4).
pub fn bdr_efficiency(k: f64) -> f64 {
    let zb: f64 = 2.0 + 4.0 * k.powf(0.13) * (-2.5 / k).exp();
    2.0 / (k * zb) * (1.0 - (-k * zb / 2.0).exp())
}

pub fn predict(p: f64, k: f64, grids: &Grids) -> Prediction {
    let theta: f64 = theta_of_p(p);
    let unfl: Model = Model {
        system: System::Unflavoured,
        k,
        theta,
        kappa: 0.0,
        eps1: 1.0,
        deps: 0.0,
        plant: Plant::None,
        tangent: false,
    };
    let mut flav: Model = unfl;
    flav.system = System::Flavoured;
    let dens: Model = density(k, p, 0.0);
    let tr0: Converged = trace_final(&unfl, grids);
    let tr_inf: Converged = trace_final(&flav, grids);
    let s1: Converged = first_order_slope(&dens, grids);
    let kappa0: f64 = (tr_inf.value - tr0.value) / s1.value;
    Prediction {
        tr0,
        tr_inf,
        s1,
        kappa0,
        kappa_half_pred: std::f64::consts::LN_2 * kappa0,
        kappa90_pred: std::f64::consts::LN_10 * kappa0,
        bdr_edge: bdr_edge(p, k),
    }
}
