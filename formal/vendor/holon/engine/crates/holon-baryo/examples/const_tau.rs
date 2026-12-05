//! The two-sector walk on a ladder of constant frames in cosmic time (`edges_tau`) against the banked ladder (`edges_geo`) and the uniform-in-z ladder
//! (`edges_lin`). `const_tau pred|tau|epoch`. Stake: `conformance/baryo/overshoot1/CONST_TAU_STAKE.md`. Measured in the two-flavour leptogenesis model's walk (the model's size is not transferred to the universe).
//! Blinded: K = 10 and 46 only.
use holon_baryo::two_sector::*;
use holon_baryo::walk::*;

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
fn sgn(x: f64) -> char {
    if x > 0.0 { '+' } else if x < 0.0 { '-' } else { '0' }
}

/// `-sum_k rho_k / z_k^2` and `sum_k rho_k` on the geo ladder `n_ref`.
fn pred_at(s: &Source, p: f64, kap: f64, n_ref: f64) -> (f64, f64) {
    let e = edges_geo(n_ref, 0.0);
    let rho = rho_frames(s, p, kap, &e);
    let c: f64 = rho.iter().sum();
    let a: f64 = -rho.iter().enumerate().map(|(k, r)| r / (e[k + 1] * e[k + 1])).sum::<f64>();
    (a, c)
}

fn pred() {
    println!("PREDICTION (made from the symmetric walk on edges_geo only): a_pred = -sum_k rho_k / z_k^2, rho_k = d ln Tr_sym / d ln kappa_k; c_sum = sum_k rho_k (= banked c, S1).");
    println!("{:>5} {:>8} {:>14} {:>14} {:>14} {:>14}", "K", "kappa", "a_pred(512)", "a_pred(1024)", "c_sum(512)", "c_sum(1024)");
    for (k, p, kap) in cells() {
        let s = source(k);
        let (a1, c1) = pred_at(&s, p, kap, 512.0);
        let (a2, c2) = pred_at(&s, p, kap, 1024.0);
        println!("{:>5} {:>8.4} {:>14.6e} {:>14.6e} {:>14.6e} {:>14.6e}", k, kap, a1, a2, c1, c2);
    }
}

fn dd(s: &Source, p: f64, kaps: &[f64], e: &[f64]) -> Vec<f64> {
    let re = walk(s, p, kaps, e, Order::RE, true, true);
    let er = walk(s, p, kaps, e, Order::ER, true, true);
    let sy = walk(s, p, kaps, e, Order::Sym, true, true);
    (0..kaps.len()).map(|i| (re[i] - er[i]) / sy[i]).collect()
}

fn tau() {
    let ladder = [8.0, 16.0, 32.0, 64.0, 128.0];
    println!("CONSTANT-FRAME WALK: D(n_M) = (Tr_RE - Tr_ER)/Tr_sym on edges_tau(n_M); n_M D at each rung; a_tau = Richardson of the last three rungs (R = 2 f(n) - f(n/2)), err = |R(128) - R(64)|, q = order (slope of -ln|D| on ln n_M, last three rungs); banked = defect_coefficient on edges_geo, ladder 16..512.");
    println!("frames at each rung: {:?}", ladder.iter().map(|&n| edges_tau(n, Z0, Z1).len() - 1).collect::<Vec<_>>());
    println!("{:>5} {:>8} | {:>12} {:>12} {:>12} {:>12} {:>12} | {:>12} {:>9} {:>6} | {:>12} {:>5} {:>12}", "K", "kappa", "nD(8)", "nD(16)", "nD(32)", "nD(64)", "nD(128)", "a_tau", "err", "q", "banked c", "sgn", "pred");
    for &k in [10.0, 46.0].iter() {
        let s = source(k);
        let c = cells().into_iter().filter(|x| x.0 == k).collect::<Vec<_>>();
        let kaps: Vec<f64> = c.iter().map(|x| x.2).collect();
        let mut d: Vec<Vec<f64>> = Vec::new();
        for &n in ladder.iter() {
            d.push(dd(&s, 0.5, &kaps, &edges_tau(n, Z0, Z1)));
        }
        for (i, &kap) in kaps.iter().enumerate() {
            let f: Vec<f64> = (0..5).map(|j| ladder[j] * d[j][i]).collect();
            let (r1, r2) = (2.0 * f[3] - f[2], 2.0 * f[4] - f[3]);
            let x: Vec<f64> = ladder[2..].iter().map(|n| n.ln()).collect();
            let y: Vec<f64> = (2..5).map(|j| d[j][i].abs().ln()).collect();
            let (mx, my) = (x.iter().sum::<f64>() / 3.0, y.iter().sum::<f64>() / 3.0);
            let sl = (0..3).map(|j| (x[j] - mx) * (y[j] - my)).sum::<f64>() / (0..3).map(|j| (x[j] - mx) * (x[j] - mx)).sum::<f64>();
            let (cb, _, _) = defect_coefficient_ladder(&s, 0.5, kap, &FRAME_LADDER);
            let (pr, _) = pred_at(&s, 0.5, kap, 512.0);
            println!(
                "{:>5} {:>8.4} | {:>12.5e} {:>12.5e} {:>12.5e} {:>12.5e} {:>12.5e} | {:>12.5e} {:>9.2e} {:>6.3} | {:>12.5e} {:>5} {:>12.5e}",
                k, kap, f[0], f[1], f[2], f[3], f[4], r2, (r2 - r1).abs(), -sl, cb, if sgn(r2) == sgn(cb) { "same" } else { "opp" }, pr
            );
        }
    }
}

