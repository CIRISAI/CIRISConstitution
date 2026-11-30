//! The frame: the universe as a grid of cells and frames, as arithmetic the engine computes.
//!
//! # What this is
//!
//! `OBJECT.md` "The frame" and `STANCE.md` statement 10 say the universe runs at a frame
//! rate: one frame is the Planck time, one cell is the Planck length, light moves one cell
//! per frame, a particle of mass `m` has a reversal amplitude `m / M_Planck` per frame and so a coherent period of `M_Planck / m` frames, and every large
//! number about the universe is a count of frames. This module is that arithmetic, so that
//! no number the documents or the registry state about the grid is typed by hand: each is a
//! function here with a test (`tests/frame.rs`) holding its expected value.
//!
//! # Constants
//!
//! The Planck units and `c` are CODATA 2018 values; the megaparsec, the Julian year, the
//! proton and the electron masses are the usual round values. **They were typed from memory
//! of those tables, not read from a file**, and are checked only by the internal consistency
//! tests (cell / frame = `c`, the age against an independent integral, the identities).
//!
//! # The cosmology written in frames
//!
//! With `n = c / (H0 * cell)` the horizon in cells (equally `1 / H0` in frames) and
//! `N = n / sqrt(Omega_Lambda)` the horizon the universe approaches, the flat
//! matter-plus-constant expansion is `n(t) = N tanh(3 t / 2N)`, with `t` in frames. RADIATION
//! IS NEGLECTED, which changes the earliest history and the age by a part in `1e4`, not the
//! form. Dark energy's share of the density is `(n / N)^2`, `Lambda = 3 / N^2` in cell units,
//! and the Record's capacity is `pi N^2` nats: the horizon's entropy, a quarter of its area `4 pi N^2` in cell areas.
//!
//! # What it refuses
//!
//! Every function takes finite inputs in its domain and returns a [`FrameRefusal`] otherwise;
//! none returns a NaN or an infinity. In particular: a negative length, time, mass, rate or
//! efficiency; a non-positive Hubble constant; `Omega_Lambda` outside `(0, 1)` (at 0 the
//! horizon never saturates, at 1 there is no matter); a horizon at or beyond `N` (the flat
//! solution reaches `N` only at infinite time); and a fraction of `N` that is not strictly
//! ahead of the present and strictly below 1.

use std::fmt;

/// Planck length in metres, CODATA 2018: one CELL.
pub const PLANCK_LENGTH_M: f64 = 1.616255e-35;
/// Planck time in seconds, CODATA 2018: one FRAME.
pub const PLANCK_TIME_S: f64 = 5.391247e-44;
/// Planck mass as an energy in GeV, CODATA 2018: the frame rate in energy units.
pub const PLANCK_MASS_GEV: f64 = 1.220890e19;
/// The speed of light in m/s, exact: one cell per frame.
pub const C_M_S: f64 = 2.99792458e8;
/// One megaparsec in metres (the usual round value).
pub const MEGAPARSEC_M: f64 = 3.0857e22;
/// The Julian year in seconds.
pub const JULIAN_YEAR_S: f64 = 3.15576e7;
/// The proton mass in GeV.
pub const PROTON_GEV: f64 = 0.93827;
/// The electron mass in GeV.
pub const ELECTRON_GEV: f64 = 0.00051100;

/// The coefficient of the Hubble rate in the radiation era, `H = 1.66 sqrt(g*) T^2 / M_Pl`.
const HUBBLE_COEFF: f64 = 1.66;
/// The matter excess per unit of bias and efficiency, `eta = 0.0096 * bias * efficiency`
/// (`OBJECT.md` "The frame" item 4).
const EXCESS_COEFF: f64 = 0.0096;

