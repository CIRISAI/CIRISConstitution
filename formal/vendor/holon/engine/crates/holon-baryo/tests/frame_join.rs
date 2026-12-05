//! FRAME-JOIN-1 (stake `conformance/omega/FRAME_JOIN1_STAKE.md`): the fixed-duration walk's A_phys, the fixed point and the plants. Written BEFORE the code.
//! Measured in the two-flavour leptogenesis model's walk (the model's size is not transferred to the universe).
use holon_baryo::two_sector::*;
use holon_baryo::walk::*;

const LADDER: [f64; 3] = [32.0, 64.0, 128.0];

/// The banked record: `CONST_TAU_WALK.md` table (b), K = 10, kappa = 0.1: A_tau/2 = 2.15787e-3 (Richardson on n_M = 32, 64, 128).
#[test]
fn a_phys_reproduces_the_banked_table_row() {
    let s = source(10.0);
    let l = TauLadder::new(&s, &LADDER);
    let a = l.a_phys(0.5, 0.1, Order::ER, Order::RE);
    assert!((a / 2.15787e-3 - 1.0).abs() < 1e-4, "A_phys {a:e}");
}

/// P-same: the same order in both sectors gives zero net.
#[test]
fn p_same_order_gives_no_excess() {
    let s = source(10.0);
    let l = TauLadder::new(&s, &LADDER);
    for o in [Order::ER, Order::RE, Order::Sym] {
        let a = l.a_phys(0.5, 0.1, o, o);
        assert!(a.abs() < 1e-12, "{a:e}");
    }
}

/// P-2x: the full-source normalisation is exactly twice A_phys (at fixed kappa the solved n doubles).
#[test]
fn p_2x_full_source_is_twice() {
    let s = source(10.0);
    let l = TauLadder::new(&s, &LADDER);
    let a = l.a_phys(0.5, 0.1, Order::ER, Order::RE);
    let b = l.a_banked(0.5, 0.1, Order::ER, Order::RE);
    assert!((b / a - 2.0).abs() < 1e-9, "{}", b / a);
}

/// The sign swap: swapping the assignment flips A exactly.
#[test]
fn swap_flips_a() {
    let s = source(10.0);
    let l = TauLadder::new(&s, &LADDER);
    let a = l.a_phys(0.5, 0.1, Order::ER, Order::RE);
    let b = l.a_phys(0.5, 0.1, Order::RE, Order::ER);
    assert!((a + b).abs() < 1e-12 * a.abs());
}

#[test]
fn the_fixed_point_solver_finds_the_analytic_root() {
    // n = a sqrt(n) has the root a^2
    for a in [3.0, 50.0, 1.0e3] {
        let r = fixed_points(&|n: f64| a * n.sqrt(), 1.0, 1.0e9, 400);
        assert_eq!(r.len(), 1, "{r:?}");
        assert!((r[0] / (a * a) - 1.0).abs() < 1e-9, "{} vs {}", r[0], a * a);
    }
    // n - n/2 > 0 everywhere: no root
    assert!(fixed_points(&|n: f64| 0.5 * n, 1.0, 1.0e9, 400).is_empty());
    // a hump: f(n) = 40 sqrt(n) exp(-n/1e4) crosses n twice
    let r = fixed_points(&|n: f64| 4000.0 * (n / 1.0e4).sqrt() * (-n / 3.0e4).exp(), 1.0, 1.0e9, 800);
    assert!(r.len() >= 1);
    for x in &r {
        let f = 4000.0 * (x / 1.0e4).sqrt() * (-x / 3.0e4).exp();
        assert!((f / x - 1.0).abs() < 1e-9);
    }
}

#[test]
fn kappa_of_n_is_the_stakes_coefficient() {
    // tan beta = 50: kappa = 2.76e-4 sqrt(n), c = 4.83e-3, y = 0.535, h = 25.1067
    let k = kappa_of_n(4.83e-3, 0.535, 25.1067, 1.0e4);
    assert!((k / 2.76e-2 - 1.0).abs() < 5e-3, "{k}");
}

/// The Hermite spline with three-point derivatives is fourth-order, not exact on cubics (the first draft of this test asked for exactness and was wrong:
/// the central difference carries an `h^2 y'''/6` term). At the walk's kappa-grid spacing (150 points over 1e-8 to 2) it must match a smooth curve to 1e-4.
#[test]
fn the_cubic_interpolation_is_fourth_order_at_the_walk_spacing() {
    let dx = (2.0f64.ln() - 1e-8f64.ln()) / 149.0;
    let x: Vec<f64> = (0..150).map(|i| 1e-8f64.ln() + dx * i as f64).collect();
    let f = |t: f64| (0.3 * t).sin() + 0.1 * t;
    let y: Vec<f64> = x.iter().map(|&t| f(t)).collect();
    for t in [-17.3, -9.11, -2.0, 0.3, 0.6] {
        assert!((interp_cubic(&x, &y, t) - f(t)).abs() < 1e-4, "{t}");
    }
}
