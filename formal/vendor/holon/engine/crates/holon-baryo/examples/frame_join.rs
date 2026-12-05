//! FRAME-JOIN-1: the walk's n* at the physical reader, joined to the final horizon and the lightest neutrino. Stake `conformance/omega/FRAME_JOIN1_STAKE.md`.
//! Measured in the two-flavour leptogenesis model's walk (the model's size is not transferred to the universe). K is at most 46 in every row (K above 46 is reserved by another stake).
use holon_baryo::two_sector::*;
use holon_baryo::walk::*;
use holon_closure::frame::*;

const ETA_OBS: f64 = 6.1e-10;
const V: f64 = 174.0;
const SIN2B: f64 = 0.9996;
const LADDER: [f64; 3] = [32.0, 64.0, 128.0];
const BAND: (f64, f64) = (0.5, 2.0);

struct Row {
    label: &'static str,
    k: f64,
    y: f64,
    c: f64,
    g: f64,
    d: f64,
    /// the joining constant's `g*` (the stake's primary: the same as `g`)
    g_join: f64,
    v: f64,
    plant_double: bool,
}

fn hh(g: f64) -> f64 {
    1.66 * g.sqrt()
}

struct Solved {
    n: f64,
    kappa: f64,
    a_direct: f64,
    n_direct: f64,
}

fn solve(row: &Row, p: f64, grid_lnk: &[f64], grid_a: &[f64], l: &TauLadder) -> Vec<Solved> {
    let h = hh(row.g);
    let scale = if row.plant_double { 2.0 } else { 1.0 };
    let n_of_a = |a: f64| scale * row.d / ETA_OBS * a.abs();
    let a_at = |kap: f64| -> f64 {
        let t = kap.ln();
        let (lo, hi) = (grid_lnk[0], grid_lnk[grid_lnk.len() - 1]);
        if t < lo {
            grid_a[0] * kap / grid_lnk[0].exp()
        } else if t > hi {
            grid_a[grid_a.len() - 1] * grid_lnk[grid_lnk.len() - 1].exp() / kap
        } else {
            interp_cubic(grid_lnk, grid_a, t)
        }
    };
    let rhs = |n: f64| n_of_a(a_at(kappa_of_n(row.c, row.y, h, n)));
    fixed_points(&rhs, 1.0, 1.0e9, 1200)
        .into_iter()
        .map(|n| {
            let kappa = kappa_of_n(row.c, row.y, h, n);
            let a_direct = l.a_phys(p, kappa, Order::ER, Order::RE);
            Solved { n, kappa, a_direct, n_direct: n_of_a(a_direct) }
        })
        .collect()
}

