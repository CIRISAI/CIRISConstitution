# FRAME_COEFF: the order defect of the walk at a finite frame rate

Tables as printed by `engine/crates/holon-baryo/examples/frame_coeff.rs` (commit 2682db9; functions in `src/walk.rs`, tests in `tests/frame_coeff.rs`, all committed before the code that passes them). Run as `cargo run --release -p holon-baryo --example frame_coeff -- 1|2|3|4|5|flip`, each through the scheduler (wall: table 1 60 s, table 2 5 s, table 3 14 s, table 4 30 s, table 5 39 s, flip 43 s; queue waits were longer, the longest about 10 minutes).

**What D and c are.** The walk (`walk.rs`) alternates EVOLVE (source and washout act) and READ (flavour coherence damped by exp(-kappa dz)) over ticks of an edge rule; `edges_geo(n)` gives n ticks per e-fold of z, that is n frames per Hubble time. RE is read-then-evolve, ER is evolve-then-read, Sym the symmetric order. D(n) = (Tr_RE - Tr_ER)/Tr_sym. c = lim n D(n), from the ladder n = 16, 32, 64, 128, 256, 512 by Richardson on the last three rungs (D = c/n + c2/n^2: R = 2 f(n) - f(n/2), f = n D); c_err = |R(512) - R(256)|; order = least-squares slope of -ln|D| on ln n over the last three rungs. K is washout strength, p the flavour mix, kappa the reader's rate in expansion units, Tr0 the unread limit. The top rung was not extended to 1024 in the tables (the test checks that moving the ladder to 32..1024 changes c by less than c_err at three points).

**What is measured, and what is assumed.** Measured: a property of this two-flavour pure-reader toy's walk. The defect is first order in 1/n (measured order 1.0000 for kappa up to about 1; it drifts to 1.00 to 1.2 at kappa of 10 to 50, where n >= 16 is not yet asymptotic for so fast a reader, and c_err grows there). c changes sign with kappa. c at kappa_peak of the symmetric walk is about 1e-4, three orders below its maximum of about 0.3 (consistent with the defect being a read-timing shift, which acts like a kappa derivative of Tr and so vanishes at a stationary top; not proven here). The curves do not collapse onto one curve per K in lambda = 2 kappa p (1-p) beyond lambda of about 0.1: the spread across p at fixed lambda is 0.02 to 0.16 for lambda <= 0.12 and up to 1.8 (K = 10), 1.0 (K = 30), 1.1 (K = 100) near the sign change (table 2). Assumed, in table 5 only: (i) the observed baryon-to-photon ratio 6.1e-10 IS the order defect; (ii) one frame IS one Planck time. Table 5 is a unit conversion under those two assumptions, not a result; nothing here is a claim about nature. Caveat from the earlier study: the overshoot's size belongs to a two-flavour pure-reader toy; a fuller published calculation shows about a 4 % effect, so c's magnitude is not transferable.

**The CP source's sign.** Both one-sided orders are computed with the SAME sign of the CP source, so D is a difference between two orderings of one process, not a CP-odd quantity. The model is linear in the source: flipping the sign of g flips Tr_RE, Tr_ER and Tr_sym, hence flips the numerator Tr_RE - Tr_ER (odd), and leaves D = numerator/Tr_sym unchanged (even); c is even. See the FLIP table at the end. The magnitude |Tr_RE - Tr_ER| is therefore itself proportional to the asymmetry it would "explain"; a defect that is a fixed fraction (c/n) of the baryon asymmetry is not an independent source of it.

Washout off or reader off: D is zero to round-off at every n (tests b, c). With washout off the read step has zero trace component, so the trace is the summed source in any order.

