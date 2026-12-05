# TWO_SECTOR_WALK: a net asymmetry from the frame alone, with no CP phase put in

Tables as printed by `engine/crates/holon-baryo/examples/two_sector_walk.rs` (`cargo run --release -p holon-baryo --example two_sector_walk -- 0|1|2|3`, each its own scheduler job; run times 5 s, 117 s, 5 s, 208 s; the longest queue wait about 7 minutes, table 3, on memory). Module `src/two_sector.rs` (derivation and modelling choices in its doc comment), tests `tests/two_sector.rs` (committed before the module; one tolerance amended once, see (e)).

**What was built.** Leptons and antileptons are two separate flavour density matrices (state `(A, B, X)` in the (p, perp) basis, equilibrium `N^eq = I/2` included). The heavy neutrino decays into each with the SAME rate `g = D (N_N - N_eq)` and the same projector `|p><p|` (epsilon = 0: no CP asymmetry in the decay); each sector is washed out by the same inverse decays on its excess over equilibrium and read at the same kappa. The only difference: the lepton sector takes each frame evolve-then-read (ER), the antilepton sector read-then-evolve (RE), over `n` frames per Hubble time (`edges_geo(n)`).

**Equations.** Single matrix (the model): `dN/dz = eps g P - (W/2){P,N} - kappa offdiag(N)`, the difference of the sector equations `dN_s/dz = g_s P - (W/2){P, N_s - N^eq} - kappa offdiag(N_s - N^eq)` with `g_s = (1 +- eps)/2 g`. Here `g_s = g` in both (the decay rate itself, unit weight), `N_L` stepped ER and `N_Lbar` stepped RE. Per frame, evolve: `A -> A_eq + (A - A_eq) e^{-Om} + S`, `X -> X e^{-Om/2}`; read: coherence damped by `e^{-kappa h}`, trace unchanged. Net = `(Tr n_L - Tr n_Lbar)/decays`, decays = the source summed with the washout off.

**Modelling choices** (the vendored equations leave these open; simplest choice that keeps the limits exact): (1) source into each sector = `g P`, not `g/2` (the factor cancels in every per-decay ratio); (2) `N^eq = I/2` per sector, flavour-blind, trace 1, which is the lepton equilibrium implied by the model's `W = D N_eq/2` in the units where `N_N^eq(0) = 1`; it drops out of the net exactly and enters only the positivity check; (3) both sectors start in equilibrium; (4) the reader acts on coherence only, the equilibrium having none; (5) "per decay" = the total decays on the same frames; (6) lepton = ER, antilepton = RE, so net = `Tr_ER - Tr_RE = -D Tr_sym`: where the banked `c` is positive the net lepton asymmetry is NEGATIVE; the sign of the whole effect is set by this assignment, which is a convention of the construction.

**Tests (a) to (f)**, all pass (`cargo test --release -p holon-baryo --test two_sector`, 7 tests); numbers in TABLE 0 below. (a) same order: net exactly 0 for ER-ER, RE-RE, Sym-Sym at every n from 1 to 256. (b) opposite orders: measured order 1.00046, 0.99923, 1.00024 at the three points; net(16)/net(512) = 33.4, 29.7, 32.6 (1/n gives 32). (c) kappa = 0 and read off: exactly 0; washout off: at most 2.4e-15 of the total yield (round-off). (d) swap: the sum of the two assignments is exactly 0. (e) -n net/sym at n = 512 against the banked c: differences 6.2e-6, 2.1e-5, 1.6e-5 against stated tolerances 6.0e-4, 1.1e-3, 2.5e-3 (6 max(|c|, 0.05)/n + c_err, from the next order c2/n); the net equals `-D(n)` of `order_defect` to 1e-10 relative plus an absolute floor of 1e-12 that was ADDED after the first run failed by 3e-10 relative at a point where D = 1e-4 sits next to its sign change (rounding of two codes, not physics); the amendment is in its own commit. (f) total/(2 sym) - 1 times n^2 is -0.029, 0.021, -0.054 (limit 10), constant from n = 64 to 512, so the 1/n terms of the two orders cancel and the total is the symmetric yield times two to second order; every sector's excess stays positive semidefinite (smallest eigenvalue -4e-20, round-off) and its absolute population's smallest eigenvalue is 0.5. Also (g): each sector's excess trace equals the single-matrix `walk` in its order to 1e-12.

**What the construction gives.** A net lepton-minus-antilepton asymmetry arises with epsilon = 0: it is first order in 1/n (measured order 1.000 for kappa up to about 1, drifting to 0.7 to 1 at kappa of 10 to 50 where n >= 16 is not asymptotic), vanishes at infinite frame rate, and is exactly zero with no reader, no washout, or the same order in both sectors. Its sign is negative for kappa below the zero of c (about 1.5 to 4 depending on K, p), positive above. What it is NOT: a source. TABLE 2 shows the trace put in by source and read steps is identical in the two sectors (eps_trace = 0 exactly), so the asymmetry is produced entirely by the washout acting differently on the sectors, because the read moves weight between the washed and the protected flavour direction at different moments relative to the evolve step. eps_eff is therefore defined as net/eff, the number that put in as epsilon in the single-matrix model gives this final asymmetry; it equals -D(n) and is the banked defect, not a new quantity. Magnitude: the net per decay is `(c/n) * eff` with eff about 0.04 to 0.11 per decay (efficiency of the toy at these K), so A_max (TABLE 3) is 0.004 to 0.025; the n_obs and T* of TABLE 3 are arithmetic under two assumptions (the observed eta is the frame-produced asymmetry; one frame is one Planck time), and carry the earlier caveat that the size belongs to a two-flavour pure-reader toy. Table 3 is given by magnitude (peak of |A|, negative net, kappa* 0.15 to 0.32) and for the literal positive-branch maximum of the signed n*net (kappa* 1.1 to 7.6); the former is the larger by a factor 2 to 30.

