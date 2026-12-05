//! FRAME-JOIN-1 (stake `conformance/omega/FRAME_JOIN1_STAKE.md`): the joining relation and the neutrino functions, tested BEFORE they exist.
//! Expected values are the stake's arithmetic, worked by hand before the functions were written.
use holon_closure::frame::*;

fn close(got: f64, want: f64, tol: f64, what: &str) {
    let rel = ((got - want) / want).abs();
    assert!(rel <= tol, "{what}: got {got:e}, want {want:e}, relative error {rel:e} > {tol:e}");
}
const N_MEAS: f64 = 1.026028e61;

#[test]
fn the_joining_constant_is_4_883e65_in_the_standard_model_and_3_336e65_in_the_susy_content() {
    close(joining_constant(106.75, 174.0).unwrap(), 4.883e65, 2e-3, "SM");
    close(joining_constant(228.75, 174.0).unwrap(), 3.336e65, 2e-3, "SUSY");
}

#[test]
fn n_pred_is_the_constant_over_n_star_and_equals_the_mass_form() {
    let n = 4.759e4;
    let a = final_horizon_from_epoch(n, 106.75, 174.0).unwrap();
    close(a, 4.883e65 / n, 2e-3, "N_pred");
    // the same through the mass scale: N = sqrt(3/8pi) (M_Pl M*/v^2)^2, M* = T*
    let m = epoch_temperature_gev(n, 106.75).unwrap();
    let b = (3.0 / (8.0 * std::f64::consts::PI)).sqrt() * (PLANCK_MASS_GEV * m / (174.0 * 174.0)).powi(2);
    close(a, b, 1e-9, "two forms");
}

#[test]
fn p_v_plant_v246_moves_n_pred_by_3_9952() {
    let a = final_horizon_from_epoch(1.0e4, 228.75, 174.0).unwrap();
    let b = final_horizon_from_epoch(1.0e4, 228.75, 246.0).unwrap();
    close(a / b, 3.9952, 1e-4, "(246/174)^4");
}

#[test]
fn the_joining_refuses_no_frame_count() {
    assert!(final_horizon_from_epoch(0.0, 228.75, 174.0).is_err());
    assert!(final_horizon_from_epoch(-1.0, 228.75, 174.0).is_err());
    assert!(final_horizon_from_epoch(f64::NAN, 228.75, 174.0).is_err());
    assert!(lightest_mass_mev(0.0).is_err());
}

#[test]
fn the_lightest_mass_identity_and_the_ident_plant() {
    let m = lightest_mass_mev(N_MEAS).unwrap();
    assert!(m >= 2.235 && m <= 2.245, "{m}");
    let half = lightest_mass_mev(4.0 * N_MEAS).unwrap();
    assert!((half - 1.120).abs() <= 0.005, "{half}");
}

#[test]
fn the_ordered_sums_and_the_j2_plant() {
    let (d21, d3l_no, d3l_io) = (7.49e-5, 2.513e-3, 2.484e-3);
    let no = neutrino_sum_mev(2.24, d21, d3l_no, Ordering::Normal).unwrap();
    let io = neutrino_sum_mev(2.24, d21, d3l_io, Ordering::Inverted).unwrap();
    assert!((no - 61.36).abs() < 0.05, "{no}");
    assert!((io - 101.26).abs() < 0.01, "{io}");
    let plant = neutrino_sum_mev(20.0, d21, d3l_no, Ordering::Normal).unwrap();
    assert!((plant - 95.8).abs() < 0.1, "{plant}");
    let ms = neutrino_masses_mev(2.24, d21, d3l_no, Ordering::Normal).unwrap();
    assert!((ms[1] - 8.94).abs() < 0.01 && (ms[2] - 50.18).abs() < 0.01, "{ms:?}");
    assert!(neutrino_sum_mev(-1.0, d21, d3l_no, Ordering::Normal).is_err());
}

#[test]
fn the_washout_strength_from_a_mass() {
    // SUSY content, doubled width, sin^2 beta = 0.9996: m~ = 2.24 meV -> K = 2.864
    close(washout_k(2.24, 228.75, 0.9996, 2.0, 174.0).unwrap(), 2.864, 2e-3, "K(m1)");
    close(washout_k(8.94, 228.75, 0.9996, 2.0, 174.0).unwrap(), 11.43, 2e-3, "K(m2)");
    // SM: single width, g* 106.75: m* = 1.069 meV gives K = 1
    close(washout_k(1.069, 106.75, 1.0, 1.0, 174.0).unwrap(), 1.0, 3e-3, "SM m*");
    assert!(washout_k(2.24, 228.75, 0.0, 2.0, 174.0).is_err());
}
