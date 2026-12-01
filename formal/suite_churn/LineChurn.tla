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
   force while any head the reader holds keeps it), NoKept (a retirement may count on statements under
   the suite it drops). *)
EXTENDS Naturals, FiniteSets, Sequences

CONSTANTS OldSch, NewSch, InitBroken, Breakable, Holders, M, Coerced, Readers,
          MaxBundles, MaxForged, Siblings, Join, SiblingRetires,
          AnyRetAnchors, RivalsVoid, NoSticky, NoKept,
          BreakAfterAck   \* the break comes only after some reader acknowledged the honest retirement

ASSUME 2 * M > Cardinality(Holders) /\ M <= Cardinality(Holders)

Algs == {"old", "new"}
Sch(a) == IF a = "old" THEN OldSch ELSE NewSch
SeatAlg(s) == IF s = "advnew" THEN "new" ELSE s
R == Readers

VARIABLES bun, broken, hb, ackRet, reanchored
vars == <<bun, broken, hb, ackRet, reanchored>>

Idxs == 1..Len(bun)
Forgeable(a) == Sch(a) \subseteq broken

RECURSIVE LinPast(_)
LinPast(j) == IF j = 0 THEN {} ELSE {j} \cup UNION {LinPast(p) : p \in bun[j].prevs}

DropsOld(i) == i # 1 /\ "old" \notin bun[i].charter /\ \E p \in bun[i].prevs : "old" \in bun[p].charter

(* ---- counting -------------------------------------------------------------------------------- *)
StmtPre(i, p, h) ==
  LET a == bun[i].valg[p][h] IN
  /\ a \in Algs /\ a \in bun[p].charter
  /\ NoKept \/ ~DropsOld(i) \/ a \in bun[i].charter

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
Mk(ps, ch, seat, role) ==
  /\ ~Has(role) /\ Len(bun) < MaxBundles
  /\ bun' = Append(bun, NewB(ps, ch, seat, HonestValg(ps), FALSE, role))
  /\ UNCHANGED <<broken, hb, ackRet, reanchored>>
AllNew == [h \in Holders |-> "new"]
Add == Mk({1}, {"old", "new"}, bun[1].seat, "add")
Rot == Has("add") /\ Mk({Idx("add")}, {"old", "new"}, AllNew, "rot")
MkA == Has("rot") /\ Mk({Idx("rot")}, IF SiblingRetires THEN {"new"} ELSE {"old", "new"}, AllNew, "A")
MkB == Siblings /\ Has("rot") /\ Mk({Idx("rot")}, {"old", "new"}, AllNew, "B")
MkJ == Join /\ Has("A") /\ Has("B") /\ Mk({Idx("A"), Idx("B")}, {"new"}, AllNew, "J")

\* a forged bundle on p: every seat the adversary can speak for speaks; where the new suite is in its
\* charter it seats the adversary's own new-suite keys for every holder
Speaks(p, h) == bun[p].seat[h] = "advnew" \/ h \in Coerced
                \/ (bun[p].seat[h] \in Algs /\ Forgeable(bun[p].seat[h]))
Forge(p, ret) ==
  LET ch == IF ret THEN bun[p].charter \ {"old"} ELSE bun[p].charter
      Sp == {h \in Holders : Speaks(p, h)} IN
  /\ Len(bun) < MaxBundles /\ NForged < MaxForged
  /\ Sp # {} /\ ch # {}
  /\ bun' = Append(bun, NewB({p}, ch,
                   IF "new" \in ch THEN [h \in Holders |-> "advnew"] ELSE bun[p].seat,
                   [q \in {p} |-> [h \in Holders |-> IF h \in Sp THEN SeatAlg(bun[p].seat[h]) ELSE "none"]],
                   TRUE, "forged"))
  /\ UNCHANGED <<broken, hb, ackRet, reanchored>>

Break == /\ BreakAfterAck => \E r \in R : HA # 0 /\ ackRet[r] = HA
         /\ \E s \in Breakable \ broken : broken' = broken \cup {s} /\ UNCHANGED <<bun, hb, ackRet, reanchored>>

(* ---- readers ------------------------------------------------------------------------------- *)
\* a bundle is admitted when it counts on the statements the reader can verify; the first retirement
\* the reader counts is the one it acknowledges
Deliver(r, i) ==
  /\ i \notin hb[r] /\ bun[i].prevs \subseteq hb[r]
  \* the steward's rule: only what counts is held (round one's rules held what counted before retirement)
  /\ IF AnyRetAnchors \/ RivalsVoid THEN PreC(hb[r] \cup {i}, i) ELSE FCH(r, hb[r] \cup {i}, i)
  /\ hb' = [hb EXCEPT ![r] = hb[r] \cup {i}]
  /\ ackRet' = IF ackRet[r] = 0 /\ DropsOld(i) /\ FCH(r, hb[r] \cup {i}, i)
               THEN [ackRet EXCEPT ![r] = i] ELSE ackRet
  /\ UNCHANGED <<bun, broken, reanchored>>
\* the operator's act: re-anchor the reader on the honest retirement, named out of band; the reader then
\* pulls the honest line again
Reanchor(r) ==
  /\ HA # 0 /\ ackRet[r] # 0 /\ ackRet[r] \notin LinPast(HA)
  /\ ackRet' = [ackRet EXCEPT ![r] = HA] /\ reanchored' = reanchored \cup {r}
  /\ UNCHANGED <<bun, broken, hb>>

Init == /\ bun = << NewB({}, {"old"}, [h \in Holders |-> "old"], [q \in {} |-> 0], FALSE, "genesis") >>
        /\ broken = InitBroken /\ hb = [r \in R |-> {1}] /\ ackRet = [r \in R |-> 0] /\ reanchored = {}

Next == \/ Add \/ Rot \/ MkA \/ MkB \/ MkJ \/ Break
        \/ \E p \in Idxs, ret \in BOOLEAN : Forge(p, ret)
        \/ \E r \in R : (\E i \in Idxs : Deliver(r, i)) \/ Reanchor(r)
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
W_LagCaptured == \A r \in R : ~(ackRet[r] # 0 /\ bun[ackRet[r]].forged /\ \E i \in Idxs : bun[i].forged /\ FC(r, i))
W_JoinCounts == \A r \in R : ~(Has("J") /\ FC(r, Idx("J")))
=============================================================================