```
TABLE 1: c(kappa) = lim n D(n), D = (Tr_RE - Tr_ER)/Tr_sym, ladder n = 16..512 (Richardson on the last three rungs); c_err = |R(512) - R(256)|; order = slope of -ln|D| on ln n, last three rungs; Tr_sym/Tr0 at n = 256.

K = 10, p = 0.15
    kappa             c      c_err  sign   order  Tr_sym/Tr0
   0.0500    1.33593e-1    1.61e-7     +  1.0000     1.16919
   0.0889    1.92285e-1    5.10e-7     +  1.0000     1.28381
   0.1581    2.46952e-1    1.10e-6     +  1.0000     1.45788
   0.2812    2.73569e-1    1.63e-6     +  1.0000     1.69677
   0.5000    2.54128e-1    1.32e-6     +  1.0000     1.97968
   0.8891    1.94262e-1    8.13e-7     +  1.0000     2.25553
   1.5811    1.21352e-1    5.25e-6     +  1.0001     2.46968
   2.8117    6.27628e-2    1.21e-5     +  1.0003     2.60123
   5.0000    2.81718e-2    2.23e-5     +  1.0014     2.66732
   8.8914    1.18372e-2    3.89e-5     +  1.0060     2.69652
  15.8114    4.99516e-3    6.60e-5     +  1.0240     2.70891
  28.1171    2.19479e-3    1.03e-4     +  1.0857     2.71435
  50.0000    9.94671e-4    1.22e-4     +  1.2370     2.71696

K = 10, p = 0.3
    kappa             c      c_err  sign   order  Tr_sym/Tr0
   0.0500    1.93649e-1    2.71e-7     +  1.0000     1.27296
   0.0889    2.59629e-1    7.01e-7     +  1.0000     1.45091
   0.1581    3.02571e-1    1.17e-6     +  1.0000     1.70893
   0.2812    2.93497e-1    9.06e-7     +  1.0000     2.03486
   0.5000    2.23428e-1    1.51e-6     +  1.0000     2.36743
   0.8891    1.19982e-1    7.36e-6     +  1.0001     2.61454
   1.5811    3.25066e-2    1.64e-5     +  1.0009     2.72691
   2.8117   -1.04570e-2    2.81e-5     -  0.9951     2.73839
   5.0000   -1.91575e-2    4.59e-5     -  0.9957     2.71229
   8.8914   -1.51820e-2    7.70e-5     -  0.9907     2.68509
  15.8114   -9.82364e-3    1.30e-4     -  0.9749     2.66611
  28.1171   -5.92711e-3    2.07e-4     -  0.9267     2.65454
  50.0000   -3.51895e-3    2.63e-4     -  0.7824     2.64797

K = 10, p = 0.5
    kappa             c      c_err  sign   order  Tr_sym/Tr0
   0.0500    2.17405e-1    3.22e-7     +  1.0000     1.32170
   0.0889    2.82597e-1    7.65e-7     +  1.0000     1.52742
   0.1581    3.15481e-1    1.12e-6     +  1.0000     1.81862
   0.2812    2.86677e-1    3.99e-7     +  1.0000     2.17012
   0.5000    1.92444e-1    3.07e-6     +  1.0000     2.49746
   0.8891    7.14315e-2    1.04e-5     +  1.0003     2.69399
   1.5811   -1.56422e-2    2.03e-5     -  0.9977     2.72998
   2.8117   -4.28080e-2    3.14e-5     -  0.9987     2.67764
   5.0000   -3.53891e-2    4.86e-5     -  0.9975     2.61604
   8.8914   -2.22941e-2    8.07e-5     -  0.9934     2.57330
  15.8114   -1.29197e-2    1.36e-4     -  0.9801     2.54805
  28.1171   -7.34933e-3    2.17e-4     -  0.9387     2.53389
  50.0000   -4.21721e-3    2.74e-4     -  0.8157     2.52616

K = 30, p = 0.15
    kappa             c      c_err  sign   order  Tr_sym/Tr0
   0.0500    1.90944e-1    1.18e-6     +  1.0000     1.26226
   0.0889    2.62688e-1    2.16e-6     +  1.0000     1.43845
   0.1581    3.18104e-1    3.25e-6     +  1.0000     1.70277
   0.2812    3.26553e-1    3.08e-6     +  1.0000     2.05588
   0.5000    2.69989e-1    1.75e-6     +  1.0000     2.44863
   0.8891    1.61299e-1    1.63e-5     +  1.0002     2.77686
   1.5811    4.45898e-2    4.33e-5     +  1.0018     2.94368
   2.8117   -3.06378e-2    7.80e-5     -  0.9954     2.94741
   5.0000   -5.03301e-2    1.18e-4     -  0.9957     2.87323
   8.8914   -4.00971e-2    1.81e-4     -  0.9917     2.79779
  15.8114   -2.55081e-2    2.92e-4     -  0.9783     2.74616
  28.1171   -1.50324e-2    4.54e-4     -  0.9368     2.71556
  50.0000   -8.74081e-3    5.59e-4     -  0.8147     2.69856

K = 30, p = 0.3
    kappa             c      c_err  sign   order  Tr_sym/Tr0
   0.0500    2.58777e-1    1.53e-6     +  1.0000     1.41562
   0.0889    3.21387e-1    2.34e-6     +  1.0000     1.67517
   0.1581    3.36941e-1    2.36e-6     +  1.0000     2.03100
   0.2812    2.75481e-1    9.77e-7     +  1.0000     2.43232
   0.5000    1.39092e-1    1.19e-5     +  1.0002     2.74818
   0.8891   -1.62188e-2    3.10e-5     -  0.9965     2.84361
   1.5811   -1.01761e-1    4.46e-5     -  0.9992     2.73501
   2.8117   -9.18676e-2    4.38e-5     -  0.9992     2.57810
   5.0000   -5.16491e-2    5.46e-5     -  0.9981     2.47429
   8.8914   -2.54350e-2    9.45e-5     -  0.9932     2.42214
  15.8114   -1.28265e-2    1.64e-4     -  0.9755     2.39688
  28.1171   -6.80434e-3    2.53e-4     -  0.9181     2.38419
  50.0000   -3.78914e-3    2.70e-4     -  0.7487     2.37771

K = 30, p = 0.5
    kappa             c      c_err  sign   order  Tr_sym/Tr0
   0.0500    2.82111e-1    1.64e-6     +  1.0000     1.48560
   0.0889    3.35104e-1    2.29e-6     +  1.0000     1.77786
   0.1581    3.28320e-1    1.73e-6     +  1.0000     2.15997
   0.2812    2.34754e-1    3.02e-6     +  1.0000     2.55100
   0.5000    6.92649e-2    1.57e-5     +  1.0004     2.79013
   0.8891   -8.53892e-2    3.18e-5     -  0.9993     2.76781
   1.5811   -1.27099e-1    3.14e-5     -  0.9996     2.58698
   2.8117   -7.84874e-2    2.32e-5     -  0.9995     2.43441
   5.0000   -3.53923e-2    3.92e-5     -  0.9980     2.35920
   8.8914   -1.64105e-2    7.71e-5     -  0.9914     2.32624
  15.8114   -8.33421e-3    1.34e-4     -  0.9688     2.31058
  28.1171   -4.49261e-3    2.02e-4     -  0.8972     2.30261
  50.0000   -2.53977e-3    1.98e-4     -  0.6865     2.29853

K = 100, p = 0.15
    kappa             c      c_err  sign   order  Tr_sym/Tr0
   0.0500    2.45353e-1    9.65e-6     +  1.0000     1.37135
   0.0889    3.19238e-1    1.27e-5     +  1.0000     1.61459
   0.1581    3.58686e-1    1.38e-5     +  1.0000     1.96748
   0.2812    3.29147e-1    7.40e-6     +  1.0000     2.40772
   0.5000    2.15229e-1    1.95e-5     +  1.0002     2.82711
   0.8891    4.29747e-2    8.26e-5     +  1.0036     3.04937
   1.5811   -1.06858e-1    1.57e-4     -  0.9974     2.98308
   2.8117   -1.43669e-1    1.48e-4     -  0.9983     2.75839
   5.0000   -9.02548e-2    8.82e-5     -  0.9985     2.57441
   8.8914   -4.13771e-2    1.35e-4     -  0.9944     2.48242
  15.8114   -1.91398e-2    2.70e-4     -  0.9732     2.44212
  28.1171   -9.74535e-3    4.20e-4     -  0.9012     2.42333
  50.0000   -5.35951e-3    3.99e-4     -  0.6880     2.41415

K = 100, p = 0.3
    kappa             c      c_err  sign   order  Tr_sym/Tr0
   0.0500    3.13139e-1    1.08e-5     +  1.0000     1.57955
   0.0889    3.58982e-1    1.16e-5     +  1.0000     1.92139
   0.1581    3.33850e-1    7.49e-6     +  1.0000     2.35547
   0.2812    2.11556e-1    9.76e-6     +  1.0001     2.76900
   0.5000    1.31668e-2    4.97e-5     +  1.0066     2.95983
   0.8891   -1.55094e-1    8.70e-5     -  0.9991     2.82662
   1.5811   -1.64488e-1    4.72e-5     -  0.9997     2.55682
   2.8117   -7.99386e-2    4.99e-6     -  1.0002     2.38279
   5.0000   -3.15098e-2    4.24e-5     -  0.9980     2.31291
   8.8914   -1.45009e-2    9.89e-5     -  0.9877     2.28438
  15.8114   -7.45039e-3    1.71e-4     -  0.9546     2.27076
  28.1171   -4.05710e-3    2.39e-4     -  0.8510     2.26383
  50.0000   -2.32436e-3    1.71e-4     -  0.5513     2.26034

K = 100, p = 0.5
    kappa             c      c_err  sign   order  Tr_sym/Tr0
   0.0500    3.32825e-1    1.09e-5     +  1.0000     1.67216
   0.0889    3.60840e-1    1.06e-5     +  1.0000     2.04806
   0.1581    3.04745e-1    4.14e-6     +  1.0000     2.49251
   0.2812    1.45850e-1    1.71e-5     +  1.0002     2.85090
   0.5000   -6.96173e-2    5.63e-5     -  0.9987     2.91419
   0.8891   -1.94156e-1    6.65e-5     -  0.9995     2.67799
   1.5811   -1.36294e-1    9.07e-6     -  1.0002     2.41959
   2.8117   -5.27935e-2    6.48e-6     -  1.0002     2.29756
   5.0000   -2.15986e-2    4.34e-5     -  0.9967     2.25270
   8.8914   -1.04920e-2    8.58e-5     -  0.9850     2.23310
  15.8114   -5.50710e-3    1.44e-4     -  0.9475     2.22338
  28.1171   -3.03335e-3    1.95e-4     -  0.8305     2.21837
  50.0000   -1.75309e-3    1.22e-4     -  0.4926     2.21585
```