/// Why a frame computation was refused. Names the argument.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum FrameRefusal {
    /// The argument is NaN or infinite.
    NotFinite(&'static str),
    /// The argument must be zero or more.
    Negative(&'static str),
    /// The argument must be strictly positive.
    NotPositive(&'static str),
    /// The argument is finite but outside the open range the formula is defined on.
    OutOfRange(&'static str),
}

impl fmt::Display for FrameRefusal {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            FrameRefusal::NotFinite(a) => write!(f, "{a} is not finite"),
            FrameRefusal::Negative(a) => write!(f, "{a} is negative"),
            FrameRefusal::NotPositive(a) => write!(f, "{a} is not positive"),
            FrameRefusal::OutOfRange(a) => write!(f, "{a} is outside the range the formula is defined on"),
        }
    }
}

impl std::error::Error for FrameRefusal {}

type R = Result<f64, FrameRefusal>;

fn finite(x: f64, name: &'static str) -> Result<(), FrameRefusal> {
    if x.is_finite() { Ok(()) } else { Err(FrameRefusal::NotFinite(name)) }
}
fn nonneg(x: f64, name: &'static str) -> Result<f64, FrameRefusal> {
    finite(x, name)?;
    if x < 0.0 { Err(FrameRefusal::Negative(name)) } else { Ok(x) }
}
fn positive(x: f64, name: &'static str) -> Result<f64, FrameRefusal> {
    finite(x, name)?;
    if x <= 0.0 { Err(FrameRefusal::NotPositive(name)) } else { Ok(x) }
}
fn omega(ol: f64) -> Result<f64, FrameRefusal> {
    finite(ol, "omega_lambda")?;
    if ol > 0.0 && ol < 1.0 { Ok(ol) } else { Err(FrameRefusal::OutOfRange("omega_lambda")) }
}
/// `0 <= n < N`, both finite, `N > 0`.
fn horizon_below_final(n: f64, n_final: f64) -> Result<(), FrameRefusal> {
    nonneg(n, "n")?;
    positive(n_final, "n_final")?;
    if n >= n_final { Err(FrameRefusal::OutOfRange("n")) } else { Ok(()) }
}
/// Finite, a positive and finite `result` — the last guard against an overflow becoming an infinity.
fn out(x: f64, name: &'static str) -> R {
    finite(x, name)?;
    Ok(x)
}

/// A length in cells: `length_m / l_Planck`. Units: m to cells. Refuses negative or non-finite.
pub fn cells(length_m: f64) -> R {
    out(nonneg(length_m, "length_m")? / PLANCK_LENGTH_M, "cells")
}

/// A time in frames: `time_s / t_Planck`. Units: s to frames. Refuses negative or non-finite.
pub fn frames(time_s: f64) -> R {
    out(nonneg(time_s, "time_s")? / PLANCK_TIME_S, "frames")
}

/// The coherent period, in frames, of the reversal amplitude of a particle of mass `m`: `M_Planck / m` (the amplitude per frame is `m / M_Planck`, not a
/// probability or a rate of events). Units: GeV, GeV to frames. Proton `1.30e19`, electron `2.39e22`.
pub fn reversal_period_frames(mass_gev: f64) -> R {
    out(PLANCK_MASS_GEV / positive(mass_gev, "mass_gev")?, "reversal_period_frames")
}

/// The Hubble horizon in cells, `n = c / (H0 * cell)`; equally `1 / H0` in frames. Units:
/// `H0` in km/s/Mpc, result in cells.
pub fn horizon_cells(h0_km_s_mpc: f64) -> R {
    let h0_per_s = positive(h0_km_s_mpc, "h0_km_s_mpc")? * 1.0e3 / MEGAPARSEC_M;
    out(C_M_S / (h0_per_s * PLANCK_LENGTH_M), "horizon_cells")
}

/// The horizon the universe approaches, `N = n / sqrt(Omega_Lambda)`, in cells. Refuses
/// `Omega_Lambda` outside `(0, 1)`.
pub fn final_horizon_cells(n: f64, omega_lambda: f64) -> R {
    positive(n, "n")?;
    out(n / omega(omega_lambda)?.sqrt(), "final_horizon_cells")
}

/// The cosmological constant in cell units, `Lambda = 3 / N^2` (per cell squared).
pub fn lambda_cell_units(n_final: f64) -> R {
    let nf = positive(n_final, "n_final")?;
    out(3.0 / (nf * nf), "lambda_cell_units")
}

/// The cosmological constant per square metre, `3 / (N^2 l_Planck^2)`.
pub fn lambda_per_m2(n_final: f64) -> R {
    out(lambda_cell_units(n_final)? / (PLANCK_LENGTH_M * PLANCK_LENGTH_M), "lambda_per_m2")
}

/// Dark energy's share of the density when the horizon is `n` cells, `(n / N)^2`.
/// Dimensionless; refuses `n > N`.
pub fn dark_energy_fraction(n: f64, n_final: f64) -> R {
    nonneg(n, "n")?;
    positive(n_final, "n_final")?;
    if n > n_final { return Err(FrameRefusal::OutOfRange("n")); }
    let x = n / n_final;
    Ok(x * x)
}

/// Dark energy's density in Planck units, `(3 / 8 pi) Omega_Lambda / n^2` (`1.134e-123`
/// at `n = 8.49e60`, `Omega_Lambda = 0.685`).
pub fn dark_energy_density_planck(n: f64, omega_lambda: f64) -> R {
    let n = positive(n, "n")?;
    out(3.0 / (8.0 * std::f64::consts::PI) * omega(omega_lambda)? / (n * n), "dark_energy_density_planck")
}

/// The horizon as a fraction of `N` at `t` frames after the start, `tanh(3 t / 2N)`. This is
/// the flat matter-plus-constant expansion written in frames; radiation is neglected.
pub fn horizon_fraction_at(t_frames: f64, n_final: f64) -> R {
    let t = nonneg(t_frames, "t_frames")?;
    let nf = positive(n_final, "n_final")?;
    Ok((1.5 * t / nf).tanh())
}

/// The age in frames at which the horizon is `n` cells, the inverse of
/// [`horizon_fraction_at`]: `(2N / 3) atanh(n / N)`. Refuses `n >= N` (reached only at
/// infinite time). Flat matter-plus-constant, radiation neglected.
pub fn age_frames(n: f64, n_final: f64) -> R {
    horizon_below_final(n, n_final)?;
    out(2.0 * n_final / 3.0 * (n / n_final).atanh(), "age_frames")
}

/// Frames from now (horizon `n`) until the horizon reaches the fraction `f` of `N`:
/// `(2N / 3) (atanh f - atanh(n / N))`. Refuses `f >= 1` (never reached) and `f` below the
/// present fraction `n / N`.
pub fn frames_until_fraction(n: f64, n_final: f64, f: f64) -> R {
    horizon_below_final(n, n_final)?;
    finite(f, "f")?;
    if f >= 1.0 || f < n / n_final { return Err(FrameRefusal::OutOfRange("f")); }
    out(2.0 * n_final / 3.0 * (f.atanh() - (n / n_final).atanh()), "frames_until_fraction")
}

/// The Record's capacity in nats, `pi N^2`: the horizon's entropy, a quarter of its area `4 pi N^2` in cell
/// areas (Bekenstein and Hawking). Refuses non-positive `N`.
pub fn record_capacity(n_final: f64) -> R {
    let nf = positive(n_final, "n_final")?;
    out(std::f64::consts::PI * nf * nf, "record_capacity")
}

/// The fraction of the Record written so far, `(n / N)^2`.
pub fn record_written_fraction(n: f64, n_final: f64) -> R {
    dark_energy_fraction(n, n_final)
}

/// The bias between matter and antimatter rates forced by the frame, `c / (2 n)`, with
/// `n` the frames per Hubble time and `c` the order coefficient (`0.30` to `0.35`).
pub fn order_bias(c: f64, n_frames_per_hubble_time: f64) -> R {
    let c = nonneg(c, "c")?;
    out(c / (2.0 * positive(n_frames_per_hubble_time, "n_frames_per_hubble_time")?), "order_bias")
}

/// Frames per Hubble time in the radiation era at temperature `T` (GeV) with `g*`
/// relativistic degrees of freedom: `H = 1.66 sqrt(g*) T^2 / M_Pl` in energy units, so
/// `n = M_Pl / H = M_Pl^2 / (1.66 sqrt(g*) T^2)` (note the SQUARE: the brief that asked for this function wrote it with M_Pl to the first power, which gives 1e7 GeV, not the 1e16 GeV the epoch needs). (The frame is `hbar / M_Pl`, so one Hubble
/// time is `M_Pl / H` frames: the Planck mass appears squared.)
pub fn frames_per_hubble_time_at(t_gev: f64, g_star: f64) -> R {
    let t = positive(t_gev, "t_gev")?;
    let g = positive(g_star, "g_star")?;
    out(PLANCK_MASS_GEV * PLANCK_MASS_GEV / (HUBBLE_COEFF * g.sqrt() * t * t), "frames_per_hubble_time_at")
}

/// The inverse of [`frames_per_hubble_time_at`]: `T = M_Pl / sqrt(1.66 sqrt(g*) n)` in GeV.
pub fn epoch_temperature_gev(n_frames_per_hubble_time: f64, g_star: f64) -> R {
    let n = positive(n_frames_per_hubble_time, "n_frames_per_hubble_time")?;
    let g = positive(g_star, "g_star")?;
    out(PLANCK_MASS_GEV / (HUBBLE_COEFF * g.sqrt() * n).sqrt(), "epoch_temperature_gev")
}

/// The epoch the observed matter excess places the origin of matter at.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Epoch {
    /// Frames per Hubble time, `n = 0.0096 (c / 2) efficiency / eta`.
    pub n_frames_per_hubble_time: f64,
    /// The temperature there, GeV.
    pub temperature_gev: f64,
    /// The expansion rate there, `M_Pl / n`, GeV.
    pub hubble_rate_gev: f64,
    /// The bias, `c / (2 n)`.
    pub bias: f64,
}

