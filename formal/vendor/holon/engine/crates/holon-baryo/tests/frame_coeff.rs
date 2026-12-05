//! The order defect of the walk at a finite frame rate: D(n) = (Tr_RE - Tr_ER) / Tr_sym with n ticks per e-fold of z,
//! and its first-order coefficient c = lim n D(n). Written BEFORE `order_defect` and `defect_coefficient` exist.
//! This measures the order coefficient on the ladder with a fixed number of frames per Hubble time, in the two-flavour leptogenesis model.
use holon_baryo::walk::*;

const POINTS: [(f64, f64, f64); 3] = [(10.0, 0.5, 1.0), (30.0, 0.3, 3.0), (100.0, 0.15, 0.5)];

/// (a) The defect is antisymmetric in the two orders: recomputing it with RE and ER swapped gives exactly the negative,
/// and it is not zero where the reader and the washout both act.
#[test]
fn a_swapping_the_orders_flips_the_sign_exactly() {
    for &(k, p, kap) in POINTS.iter() {
        let (re, er, sym, d) = order_defect(k, p, kap, 32.0);
        let s = source(k);
        let e = edges_geo(32.0, 0.0);
        let re2 = walk(&s, p, &[kap], &e, Order::ER, true, true)[0]; // the "first" order is now ER
        let er2 = walk(&s, p, &[kap], &e, Order::RE, true, true)[0];
        assert_eq!(re2, er);
        assert_eq!(er2, re);
        let d_swapped = (re2 - er2) / sym;
        assert_eq!(d_swapped, -d, "K={} p={} kappa={}", k, p, kap);
        assert_eq!(d, (re - er) / sym);
        assert!(d.abs() > 1e-6, "the defect is not zero at K={} p={} kappa={}: {}", k, p, kap, d);
    }
}

/// (b) With the read step off the two orders are the same evolve steps: D is zero to round-off at every n.
#[test]
fn b_read_off_gives_zero_defect_at_every_n() {
    let s = source(30.0);
    for &n in [1.0, 4.0, 16.0, 64.0, 256.0].iter() {
        let e = edges_geo(n, 0.0);
        let re = walk(&s, 0.3, &[2.0], &e, Order::RE, true, false)[0];
        let er = walk(&s, 0.3, &[2.0], &e, Order::ER, true, false)[0];
        assert!(((re - er) / re).abs() < 1e-13, "n={} {:e}", n, (re - er) / re);
    }
    // and kappa = 0 with the read on: exp(0) - 1 = 0, the read step is the identity
    for &(k, p, _) in POINTS.iter() {
        for &n in [1.0, 16.0, 128.0].iter() {
            let (_, _, _, d) = order_defect(k, p, 0.0, n);
            assert!(d.abs() < 1e-13, "kappa=0 n={} d={:e}", n, d);
        }
    }
}

/// (c) With the washout off, the read step moves weight between A - B and the cross term but its three-vector has zero
/// trace component (s2 - s2), so the final trace is the summed source whatever the order: D is zero to round-off.
#[test]
fn c_washout_off_gives_zero_defect_at_every_n() {
    for &(k, p, kap) in POINTS.iter() {
        let s = source(k);
        for &n in [1.0, 4.0, 16.0, 64.0, 256.0].iter() {
            let e = edges_geo(n, 0.0);
            let re = walk(&s, p, &[kap], &e, Order::RE, false, true)[0];
            let er = walk(&s, p, &[kap], &e, Order::ER, false, true)[0];
            assert!(((re - er) / re).abs() < 1e-13, "K={} n={} {:e}", k, n, (re - er) / re);
        }
    }
}

/// (d) The measured order is 1 within 5 % at three (K, p, kappa) points.
#[test]
fn d_the_measured_order_is_one_within_five_percent() {
    for &(k, p, kap) in POINTS.iter() {
        let (c, c_err, order) = defect_coefficient(k, p, kap);
        assert!(c.is_finite() && c != 0.0 && c_err.is_finite());
        assert!((order - 1.0).abs() < 0.05, "K={} p={} kappa={}: order {} (c {} +- {})", k, p, kap, order, c, c_err);
    }
}

