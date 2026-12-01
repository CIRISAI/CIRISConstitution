# Rotating across a suite retirement: the rule

Each sentence is followed by the run that checks it: a configuration that closes at the stated bounds,
and the plant (a broken rule) that fails it. A run is named by its configuration in `runs.tsv`. Bounds
are given as n (serve seats), Q (the reader's quorum), R (the person's receipt target), e (lying seats)
and w (withholding seats). Anything not stated here fails closed.

## Suites in force

1. The signature, key-exchange and digest suites in force MUST be those named by the `suites` member of the charter of the reader's bundle in force; an absent member MUST read as today's suites.
   Checked by: `SigChurn_rows`, `KexChurn`, `DigestChurn` (each model reads the in-force set from the charter in force, starting from today's suites).

2. A reader MUST NOT hold a row, wrap or reference under a suite or digest form not in force for it, or not implemented by its software.
   Checked by: `SigChurn_rows`, `KexChurn`, `DigestChurn` close; plants `SigChurn_holdunverified`, `KexChurn_holdunknown`, `DigestChurn_ignoreref` fail.

3. A reader whose bundle in force names a suite its software lacks MUST report that it is behind, and MAY pull refused rows again after upgrading.
   Checked by: `SigChurn_upgrade` (110,050 states); witness `SigChurn_w_behind`.

4. A suite MUST be added or retired only by a later bundle counted by the accord's M of N of the predecessor's live holders.
   Checked by: `LineChurn4_LA` (676,288, one reader, 8 bundles, 4 forged); `LineChurn_coerce2` (M coerced holders capture, as the count allows).

5. Software that verifies a suite MUST ship before the bundle that adds it, and adding a suite MUST NOT change the verdict on any row a reader holds.
   Checked by: `SigChurn_upgrade` (`Prop_AddNoVerdict`); plant `SigChurn_addretires` fails.

6. No bundle MAY leave a suite set empty, and each suite added MUST rest on at least two schemes not known broken.
   Checked by: `SigChurn_lineage` (191,596); plants `SigChurn_retireempty`, `SigChurn_single` fail.

7. A recovery bundle MUST NOT change the suites in force.
   Checked by: `SigChurn_lineage`; plant `SigChurn_recoverymoves` fails.

## Retiring

8. Before a suite retires, every holder MUST be re-seated, and every recovery commitment re-made, under a suite that stays in force.
   Checked by: `SigChurn_lineage`; plants `SigChurn_unrotated`, `SigChurn_oldrec` fail.

9. The retiring bundle MUST join every honest tip its signers hold, and its statements MAY be under the suite it retires.
   Checked by: `LineChurn4_LC` (701,441, two evictions, 2 forged); plants `LineChurn4_keptonly`, `LineChurn3_nojoin` fail.

10. A reader MUST acknowledge only the retirement first registered at a strict majority of the lineage's head logs, and MUST acknowledge nothing until one qualifies.
    Checked by: `LineChurn4_LA` (3 head logs, quorum 2, one adversarial); plant `LineChurn4_LA_firstarrival` fails.

11. After acknowledging, a reader MUST count statements under the retired suite only in the acknowledged retirement's lineage past; a rival retirement MUST anchor nothing.
    Checked by: `LineChurn4_LA`, `LineChurn4_LB2` (2,109,522, forged joins over forged bundles); plants `LineChurn4_LA_anyret`, `LineChurn_rivalsvoid` fail.

12. A retirement MUST stay in effect for a reader whatever other heads it holds.
    Checked by: `LineChurn_join`, `LineChurn_join_wide` (367,221, siblings and a join, two readers); plant `LineChurn_nosticky` fails.

13. A reader that acknowledged another retirement MUST return to the honest line only by its owner's re-anchoring.
    Checked by: `LineChurn_f1` (`Inv_NoCapture` after re-anchoring); witness `LineChurn_w_lag`.

## A key across a retirement

14. A key MUST stand after a retirement only through its key record, whose object id a row named before the break under a digest form then kept.
    Checked by: `attack/r3/KC_keyonly_early` closes (285, the record named before the break); `attack/r3/KC_keyonly` fails (enrolment after the break).

15. A key record MAY carry a commitment to its successor record; a rotation that reveals the committed record MUST stand whatever the logs show, and nothing signed under a retired suite ends it.
    Checked by: `attack/r3/KC_keyonly_early`, `attack/r4/K2_ok` (48, three generations, three suites).

16. A commitment MUST pin the successor record with that record's own next commitment, MUST blind the options not chosen, and MUST be computed under two independent digests.
    Checked by: `attack/r4/K2_dig2` (96); plants `attack/r3/KC_nopin`, `attack/r4/K2_public_pop`, `attack/r3/KC_dig1`, `attack/r4/K2_dig2_both` fail.

17. A committed person MUST rotate before every suite its commitment names is broken.
    Checked by: `attack/r4/K2_single_b1` closes (10); `attack/r4/K2_single`, `attack/r4/K2_maxbrk3` fail when it does not.

18. Without a commitment, a first rotation of a key MUST stand where it is first in at least Q live serve-seat checkpoints and no rival is first in Q, Q a strict majority.
    Checked by: `KS5_count_w1` (5,057), `KS5_nonatomic` (16,887), `KS5_count_w1e1_safe` (1,323,219); plants `KS5_forkrule_w1`, `attack/r4/CF_n4q2_w2` (Q = n/2) fail.

19. A rotation MUST NOT count as protected below R receipts from before the break, where (n−R)+e < Q and e ≤ R−Q; for one lying seat, R is 3, 4 and 4 at three, four and five seats.
    Checked by: `KS7_n3q2r3_e1` (1,579), `KS7_n4q3r4_e1` (7,649), `KS7_n5q3r4_e1` (39,722) close both safety and keeping, one lying seat, evidence never awaited, non-atomic registration; `KS7_n3q2r2_e1` fails safety; `KS7_n4q3r3_e1` closes safety (8,307) but `KS7_n4q3r3_e1_kept` fails keeping.

20. A protected rotation MUST keep standing while lying seats number at most R − Q and withholding seats at most n − R.
    Checked by: the `KS7` runs above (`Inv_QKept`), `attack/r5/B2_R4_n5q3_e1`, `attack/r5/B5_R5_n5q3_e2` close; `attack/r5/B4_R4_n5q3_e2_live`, `attack/r5/B6_Q4_n5_e1` fail beyond it.

21. A later rotation MUST stand only on a standing earlier rotation, each decided at its own retirement's checkpoint.
    Checked by: `attack/r5/C1_chain_clean`, `attack/r5/C4_chain_e1_nodeliver_check`, `attack/r5/LANE_chain_n5q3_w1e1` (33,490,982), `attack/r6/G1_chain_n4q3R3_e1_safety`; `attack/r5/C5_chain_voidkills` shows an ended hop ends the tail.

## Voids, revocations, evictions

22. A void of a rotation MUST be signed by the key that rotation rotated into; it ends that rotation and MUST NOT give its place to another.
    Checked by: `KS6_newvoid_all` (50,758), `KS6_enables_newvoid` (259,171); plants `KS6_oldvoid_all`, `KS5_enables` fail.

23. A revocation of a key MUST end a rotation of that key only where it precedes the rotation in at least Q live checkpoints.
    Checked by: `attack/r5/A3_rev_precedes`, `attack/r5/A6_rev_precedes_nonatomic`, `attack/r6/E4a_rev_n4q3R4_e1`; plant `KS6_rev_whatever` fails.

24. Each roster key MUST be rotated by a protected rotation, or evicted by a standing eviction, with that rotation or eviction registered before the break.
    Checked by: `attack/r6/T2_dormant_prophylactic`; `attack/r6/T1_dormant_noev`, `attack/r6/T3_dormant_lateev` fail without it.

25. A roster eviction MUST be signed by the kept-suite key of the rotation that wins its line; two valid evictions of different lines MUST annul each other, leaving the roster contested.
    Checked by: `attack/r6/T7_active_annul`; witness `attack/r6/T18_wit_contested_annul`; `attack/r6/T6_active_first` fails under first-registered.

26. An eviction no rival answers MUST stand only if it is at least two checkpoints old at the retirement. A rival eviction annuls whatever its age.
    Checked by: `attack/r6/T9_active_annulW`, `attack/r6/T10_active_annulW_noU` (W = 2, rivals annulling at any age).

## Grants and removals

27. After a retirement a grant MUST stand only if re-attested under a kept suite, with the re-attestation registered before the break with R receipts.
    Checked by: `attack/r6/Y1_precedes`, `RowChurn_fg_reattested`; `attack/r6/Y2_precedes_any`, `RowChurn_fg_anchored`, `attack/r6/Z1c_anch_failclosed_fg` fail.

28. An old-suite removal MUST end a grant only where it precedes the re-attestation in at least Q live checkpoints; a kept-suite removal by the grantor MUST end any re-attested grant.
    Checked by: `attack/r6/Y1_precedes` (one log, so Q = 1); `attack/r6/Y3_anchored_reg`, `attack/r6/Z2b_anch_s20a_kill`, `attack/r6/Z4_reatt_s20a` fail.

29. Any other row under the retired suite MUST NOT count after the retirement.
    Checked by: `RowChurn_fg_reattested` (the forged grant, the only other row the model makes, never counts).

## Digest forms

30. After a digest form retires, a name in it MUST resolve only among objects pinned under a kept form; two pinned candidates MUST be reported as a break.
    Checked by: `DigestChurn` (165,164); plants `DigestChurn_killswitch`, `DigestChurn_cpd1`, `DigestChurn_earlyhold` fail.

31. Software shipped from an add MUST carry the genesis anchor under the kept digest; a reader anchored only under the retired form MUST be refused.
    Checked by: `DigestChurn_genesis` (36,728).

32. A tally MUST count one voice per signer per resolved object.
    Checked by: `DigestChurn`; plant `DigestChurn_rowid` fails.

## Key exchange

33. A writer MUST wrap only under a key-exchange suite in force for it, to the newest occurrence it holds; a recipient without such a key MUST get no wrap.
    Checked by: `KexChurn` (5,692,320); plants `KexChurn_fallback`, `KexChurn_preferold`, `KexChurn_ignorecharter` fail.

34. A link MUST settle only on a key-exchange suite in force for both ends.
    Checked by: `KexChurn`; plant `KexChurn_negotiateany` fails.

## Costs

- A person who neither committed nor registered its rotation with R receipts before the break loses the key's standing; the only remedy is re-seating by its roster or by the accord.
- A person whose key a thief rotated first cannot recover that key without a commitment; the only remedy is re-seating.
- A person who stays dormant through the window between the break and the retirement loses the key's standing; the only remedy is re-seating.
- A committed person whose named suites all break before it rotates again falls to the uncommitted tier.
- At three or four serve seats, tolerating one lying seat forces R = n, so no withholding seat is tolerated; five seats are the smallest number that tolerates one of each.
- More than R − Q lying seats or n − R withholding seats lock a protected person out without taking the key.
- A void signed under the old suite counts for nothing, so a person can void its own rotation only with the new key.
- A revocation made after the rotation it names does not end it.
- An unrotated, unevicted roster key lets the post-break adversary evict the rotated one.
- A thief holding a roster line that answers an eviction leaves the roster contested, and recovery is denied.
- An eviction no rival answers takes two checkpoints to stand.
- A grant not re-attested under a kept suite before the break dies with the suite.
- A row nobody registered with R receipts before the break does not count after the retirement.
- A reader that acknowledged a forged retirement first stays on it until its owner re-anchors it.
- A forged retirement registered before the honest one wins every reader.
- An eviction made after the retiring bundle exists is not in its past and stops counting at the acknowledgement.
- A reader that has not received the retiring bundle accepts what it accepted before the retirement.
- Content wrapped under a suite before its retirement stays readable to whoever breaks every scheme of that suite.

## Not modelled

- Which receipt a person must hold: that it names the row, its index and the tree head is not stated. The runs take a receipt to bind a position; receipts that bind only a timestamp, and backdating against them, are not modelled.
- The order of an old-suite removal and a re-attestation at more than one serve seat.
- A committed tier with two persons and a record forged for a thief's key.
- Forged joins over any two bundles at 8 bundles and 4 forged.
- A revocation rule at five seats with lying seats.
- A chain of rotations with a forged first hop and non-atomic registration at both hops.
- Two readers holding different checkpoints of one seat.
- Clocks, timeouts and a pending verdict.
- The count rule applied to evictions and re-attestations.
- The obligation to add a further suite when one scheme of a suite in force breaks.
