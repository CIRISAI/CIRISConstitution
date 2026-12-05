------------------------------ MODULE LineChurn ------------------------------
(* The lineage through a suite rotation, round two (CC 2.6.1.11, CC 4.2.6): adversary seats that speak,
   rival retirements, honest siblings and a join.

   Bundles name one or more predecessors (`prevs`; more than one is a join). A bundle counts when, for
   each predecessor, M of its holders make statements under the keys that predecessor seats. A seat is
   "old", "new", or "advnew": a new-suite key the adversary made and controls (it speaks wherever it is
   seated). The adversary also speaks under any seat whose suite it has broken, and under the seats of
   holders in Coerced.

   The honest lineage: genesis {old} -> Add {old, new} -> Rot (every holder re-seated at new, counted
   under the old seats) -> A on Rot. With Siblings, a second honest bundle B on Rot keeps the old suite,
   and with Join a join J of A and B carries {new}. A drops old when SiblingRetires; otherwise only J
   drops it.

   A bundle is a retirement of old when it drops old from any predecessor. A bundle that retires a suite
   counts only on statements under suites it keeps (round one). A reader acknowledges the first
   retirement it counts (arrival order chooses between rivals, and only between rivals). After that,
   statements under old count only on the line of the acknowledged retirement: in its lineage past. A
   rival retirement (neither in the other's past) anchors nothing. The retirement is sticky: old stays
   retired for the reader whatever heads it holds. The reader's operator may re-anchor it on the honest
   retirement (an owner's act).

   Plants: AnyRetAnchors (round one: any counted retirement anchors its own past; the kernel's capture),
   RivalsVoid (old statements count only in the past of every retirement held), NoSticky (old stays in
   force while any head the reader holds keeps it).
   DropCounts: TRUE is the round-three rule (a retirement may count on statements under the suite it drops,
   so it can join an old-seated eviction); FALSE is round one's rule (it counts only on kept suites), whose
   twin `LineChurn4_keptonly` must fail `Inv_HonestRetAdmissible` (the honest retirement over an eviction never counts). *)
EXTENDS Naturals, FiniteSets, Sequences

CONSTANTS OldSch, NewSch, InitBroken, Breakable, Holders, M, Coerced, Readers,
          MaxBundles, MaxForged, Siblings, Join, SiblingRetires,
          AnyRetAnchors, RivalsVoid, NoSticky, DropCounts,
          BreakAfterAck,  \* the break comes only after some reader acknowledged the honest retirement
          Evict,          \* how many honest evictions (0, 1, 2) on the add bundle, concurrent with the rotation
          LateEvict,      \* an honest eviction made after the retirement exists, by holders that lack it
          JoinAllTips,    \* rule: the honest retirement joins every honest tip (the rotation and S)
          ReceiptRule,    \* rule: a reader acknowledges only the retirement first registered in a quorum of logs
          ForgeJoins,     \* the adversary may forge joins of two bundles
          JoinForgedOnly  \* a forged join names two forged bundles (the kernel's L-B shape)

ASSUME 2 * M > Cardinality(Holders) /\ M <= Cardinality(Holders)

Algs == {"old", "new"}
Sch(a) == IF a = "old" THEN OldSch ELSE NewSch
SeatAlg(s) == IF s = "advnew" THEN "new" ELSE s
R == Readers

VARIABLES bun, broken, hb, ackRet, reanchored,
          firstRet   \* [BLogs -> the first retirement registered at each honest log, or 0]
vars == <<bun, broken, hb, ackRet, reanchored, firstRet>>

\* three logs for lineage heads at quorum 2: L1 and L2 honest, a third controlled by the adversary, which
\* vouches for any forged retirement and never for the honest one
BLogs == {"L1", "L2"}
BQ == 2

Idxs == 1..Len(bun)
Forgeable(a) == Sch(a) \subseteq broken

RECURSIVE LinPast(_)
LinPast(j) == IF j = 0 THEN {} ELSE {j} \cup UNION {LinPast(p) : p \in bun[j].prevs}

DropsOld(i) == i # 1 /\ "old" \notin bun[i].charter /\ \E p \in bun[i].prevs : "old" \in bun[p].charter

(* ---- counting -------------------------------------------------------------------------------- *)
StmtPre(i, p, h) ==
  LET a == bun[i].valg[p][h] IN
  /\ a \in Algs /\ a \in bun[p].charter
  /\ DropCounts \/ ~DropsOld(i) \/ a \in bun[i].charter

RECURSIVE PreC(_, _)
PreC(hbr, i) ==
  /\ i \in hbr
  /\ \/ i = 1
     \/ \A p \in bun[i].prevs : PreC(hbr, p) /\ Cardinality({h \in Holders : StmtPre(i, p, h)}) >= M

RetsPre(hbr) == {q \in Idxs : DropsOld(q) /\ PreC(hbr, q)}

\* under old, after the reader's retirement: only on the line of the acknowledged retirement
OldOK(r, i, hbr) ==
  IF AnyRetAnchors THEN \E q \in RetsPre(hbr) : i \in LinPast(q)
  ELSE IF RivalsVoid THEN \A q \in RetsPre(hbr) : i \in LinPast(q)
  ELSE i \in LinPast(ackRet[r])

Heads(hbr) == {i \in hbr : PreC(hbr, i) /\ ~\E j \in hbr : PreC(hbr, j) /\ i \in bun[j].prevs}
RetiredFor(r, hbr) ==
  IF NoSticky THEN \A h \in Heads(hbr) : "old" \notin bun[h].charter
  ELSE IF AnyRetAnchors \/ RivalsVoid THEN RetsPre(hbr) # {}
  ELSE ackRet[r] # 0

StmtFin(r, i, p, h, hbr) ==
  LET a == bun[i].valg[p][h] IN
  /\ StmtPre(i, p, h)
  /\ a # "old" \/ ~RetiredFor(r, hbr) \/ OldOK(r, i, hbr)

RECURSIVE FCH(_, _, _)
FCH(r, hbr, i) ==
  /\ i \in hbr
  /\ \/ i = 1
     \/ \A p \in bun[i].prevs : FCH(r, hbr, p) /\ Cardinality({h \in Holders : StmtFin(r, i, p, h, hbr)}) >= M
FC(r, i) == FCH(r, hb[r], i)

InForce(r) == LET hs == {i \in hb[r] : FC(r, i) /\ ~\E j \in hb[r] : FC(r, j) /\ i \in bun[j].prevs} IN
              {a \in Algs : (\A h \in hs : a \in bun[h].charter) /\ ~(a = "old" /\ RetiredFor(r, hb[r]))}

(* ---- the lineage --------------------------------------------------------------------------- *)
RoleIdx(role) == {i \in Idxs : bun[i].role = role}
Has(role) == RoleIdx(role) # {}
Idx(role) == CHOOSE i \in RoleIdx(role) : TRUE
NForged == Cardinality({i \in Idxs : bun[i].forged})
HA == IF Has("A") /\ DropsOld(Idx("A")) THEN Idx("A") ELSE IF Has("J") THEN Idx("J") ELSE 0

\* statements of every holder under the seats of each predecessor
HonestValg(ps) == [p \in ps |-> [h \in Holders |-> SeatAlg(bun[p].seat[h])]]
NewB(ps, ch, seat, valg, forged, role) ==
  [prevs |-> ps, charter |-> ch, seat |-> seat, valg |-> valg, forged |-> forged, role |-> role]
\* an honest bundle; an honest retirement is registered at every honest log as it is made
Mk(ps, ch, seat, role) ==
  /\ ~Has(role) /\ Len(bun) < MaxBundles
  /\ bun' = Append(bun, NewB(ps, ch, seat, HonestValg(ps), FALSE, role))
  /\ firstRet' = IF "old" \notin ch /\ \E q \in ps : "old" \in bun[q].charter
                 THEN [L \in BLogs |-> IF firstRet[L] = 0 THEN Len(bun) + 1 ELSE firstRet[L]] ELSE firstRet
  /\ UNCHANGED <<broken, hb, ackRet, reanchored>>
AllNew == [h \in Holders |-> "new"]
Add == Mk({1}, {"old", "new"}, bun[1].seat, "add")
Rot == Has("add") /\ Mk({Idx("add")}, {"old", "new"}, AllNew, "rot")
\* evictions on the add bundle, concurrent with the rotation: S1 evicts h1, S2 evicts h2 (Evict = how many);
\* SL is an eviction made after A exists, by holders that have not received A (LateEvict)
Evictee(role) == IF role = "S2" THEN "h2" ELSE "h1"
SRoles == IF Evict >= 2 THEN {"S1", "S2"} ELSE IF Evict = 1 THEN {"S1"} ELSE {}
MkSr(role) == /\ role \in SRoles /\ Has("add") /\ ~Has("A")
              /\ Mk({Idx("add")}, {"old", "new"},
                    [h \in Holders |-> IF h = Evictee(role) THEN "none" ELSE bun[Idx("add")].seat[h]], role)
MkS == \E role \in SRoles : MkSr(role)
MkSL == /\ LateEvict /\ Has("A") /\ Has("add")
        /\ Mk({Idx("add")}, {"old", "new"},
              [h \in Holders |-> IF h = "h2" THEN "none" ELSE bun[Idx("add")].seat[h]], "SL")
SMade == {role \in SRoles : Has(role)}
MkA == /\ Has("rot")
       /\ LET withS == IF JoinAllTips THEN SMade ELSE {}
              evicted == {Evictee(s) : s \in withS} IN
          Mk({Idx("rot")} \cup {Idx(s) : s \in withS},
             IF SiblingRetires THEN {"new"} ELSE {"old", "new"},
             [h \in Holders |-> IF h \in evicted THEN "none" ELSE "new"], "A")
MkB == Siblings /\ Has("rot") /\ Mk({Idx("rot")}, {"old", "new"}, AllNew, "B")
MkJ == Join /\ Has("A") /\ Has("B") /\ Mk({Idx("A"), Idx("B")}, {"new"}, AllNew, "J")

\* a forged bundle on p: every seat the adversary can speak for speaks; where the new suite is in its
\* charter it seats the adversary's own new-suite keys for every holder
Speaks(p, h) == bun[p].seat[h] = "advnew" \/ h \in Coerced
                \/ (bun[p].seat[h] \in Algs /\ Forgeable(bun[p].seat[h]))
\* a forged bundle on the predecessors ps (two of them: a forged join)
Forge(ps, ret) ==
  LET all == UNION {bun[p].charter : p \in ps}
      ch == IF ret THEN all \ {"old"} ELSE all
      p0 == CHOOSE p \in ps : TRUE IN
  /\ Len(bun) < MaxBundles /\ NForged < MaxForged
  /\ ps # {} /\ Cardinality(ps) <= (IF ForgeJoins THEN 2 ELSE 1)
  /\ (JoinForgedOnly /\ Cardinality(ps) = 2) => \A p \in ps : bun[p].forged
  /\ \A p \in ps : \E h \in Holders : Speaks(p, h)
  /\ ch # {}
  \* a second forged bundle with the same predecessors and charter adds nothing the first does not
  /\ ~\E j \in Idxs : bun[j].forged /\ bun[j].prevs = ps /\ bun[j].charter = ch
  /\ bun' = Append(bun, NewB(ps, ch,
                   IF "new" \in ch THEN [h \in Holders |-> "advnew"] ELSE bun[p0].seat,
                   [q \in ps |-> [h \in Holders |-> IF Speaks(q, h) THEN SeatAlg(bun[q].seat[h]) ELSE "none"]],
                   TRUE, "forged"))
  /\ UNCHANGED <<broken, hb, ackRet, reanchored, firstRet>>
\* the adversary registers a forged retirement at an honest log
AdvBReg(L, i) == /\ bun[i].forged /\ DropsOld(i) /\ firstRet[L] = 0 /\ firstRet' = [firstRet EXCEPT ![L] = i]
                 /\ UNCHANGED <<bun, broken, hb, ackRet, reanchored>>
Qualifies(i) == DropsOld(i) /\ Cardinality({L \in BLogs : firstRet[L] = i}) + (IF bun[i].forged THEN 1 ELSE 0) >= BQ
MayAck(i) == ~ReceiptRule \/ Qualifies(i)

Break == /\ BreakAfterAck => \E r \in R : HA # 0 /\ ackRet[r] = HA
         /\ \E s \in Breakable \ broken : broken' = broken \cup {s} /\ UNCHANGED <<bun, hb, ackRet, reanchored, firstRet>>

(* ---- readers ------------------------------------------------------------------------------- *)
\* a bundle is admitted when it counts on the statements the reader can verify; the first retirement
\* the reader counts is the one it acknowledges
Deliver(r, i) ==
  /\ i \notin hb[r] /\ bun[i].prevs \subseteq hb[r]
  \* the steward's rule: only what counts is held (round one's rules held what counted before retirement)
  /\ IF AnyRetAnchors \/ RivalsVoid THEN PreC(hb[r] \cup {i}, i) ELSE FCH(r, hb[r] \cup {i}, i)
  /\ hb' = [hb EXCEPT ![r] = hb[r] \cup {i}]
  /\ ackRet' = IF ackRet[r] = 0 /\ DropsOld(i) /\ FCH(r, hb[r] \cup {i}, i) /\ MayAck(i)
               THEN [ackRet EXCEPT ![r] = i] ELSE ackRet
  /\ UNCHANGED <<bun, broken, reanchored, firstRet>>
\* a held retirement the reader could not acknowledge on arrival qualifies later
AckLater(r) == /\ ackRet[r] = 0
               /\ \E i \in hb[r] : /\ DropsOld(i) /\ FC(r, i) /\ MayAck(i)
                                  /\ ackRet' = [ackRet EXCEPT ![r] = i]
               /\ UNCHANGED <<bun, broken, hb, reanchored, firstRet>>
\* the operator's act: re-anchor the reader on the honest retirement, named out of band; the reader then
\* pulls the honest line again
Reanchor(r) ==
  /\ HA # 0 /\ ackRet[r] # 0 /\ ackRet[r] \notin LinPast(HA)
  /\ ackRet' = [ackRet EXCEPT ![r] = HA] /\ reanchored' = reanchored \cup {r}
  /\ UNCHANGED <<bun, broken, hb, firstRet>>

Init == /\ bun = << NewB({}, {"old"}, [h \in Holders |-> "old"], [q \in {} |-> 0], FALSE, "genesis") >>
        /\ broken = InitBroken /\ hb = [r \in R |-> {1}] /\ ackRet = [r \in R |-> 0] /\ reanchored = {}
        /\ firstRet = [L \in BLogs |-> 0]

Next == \/ Add \/ Rot \/ MkS \/ MkSL \/ MkA \/ MkB \/ MkJ \/ Break
        \/ \E ps \in SUBSET Idxs, ret \in BOOLEAN : Forge(ps, ret)
        \/ \E L \in BLogs, i \in Idxs : AdvBReg(L, i)
        \/ \E r \in R : (\E i \in Idxs : Deliver(r, i)) \/ Reanchor(r) \/ AckLater(r)
Spec == Init /\ [][Next]_vars

(* ---- properties ---------------------------------------------------------------------------- *)
\* F1. A reader whose acknowledged retirement is the honest one counts no forged bundle.
Inv_NoCapture == \A r \in R : (HA # 0 /\ ackRet[r] \in LinPast(HA)) => \A i \in Idxs : bun[i].forged => ~FC(r, i)
\* A reader holding the honest retirement and its past, acknowledged on it, counts it.
Inv_NoFreeze == \A r \in R : (HA # 0 /\ LinPast(HA) \subseteq hb[r] /\ ackRet[r] \in LinPast(HA) \cup {0})
                               => FC(r, HA)
\* A reader that counts a retirement holds the old suite retired, whatever other heads it holds.
Inv_RetiredWhenHeld == \A r \in R, i \in Idxs : (DropsOld(i) /\ FC(r, i)) => "old" \notin InForce(r)
\* F9. After the rotation, every suite in force keeps at least two unbroken schemes.
Inv_TwoUnbrokenAfterRet == \A r \in R : (HA # 0 /\ ackRet[r] \in LinPast(HA))
                             => \A a \in InForce(r) : Cardinality(Sch(a) \ broken) >= 2

\* Witnesses, each required to fail: a reader that acknowledged the forged retirement first counts the
\* forged line (until its operator re-anchors it); the honest join counts.
\* F-F. Where the honest retirement was registered first at the honest logs, every reader that
\* acknowledges anything acknowledges the honest line, whatever reached it first.
HonestFirst == HA # 0 /\ \A L \in BLogs : firstRet[L] = HA
Inv_AckedHonest == \A r \in R : (HonestFirst /\ ackRet[r] # 0) => ackRet[r] \in LinPast(HA)
\* F-E. An honest eviction concurrent with the rotation keeps counting after the retirement.
Inv_EvictionKept == \A r \in R, role \in SMade :
  (Idx(role) \in hb[r] /\ HA # 0 /\ ackRet[r] \in LinPast(HA)) => FC(r, Idx(role))
\* The honest retirement is admissible to a reader that holds its past (it is not a bundle no one can count).
Inv_HonestRetAdmissible == \A r \in R :
  (HA # 0 /\ (LinPast(HA) \ {HA}) \subseteq hb[r] /\ HA \notin hb[r] /\ ackRet[r] \in LinPast(HA) \cup {0})
    => FCH(r, hb[r] \cup {HA}, HA)
\* F-O, required to fail: an eviction made after the retirement exists is not in its past and un-counts.
Inv_LateEvictionKept == \A r \in R :
  (Has("SL") /\ Idx("SL") \in hb[r] /\ HA # 0 /\ ackRet[r] \in LinPast(HA)) => FC(r, Idx("SL"))
\* Witness, required to fail: a forged join counts for some reader.
W_ForgedJoin == \A r \in R, i \in Idxs : ~(bun[i].forged /\ Cardinality(bun[i].prevs) = 2 /\ FC(r, i))
\* r4: a forged join over one honest and one forged bundle counts for some reader
W_MixedJoin == \A r \in R, i \in Idxs : ~(bun[i].forged /\ Cardinality(bun[i].prevs) = 2 /\ (\E p \in bun[i].prevs : ~bun[p].forged) /\ FC(r, i))
\* r4: no reader acknowledged on the honest line counts a forged bundle with an honest predecessor
Inv_NoMixed == \A r \in R : (HA # 0 /\ ackRet[r] \in LinPast(HA)) => \A i \in Idxs : (bun[i].forged /\ \E p \in bun[i].prevs : ~bun[p].forged) => ~FC(r, i)
W_LagCaptured == \A r \in R : ~(ackRet[r] # 0 /\ bun[ackRet[r]].forged /\ \E i \in Idxs : bun[i].forged /\ FC(r, i))
W_JoinCounts == \A r \in R : ~(Has("J") /\ FC(r, Idx("J")))
=============================================================================