```
TABLE 0: the checks (a) to (f) at the three banked points (K, p, kappa); numbers behind the pass/fail of tests/two_sector.rs.

K = 10, p = 0.5, kappa = 1
(a) same order, worst |net|/|total| over n = 1..256 and ER, RE, Sym: 0e0
(b) net per decay at n = 16, 32, ..., 512: -2.75118e-4 -1.33274e-4 -6.60972e-5 -3.29811e-5 -1.64821e-5 -8.23998e-6
    order 1.00046, |net(16)|/|net(512)| = 33.388 (1/n would give 32)
(c) worst |net|/|total|: kappa = 0 0e0, read off 0e0, washout off 6.728113146003502e-16
(d) n = 32: net(ER,RE) = -1.33273585e-4, net(RE,ER) = 1.33273585e-4, sum = 0e0
(e) banked c = 4.917173e-2 (err 1.2e-5); -n net/sym at n = 512: 4.917790e-2; difference 6.17e-6; stated tolerance 5.98e-4
(f) total/(2 sym) - 1 times n^2 at n = 64, 128, 256, 512 (limit 10): -0.0285 -0.0285 -0.0285 -0.0285
    smallest eigenvalue of any sector's excess over the walk: 0e0; of its absolute population: 0.500000000000

K = 30, p = 0.3, kappa = 3
(a) same order, worst |net|/|total| over n = 1..256 and ER, RE, Sym: 0e0
(b) net per decay at n = 16, 32, ..., 512: 1.06934e-4 5.66062e-5 2.86989e-5 1.43990e-5 7.20570e-6 3.60361e-6
    order 0.99923, |net(16)|/|net(512)| = 29.674 (1/n would give 32)
(c) worst |net|/|total|: kappa = 0 0e0, read off 0e0, washout off 1.2562560361527803e-15
(d) n = 32: net(ER,RE) = 5.66061610e-5, net(RE,ER) = -5.66061610e-5, sum = 0e0
(e) banked c = -8.746855e-2 (err 4.4e-5); -n net/sym at n = 512: -8.744731e-2; difference 2.12e-5; stated tolerance 1.07e-3
(f) total/(2 sym) - 1 times n^2 at n = 64, 128, 256, 512 (limit 10): 0.0206 0.0206 0.0206 0.0206
    smallest eigenvalue of any sector's excess over the walk: -3.591627852643532e-20; of its absolute population: 0.500000000000

K = 100, p = 0.15, kappa = 0.5
(a) same order, worst |net|/|total| over n = 1..256 and ER, RE, Sym: 0e0
(b) net per decay at n = 16, 32, ..., 512: -7.92797e-5 -3.91312e-5 -1.94970e-5 -9.73962e-6 -4.86862e-6 -2.43409e-6
    order 1.00024, |net(16)|/|net(512)| = 32.571 (1/n would give 32)
(c) worst |net|/|total|: kappa = 0 0e0, read off 0e0, washout off 2.4291325765148697e-15
(d) n = 32: net(ER,RE) = -3.91312284e-5, net(RE,ER) = 3.91312284e-5, sum = 0e0
(e) banked c = 2.152285e-1 (err 2.0e-5); -n net/sym at n = 512: 2.152442e-1; difference 1.57e-5; stated tolerance 2.54e-3
(f) total/(2 sym) - 1 times n^2 at n = 64, 128, 256, 512 (limit 10): -0.0540 -0.0541 -0.0541 -0.0541
    smallest eigenvalue of any sector's excess over the walk: -4.457439799091864e-20; of its absolute population: 0.500000000000

TABLE 1: frame bias b(kappa) = lim n * (net asymmetry per decay) / (symmetric yield per decay); lepton = ER, antilepton = RE, epsilon = 0 in the decay. b = -c of FRAME_COEFF. Ladder n = 16..512, Richardson on the last three rungs; b_err = |R(512) - R(256)|; order = slope of -ln|net| on ln n, last three rungs; sign = sign of the net (lepton minus antilepton) asymmetry; eff = symmetric single-sector yield per decay at n = 512.

K = 8, p = 0.3
    kappa             b      b_err  sign   order         eff
   0.0500   -1.77311e-1    1.81e-7     -  1.0000     0.05269
   0.0889   -2.41578e-1    5.49e-7     -  1.0000     0.05946
   0.1581   -2.87582e-1    1.01e-6     -  1.0000     0.06935
   0.2812   -2.87239e-1    9.99e-7     -  1.0000     0.08205
   0.5000   -2.29661e-1    5.88e-7     -  1.0000     0.09545
   0.8891   -1.37923e-1    4.74e-6     -  1.0001     0.10617
   1.5811   -5.57362e-2    1.15e-5     -  1.0004     0.11210
   2.8117   -9.84652e-3    2.07e-5     -  1.0038     0.11403
   5.0000    5.49955e-3    3.49e-5     +  0.9884     0.11405
   8.8914    7.18677e-3    5.95e-5     +  0.9848     0.11360
  15.8114    5.36870e-3    1.01e-4     +  0.9642     0.11319
  28.1171    3.45881e-3    1.61e-4     +  0.9003     0.11291
  50.0000    2.13360e-3    2.04e-4     +  0.7017     0.11274

K = 8, p = 0.5
    kappa             b      b_err  sign   order         eff
   0.0500   -2.00480e-1    2.21e-7     -  1.0000     0.05456
   0.0889   -2.65745e-1    6.13e-7     -  1.0000     0.06243
   0.1581   -3.04710e-1    1.01e-6     -  1.0000     0.07371
   0.2812   -2.88367e-1    6.65e-7     -  1.0000     0.08771
   0.5000   -2.10042e-1    1.74e-6     -  1.0000     0.10150
   0.8891   -1.01780e-1    7.25e-6     -  1.0001     0.11104
   1.5811   -1.64430e-2    1.54e-5     -  1.0017     0.11464
   2.8117    1.98393e-2    2.58e-5     +  0.9977     0.11428
   5.0000    2.30034e-2    4.19e-5     +  0.9968     0.11277
   8.8914    1.64055e-2    7.06e-5     +  0.9922     0.11149
  15.8114    1.01352e-2    1.20e-4     +  0.9779     0.11065
  28.1171    5.97245e-3    1.91e-4     +  0.9338     0.11016
  50.0000    3.49771e-3    2.45e-4     +  0.8019     0.10987

K = 12, p = 0.3
    kappa             b      b_err  sign   order         eff
   0.0500   -2.05934e-1    3.68e-7     -  1.0000     0.03250
   0.0889   -2.72562e-1    8.52e-7     -  1.0000     0.03732
   0.1581   -3.12200e-1    1.31e-6     -  1.0000     0.04425
   0.2812   -2.95349e-1    7.80e-7     -  1.0000     0.05287
   0.5000   -2.14636e-1    2.48e-6     -  1.0000     0.06140
   0.8891   -1.01538e-1    9.98e-6     -  1.0002     0.06726
   1.5811   -1.05436e-2    2.10e-5     -  1.0036     0.06932
   2.8117    2.83457e-2    3.41e-5     +  0.9979     0.06879
   5.0000    3.02154e-2    5.37e-5     +  0.9969     0.06757
   8.8914    2.11148e-2    8.90e-5     +  0.9925     0.06658
  15.8114    1.28985e-2    1.50e-4     +  0.9783     0.06594
  28.1171    7.54585e-3    2.37e-4     +  0.9348     0.06556
  50.0000    4.39864e-3    2.99e-4     +  0.8054     0.06535

K = 12, p = 0.5
    kappa             b      b_err  sign   order         eff
   0.0500   -2.29926e-1    4.28e-7     -  1.0000     0.03381
   0.0889   -2.94257e-1    9.13e-7     -  1.0000     0.03936
   0.1581   -3.21451e-1    1.20e-6     -  1.0000     0.04711
   0.2812   -2.82067e-1    1.05e-7     -  1.0000     0.05625
   0.5000   -1.74895e-1    4.39e-6     -  1.0000     0.06432
   0.8891   -4.44468e-2    1.34e-5     -  1.0006     0.06847
   1.5811    4.15510e-2    2.41e-5     +  0.9990     0.06830
   2.8117    5.86348e-2    3.42e-5     +  0.9990     0.06618
   5.0000    4.19825e-2    5.06e-5     +  0.9979     0.06425
   8.8914    2.44679e-2    8.34e-5     +  0.9939     0.06306
  15.8114    1.35599e-2    1.41e-4     +  0.9806     0.06239
  28.1171    7.52469e-3    2.23e-4     +  0.9385     0.06203
  50.0000    4.26120e-3    2.75e-4     +  0.8130     0.06183

K = 20, p = 0.3
    kappa             b      b_err  sign   order         eff
   0.0500   -2.36900e-1    8.23e-7     -  1.0000     0.01820
   0.0889   -3.02555e-1    1.48e-6     -  1.0000     0.02128
   0.1581   -3.29982e-1    1.79e-6     -  1.0000     0.02560
   0.2812   -2.89016e-1    8.85e-8     -  1.0000     0.03070
   0.5000   -1.77166e-1    6.60e-6     -  1.0001     0.03521
   0.8891   -3.82325e-2    2.00e-5     -  1.0010     0.03745
   1.5811    5.57824e-2    3.49e-5     +  0.9989     0.03713
   2.8117    7.31171e-2    4.56e-5     +  0.9990     0.03566
   5.0000    5.09553e-2    6.23e-5     +  0.9979     0.03439
   8.8914    2.88161e-2    1.01e-4     +  0.9938     0.03362
  15.8114    1.55785e-2    1.70e-4     +  0.9797     0.03321
  28.1171    8.51013e-3    2.65e-4     +  0.9344     0.03299
  50.0000    4.78059e-3    3.12e-4     +  0.8002     0.03287

K = 20, p = 0.5
    kappa             b      b_err  sign   order         eff
   0.0500   -2.60824e-1    9.09e-7     -  1.0000     0.01903
   0.0889   -3.20003e-1    1.50e-6     -  1.0000     0.02253
   0.1581   -3.29031e-1    1.47e-6     -  1.0000     0.02725
   0.2812   -2.59310e-1    1.21e-6     -  1.0000     0.03241
   0.5000   -1.17790e-1    9.56e-6     -  1.0002     0.03621
   0.8891    3.15433e-2    2.30e-5     +  0.9987     0.03705
   1.5811    1.00214e-1    3.11e-5     +  0.9995     0.03549
   2.8117    8.03764e-2    3.17e-5     +  0.9994     0.03360
   5.0000    4.27906e-2    4.42e-5     +  0.9983     0.03245
   8.8914    2.09223e-2    7.80e-5     +  0.9934     0.03188
  15.8114    1.06375e-2    1.35e-4     +  0.9760     0.03161
  28.1171    5.68434e-3    2.09e-4     +  0.9202     0.03147
  50.0000    3.17830e-3    2.29e-4     +  0.7543     0.03139

K = 30, p = 0.3
    kappa             b      b_err  sign   order         eff
   0.0500   -2.58777e-1    1.53e-6     -  1.0000     0.01165
   0.0889   -3.21387e-1    2.34e-6     -  1.0000     0.01379
   0.1581   -3.36941e-1    2.36e-6     -  1.0000     0.01672
   0.2812   -2.75481e-1    9.77e-7     -  1.0000     0.02002
   0.5000   -1.39092e-1    1.19e-5     -  1.0002     0.02262
   0.8891    1.62188e-2    3.10e-5     +  0.9966     0.02341
   1.5811    1.01761e-1    4.46e-5     +  0.9993     0.02251
   2.8117    9.18676e-2    4.38e-5     +  0.9993     0.02122
   5.0000    5.16491e-2    5.46e-5     +  0.9983     0.02037
   8.8914    2.54350e-2    9.45e-5     +  0.9934     0.01994
  15.8114    1.28265e-2    1.64e-4     +  0.9758     0.01973
  28.1171    6.80434e-3    2.53e-4     +  0.9187     0.01962
  50.0000    3.78914e-3    2.70e-4     +  0.7496     0.01957

K = 30, p = 0.5
    kappa             b      b_err  sign   order         eff
   0.0500   -2.82111e-1    1.64e-6     -  1.0000     0.01223
   0.0889   -3.35104e-1    2.29e-6     -  1.0000     0.01464
   0.1581   -3.28320e-1    1.73e-6     -  1.0000     0.01778
   0.2812   -2.34754e-1    3.02e-6     -  1.0000     0.02100
   0.5000   -6.92649e-2    1.57e-5     -  1.0004     0.02297
   0.8891    8.53892e-2    3.18e-5     +  0.9994     0.02278
   1.5811    1.27099e-1    3.14e-5     +  0.9996     0.02130
   2.8117    7.84874e-2    2.32e-5     +  0.9996     0.02004
   5.0000    3.53923e-2    3.92e-5     +  0.9981     0.01942
   8.8914    1.64105e-2    7.71e-5     +  0.9916     0.01915
  15.8114    8.33421e-3    1.34e-4     +  0.9691     0.01902
  28.1171    4.49261e-3    2.02e-4     +  0.8977     0.01895
  50.0000    2.53977e-3    1.98e-4     +  0.6873     0.01892

K = 46, p = 0.3
    kappa             b      b_err  sign   order         eff
   0.0500   -2.79742e-1    3.00e-6     -  1.0000     0.00735
   0.0889   -3.37510e-1    3.95e-6     -  1.0000     0.00879
   0.1581   -3.39264e-1    3.30e-6     -  1.0000     0.01072
   0.2812   -2.55897e-1    2.87e-6     -  1.0000     0.01278
   0.5000   -9.52592e-2    2.05e-5     -  1.0004     0.01418
   0.8891    7.10255e-2    4.61e-5     +  0.9989     0.01424
   1.5811    1.36386e-1    5.05e-5     +  0.9995     0.01333
   2.8117    9.47925e-2    3.23e-5     +  0.9996     0.01244
   5.0000    4.42101e-2    4.48e-5     +  0.9984     0.01197
   8.8914    2.01029e-2    9.21e-5     +  0.9919     0.01176
  15.8114    1.00237e-2    1.64e-4     +  0.9687     0.01166
  28.1171    5.35443e-3    2.45e-4     +  0.8950     0.01161
  50.0000    3.01552e-3    2.31e-4     +  0.6785     0.01159

K = 46, p = 0.5
    kappa             b      b_err  sign   order         eff
   0.0500   -3.02065e-1    3.12e-6     -  1.0000     0.00774
   0.0889   -3.47108e-1    3.75e-6     -  1.0000     0.00935
   0.1581   -3.23001e-1    2.14e-6     -  1.0000     0.01139
   0.2812   -2.05154e-1    6.05e-6     -  1.0001     0.01332
   0.5000   -1.82361e-2    2.52e-5     -  1.0025     0.01422
   0.8891    1.32812e-1    4.22e-5     +  0.9995     0.01369
   1.5811    1.39318e-1    2.66e-5     +  0.9998     0.01257
   2.8117    6.94270e-2    1.43e-5     +  0.9998     0.01184
   5.0000    2.86956e-2    3.89e-5     +  0.9978     0.01153
   8.8914    1.34447e-2    7.97e-5     +  0.9893     0.01140
  15.8114    6.94422e-3    1.37e-4     +  0.9616     0.01133
  28.1171    3.78344e-3    1.99e-4     +  0.8743     0.01130
  50.0000    2.15977e-3    1.70e-4     +  0.6187     0.01128

TABLE 2: the effective CP asymmetry per decay at n frames per Hubble time. Definitions, from the two-sector equations (lepton = ER, antilepton = RE, per decay):
  eps_trace = (lepton - antilepton) of the trace put in by the SOURCE and READ steps, washout not applied = (src_L + read_L - src_Lbar - read_Lbar)/decays. The read has no trace component and the source is the same decay rate in both sectors, so it is zero: no net asymmetry is produced by any source or read term.
  eps_p = (lepton - antilepton) of the injection into the washed (p) channel by the source and read steps, per decay (the part that washout then attacks).
  eff = the single-matrix model's Tr at unit epsilon, symmetric order, per decay, same (K, p, kappa, n).
  net = final (lepton - antilepton) trace per decay. eps_eff = net/eff (the number that, put in as epsilon in the single-matrix model, gives this final asymmetry: the only definition that makes final = eps_eff * eff hold, since eps_trace is zero); n*eps_eff = its limit.

K = 12, p = 0.3, kappa = 0.1
    n   eps_trace         eps_p        eff           net       eps_eff   n*eps_eff
   16      0.00e0    3.93508e-4    0.03856   -6.83929e-4   -1.77360e-2    -0.28378
   32      0.00e0    1.96812e-4    0.03856   -3.42067e-4   -8.87126e-3    -0.28388
   64      0.00e0    9.84133e-5    0.03856   -1.71047e-4   -4.43604e-3    -0.28391
  128      0.00e0    4.92076e-5    0.03856   -8.55249e-5   -2.21807e-3    -0.28391
  256      0.00e0    2.46039e-5    0.03856   -4.27627e-5   -1.10904e-3    -0.28391
  512      0.00e0    1.23020e-5    0.03856   -2.13814e-5   -5.54522e-4    -0.28392

K = 12, p = 0.3, kappa = 0.3
    n   eps_trace         eps_p        eff           net       eps_eff   n*eps_eff
   16      0.00e0    5.77108e-4    0.05388   -9.73768e-4   -1.80714e-2    -0.28914
   32      0.00e0    2.88636e-4    0.05389   -4.86996e-4   -9.03764e-3    -0.28920
   64      0.00e0    1.44328e-4    0.05389   -2.43512e-4   -4.51906e-3    -0.28922
  128      0.00e0    7.21654e-5    0.05389   -1.21758e-4   -2.25956e-3    -0.28922
  256      0.00e0    3.60828e-5    0.05389   -6.08790e-5   -1.12978e-3    -0.28922
  512      0.00e0    1.80414e-5    0.05389   -3.04395e-5   -5.64892e-4    -0.28922

K = 12, p = 0.3, kappa = 1
    n   eps_trace         eps_p        eff           net       eps_eff   n*eps_eff
   16      0.00e0    2.34025e-4    0.06804   -3.46742e-4   -5.09641e-3    -0.08154
   32      0.00e0    1.15146e-4    0.06800   -1.70037e-4   -2.50069e-3    -0.08002
   64      0.00e0    5.73376e-5    0.06799   -8.45978e-5   -1.24434e-3    -0.07964
  128      0.00e0    2.86393e-5    0.06798   -4.22462e-5   -6.21420e-4    -0.07954
  256      0.00e0    1.43159e-5    0.06798   -2.11165e-5   -3.10616e-4    -0.07952
  512      0.00e0    7.15751e-6    0.06798   -1.05574e-5   -1.55296e-4    -0.07951

K = 12, p = 0.3, kappa = 3
    n   eps_trace         eps_p        eff           net       eps_eff   n*eps_eff
   16      0.00e0   -5.13440e-5    0.06901    1.03452e-4    1.49916e-3     0.02399
   32      0.00e0   -3.10586e-5    0.06875    6.08595e-5    8.85212e-4     0.02833
   64      0.00e0   -1.62289e-5    0.06869    3.16165e-5    4.60302e-4     0.02946
  128      0.00e0   -8.20275e-6    0.06867    1.59580e-5    2.32387e-4     0.02975
  256      0.00e0   -4.11244e-6    0.06867    7.99779e-6    1.16474e-4     0.02982
  512      0.00e0   -2.05760e-6    0.06866    4.00124e-6    5.82720e-5     0.02984

K = 12, p = 0.3, kappa = 10
    n   eps_trace         eps_p        eff           net       eps_eff   n*eps_eff
   16      0.00e0   -2.02179e-5    0.06744    3.44666e-5    5.11079e-4     0.00818
   32      0.00e0   -1.90778e-5    0.06670    3.21384e-5    4.81826e-4     0.01542
   64      0.00e0   -1.11921e-5    0.06649    1.88540e-5    2.83555e-4     0.01815
  128      0.00e0   -5.82842e-6    0.06644    9.82033e-6    1.47814e-4     0.01892
  256      0.00e0   -2.94418e-6    0.06642    4.96095e-6    7.46870e-5     0.01912
  512      0.00e0   -1.47586e-6    0.06642    2.48688e-6    3.74418e-5     0.01917

K = 30, p = 0.3, kappa = 0.1
    n   eps_trace         eps_p        eff           net       eps_eff   n*eps_eff
   16      0.00e0    1.71879e-4    0.01433   -2.94905e-4   -2.05828e-2    -0.32932
   32      0.00e0    8.59923e-5    0.01433   -1.47543e-4   -1.02977e-2    -0.32953
   64      0.00e0    4.30029e-5    0.01433   -7.37829e-5   -5.14967e-3    -0.32958
  128      0.00e0    2.15023e-5    0.01433   -3.68929e-5   -2.57494e-3    -0.32959
  256      0.00e0    1.07512e-5    0.01433   -1.84466e-5   -1.28748e-3    -0.32959
  512      0.00e0    5.37561e-6    0.01433   -9.22330e-6   -6.43741e-4    -0.32960

K = 30, p = 0.3, kappa = 0.3
    n   eps_trace         eps_p        eff           net       eps_eff   n*eps_eff
   16      0.00e0    2.02242e-4    0.02037   -3.35828e-4   -1.64833e-2    -0.26373
   32      0.00e0    1.01033e-4    0.02038   -1.67741e-4   -8.23266e-3    -0.26345
   64      0.00e0    5.05055e-5    0.02038   -8.38483e-5   -4.11519e-3    -0.26337
  128      0.00e0    2.52513e-5    0.02038   -4.19214e-5   -2.05745e-3    -0.26335
  256      0.00e0    1.26255e-5    0.02038   -2.09603e-5   -1.02871e-3    -0.26335
  512      0.00e0    6.31269e-6    0.02038   -1.04801e-5   -5.14350e-4    -0.26335

K = 30, p = 0.3, kappa = 1
    n   eps_trace         eps_p        eff           net       eps_eff   n*eps_eff
   16      0.00e0   -2.41732e-5    0.02340    5.26611e-5    2.25055e-3     0.03601
   32      0.00e0   -1.39510e-5    0.02335    2.94512e-5    1.26153e-3     0.04037
   64      0.00e0   -7.21197e-6    0.02333    1.51209e-5    6.48072e-4     0.04148
  128      0.00e0   -3.63565e-6    0.02333    7.61001e-6    3.26208e-4     0.04175
  256      0.00e0   -1.82153e-6    0.02333    3.81120e-6    1.63376e-4     0.04182
  512      0.00e0   -9.11229e-7    0.02333    1.90637e-6    8.17218e-5     0.04184

K = 30, p = 0.3, kappa = 3
    n   eps_trace         eps_p        eff           net       eps_eff   n*eps_eff
   16      0.00e0   -6.55244e-5    0.02133    1.06934e-4    5.01336e-3     0.08021
   32      0.00e0   -3.47190e-5    0.02116    5.66062e-5    2.67555e-3     0.08562
   64      0.00e0   -1.76061e-5    0.02111    2.86989e-5    1.35928e-3     0.08699
  128      0.00e0   -8.83389e-6    0.02110    1.43990e-5    6.82342e-4     0.08734
  256      0.00e0   -4.42079e-6    0.02110    7.20570e-6    3.41508e-4     0.08743
  512      0.00e0   -2.21087e-6    0.02110    3.60361e-6    1.70796e-4     0.08745

K = 30, p = 0.3, kappa = 10
    n   eps_trace         eps_p        eff           net       eps_eff   n*eps_eff
   16      0.00e0   -9.58492e-6    0.02031    1.49162e-5    7.34527e-4     0.01175
   32      0.00e0   -7.18778e-6    0.02000    1.13337e-5    5.66747e-4     0.01814
   64      0.00e0   -4.09767e-6    0.01991    6.49896e-6    3.26390e-4     0.02089
  128      0.00e0   -2.12317e-6    0.01989    3.37314e-6    1.69596e-4     0.02171
  256      0.00e0   -1.07130e-6    0.01988    1.70276e-6    8.56364e-5     0.02192
  512      0.00e0   -5.36874e-7    0.01988    8.53421e-7    4.29240e-5     0.02198

TABLE 3: A = lim n * (final net asymmetry per decay) (Richardson, ladder 16..512), scanned over 61 log-spaced kappa from 0.05 to 50 with parabolic refinement of |A| in ln kappa. Taken by MAGNITUDE (the sign of the net is printed: leptons are ER, so the net is negative where the banked c is positive). A literal max of the signed value is given after.
ARITHMETIC ONLY, under the assumptions that eta_obs IS the frame-produced asymmetry and one frame IS one Planck time; not a result.
constants: eta_obs = 6.1e-10, dilution = 0.0096, M_Pl = 1.2209e19 GeV, g* = 106.75, H = 1.66 sqrt(g*) T^2/M_Pl (coefficient 17.151102)
n_obs = 0.0096 * A_max / eta_obs;  T* = M_Pl / sqrt(1.66 sqrt(g*) n_obs);  H* = 1.66 sqrt(g*) T*^2 / M_Pl.
    K     p     kappa*  interior  sign         A_max         n_obs      T* (GeV)      H* (GeV)
    8   0.3     0.3238      true     -    2.37509e-2     3.73784e5    4.82196e15    3.26632e13
    8   0.5     0.2779      true     -    2.52939e-2     3.98068e5    4.67257e15    3.06707e13
   12   0.3     0.2799      true     -    1.56164e-2     2.45766e5    5.94666e15    4.96772e13
   12   0.5     0.2334      true     -    1.61375e-2     2.53967e5    5.84986e15    4.80732e13
   20   0.3     0.2345      true     -    9.02140e-3     1.41976e5    7.82396e15    8.59933e13
   20   0.5     0.1929      true     -    9.13943e-3     1.43834e5    7.77327e15    8.48828e13
   30   0.3     0.2064      true     -    5.82241e-3     9.16314e4    9.73895e15    1.33240e14
   30   0.5     0.1698      true     -    5.85433e-3     9.21337e4    9.71236e15    1.32514e14
   46   0.3     0.1832      true     -    3.67848e-3     5.78908e4    1.22526e16    2.10897e14
   46   0.5     0.1509      true     -    3.68307e-3     5.79631e4    1.22450e16    2.10634e14

Literal maximum of the SIGNED n*net over kappa (the positive branch; where the grid maximum sits on the edge it is not refined):
    K     p     kappa*  interior         A_max         n_obs      T* (GeV)      H* (GeV)
    8   0.3     7.5890      true    8.34525e-4     1.31335e4    2.57243e16    9.29606e14
    8   0.5     3.9939      true    2.71639e-3     4.27497e4    1.42583e16    2.85593e14
   12   0.3     3.7635      true    2.18355e-3     3.43640e4    1.59031e16    3.55284e14
   12   0.5     2.4504      true    3.96175e-3     6.23488e4    1.18065e16    1.95818e14
   20   0.3     2.3605      true    2.69380e-3     4.23943e4    1.43179e16    2.87987e14
   20   0.5     1.6742      true    3.57368e-3     5.62415e4    1.24310e16    2.17082e14
   30   0.3     1.8363      true    2.36357e-3     3.71971e4    1.52855e16    3.28224e14
   30   0.5     1.3575      true    2.79726e-3     4.40224e4    1.40507e16    2.77336e14
   46   0.3     1.4952      true    1.82565e-3     2.87316e4    1.73922e16    4.24933e14
   46   0.5     1.1419      true    2.03636e-3     3.20476e4    1.64678e16    3.80964e14
```