fn epoch() {
    let (eta, mpl, gs, dil) = (6.1e-10, 1.2209e19, 106.75f64, 0.0096);
    let cc = 1.66 * gs.sqrt();
    let ladder = [32.0, 64.0, 128.0];
    println!("EPOCH: A = lim n_M * (net per decay), lepton = ER, antilepton = RE, two-sector walk on edges_tau, ladder 32, 64, 128 (Richardson on the three rungs); 61 log-spaced kappa 0.05..50, |A| refined by a parabola in ln kappa.");
    println!("n_M = {} |A| / {:e} (frames per Hubble time at z = 1, T = M); T = M = M_Pl / sqrt({:.4} n_M) with M_Pl = {:e} GeV, one frame = 1/M_Pl.", dil, eta, cc, mpl);
    let kap = geomspace(0.05, 50.0, 61);
    let lk: Vec<f64> = kap.iter().map(|x| x.ln()).collect();
    println!("{:>5} {:>7} {:>10} {:>9} {:>5} {:>13} {:>13} {:>13} | banked: {:>10} {:>5} {:>13} {:>13} {:>13}", "K", "ladder", "kappa*", "interior", "sign", "A_max", "n_M", "T=M (GeV)", "kappa*", "sign", "A_max", "n_obs", "T* (GeV)");
    for &k in [10.0, 46.0].iter() {
        let s = source(k);
        let m = ladder.len();
        let mut a: Vec<Vec<f64>> = Vec::new();
        for &n in ladder.iter() {
            let e = edges_tau(n, Z0, Z1);
            let t = Ticks::new(&s, &e);
            a.push(kap.iter().map(|&x| n * two_sector_ticks(&t, 0.5, x, Order::ER, Order::RE, true, true).net_per_decay).collect());
        }
        let r: Vec<f64> = (0..kap.len()).map(|i| 2.0 * a[m - 1][i] - a[m - 2][i]).collect();
        let ab: Vec<f64> = r.iter().map(|v| v.abs()).collect();
        let (kp, av, inter) = peak(&lk, &ab);
        let i = (0..kap.len()).min_by(|&x, &y| (lk[x] - kp.ln()).abs().partial_cmp(&(lk[y] - kp.ln()).abs()).unwrap()).unwrap();
        let n_m = dil * av / eta;
        let tt = mpl / (cc * n_m).sqrt();
        let bs = bias_scan(&s, 0.5, &kap, &FRAME_LADDER);
        let ba: Vec<f64> = bs.iter().map(|b| b.a_lim.abs()).collect();
        let (kb, avb, _) = peak(&lk, &ba);
        let ib = (0..kap.len()).min_by(|&x, &y| (lk[x] - kb.ln()).abs().partial_cmp(&(lk[y] - kb.ln()).abs()).unwrap()).unwrap();
        let n_b = dil * avb / eta;
        println!(
            "{:>5} {:>7} {:>10.4} {:>9} {:>5} {:>13.5e} {:>13.5e} {:>13.5e} | banked: {:>10.4} {:>5} {:>13.5e} {:>13.5e} {:>13.5e}",
            k, "32-128", kp, inter, sgn(r[i]), av, n_m, tt, kb, sgn(bs[ib].a_lim), avb, n_b, mpl / (cc * n_b).sqrt()
        );
        // convergence: the same maximum from the previous rung pair
        let r_prev: Vec<f64> = (0..kap.len()).map(|i| 2.0 * a[m - 2][i] - a[m - 3 + 0][i]).collect();
        let abp: Vec<f64> = r_prev.iter().map(|v| v.abs()).collect();
        let (kpp, avp, _) = peak(&lk, &abp);
        println!("      previous Richardson pair (32,64): kappa* {:.4}, A_max {:.5e} (change {:+.2e})", kpp, avp, av / avp - 1.0);
        // the other assignment
        let e = edges_tau(ladder[2], Z0, Z1);
        let t = Ticks::new(&s, &e);
        let x = kap[i];
        let n1 = two_sector_ticks(&t, 0.5, x, Order::ER, Order::RE, true, true).net_per_decay;
        let n2 = two_sector_ticks(&t, 0.5, x, Order::RE, Order::ER, true, true).net_per_decay;
        println!("      swap check at kappa {:.4}, n_M = 128: net(ER,RE) = {:+.6e}, net(RE,ER) = {:+.6e}, sum = {:e}", x, n1, n2, n1 + n2);
    }
}