```
TABLE 2: c against lambda = 2 kappa p (1-p), the 13-point curves of table 1 interpolated linearly in ln lambda onto 9 common lambda values (the overlap of the three p ranges). spread = (max - min over p)/max|c over p|.

K = 10  (lambda from 0.0250 to 12.7500)
   lambda     c(p=0.15)     c(p=0.30)     c(p=0.50)    spread
   0.0250    2.01563e-1    2.13633e-1    2.17405e-1    0.0729
   0.0545    2.60886e-1    2.87828e-1    2.94231e-1    0.1133
   0.1188    2.56514e-1    2.92765e-1    2.95100e-1    0.1308
   0.2590    1.77414e-1    1.85749e-1    1.85019e-1    0.0449
   0.5646    8.70854e-2    5.71727e-2    3.52837e-2    0.5948
   1.2308    3.02941e-2   -1.10818e-2   -3.65306e-2    1.8293
   2.6830    9.83638e-3   -1.74656e-2   -3.37823e-2    1.2912
   5.8488    3.18552e-3   -1.10058e-2   -1.78273e-2    1.1787
  12.7500    9.94671e-4   -5.60643e-3   -8.29473e-3    1.1199
worst spread at K = 10: 1.8293

K = 30  (lambda from 0.0250 to 12.7500)
   lambda     c(p=0.15)     c(p=0.30)     c(p=0.50)    spread
   0.0250    2.72093e-1    2.77740e-1    2.82111e-1    0.0355
   0.0545    3.22527e-1    3.31601e-1    3.32704e-1    0.0306
   0.1188    2.76930e-1    2.74056e-1    2.62116e-1    0.0535
   0.2590    1.34331e-1    8.25221e-2    5.97760e-2    0.5550
   0.5646    5.92241e-4   -7.76402e-2   -1.02705e-1    1.0058
   1.2308   -4.91219e-2   -8.89796e-2   -8.97204e-2    0.4525
   2.6830   -3.58308e-2   -4.04926e-2   -3.30630e-2    0.1835
   5.8488   -1.87386e-2   -1.56082e-2   -1.25622e-2    0.3296
  12.7500   -8.74081e-3   -6.40282e-3   -5.14460e-3    0.4114
worst spread at K = 30: 1.0058

K = 100  (lambda from 0.0250 to 12.7500)
   lambda     c(p=0.15)     c(p=0.30)     c(p=0.50)    spread
   0.0250    3.25933e-1    3.27024e-1    3.32825e-1    0.0207
   0.0545    3.43222e-1    3.42479e-1    3.40994e-1    0.0065
   0.1188    2.29208e-1    2.09482e-1    1.92316e-1    0.1610
   0.2590    8.35206e-3   -4.81202e-2   -7.72584e-2    1.1081
   0.5646   -1.28387e-1   -1.61839e-1   -1.70135e-1    0.2454
   1.2308   -9.35321e-2   -7.64610e-2   -7.20884e-2    0.2293
   2.6830   -3.48742e-2   -2.42710e-2   -2.02357e-2    0.4198
   5.8488   -1.30690e-2   -9.00589e-3   -8.11673e-3    0.3789
  12.7500   -5.35951e-3   -3.82636e-3   -3.45319e-3    0.3557
worst spread at K = 100: 1.1081
```

