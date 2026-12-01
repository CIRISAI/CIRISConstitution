//! The order defect of the walk at a finite frame rate: D(n) = (Tr_RE - Tr_ER)/Tr_sym, c = lim n D(n), n = frames (ticks) per
//! Hubble time. `frame_coeff TABLE` with TABLE in 1 2 3 4 5 flip. This measures the order coefficient on the ladder with a fixed number of frames per Hubble time, in the two-flavour leptogenesis model.
use holon_baryo::walk::*;

const KS: [f64; 3] = [10.0, 30.0, 100.0];
const PS: [f64; 3] = [0.15, 0.3, 0.5];
const KS4: [f64; 5] = [8.0, 12.0, 20.0, 30.0, 46.0];
const PS4: [f64; 2] = [0.3, 0.5];
const NPEAK: f64 = 256.0;

fn kappas13() -> Vec<f64> {
    geomspace(0.05, 50.0, 13)
}
fn sgn(x: f64) -> char {
    if x > 0.0 { '+' } else if x < 0.0 { '-' } else { '0' }
}
/// Sym peak over the 121-point kappa grid at n = NPEAK: (kappa_peak, Tr_peak/Tr0, interior).
fn sym_peak(s: &Source, p: f64) -> (f64, f64, bool) {
    let kg = kgrid();
    let e = edges_geo(NPEAK, 0.0);
    let (t0, _) = limits(s, p);
    let tr = walk(s, p, &kg, &e, Order::Sym, true, true);
    let r: Vec<f64> = tr.iter().map(|&x| x / t0).collect();
    let lk: Vec<f64> = kg.iter().map(|&x| x.ln()).collect();
    let (kp, rp, inter) = peak(&lk, &r);
    (kp, rp, inter)
}
fn c_at(s: &Source, p: f64, kappa: f64) -> (f64, f64, f64) {
    defect_coefficient_ladder(s, p, kappa, &FRAME_LADDER)
}
fn tr_ratio(s: &Source, p: f64, kappa: f64) -> f64 {
    let (t0, _) = limits(s, p);
    walk(s, p, &[kappa], &edges_geo(NPEAK, 0.0), Order::Sym, true, true)[0] / t0
}

fn table1() {
    println!("TABLE 1: c(kappa) = lim n D(n), D = (Tr_RE - Tr_ER)/Tr_sym, ladder n = 16..512 (Richardson on the last three rungs); c_err = |R(512) - R(256)|; order = slope of -ln|D| on ln n, last three rungs; Tr_sym/Tr0 at n = {}.", NPEAK);
    let kap = kappas13();
    for &k in KS.iter() {
        let s = source(k);
        for &p in PS.iter() {
            println!("\nK = {}, p = {}", k, p);
            println!("{:>9} {:>13} {:>10} {:>5} {:>7} {:>11}", "kappa", "c", "c_err", "sign", "order", "Tr_sym/Tr0");
            let sc = defect_coefficient_scan(&s, p, &kap, &FRAME_LADDER);
            for (i, &x) in kap.iter().enumerate() {
                println!("{:>9.4} {:>13.5e} {:>10.2e} {:>5} {:>7.4} {:>11.5}", x, sc[i].0, sc[i].1, sgn(sc[i].0), sc[i].2, tr_ratio(&s, p, x));
            }
        }
    }
}

/// c at `lam` by linear interpolation in ln lambda along one (K, p) curve (lambda = 2 kappa p (1-p)).
fn c_of_lambda(lams: &[f64], cs: &[f64], lam: f64) -> f64 {
    let ll: Vec<f64> = lams.iter().map(|x| x.ln()).collect();
    interp(lam.ln(), &ll, cs)
}