fn main() {
    let p = 0.5;
    let n_meas = Universe::new(67.4, 0.685).unwrap().n_final();
    let m_meas = lightest_mass_mev(n_meas).unwrap();
    let (d21, d3l_no, d3l_io) = (7.49e-5, 2.513e-3, 2.484e-3);
    println!("N_meas = {:.6e}  (frame module, H0 = 67.4, Omega_Lambda = 0.685); m_light(N_meas) = {:.5} meV", n_meas, m_meas);
    let k1 = washout_k(2.24, 228.75, SIN2B, 2.0, V).unwrap();
    let k2 = washout_k(8.94, 228.75, SIN2B, 2.0, V).unwrap();
    let k_sm = washout_k(2.24, 106.75, 1.0, 1.0, V).unwrap();
    println!("K from the frame's spectrum (SUSY m*): m1 -> {:.4}, m2 -> {:.4}, m3 -> {:.3} (not run, above 46); SM m* with m1 -> {:.4}", k1, k2, washout_k(50.18, 228.75, SIN2B, 2.0, V).unwrap(), k_sm);
    let susy = |label, k, y, c, plant_double| Row { label, k, y, c, g: 228.75, d: 8.92e-3, g_join: 228.75, v: V, plant_double };
    let rows = vec![
        susy("PRIMARY tan beta 50", k1, 0.535, 4.83e-3, false),
        susy("J1w tan beta 45", k1, 0.421, 4.83e-3, false),
        susy("J1w tan beta 55", k1, 0.732, 4.83e-3, false),
        susy("secondary m2 (K=11.4)", k2, 0.535, 4.83e-3, false),
        susy("secondary 2c", k1, 0.535, 9.66e-3, false),
        susy("P-2x self-consistent", k1, 0.535, 4.83e-3, true),
        Row { label: "secondary SM content, SM reader", k: k_sm, y: 0.0100, c: 4.83e-3, g: 106.75, d: 9.6e-3, g_join: 106.75, v: V, plant_double: false },
    ];
    let lnk: Vec<f64> = geomspace(1e-8, 2.0, 150).iter().map(|x| x.ln()).collect();
    let mut primary_ratio = f64::NAN;
    let mut primary_n = f64::NAN;
    for row in &rows {
        let s = source(row.k);
        let l = TauLadder::new(&s, &LADDER);
        let a: Vec<f64> = lnk.iter().map(|&t| l.a_phys(p, t.exp(), Order::ER, Order::RE)).collect();
        let (imax, amax) = a.iter().enumerate().fold((0, 0.0f64), |b, (i, &v)| if v.abs() > b.1 { (i, v.abs()) } else { b });
        let n_max = row.d / ETA_OBS * amax;
        let sols = solve(row, p, &lnk, &a, &l);
        println!("\n=== {} : K = {:.4}, y_tau = {}, c = {:e}, g* = {}, d = {:e}, h = {:.4}", row.label, row.k, row.y, row.c, row.g, row.d, hh(row.g));
        println!("    walk's full range (an UPPER bound on n*, maximum over kappa): kappa* = {:.4e}, |A_phys|max = {:.5e} (sign {}), n_max = {:.4e}, N_pred(n_max) = {:.4e}, ratio {:.4e}",
            lnk[imax].exp(), amax, if a[imax] > 0.0 { '+' } else { '-' }, n_max,
            final_horizon_from_epoch(n_max, row.g_join, row.v).unwrap(), final_horizon_from_epoch(n_max, row.g_join, row.v).unwrap() / n_meas);
        if sols.is_empty() {
            println!("    NO-ROOT: no fixed point n = (d/eta)|A(kappa(n))| in [1, 1e9]");
            continue;
        }
        for (i, so) in sols.iter().enumerate() {
            let tstar = epoch_temperature_gev(so.n, row.g).unwrap();
            let npred = final_horizon_from_epoch(so.n, row.g_join, row.v).unwrap();
            let r = npred / n_meas;
            let resid = (so.n_direct / so.n - 1.0).abs();
            let lam2 = (row.k * 0.0 + 2.24e-12 * tstar) / (V * V * SIN2B);
            println!("    root {}{}: n* = {:.5e}  kappa = {:.5e}  T* = M = {:.4e} GeV  A_phys(direct) = {:+.5e}  n_direct = {:.5e}  residual {:.2e}{}",
                i, if i + 1 == sols.len() { " (primary: largest)" } else { "" }, so.n, so.kappa, tstar, so.a_direct, so.n_direct, resid, if resid > 0.01 { "  *** NOT READ: residual above 1 %" } else { "" });
            println!("       N_pred = {:.5e}  r = N_pred/N_meas = {:.5}  m_light(N_pred) = {:.4} meV  lambda^2(m~ = 2.24 meV) = {:.3}  n* >= 30: {}", npred, r, lightest_mass_mev(npred).unwrap(), lam2, so.n >= 30.0);
            if i + 1 == sols.len() {
                if row.label.starts_with("PRIMARY") {
                    primary_ratio = r;
                    primary_n = so.n;
                }
                let verdict = |r: f64| if r < BAND.0 { "MISS-LOW" } else if r > BAND.1 { "MISS-HIGH" } else { "MET" };
                println!("       band [{}, {}]: {}", BAND.0, BAND.1, verdict(r));
                let rr = final_horizon_from_epoch(so.n, row.g_join, row.v).unwrap() / n_meas;
                let alt = 4.883e65 / so.n / n_meas;
                println!("       with the joining coefficient as printed (4.883e65, SM g*): r = {:.5}", alt);
                let _ = rr;
            }
        }
    }
    println!("\n=== PLANTS");
    if primary_n.is_finite() {
        let r246 = final_horizon_from_epoch(primary_n, 228.75, 246.0).unwrap() / n_meas;
        println!("P-v   v = 246: r = {:.5} (= primary / {:.4}); outside [0.5, 2]: {}", r246, primary_ratio / r246, r246 < BAND.0 || r246 > BAND.1);
    }
    {
        let s = source(k1);
        let l = TauLadder::new(&s, &LADDER);
        let a = l.a_phys(p, 0.05, Order::ER, Order::RE);
        let b = l.a_banked(p, 0.05, Order::ER, Order::RE);
        println!("P-2x  fixed kappa 0.05: A_banked/A_phys = {:.12} (n doubles, N_pred halves)", b / a);
        for o in [Order::ER, Order::RE, Order::Sym] {
            println!("P-same {:?},{:?}: A_phys = {:e}", o, o, l.a_phys(p, 0.05, o, o));
        }
        println!("      engine joining refuses n* = 0: {}", final_horizon_from_epoch(0.0, 228.75, V).is_err());
    }
    println!("\n=== J2");
    println!("(a) m_light(N_meas) = {:.5} meV in [2.235, 2.245]: {}", m_meas, m_meas >= 2.235 && m_meas <= 2.245);
    let bound = 64.2;
    let no = neutrino_sum_mev(2.24, d21, d3l_no, Ordering::Normal).unwrap();
    let io = neutrino_sum_mev(2.24, d21, d3l_io, Ordering::Inverted).unwrap();
    let ms = neutrino_masses_mev(2.24, d21, d3l_no, Ordering::Normal).unwrap();
    println!("(b) masses NO {:?} meV; S_NO = {:.3} meV < {} : {}; S_IO = {:.3} meV > {} : {}", ms, no, bound, no < bound, io, bound, io > bound);
    let pl = neutrino_sum_mev(20.0, d21, d3l_no, Ordering::Normal).unwrap();
    println!("P-J2  m_light = 20 meV: S_NO = {:.3} meV, below the bound: {} (must be false)", pl, pl < bound);
    println!("P-ident N = 4 N_meas: m_light = {:.5} meV (must be 1.120 +- 0.005)", lightest_mass_mev(4.0 * n_meas).unwrap());
    println!("J2 verdict: {}", if m_meas >= 2.235 && m_meas <= 2.245 && no < bound && io > bound { "MET" } else { "MISS" });
    println!("\nprimary: n* = {:.5e}, r = {:.5}", primary_n, primary_ratio);
}