/// (e) c is stable: moving the ladder's top rung from 512 to 1024 changes it by less than its error estimate.
#[test]
fn e_c_is_stable_when_the_top_rung_doubles() {
    for &(k, p, kap) in POINTS.iter() {
        let s = source(k);
        let (c1, e1, _) = defect_coefficient_ladder(&s, p, kap, &[16.0, 32.0, 64.0, 128.0, 256.0, 512.0]);
        let (c2, _, _) = defect_coefficient_ladder(&s, p, kap, &[32.0, 64.0, 128.0, 256.0, 512.0, 1024.0]);
        assert!((c2 - c1).abs() < e1, "K={} p={} kappa={}: c {} -> {} (err {})", k, p, kap, c1, c2, e1);
        // the public entry point is the first ladder
        let (c0, e0, _) = defect_coefficient(k, p, kap);
        assert_eq!((c0, e0), (c1, e1));
    }
}

/// The CP source's sign: the model is linear in the source, so flipping it flips Tr_RE, Tr_ER, Tr_sym and D is unchanged
/// (D is a ratio to Tr_sym, even) while the numerator Tr_RE - Tr_ER is odd.
#[test]
fn flipping_the_cp_source_flips_both_traces_and_leaves_the_ratio_alone() {
    let (k, p, kap, n) = (30.0, 0.3, 3.0, 64.0);
    let s = source(k);
    let mut f = source(k);
    for g in f.g.iter_mut() {
        *g = -*g;
    }
    let e = edges_geo(n, 0.0);
    for ord in [Order::RE, Order::ER, Order::Sym] {
        let a = walk(&s, p, &[kap], &e, ord, true, true)[0];
        let b = walk(&f, p, &[kap], &e, ord, true, true)[0];
        assert!(((a + b) / a).abs() < 1e-12, "{:?}: {} {}", ord, a, b);
    }
}

/// The scan over a kappa grid gives the same numbers as the single-point entry on the same ladder.
#[test]
fn the_scan_equals_the_single_point_function() {
    let s = source(30.0);
    let ks = [0.3, 1.0, 17.0];
    let sc = defect_coefficient_scan(&s, 0.3, &ks, &FRAME_LADDER);
    for (i, &kap) in ks.iter().enumerate() {
        let (c, e, o) = defect_coefficient_ladder(&s, 0.3, kap, &FRAME_LADDER);
        assert!((sc[i].0 - c).abs() <= 1e-12 * c.abs() && (sc[i].1 - e).abs() <= 1e-9 * e.abs().max(1e-30) && (sc[i].2 - o).abs() < 1e-9);
    }
}

/// (f) The lowest maximum of c in FRAME_COEFF.md's table 4 (washout strength 8, flavour mix 0.3) is reproduced: the largest |c| over the
/// 121-point kappa grid, refined by a parabola in ln kappa and read by the ladder, is 0.294581 to within 1e-5, at kappa near 0.2112.
/// The floor claim of `standard/registry/cosmos.frame.json` rests on this test.
#[test]
fn f_table_4_lowest_maximum_is_reproduced() {
    let s = source(8.0);
    let kg = kgrid();
    let lk: Vec<f64> = kg.iter().map(|x| x.ln()).collect();
    let sc = defect_coefficient_scan(&s, 0.3, &kg, &FRAME_LADDER);
    let a: Vec<f64> = sc.iter().map(|t| t.0.abs()).collect();
    let (km, _, interior) = peak(&lk, &a);
    assert!(interior, "the maximum sits on the grid edge");
    assert!((km - 0.2112).abs() < 5e-4, "kappa at the maximum: {}", km);
    let (cm, _, _) = defect_coefficient_ladder(&s, 0.3, km, &FRAME_LADDER);
    assert!((cm - 0.294581).abs() < 1e-5, "c at the maximum: {}", cm);
}