/// From the observed matter excess `eta` (`6.1e-10`), the order coefficient `c`, the washout
/// `efficiency` and `g*`: `n = 0.0096 (c / 2) efficiency / eta`, then the temperature and the
/// expansion rate there. Refuses a non-positive `eta`, `g*` or `efficiency`, and negative `c`.
pub fn epoch_from_excess(eta: f64, c: f64, efficiency: f64, g_star: f64) -> Result<Epoch, FrameRefusal> {
    let eta = positive(eta, "eta")?;
    let c = positive(c, "c")?;
    let eff = positive(efficiency, "efficiency")?;
    let n = out(EXCESS_COEFF * (c / 2.0) * eff / eta, "n")?;
    Ok(Epoch {
        n_frames_per_hubble_time: n,
        temperature_gev: epoch_temperature_gev(n, g_star)?,
        hubble_rate_gev: PLANCK_MASS_GEV / n,
        bias: order_bias(c, n)?,
    })
}

/// A universe: the flat matter-plus-constant expansion fixed by `(H0, Omega_Lambda)`.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Universe {
    h0: f64,
    omega_lambda: f64,
    n: f64,
    n_final: f64,
}

/// The registry's numbers in one struct. Units are in the field names.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Summary {
    pub h0_km_s_mpc: f64,
    pub omega_lambda: f64,
    pub cell_m: f64,
    pub frame_s: f64,
    /// The horizon now, cells.
    pub n: f64,
    /// The horizon the universe approaches, cells.
    pub n_final: f64,
    pub n_over_n_final: f64,
    pub age_frames: f64,
    pub age_gyr: f64,
    pub to_090_frames: f64,
    pub to_090_gyr: f64,
    pub to_099_frames: f64,
    pub to_099_gyr: f64,
    pub to_0999_frames: f64,
    pub to_0999_gyr: f64,
    /// The characteristic time, `N` frames, in billions of years.
    pub n_frames_gyr: f64,
    /// The Record's capacity, nats: `pi N^2`, a quarter of the horizon's area in cell areas.
    pub capacity_nats: f64,
    pub written_fraction: f64,
    pub lambda_cell_units: f64,
    pub lambda_per_m2: f64,
    /// Dark energy's density in Planck units.
    pub dark_energy_density_planck: f64,
}