/// Per-decay normalisation: the banked sectors are each driven by the full source `g` and divided by the total decays `Sum g`. Physically one decay feeds
/// the lepton OR the antilepton sector (weight 1/2 each at epsilon = 0), so each sector gets `g/2`. Linear model: run it with `sv` halved.
fn split() {
    println!("SPLIT-SOURCE CHECK: net per decay with each sector driven by the full source (banked) and by half of it (g/2 to each, divided by the same total decays Sum g).");
    println!("{:>5} {:>8} {:>6} {:>15} {:>15} {:>10}", "K", "kappa", "n", "net full", "net half", "ratio");
    for &(k, kap) in [(10.0, 0.1581), (46.0, 0.1581), (46.0, 1.0)].iter() {
        let s = source(k);
        for (name, e) in [("geo64", edges_geo(64.0, 0.0)), ("tau16", edges_tau(16.0, Z0, Z1))] {
            let t = Ticks::new(&s, &e);
            let full = two_sector_ticks(&t, 0.5, kap, Order::ER, Order::RE, true, true).net_per_decay;
            let mut th = Ticks { om: t.om.clone(), sv: t.sv.iter().map(|v| 0.5 * v).collect(), h: t.h.clone(), decays: t.decays };
            let half = two_sector_ticks(&th, 0.5, kap, Order::ER, Order::RE, true, true).net_per_decay;
            th.decays = t.decays;
            println!("{:>5} {:>8.4} {:>6} {:>15.8e} {:>15.8e} {:>10.6}", k, kap, name, full, half, half / full);
        }
    }
}

/// Net per decay (physical, source split 1/2 each) against kappa, on the constant-frame ladder and the banked one, with the n and T each implies.
fn table() {
    let (eta, mpl, gs, dil) = (6.1e-10, 1.2209e19, 106.75f64, 0.0096);
    let cc = 1.66 * gs.sqrt();
    let kaps = [2.5e-5, 4e-5, 0.03, 0.06, 0.1, 0.11, 0.2, 0.5, 1.0];
    println!("A_phys = lim n * (net per decay) with the source split g/2 to each sector = A_banked/2; n = {} |A_phys| / {:e}; T = M_Pl / sqrt({:.4} n). tau ladder: n = n_M at z = 1 (T = M); geo ladder: n frames per Hubble time at every T.", dil, eta, cc);
    println!("tau Richardson on n_M = 32, 64, 128; geo on 128, 256, 512.");
    println!("{:>5} {:>9} | {:>13} {:>12} {:>12} | {:>13} {:>12} {:>12}", "K", "kappa", "A_tau/2", "n_M", "T=M (GeV)", "A_geo/2", "n", "T (GeV)");
    for &k in [10.0, 46.0].iter() {
        let s = source(k);
        let rich = |ladder: [f64; 3], tau: bool| -> Vec<f64> {
            let a: Vec<Vec<f64>> = ladder.iter().map(|&n| {
                let e = if tau { edges_tau(n, Z0, Z1) } else { edges_geo(n, 0.0) };
                let t = Ticks::new(&s, &e);
                kaps.iter().map(|&x| 0.5 * n * two_sector_ticks(&t, 0.5, x, Order::ER, Order::RE, true, true).net_per_decay).collect()
            }).collect();
            (0..kaps.len()).map(|i| 2.0 * a[2][i] - a[1][i]).collect()
        };
        let at = rich([32.0, 64.0, 128.0], true);
        let ag = rich([128.0, 256.0, 512.0], false);
        for (i, &x) in kaps.iter().enumerate() {
            let (nt, ng) = (dil * at[i].abs() / eta, dil * ag[i].abs() / eta);
            println!("{:>5} {:>9.2e} | {:>13.5e} {:>12.4e} {:>12.4e} | {:>13.5e} {:>12.4e} {:>12.4e}", k, x, at[i], nt, mpl / (cc * nt).sqrt(), ag[i], ng, mpl / (cc * ng).sqrt());
        }
    }
}