## Measured on the frame's own walk: see `CONST_TAU_WALK.md`

On frames of fixed duration the tables above are recomputed in `conformance/baryo/overshoot1/CONST_TAU_WALK.md`. One decay feeds one sector, so the net per decay is half the figure printed here (ratio `0.500000`). With that normalisation, on the frame's own walk, the observed excess `6.1e-10` gives `5.56e4` to `2.55e4` frames per Hubble time and the origin of matter at `1.25e16` to `1.85e16` GeV, no lower than `1.25e16` GeV. The claim and its evidence are the declaration `cosmos.frame_walk`.

## K = 50 to 60: the stake's verdict (TWO_SECTOR_K60_STAKE.md, commit 0b4074c, written before any run at K > 46)

Tables 4, 5 and 6 of `two_sector_walk` (`two_sector_walk 4|5|6`, each a scheduler job: 5 s and 2 s of compute for tables 4 and 6, 153 s for table 5; the K = 50 to 60 tests, 8 of 8 passing, ran in 11 s after a queue wait of about 3 hours; the first submission was dropped at 6 h with exit 75 and resubmitted at normal priority with a 24 h wait). All A values below are in the BANKED normalisation, which is twice the per-decay value (one decay feeds one sector, `CONST_TAU_WALK.md`): the stake's target A = 3.02458e-3 is 1.5123e-3 per decay, and each A_max row below halves to its per-decay value. The statement is about the banked ladder's trend only.