impl Universe {
    /// Build from `H0` (km/s/Mpc) and `Omega_Lambda`; refuses what the free functions refuse.
    pub fn new(h0_km_s_mpc: f64, omega_lambda: f64) -> Result<Universe, FrameRefusal> {
        let n = horizon_cells(h0_km_s_mpc)?;
        let n_final = final_horizon_cells(n, omega_lambda)?;
        Ok(Universe { h0: h0_km_s_mpc, omega_lambda, n, n_final })
    }
    /// The horizon now, cells.
    pub fn n(&self) -> f64 { self.n }
    /// The horizon the universe approaches, cells.
    pub fn n_final(&self) -> f64 { self.n_final }
    /// `Omega_Lambda`.
    pub fn omega_lambda(&self) -> f64 { self.omega_lambda }
    /// `H0` in km/s/Mpc.
    pub fn h0(&self) -> f64 { self.h0 }
    /// Today's age in frames.
    pub fn age_frames(&self) -> f64 {
        2.0 * self.n_final / 3.0 * (self.n / self.n_final).atanh()
    }
    /// Frames from now until the horizon is `f` of `N`.
    pub fn frames_until(&self, f: f64) -> R { frames_until_fraction(self.n, self.n_final, f) }
    /// Dark energy's share now, `(n / N)^2` (equals `Omega_Lambda` by construction).
    pub fn dark_energy_fraction(&self) -> f64 { (self.n / self.n_final).powi(2) }
    /// The Record's capacity, nats: a quarter of the horizon's area in cell areas.
    pub fn record_capacity(&self) -> f64 { std::f64::consts::PI * self.n_final * self.n_final }
    /// `Lambda` in cell units.
    pub fn lambda_cell_units(&self) -> f64 { 3.0 / (self.n_final * self.n_final) }
    /// `Lambda` per square metre.
    pub fn lambda_per_m2(&self) -> f64 { self.lambda_cell_units() / (PLANCK_LENGTH_M * PLANCK_LENGTH_M) }
    /// Frames to billions of years.
    pub fn frames_to_gyr(frames: f64) -> f64 { frames * PLANCK_TIME_S / JULIAN_YEAR_S / 1.0e9 }