/// The excess `eta = 0.0096 * A_phys / n` as a fraction of 6.1e-10 at the n of given heavy-neutrino masses: `n_M = M_Pl^2 / (17.1511 M^2)` is the frames per
/// Hubble time at z = 1 (T = M) for one frame = 1/M_Pl, H = 1.66 sqrt(g*) T^2/M_Pl, g* = 106.75. `A_phys = A_banked/2`. The maxima over kappa are the
/// `epoch` run's printed A_max (banked normalisation, halved here).
fn excess() {
    let (eta, mpl, gs, dil) = (6.1e-10, 1.2209e19, 106.75f64, 0.0096);
    let cc = 1.66 * gs.sqrt();
    let masses = [1e13, 1e15, 7.7e15, 1.06e16];
    print!("n at M =");
    for &m in masses.iter() {
        print!("  {:e} GeV: {:.4e}", m, mpl * mpl / (cc * m * m));
    }
    println!();
    println!("excess/6.1e-10 = 0.0096 A_phys / (n 6.1e-10); A_phys = lim n * net per decay, source split g/2. tau ladder n = n_M(z=1) by Richardson on 32, 64, 128; banked ladder n = frames per Hubble time, Richardson on 128, 256, 512.");
    println!("{:>5} {:>8} {:>7} {:>13} | {:>11} {:>11} {:>11} {:>11}", "K", "kappa", "ladder", "A_phys", "M=1e13", "M=1e15", "M=7.7e15", "M=1.06e16");
    let kaps = [2.5e-5, 0.03, 0.06, 0.1, 0.2];
    for &k in [10.0, 46.0].iter() {
        let s = source(k);
        let maxima: [(f64, f64); 2] = if k == 10.0 { [(0.3576, 0.5 * 7.06756e-3), (0.2518, -0.5 * 1.97796e-2)] } else { [(0.2417, 0.5 * 3.24577e-3), (0.1509, -0.5 * 3.68307e-3)] };
        for (li, name) in ["tau", "geo"].iter().enumerate() {
            let ladder = if li == 0 { [32.0, 64.0, 128.0] } else { [128.0, 256.0, 512.0] };
            let a: Vec<Vec<f64>> = ladder.iter().map(|&n| {
                let e = if li == 0 { edges_tau(n, Z0, Z1) } else { edges_geo(n, 0.0) };
                let t = Ticks::new(&s, &e);
                kaps.iter().map(|&x| 0.5 * n * two_sector_ticks(&t, 0.5, x, Order::ER, Order::RE, true, true).net_per_decay).collect()
            }).collect();
            let mut rows: Vec<(String, f64)> = (0..kaps.len()).map(|i| (format!("{:.1e}", kaps[i]), 2.0 * a[2][i] - a[1][i])).collect();
            rows.push((format!("max {:.3}", maxima[li].0), maxima[li].1));
            for (lab, av) in rows {
                print!("{:>5} {:>8} {:>7} {:>13.5e} |", k, lab, name, av);
                for &m in masses.iter() {
                    let n = mpl * mpl / (cc * m * m);
                    print!(" {:>11.4e}", dil * av / (n * eta));
                }
                println!();
            }
        }
    }
}

fn main() {
    match std::env::args().nth(1).as_deref() {
        Some("pred") => pred(),
        Some("tau") => tau(),
        Some("epoch") => epoch(),
        Some("split") => split(),
        Some("table") => table(),
        Some("excess") => excess(),
        _ => eprintln!("usage: const_tau pred|tau|epoch"),
    }
}