```
TABLE 3: at kappa_peak (the peak of the symmetric walk over the 121-point kappa grid, parabolic refinement, n = 256): c_peak and c_peak/(Tr_peak/Tr0 - 1).
     K     p  kappa_peak  interior Tr_pk/Tr0        c_peak      c_err  sign     c/(peak-1)
    10  0.15  10000.0000     false   2.72077    3.66357e-9    3.62e-9     +     2.12903e-9
    10   0.3      2.2920      true   2.74163   -2.76912e-4    2.36e-5     -    -1.58996e-4
    10   0.5      1.3784      true   2.73306   -3.94171e-4    1.79e-5     -    -2.27442e-4
    30  0.15      2.1067      true   2.96164   -1.90708e-4    6.01e-5     -    -9.72189e-5
    30   0.3      0.8318      true   2.84522   -2.39110e-4    2.87e-5     -    -1.29584e-4
    30   0.5      0.6290      true   2.81200   -4.15000e-4    2.27e-5     -    -2.29029e-4
   100  0.15      1.0253      true   3.05863   -3.61810e-4    1.03e-4     -    -1.75753e-4
   100   0.3      0.5188      true   2.96056   -1.89396e-4    5.28e-5     -    -9.66029e-5
   100   0.5      0.4142      true   2.93367   -1.22127e-4    4.27e-5     -    -6.31581e-5
```