fn table2() {
    println!("TABLE 2: c against lambda = 2 kappa p (1-p), the 13-point curves of table 1 interpolated linearly in ln lambda onto 9 common lambda values (the overlap of the three p ranges). spread = (max - min over p)/max|c over p|.");
    let kap = kappas13();
    for &k in KS.iter() {
        let s = source(k);
        let mut curves: Vec<(Vec<f64>, Vec<f64>)> = Vec::new();
        for &p in PS.iter() {
            let sc = defect_coefficient_scan(&s, p, &kap, &FRAME_LADDER);
            curves.push((kap.iter().map(|&x| 2.0 * x * p * (1.0 - p)).collect(), sc.iter().map(|t| t.0).collect()));
        }
        let lo = curves.iter().map(|c| c.0[0]).fold(f64::MIN, f64::max);
        let hi = curves.iter().map(|c| c.0[12]).fold(f64::MAX, f64::min);
        let grid = geomspace(lo, hi, 9);
        println!("\nK = {}  (lambda from {:.4} to {:.4})", k, lo, hi);
        println!("{:>9} {:>13} {:>13} {:>13} {:>9}", "lambda", "c(p=0.15)", "c(p=0.30)", "c(p=0.50)", "spread");
        let mut worst: f64 = 0.0;
        for &l in grid.iter() {
            let v: Vec<f64> = curves.iter().map(|c| c_of_lambda(&c.0, &c.1, l)).collect();
            let mx = v.iter().cloned().fold(f64::MIN, f64::max);
            let mn = v.iter().cloned().fold(f64::MAX, f64::min);
            let amax = v.iter().map(|x| x.abs()).fold(0.0, f64::max);
            let sp = (mx - mn) / amax;
            worst = worst.max(sp);
            println!("{:>9.4} {:>13.5e} {:>13.5e} {:>13.5e} {:>9.4}", l, v[0], v[1], v[2], sp);
        }
        println!("worst spread at K = {}: {:.4}", k, worst);
    }
}

fn table3() {
    println!("TABLE 3: at kappa_peak (the peak of the symmetric walk over the 121-point kappa grid, parabolic refinement, n = {}): c_peak and c_peak/(Tr_peak/Tr0 - 1).", NPEAK);
    println!("{:>6} {:>5} {:>11} {:>9} {:>9} {:>13} {:>10} {:>5} {:>14}", "K", "p", "kappa_peak", "interior", "Tr_pk/Tr0", "c_peak", "c_err", "sign", "c/(peak-1)");
    for &k in KS.iter() {
        let s = source(k);
        for &p in PS.iter() {
            let (kp, rp, inter) = sym_peak(&s, p);
            let (c, ce, _) = c_at(&s, p, kp);
            println!("{:>6} {:>5} {:>11.4} {:>9} {:>9.5} {:>13.5e} {:>10.2e} {:>5} {:>14.5e}", k, p, kp, inter, rp, c, ce, sgn(c), c / (rp - 1.0));
        }
    }
}

/// Table 4 rows: (K, p, kappa_peak, c_peak, c_err, c(kappa=1), c_err, kappa_at_max, |c|max (signed), interior).
fn table4_rows() -> Vec<[f64; 10]> {
    let kg = kgrid();
    let lk: Vec<f64> = kg.iter().map(|x| x.ln()).collect();
    let mut rows = Vec::new();
    for &k in KS4.iter() {
        let s = source(k);
        for &p in PS4.iter() {
            let (kp, _, _) = sym_peak(&s, p);
            let (cp, ep, _) = c_at(&s, p, kp);
            let (c1, e1, _) = c_at(&s, p, 1.0);
            let sc = defect_coefficient_scan(&s, p, &kg, &FRAME_LADDER);
            let a: Vec<f64> = sc.iter().map(|t| t.0.abs()).collect();
            let (km, _, inter) = peak(&lk, &a);
            let (cm, _, _) = c_at(&s, p, km);
            rows.push([k, p, kp, cp, ep, c1, e1, km, cm, if inter { 1.0 } else { 0.0 }]);
        }
    }
    rows
}

