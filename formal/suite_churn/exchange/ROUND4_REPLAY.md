# Round 4 replay: the kernel's 59 configurations, run as given

| Configuration | Spec | Mine (verdict, distinct states) | Kernel's | Verdict |
|---|---|---|---|---|
| `CF_n3_w1e1` | KeyStand | violated Inv_QKept, 30 | violated Inv_QKept, 40 | same |
| `CF_n3_w1e1_nodeliver` | KeyStand | violated Inv_QNoTakeover, 304 | violated Inv_QNoTakeover, 262 | same |
| `CF_n5q3_w1e1` | KeyStand | closes, 2163 | closes, 2163 | same |
| `CF_n5q3_w1e2_kept` | KeyStand | violated Inv_QKept, 60 | violated Inv_QKept, 26 | same |
| `CF_n5q3_w1e2_safe` | KeyStand | closes, 5757 | closes, 5757 | same |
| `CF_n5q3_w2e1_safe` | KeyStand | closes, 3607 | closes, 3607 | same |
| `CF_n5q3_w2e1_nodeliver` | KeyStand | violated Inv_QNoTakeover, 2340 | violated Inv_QNoTakeover, 2430 | same |
| `CF_n4q2_w2` | KeyStand | violated Inv_QKept, 440 | violated Inv_QKept, 483 | same |
| `CF_n4q2_w2_safe` | KeyStand | closes, 656 | closes, 656 | same |
| `CF_n4q3_w1` | KeyStand | closes, 400 | closes, 400 | same |
| `CF_n3_thief` | KeyStand | violated Inv_QNoTakeover, 282 | violated Inv_QNoTakeover, 267 | same |
| `CF_n5q3_nonatomic_w1e1` | KeyStand | closes, 23353 | closes, 23353 | same |
| `CF_n5q3_nonatomic` | KeyStand | closes, 14254 | closes, 14254 | same |
| `CF_n3_allrows_w1e1` | KeyStand | closes, 1323219 | closes, 1323219 | same |
| `CF_n5q3_void_w1` | KeyStand | closes, 492473 | closes, 492473 | same |
| `HV_n3_clean` | KeyStand3 | violated Inv_VoidWorks, 58 | violated Inv_VoidWorks, 52 | same |
| `HV_n3_clean_takeover` | KeyStand3 | closes, 360 | closes, 360 | same |
| `NDNA_n3_e1` | KeyStand2 | violated Inv_QNoTakeover, 710 | violated Inv_QNoTakeover, 706 | same |
| `NDNA_n5q3_e1` | KeyStand2 | violated Inv_QNoTakeover, 12813 | violated Inv_QNoTakeover, 12896 | same |
| `NDNA_n5q3_e1_delivered` | KeyStand2 | closes, 25765 | closes, 25765 | same |
| `NDNA_n5q4_e1` | KeyStand2 | closes, 23051 | closes, 23051 | same |
| `RC_n3_w1e1_backdate` | KeyStand2 | violated Inv_QKept, 270 | violated Inv_QKept, 258 | same |
| `RC_n5q3_w1e2_backdate` | KeyStand2 | violated Inv_QKept, 3020 | violated Inv_QKept, 3036 | same |
| `RC_n3_w1e1` | KeyStand2 | closes, 315 | closes, 315 | same |
| `RC_n3_w1e1_nodeliver` | KeyStand2 | violated Inv_QNoTakeover, 284 | violated Inv_QNoTakeover, 305 | same |
| `RC_n5q3_w1e1` | KeyStand2 | closes, 2163 | closes, 2163 | same |
| `RC_n5q3_w1e2_both` | KeyStand2 | closes, 5757 | closes, 5757 | same |
| `RC_n5q3_w2e1_safe` | KeyStand2 | closes, 3607 | closes, 3607 | same |
| `RC_n5q3_w2e1_kept` | KeyStand2 | closes, 3607 | closes, 3607 | same |
| `RC_n5q3_w2e1_nodeliver` | KeyStand2 | violated Inv_QNoTakeover, 2424 | violated Inv_QNoTakeover, 2368 | same |
| `RC_n3_thief` | KeyStand2 | violated Inv_QNoTakeover, 291 | violated Inv_QNoTakeover, 282 | same |
| `RC_n4q2_w2` | KeyStand2 | violated Inv_QKept, 511 | violated Inv_QKept, 464 | same |
| `RC_n3_allrows_w1e1` | KeyStand2 | closes, 1323219 | closes, 1323219 | same |
| `RC_n5q3_void_w1` | KeyStand2 | closes, 492473 | closes, 492473 | same |
| `RC_n5q3_w1e2_kept` | KeyStand2 | closes, 5757 | closes, 5757 | same |
| `RC_n3_e2` | KeyStand2 | closes, 472 | closes, 472 | same |
| `RC_n3_e2_backdate` | KeyStand2 | violated Inv_QKept, 233 | violated Inv_QKept, 377 | same |
| `ND_n3_e1` | KeyStand2 | closes, 196 | closes, 196 | same |
| `ND_n5q3_w1e1` | KeyStand2 | closes, 2163 | closes, 2163 | same |
| `ND_n5q3_e2` | KeyStand2 | closes, 3460 | closes, 3460 | same |
| `LATE_n3` | KeyStand2 | violated Inv_LateKept, 9 | violated Inv_LateKept, 9 | same |
| `NA_n5q3_w2` | KeyStand2 | closes, 11842 | closes, 11842 | same |
| `NA_n3_w1e1_rc` | KeyStand2 | closes, 985 | closes, 985 | same |
| `K2_ok` | KeyCommit2 | closes, 48 | closes, 48 | same |
| `K2_single` | KeyCommit2 | violated Inv_CanRotate, 12 | violated Inv_CanRotate, 12 | same |
| `K2_single_b1` | KeyCommit2 | closes, 10 | closes, 10 | same |
| `K2_public_nopop` | KeyCommit2 | violated Inv_NoFork, 13 | violated Inv_NoFork, 13 | same |
| `K2_public_pop` | KeyCommit2 | violated Inv_NoFork, 34 | violated Inv_NoFork, 34 | same |
| `K2_public_pop_nofork` | KeyCommit2 | closes, 64 | closes, 64 | same |
| `K2_end` | KeyCommit2 | violated Inv_NoTakeoverEnd, 43 | violated Inv_NoTakeoverEnd, 42 | same |
| `K2_dig1` | KeyCommit2 | violated Inv_NoTakeover, 24 | violated Inv_NoTakeover, 24 | same |
| `K2_dig2` | KeyCommit2 | closes, 96 | closes, 96 | same |
| `K2_dig2_both` | KeyCommit2 | violated Inv_NoTakeover, 69 | violated Inv_NoTakeover, 83 | same |
| `K2_maxbrk3` | KeyCommit2 | violated Inv_CanRotate, 40 | violated Inv_CanRotate, 36 | same |
| `LB3_w_mixed` | LineChurn | violated W_MixedJoin, 1250 | violated W_MixedJoin, 1137 | same |
| `LB3_noeo` | LineChurn | closes, 1247234 | closes, 1247234 | same |
| `LB3_s1_noreceipt` | LineChurn | violated Inv_AckedHonest, 54758 | violated Inv_AckedHonest, 39118 | same |
| `LB3_coerce1` | LineChurn | closes, 5823907 | closes, 5823907 | same |
| `LB3_s1` | LineChurn | closes, 9980717 | closes, 9980717 | same |
59 runs; 59 same verdict