```
TABLE 4: washout range K = 8..46, p = 0.3 and 0.5: c at kappa_peak, c at kappa = 1, and max |c| over the 121-point kappa grid (1e-2..1e4, parabolic refinement of |c| in ln kappa; interior = 0 means the maximum sits on the grid edge).
    K     p   kappa_pk     c(kap_pk)       err      c(kap=1)       err   kappa@max         c@max  interior
    8   0.3     3.6912   -1.23818e-4    2.7e-5    1.19011e-1    5.9e-6      0.2112    2.94581e-1      true
    8   0.5     1.8959   -1.55475e-4    1.8e-5    8.09527e-2    8.7e-6      0.1827    3.06652e-1      true
   12   0.3     1.7542   -3.82721e-4    2.3e-5    7.95056e-2    1.2e-5      0.1824    3.14147e-1      true
   12   0.5     1.1341   -4.69942e-4    1.8e-5    2.14046e-2    1.6e-5      0.1545    3.21502e-1      true
   20   0.3     1.0716   -2.72257e-4    2.5e-5    1.32484e-2    2.3e-5      0.1539    3.30053e-1      true
   20   0.5     0.7751   -4.22932e-4    2.0e-5   -5.42354e-2    2.5e-5      0.1288    3.33815e-1      true
   30   0.3     0.8318   -2.39110e-4    2.9e-5   -4.18589e-2    3.5e-5      0.1363    3.39432e-1      true
   30   0.5     0.6290   -4.15000e-4    2.3e-5   -1.04958e-1    3.4e-5      0.1136    3.41650e-1      true
   46   0.3     0.6806   -2.93819e-4    3.5e-5   -9.52521e-2    5.0e-5      0.1213    3.47772e-1      true
   46   0.5     0.5284   -1.31040e-4    2.7e-5   -1.46867e-1    4.2e-5      0.1010    3.49026e-1      true
```

