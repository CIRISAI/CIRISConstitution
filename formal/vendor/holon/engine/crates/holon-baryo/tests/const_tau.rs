//! Constant-frame ladders: `edges_tau` (ticks uniform in z^2, `n(z) = n_M z^2` frames per e-fold) and `edges_lin` (uniform in z), and the
//! per-frame response `rho_k` of the symmetric yield. Written BEFORE those functions exist; staked in `conformance/baryo/overshoot1/CONST_TAU_STAKE.md`
//! (S1, S2, plants P1, P2, P4, P5). Measured in the two-flavour leptogenesis model's walk (the model's size is not transferred to the universe).
use holon_baryo::two_sector::*;
use holon_baryo::walk::*;

/// The staked cells: K in {10, 46}, p = 0.5, kappa in {0.0889, 0.1581, 0.2812, 0.5, 1.0, 5.0} (grid values of geomspace(0.05, 50, 13)).
fn cells() -> Vec<(f64, f64, f64)> {
    let g = geomspace(0.05, 50.0, 13);
    let ks = [g[1], g[2], g[3], g[4], 1.0, g[8]];
    let mut v = Vec::new();
    for &k in [10.0, 46.0].iter() {
        for &kap in ks.iter() {
            v.push((k, 0.5, kap));
        }
    }
    v
}

/// P5: the shape of the two ladders.
#[test]
fn p5_edges_tau_and_lin_have_the_documented_shape() {
    for &nm in [1.0, 8.0, 64.0].iter() {
        let e = edges_tau(nm, Z0, Z1);
        assert_eq!(e[0], Z0);
        assert_eq!(*e.last().unwrap(), Z1);
        assert!(e.windows(2).all(|w| w[1] > w[0]));
        // interior spacing in z^2 is 2/n_m, every frame but the last
        for w in e[..e.len() - 1].windows(2) {
            assert!(((w[1] * w[1] - w[0] * w[0]) * nm / 2.0 - 1.0).abs() < 1e-9, "n_m={} {:?}", nm, w);
        }
        let last = e[e.len() - 1] * e[e.len() - 1] - e[e.len() - 2] * e[e.len() - 2];
        assert!(last > 0.0 && last <= 2.0 / nm * (1.0 + 1e-9));
        let want = ((Z1 * Z1 - Z0 * Z0) * nm / 2.0).ceil();
        assert!(((e.len() - 1) as f64 - want).abs() <= 1.0, "n_m={}: {} frames, formula {}", nm, e.len() - 1, want);
        // frames per e-fold of z at z: 1/(d ln z) = n_m z^2 (checked at a mid-ladder frame)
        let k = e.len() / 2;
        let nz = 1.0 / (e[k + 1].ln() - e[k].ln());
        let zm = (e[k] * e[k + 1]).sqrt();
        assert!((nz / (nm * zm * zm) - 1.0).abs() < 0.02, "n(z) {} vs {}", nz, nm * zm * zm);
    }
    for &nl in [4.0, 16.0, 256.0].iter() {
        let e = edges_lin(nl, Z0, Z1);
        assert_eq!(e[0], Z0);
        assert_eq!(*e.last().unwrap(), Z1);
        assert!(e.windows(2).all(|w| w[1] > w[0]));
        for w in e[..e.len() - 1].windows(2) {
            assert!(((w[1] - w[0]) * nl - 1.0).abs() < 1e-9);
        }
        let want = ((Z1 - Z0) * nl).ceil();
        assert!(((e.len() - 1) as f64 - want).abs() <= 1.0);
    }
}

/// P1 and P2 on every ladder: the same order in both sectors gives zero net, and swapping the assignment flips the sign exactly.
#[test]
fn p1_p2_same_order_zero_and_swap_flips_on_every_ladder() {
    let s = source(46.0);
    let ladders: Vec<(&str, Vec<f64>)> = vec![("geo", edges_geo(16.0, 0.0)), ("lin", edges_lin(16.0, Z0, Z1)), ("tau", edges_tau(4.0, Z0, Z1))];
    for (name, e) in ladders.iter() {
        let t = Ticks::new(&s, e);
        for &kap in [0.1581, 1.0, 5.0].iter() {
            for ord in [Order::ER, Order::RE, Order::Sym] {
                let n = two_sector_ticks(&t, 0.5, kap, ord, ord, true, true);
                assert!(n.net_per_decay.abs() <= 1e-12 * n.total_per_decay.abs(), "{} {:?}", name, ord);
            }
            let a = two_sector_ticks(&t, 0.5, kap, Order::ER, Order::RE, true, true).net_per_decay;
            let b = two_sector_ticks(&t, 0.5, kap, Order::RE, Order::ER, true, true).net_per_decay;
            assert_eq!(a + b, 0.0, "{} kappa {}", name, kap);
        }
    }
}

