# Round 5 replay: the kernel's configurations, run as given

`KS5_thief_removes` had no kernel log; it closes here at 6,907.

| Configuration | Spec | Mine (verdict, distinct states) | Kernel's | Verdict |
|---|---|---|---|---|
| `A1_forgedvoid_kept` | KS6 | violated Inv_QKeptAll, 94 | violated Inv_QKeptAll, 94 | same |
| `A2_rev_whatever` | KS6 | violated Inv_QKeptAll, 408 | violated Inv_QKeptAll, 391 | same |
| `A3_rev_precedes` | KS6 | closes, 3487 | closes, 3487 | same |
| `A4_new_all_w1` | KS6 | closes, 50758 | closes, 50758 | same |
| `A5_new_all_w1e1_safe` | KS6 | closes, 265062 | closes, 265062 | same |
| `A6_rev_precedes_nonatomic` | KS6 | closes, 16887 | closes, 16887 | same |
| `B1_R3_n5q3_e1` | KS6 | violated Inv_QNoTakeover, 15969 | violated Inv_QNoTakeover, 16040 | same |
| `B2_R4_n5q3_e1` | KS6 | closes, 39722 | closes, 39722 | same |
| `B3_R4_n5q3_e2` | KS6 | violated Inv_QNoTakeover, 29126 | violated Inv_QNoTakeover, 29126 | same |
| `B4_R4_n5q3_e2_live` | KS6 | violated Inv_QKept, 271 | violated Inv_QKept, 274 | same |
| `B5_R5_n5q3_e2` | KS6 | closes, 89151 | closes, 89151 | same |
| `B6_Q4_n5_e1` | KS6 | violated Inv_QKept, 226 | violated Inv_QKept, 183 | same |
| `B7_Q4_n5_e1_w1live` | KS6 | violated Inv_QKept, 185 | violated Inv_QKept, 228 | same |
| `B8_wait_n5q3` | KS6 | closes, 44420 | closes, 44420 | same |
| `D1_n5Q4_e2` | KS6 | closes, 93364 | closes, 93364 | same |
| `D2_n4Q3_e2` | KS6 | violated Inv_QNoTakeover, 11869 | violated Inv_QNoTakeover, 9225 | same |
| `D3_n4Q3_e1` | KS6 | closes, 8307 | closes, 8307 | same |
| `D4_n4Q3R4_e1` | KS6 | closes, 7649 | closes, 7649 | same |
| `C1_chain_clean` | Chain | closes, 231065 | closes, 231065 | same |
| `C2_chain_w1` | Chain | closes, 627075 | closes, 627075 | same |
| `C3_chain_w1e1_safe` | Chain | violated Inv_NoTakeover, 2945 | violated Inv_NoTakeover, 4407 | same |
| `C3b_chain_w1e1_evid` | Chain | closes, 699891 | closes, 699891 | same |
| `C4_chain_e1_nodeliver_check` | Chain | closes, 214651 | closes, 214651 | same |
| `C5_chain_voidkills` | Chain | violated Inv_KeptAny, 284 | violated Inv_KeptAny, 283 | same |
| `KS5_enables` | KeyStand | violated Inv_QNoTakeover, 2397 | violated Inv_QNoTakeover, 3077 | same |
| `KS5_thief_removes` | KeyStand | closes, 6907 | other: theirs:  (),  | DIFFERENT |
26 runs; 25 same verdict