fn table4() {
    println!("TABLE 4: washout range K = 8..46, p = 0.3 and 0.5: c at kappa_peak, c at kappa = 1, and max |c| over the 121-point kappa grid (1e-2..1e4, parabolic refinement of |c| in ln kappa; interior = 0 means the maximum sits on the grid edge).");
    println!("{:>5} {:>5} {:>10} {:>13} {:>9} {:>13} {:>9} {:>11} {:>13} {:>9}", "K", "p", "kappa_pk", "c(kap_pk)", "err", "c(kap=1)", "err", "kappa@max", "c@max", "interior");
    for r in table4_rows() {
        println!("{:>5} {:>5} {:>10.4} {:>13.5e} {:>9.1e} {:>13.5e} {:>9.1e} {:>11.4} {:>13.5e} {:>9}", r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9] == 1.0);
    }
}

fn table5() {
    let (eta, mpl, gs) = (6.1e-10, 1.2209e19, 106.75f64);
    let cc = 1.66 * gs.sqrt();
    println!("TABLE 5 (the fixed-count ladder's unit conversion: c alone, no efficiency and no factor 1/2, under two assumptions: that the observed baryon-to-photon ratio IS the order defect, and that one frame IS one Planck time. The frame's own walk, frames of fixed duration, gives the epoch in `const_tau epoch`: 1.25e16 to 1.85e16 GeV, conformance/baryo/overshoot1/CONST_TAU_WALK.md).");
    println!("constants: eta_obs = {:e}, M_Pl = {:e} GeV, g* = {}, H = 1.66 sqrt(g*) T^2 / M_Pl (coefficient {:.6})", eta, mpl, gs, cc);
    println!("n_obs = |c| / eta_obs;  T* = M_Pl sqrt(eta_obs/(|c| 1.66 sqrt(g*)));  H* = 1.66 sqrt(g*) T*^2/M_Pl.  c is each of the three table-4 columns.");
    println!("{:>5} {:>5} {:>9} {:>13} {:>13} {:>13} {:>13}", "K", "p", "which", "c", "n_obs", "T* (GeV)", "H* (GeV)");
    for r in table4_rows() {
        for (nm, c) in [("kap_pk", r[3]), ("kap=1", r[5]), ("max|c|", r[8])] {
            let n = c.abs() / eta;
            let t = mpl * (eta / (c.abs() * cc)).sqrt();
            let h = cc * t * t / mpl;
            println!("{:>5} {:>5} {:>9} {:>13.5e} {:>13.5e} {:>13.5e} {:>13.5e}", r[0], r[1], nm, c, n, t, h);
        }
    }
}

fn flip() {
    println!("FLIP: the CP source's sign reversed (g -> -g), n = 64, p = 0.3. Tr is the final trace of the walk.");
    println!("{:>5} {:>7} {:>13} {:>13} {:>13} {:>13} | {:>13} {:>13} {:>13} {:>13}", "K", "kappa", "Tr_RE", "Tr_ER", "Tr_sym", "D", "Tr_RE'", "Tr_ER'", "Tr_sym'", "D'");
    for &(k, kap) in [(10.0, 1.0), (30.0, 3.0), (100.0, 0.5)].iter() {
        let s = source(k);
        let mut f = source(k);
        for g in f.g.iter_mut() {
            *g = -*g;
        }
        let a = order_defect_with(&s, 0.3, kap, 64.0);
        let b = order_defect_with(&f, 0.3, kap, 64.0);
        println!("{:>5} {:>7} {:>13.5e} {:>13.5e} {:>13.5e} {:>13.5e} | {:>13.5e} {:>13.5e} {:>13.5e} {:>13.5e}", k, kap, a.0, a.1, a.2, a.3, b.0, b.1, b.2, b.3);
        println!("      numerator Tr_RE - Tr_ER: {:.5e} -> {:.5e}", a.0 - a.1, b.0 - b.1);
    }
}

fn main() {
    match std::env::args().nth(1).as_deref() {
        Some("1") => table1(),
        Some("2") => table2(),
        Some("3") => table3(),
        Some("4") => table4(),
        Some("5") => table5(),
        Some("flip") => flip(),
        _ => eprintln!("usage: frame_coeff 1|2|3|4|5|flip"),
    }
}