```
TABLE 5 (ARITHMETIC ONLY, a unit conversion under two assumptions: that the observed baryon-to-photon ratio IS the order defect, and that one frame IS one Planck time; not a result).
constants: eta_obs = 6.1e-10, M_Pl = 1.2209e19 GeV, g* = 106.75, H = 1.66 sqrt(g*) T^2 / M_Pl (coefficient 17.151102)
n_obs = |c| / eta_obs;  T* = M_Pl sqrt(eta_obs/(|c| 1.66 sqrt(g*)));  H* = 1.66 sqrt(g*) T*^2/M_Pl.  c is each of the three table-4 columns.
    K     p     which             c         n_obs      T* (GeV)      H* (GeV)
    8   0.3    kap_pk   -1.23818e-4     2.02981e5    6.54344e15    6.01485e13
    8   0.3     kap=1    1.19011e-1     1.95100e8    2.11060e14    6.25783e10
    8   0.3    max|c|    2.94581e-1     4.82920e8    1.34152e14    2.52816e10
    8   0.5    kap_pk   -1.55475e-4     2.54877e5    5.83941e15    4.79015e13
    8   0.5     kap=1    8.09527e-2     1.32709e8    2.55908e14    9.19981e10
    8   0.5    max|c|    3.06652e-1     5.02708e8    1.31485e14    2.42865e10
   12   0.3    kap_pk   -3.82721e-4     6.27412e5    3.72184e15    1.94593e13
   12   0.3     kap=1    7.95056e-2     1.30337e8    2.58226e14    9.36725e10
   12   0.3    max|c|    3.14147e-1     5.14995e8    1.29907e14    2.37070e10
   12   0.5    kap_pk   -4.69942e-4     7.70397e5    3.35874e15    1.58477e13
   12   0.5     kap=1    2.14046e-2     3.50895e7    4.97675e14    3.47939e11
   12   0.5    max|c|    3.21502e-1     5.27052e8    1.28413e14    2.31647e10
   20   0.3    kap_pk   -2.72257e-4     4.46324e5    4.41275e15    2.73546e13
   20   0.3     kap=1    1.32484e-2     2.17187e7    6.32583e14    5.62143e11
   20   0.3    max|c|    3.30053e-1     5.41070e8    1.26738e14    2.25645e10
   20   0.5    kap_pk   -4.22932e-4     6.93332e5    3.54049e15    1.76092e13
   20   0.5     kap=1   -5.42354e-2     8.89106e7    3.12649e14    1.37318e11
   20   0.5    max|c|    3.33815e-1     5.47238e8    1.26022e14    2.23102e10
   30   0.3    kap_pk   -2.39110e-4     3.91984e5    4.70869e15    3.11466e13
   30   0.3     kap=1   -4.18589e-2     6.86211e7    3.55881e14    1.77919e11
   30   0.3    max|c|    3.39432e-1     5.56445e8    1.24975e14    2.19411e10
   30   0.5    kap_pk   -4.15000e-4     6.80327e5    3.57417e15    1.79458e13
   30   0.5     kap=1   -1.04958e-1     1.72063e8    2.24745e14    7.09566e10
   30   0.5    max|c|    3.41650e-1     5.60082e8    1.24568e14    2.17986e10
   46   0.3    kap_pk   -2.93819e-4     4.81670e5    4.24775e15    2.53472e13
   46   0.3     kap=1   -9.52521e-2     1.56151e8    2.35918e14    7.81872e10
   46   0.3    max|c|    3.47772e-1     5.70118e8    1.23467e14    2.14149e10
   46   0.5    kap_pk   -1.31040e-4     2.14820e5    6.36057e15    5.68335e13
   46   0.5     kap=1   -1.46867e-1     2.40765e8    1.89993e14    5.07092e10
   46   0.5    max|c|    3.49026e-1     5.72173e8    1.23245e14    2.13380e10
```

```
FLIP: the CP source's sign reversed (g -> -g), n = 64, p = 0.3. Tr is the final trace of the walk.
    K   kappa         Tr_RE         Tr_ER        Tr_sym             D |        Tr_RE'        Tr_ER'       Tr_sym'            D'
   10       1    8.38100e-2    8.36799e-2    8.37456e-2    1.55331e-3 |   -8.38100e-2   -8.36799e-2   -8.37456e-2    1.55331e-3
      numerator Tr_RE - Tr_ER: 1.30083e-4 -> -1.30083e-4
   30       3    2.11001e-2    2.11288e-2    2.11144e-2   -1.35928e-3 |   -2.11001e-2   -2.11288e-2   -2.11144e-2   -1.35928e-3
      numerator Tr_RE - Tr_ER: -2.87004e-5 -> 2.87004e-5
  100     0.5    6.06469e-3    6.06339e-3    6.06411e-3    2.14080e-4 |   -6.06469e-3   -6.06339e-3   -6.06411e-3    2.14080e-4
      numerator Tr_RE - Tr_ER: 1.29820e-6 -> -1.29820e-6
```