/// P4: read off and washout off give zero defect on the lin and tau ladders.
#[test]
fn p4_read_off_and_washout_off_are_zero_on_lin_and_tau() {
    let s = source(46.0);
    for e in [edges_lin(16.0, Z0, Z1), edges_tau(4.0, Z0, Z1)].iter() {
        let (re, er) = (walk(&s, 0.5, &[2.0], e, Order::RE, true, false)[0], walk(&s, 0.5, &[2.0], e, Order::ER, true, false)[0]);
        assert!(((re - er) / re).abs() < 1e-13);
        let (re, er) = (walk(&s, 0.5, &[2.0], e, Order::RE, false, true)[0], walk(&s, 0.5, &[2.0], e, Order::ER, false, true)[0]);
        assert!(((re - er) / re).abs() < 1e-13);
        let (re, er) = (walk(&s, 0.5, &[0.0], e, Order::RE, true, true)[0], walk(&s, 0.5, &[0.0], e, Order::ER, true, true)[0]);
        assert!(((re - er) / re).abs() < 1e-13);
    }
}

fn dsym(s: &Source, p: f64, kap: f64, e: &[f64]) -> (f64, f64) {
    let re = walk(s, p, &[kap], e, Order::RE, true, true)[0];
    let er = walk(s, p, &[kap], e, Order::ER, true, true)[0];
    let sy = walk(s, p, &[kap], e, Order::Sym, true, true)[0];
    ((re - er) / sy, sy)
}

/// S1: c = d ln Tr_sym / d ln kappa, central difference on the banked ladder, step halved; 12 cells.
#[test]
fn s1_the_order_coefficient_is_the_log_derivative_of_the_symmetric_yield() {
    let e = edges_geo(512.0, 0.0);
    for (k, p, kap) in cells() {
        let s = source(k);
        let g = |st: f64| {
            let t = walk(&s, p, &[kap * st.exp(), kap * (-st).exp()], &e, Order::Sym, true, true);
            (t[0].ln() - t[1].ln()) / (2.0 * st)
        };
        let (g1, g2) = (g(0.04), g(0.02));
        let err = (g1 - g2).abs() / 3.0;
        let (c, c_err, _) = defect_coefficient_ladder(&s, p, kap, &FRAME_LADDER);
        eprintln!("S1 K={} kappa={:.4}: c={:+.6e} (c_err {:.1e}) G(0.04)={:+.6e} G(0.02)={:+.6e} E={:.1e} diff={:+.2e}", k, kap, c, c_err, g1, g2, err, c - g2);
        assert!(err <= 1e-4, "K={} kappa={}: finite-difference error {:e}", k, kap, err);
        assert!((c - g2).abs() <= 5e-4, "K={} kappa={}: c {} vs G {}", k, kap, c, g2);
    }
}

/// S2: on the uniform-in-z ladder the first-order coefficient is zero; 12 cells.
#[test]
fn s2_uniform_in_z_ladder_has_no_first_order_defect() {
    for (k, p, kap) in cells() {
        let s = source(k);
        let rungs = [16.0, 32.0, 64.0, 128.0, 256.0];
        let d: Vec<f64> = rungs.iter().map(|&n| dsym(&s, p, kap, &edges_lin(n, Z0, Z1)).0).collect();
        eprintln!("S2 K={} kappa={:.4}: D = {:?}  n*D(256) = {:+.2e}", k, kap, d, 256.0 * d[4]);
        assert!((256.0 * d[4]).abs() <= 1e-3, "K={} kappa={}: n D = {:e}", k, kap, 256.0 * d[4]);
        let floor = d.iter().all(|v| v.abs() <= 1e-12);
        if !floor {
            let x: Vec<f64> = rungs[2..].iter().map(|n| n.ln()).collect();
            let y: Vec<f64> = d[2..].iter().map(|v| v.abs().ln()).collect();
            let (mx, my) = (x.iter().sum::<f64>() / 3.0, y.iter().sum::<f64>() / 3.0);
            let sl = (0..3).map(|i| (x[i] - mx) * (y[i] - my)).sum::<f64>() / (0..3).map(|i| (x[i] - mx) * (x[i] - mx)).sum::<f64>();
            assert!(sl <= -1.8, "K={} kappa={}: slope {}", k, kap, sl);
        }
    }
}

/// `walk_profile` with every multiplier 1 is the Sym walk, and the per-frame responses sum to the log-derivative in kappa.
#[test]
fn rho_frames_sum_to_the_log_derivative_and_profile_one_is_the_sym_walk() {
    let s = source(10.0);
    let e = edges_geo(64.0, 0.0);
    let (p, kap) = (0.5, 0.1581);
    let m = e.len() - 1;
    let sym = walk(&s, p, &[kap], &e, Order::Sym, true, true)[0];
    let prof = walk_profile(&s, p, kap, &e, &vec![1.0; m]);
    assert!(((prof - sym) / sym).abs() < 1e-13, "{} vs {}", prof, sym);
    let rho = rho_frames(&s, p, kap, &e);
    assert_eq!(rho.len(), m);
    let t = walk(&s, p, &[kap * 0.01f64.exp(), kap * (-0.01f64).exp()], &e, Order::Sym, true, true);
    let g = (t[0].ln() - t[1].ln()) / 0.02;
    let sum: f64 = rho.iter().sum();
    assert!((sum - g).abs() < 2e-4 * g.abs().max(1.0), "sum rho {} vs G {}", sum, g);
}