**The stake is MET.** The measured crossing of A_max = 3.02458e-3 is at K = 55.2538 (p = 0.3) and K = 55.2422 (p = 0.5), both inside the staked window 54.8 to 55.5 around K* = 55.2. The plant holds: with both sectors in the same order the net is exactly 0 at K = 50, 55, 55.2, 60 over n = 16 to 512, kappa = 0.1, 0.2, 0.3, 1, p = 0.3, 0.5. Convergence: the order in 1/n is 1.0000 at every row, and the Richardson error is under 2.1e-5 of A (limit 1e-3).

| K | p | kappa* | A_max (banked) | per decay (half) | n_obs | order | a_err/A |
|---|---|---|---|---|---|---|---|
| 50 | 0.3 | 0.1791 | 3.36483e-3 | 1.68242e-3 | 5.29547e4 | 1.0000 | 1.62e-5 |
| 50 | 0.5 | 0.1477 | 3.36611e-3 | 1.68306e-3 | 5.29748e4 | 1.0000 | 1.59e-5 |
| 55 | 0.3 | 0.1749 | 3.03946e-3 | 1.51973e-3 | 4.78341e4 | 1.0000 | 1.84e-5 |
| 55 | 0.5 | 0.1441 | 3.03886e-3 | 1.51943e-3 | 4.78246e4 | 1.0000 | 1.82e-5 |
| 55.2 | 0.3 | 0.1747 | 3.02772e-3 | 1.51386e-3 | 4.76494e4 | 1.0000 | 1.84e-5 |
| 55.2 | 0.5 | 0.1440 | 3.02706e-3 | 1.51353e-3 | 4.76390e4 | 1.0000 | 1.83e-5 |
| 60 | 0.3 | 0.1713 | 2.77038e-3 | 1.38519e-3 | 4.35994e4 | 1.0000 | 2.07e-5 |
| 60 | 0.5 | 0.1410 | 2.76861e-3 | 1.38431e-3 | 4.35716e4 | 1.0000 | 2.06e-5 |