    /// Everything the registry states, from the two inputs.
    pub fn summary(&self) -> Summary {
        let g = Universe::frames_to_gyr;
        // the fractions 0.90, 0.99, 0.999 are strictly ahead of any n/N < 0.9 and below 1; a
        // universe already past 0.9 of N refuses those and is reported as NaN-free zero-wait
        let until = |f: f64| self.frames_until(f).unwrap_or(0.0);
        let (a, b, c) = (until(0.90), until(0.99), until(0.999));
        Summary {
            h0_km_s_mpc: self.h0,
            omega_lambda: self.omega_lambda,
            cell_m: PLANCK_LENGTH_M,
            frame_s: PLANCK_TIME_S,
            n: self.n,
            n_final: self.n_final,
            n_over_n_final: self.n / self.n_final,
            age_frames: self.age_frames(),
            age_gyr: g(self.age_frames()),
            to_090_frames: a,
            to_090_gyr: g(a),
            to_099_frames: b,
            to_099_gyr: g(b),
            to_0999_frames: c,
            to_0999_gyr: g(c),
            n_frames_gyr: g(self.n_final),
            capacity_nats: self.record_capacity(),
            written_fraction: self.dark_energy_fraction(),
            lambda_cell_units: self.lambda_cell_units(),
            lambda_per_m2: self.lambda_per_m2(),
            dark_energy_density_planck: 3.0 / (8.0 * std::f64::consts::PI) * self.omega_lambda / (self.n * self.n),
        }
    }
}