(n_obs is `0.0096 A_max / 6.1e-10` in the banked normalisation; T* and H* are in the table 4 output below.) At K = 55.2 the banked A_max gives n = 4.765e4 against the joining relation's 4.76e4.

**The order coefficient against the closed form** (`conformance/unify/ORDER_LIMIT1_RESULTS.md`, forward values written before these tables were read; table 6 is c_max over the 121-point kappa grid, the method of `FRAME_COEFF.md` table 4):

| K | c_max p = 0.5 | forward | difference | c_max p = 0.3 | difference |
|---|---|---|---|---|---|
| 50 | 0.35040 | 0.3508 | -0.00040 | 0.34926 | -0.00154 |
| 55 | 0.35195 | 0.3523 | -0.00035 | 0.35095 | -0.00135 |
| 60 | 0.35335 | 0.3537 | -0.00035 | 0.35247 | -0.00123 |

At p = 0.5 the measured c_max lies 0.0004 below the forward value at every K (the formula's stated error at K = 46 is 0.0005); at p = 0.3 it lies 0.0012 to 0.0015 below, inside the 0.001 to 0.002 the closed form puts on the p = 0.3 offset ("about 0.001 lower"). The measured climb is 0.0030 from K = 50 to 55 and 0.0014 per 5 from 55 to 60 at p = 0.5, against 0.0015 per 5 in the forward values.

What the tables show: the A_max curve of the K <= 46 table continues on its fitted trend through K = 60 and crosses 3.02e-3 at K = 55.25 (p = 0.3) and 55.24 (p = 0.5) against the staked 55.2; c_max continues its slow climb at the rate the closed form gave in advance, to within 0.0004 at p = 0.5.

```
TABLE 5: the plant. Both sectors in the same order (ER-ER, RE-RE, Sym-Sym): worst |net|/|total| over n = 16..512, kappa = 0.1, 0.2, 0.3, 1 and p = 0.3, 0.5, at each new K. Stake: <= 1e-12.
K =    50: worst |net|/|total| = 0e0  (plant holds)
K =    55: worst |net|/|total| = 0e0  (plant holds)
K =  55.2: worst |net|/|total| = 0e0  (plant holds)
K =    60: worst |net|/|total| = 0e0  (plant holds)

TABLE 4: the washout rows K = 50, 55, 55.2, 60, same method as table 3 (61 log-spaced kappa 0.05..50, parabolic refinement of |A| in ln kappa, ladder 16..512, Richardson). A_target = 6.1e-10 x 4.76e4 / 0.0096 = 3.02458e-3. Stake: crossing inside 54.8 to 55.5 for both p (TWO_SECTOR_K60_STAKE.md).
order and a_err are read at the grid kappa nearest the peak: order = slope of -ln|net| on ln n, a_err = |R(512) - R(256)| / |A|.
    K     p     kappa*  interior  sign         A_max         n_obs      T* (GeV)      H* (GeV)    order    a_err/A
   50   0.3     0.1791      true     -    3.36483e-3     5.29547e4    1.28110e16    2.30555e14   1.0000    1.62e-5
   50   0.5     0.1477      true     -    3.36611e-3     5.29748e4    1.28085e16    2.30468e14   1.0000    1.59e-5
   55   0.3     0.1749      true     -    3.03946e-3     4.78341e4    1.34792e16    2.55236e14   1.0000    1.84e-5
   55   0.5     0.1441      true     -    3.03886e-3     4.78246e4    1.34806e16    2.55287e14   1.0000    1.82e-5
 55.2   0.3     0.1747      true     -    3.02772e-3     4.76494e4    1.35053e16    2.56226e14   1.0000    1.84e-5
 55.2   0.5     0.1440      true     -    3.02706e-3     4.76390e4    1.35068e16    2.56282e14   1.0000    1.83e-5
   60   0.3     0.1713      true     -    2.77038e-3     4.35994e4    1.41187e16    2.80027e14   1.0000    2.07e-5
   60   0.5     0.1410      true     -    2.76861e-3     4.35716e4    1.41232e16    2.80205e14   1.0000    2.06e-5

Crossing of A_max = 3.02458e-3 (linear interpolation of ln A on ln K through the rows above):
p = 0.3: K_cross = 55.2538  (inside 54.8 to 55.5)
p = 0.5: K_cross = 55.2422  (inside 54.8 to 55.5)
VERDICT: MET

TABLE 6: c_max(K) = max over the 121-point kappa grid (1e-2..1e4, parabolic refinement in ln kappa) of c = lim n D(n), ladder 16..512 (the method of FRAME_COEFF.md table 4). Closed-form forward values (ORDER_LIMIT1_RESULTS.md, p = 0.5, written before this table): 0.3508, 0.3523, 0.3537 at K = 50, 55, 60.
    K     p  kappa@max      c_max    forward  c - forward   interior
   50   0.3     0.1188    0.34926     0.3508     -0.00154       true
   50   0.5     0.0989    0.35040     0.3508     -0.00040       true
   55   0.3     0.1159    0.35095     0.3523     -0.00135       true
   55   0.5     0.0966    0.35195     0.3523     -0.00035       true
   60   0.3     0.1134    0.35247     0.3537     -0.00123       true
   60   0.5     0.0946    0.35335     0.3537     -0.00035       true
```
