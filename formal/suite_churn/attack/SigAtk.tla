------------------------------ MODULE SigAtk ------------------------------
(* Rotating the mesh from one signature suite to another (CC 2.6.1.7, CC 2.6.1.8, CC 2.6.1.11, CC 4.2.6).

   A suite is an algorithm identifier. Each suite is made of one or more schemes, and a signature under
   a suite is forgeable only when every scheme of it is broken. The genesis suite is "old"; the suite
   being added is "new". OldSch and NewSch name their schemes, so the same spec checks an abstract
   world (old = {A}, new = {B}) and a composite one (old = {P, C}, new = {N, C}).

   The lineage. Bundles form a lineage by `prev`. Each carries a charter naming the signature suites in
   force, the suite of each holder's seated key and of each holder's committed recovery key. A later
   bundle counts on M statements of the predecessor's holders (M of N, M a strict majority), each under
   the key the predecessor seats. A recovery counts on one statement under the holder's recovery key.
   The honest holders make three bundles in order: an add (charter gains "new"), a rotation (every
   holder re-seated and re-committed at "new" keys, counted under the old seats), and a retirement
   (charter loses "old", counted under the new seats).

   The rows. Fixed slots stand for the rows that matter:
     uA    an honest row of person U under U's genesis key u0 (old suite)
     uRot  U's rotation record u0 -> u1, signed by u0 (old suite), made after the add
     uB    a row of U under u1 (new suite), naming uRot
     uRe   U's re-attestation under u1 of uA and uRot ("I held these before the retirement")
     tRe   reader r1's re-attestation under its own key t1 (new suite) of the old rows that count for it;
           r2 has t1 in its trust set
     halt  a halt pre-signed by the holders under their old keys before the rotation, released at any time
     fA    a row forged under u0 once the old suite is broken (any claimed past, any claimed instant)
     fRot  a rotation u0 -> x forged once the old suite is broken; x is the adversary's own new-suite key
     xRe   x's re-attestation, as U, of fA and fRot
     xCite a row of the adversary's own identity under x that names fRot: an ordinary citation

   The reader. A reader admits a row only when it verifies and counts at that moment (the steward's
   rule: a row under a suite not in force for the reader, or one its software does not implement, is
   refused and not held). The reader's suites in force are those named by the charters of the bundles it
   counts. A row under a retired suite counts only where it is anchored: in the past of the retiring
   bundle, in the reader's own acknowledgement, or in an explicit re-attestation by the same issuer
   under a suite in force (with that key's standing not resting on the row it re-attests) or by a key in
   the reader's trust set. A refused row can be pulled again later.

   The adversary breaks schemes in Breakable at any moment, forges any row or bundle statement under any
   key whose suite it has broken, signs anything under the keys of the holders in Coerced, controls
   delivery, and may withhold anything.

   Rule switches (TRUE in the configuration that closes):
     AckClock        an acknowledgement anchors a retired-suite row only when made, by the reader's own
                     clock, before the retiring bundle's asserted_at
     RetCites        the retiring bundle cites by row id the rotation records and pre-signed rows the
                     holders hold
     RetireNeedsKept a bundle that retires a suite counts only on statements under suites it keeps
     CompositeRule   FALSE: a suite counts unanchored only while its own identifier is in force
                     (TRUE is A-23's "a composite counts after one of its suites retires while the other
                     is in force")
   Planted breaks (FALSE in the configuration that closes); each twin turns one on. *)
EXTENDS Naturals, FiniteSets, Sequences

CONSTANTS OldSch, NewSch, Breakable, Holders, M, Coerced, MaxBundles, MaxForged, Upgradable,
          Readers,      \* {"r1", "r2"}, or one of them where the property needs no trust between readers
          ActiveSlots,  \* the row slots a configuration lets exist (each property needs only some)
          InitBroken,   \* the schemes already broken at the start (the weak scheme that prompts the rotation)
          InitKnown,    \* the suites every reader's software implements at the start
          AckClock, RetCites, RetireNeedsKept, CompositeRule,
          RetiredCountsInBundles, \* bundle statements under a retired suite count anywhere
          RetireUnrotated,        \* the retirement may come before the holders' keys rotate
          RetireOldRec,           \* the rotation leaves recovery commitments at old-suite keys
          CitationAnchors,        \* an ordinary citation by a row that counts anchors what it names
          GreatestFixpoint,       \* a same-issuer re-attestation may support its own key's standing
          HoldUnverified,         \* a reader holds a row it has not verified under a suite in force
          AddRetires,             \* the adding bundle also drops the old suite
          RetireEmpty,            \* a retirement need not wait for an add
          NoAnchors,              \* a retirement voids every old-suite row, anchored or not
          ReattLagging,           \* r1 re-attests before it holds the retiring bundle
          RecoveryMovesSuites,    \* a recovery bundle may also change the suites in force
          AdvNewSeats, ForgeAfterRet

ASSUME 2 * M > Cardinality(Holders) /\ M <= Cardinality(Holders)

Algs == {"old", "new"}
Sch(a) == IF a = "old" THEN OldSch ELSE NewSch
R == Readers
Trust(r) == IF r = "r2" THEN {"t1"} ELSE {}
OldRows == {"uA", "uRot", "halt", "fA", "fRot"}
Slots == OldRows \cup {"uB", "uRe", "tRe", "xRe", "xCite"}
Reatt == {"uRe", "tRe", "xRe"}
Forged == {"fA", "fRot"}
Alg(id) == IF id \in OldRows THEN "old" ELSE "new"
Key(id) == CASE id \in {"uA", "uRot", "fA", "fRot"} -> "u0"
             [] id \in {"uB", "uRe"} -> "u1"
             [] id = "xRe" -> "x"
             [] id = "xCite" -> "xown"
             [] id = "tRe" -> "t1"
             [] OTHER -> "holders"
NoAck == 99
H1 == CHOOSE h \in Holders : TRUE

VARIABLES bun,      \* the bundles, a sequence; index 1 is the first bundle
          made,     \* the row slots made so far
          at,       \* [Slots -> instant made]
          treNames, \* what tRe names
          broken,   \* the schemes the adversary has broken
          now,      \* the true instant: each honest bundle advances it
          held,     \* [R -> rows admitted]
          hb,       \* [R -> bundles admitted]
          ackAt,    \* [R -> [Slots -> instant of the reader's acknowledgement, or NoAck]]
          known,    \* [R -> suites the reader's software implements]
          unver,    \* [R -> rows held without verification] (only the plant fills it)
          lastAct
vars == <<bun, made, at, treNames, broken, now, held, hb, ackAt, known, unver, lastAct>>

Names(id) == CASE id = "uB" -> {"uRot"} [] id = "uRe" -> {"uA", "uRot"} [] id = "tRe" -> treNames
               [] id = "xRe" -> {"fA", "fRot"} [] id = "xCite" -> {"fRot"} [] OTHER -> {}
Forgeable(a) == Sch(a) \subseteq broken
Idxs == 1..Len(bun)

RECURSIVE LinPast(_)
LinPast(j) == IF j = 0 THEN {} ELSE {j} \cup LinPast(bun[j].prev)

(* ---- counting a bundle ---------------------------------------------------------------------- *)
Signers(i) == {h \in Holders : bun[i].valg[h] \in Algs}

RECURSIVE PreC(_, _, _)
StmtPre(r, i, h, hbr) ==
  LET a == bun[i].valg[h]  p == bun[i].prev IN
  /\ a \in Algs /\ a \in known[r] /\ a \in bun[p].charter
  /\ (~RetireNeedsKept \/ ~bun[i].retires \/ a \in bun[i].charter)
CountMet(r, i, hbr, ok(_)) ==
  IF bun[i].kind = "recovery"
  THEN ok(H1) /\ (RecoveryMovesSuites \/ bun[i].charter = bun[bun[i].prev].charter)
  ELSE Cardinality({h \in Holders : ok(h)}) >= M
PreC(r, i, hbr) ==
  /\ i \in hbr
  /\ \/ i = 1
     \/ /\ PreC(r, bun[i].prev, hbr)
        /\ LET ok(h) == StmtPre(r, i, h, hbr) IN CountMet(r, i, hbr, ok)

RetSetH(r, a, hbr) == {j \in Idxs : j # 1 /\ bun[j].retires /\ a \in bun[bun[j].prev].charter
                                    /\ a \notin bun[j].charter /\ PreC(r, j, hbr)}
ActivePre(r, a, hbr) == \E i \in Idxs : PreC(r, i, hbr) /\ a \in bun[i].charter
InForceSchH(r, hbr) == UNION {Sch(b) : b \in {c \in Algs : ActivePre(r, c, hbr) /\ RetSetH(r, c, hbr) = {}}}
EffH(r, a, hbr) == CompositeRule /\ Sch(a) \cap InForceSchH(r, hbr) # {}

RECURSIVE FCH(_, _, _)
StmtFin(r, i, h, hbr) ==
  LET a == bun[i].valg[h] IN
  /\ StmtPre(r, i, h, hbr)
  /\ \/ RetiredCountsInBundles
     \/ RetSetH(r, a, hbr) = {}
     \/ EffH(r, a, hbr)
     \/ \E q \in RetSetH(r, a, hbr) : i \in LinPast(q)
FCH(r, i, hbr) ==
  /\ i \in hbr
  /\ \/ i = 1
     \/ /\ FCH(r, bun[i].prev, hbr)
        /\ LET ok(h) == StmtFin(r, i, h, hbr) IN CountMet(r, i, hbr, ok)

FC(r, i) == FCH(r, i, hb[r])
RetSet(r, a) == RetSetH(r, a, hb[r])
RetiredFor(r, a) == RetSet(r, a) # {}
Active(r, a) == \E i \in Idxs : FC(r, i) /\ a \in bun[i].charter
Eff(r, a) == EffH(r, a, hb[r])
InForce(r, a) == Active(r, a) /\ ~RetiredFor(r, a)

HonestIdx(role) == {i \in Idxs : bun[i].role = role}
Has(role) == HonestIdx(role) # {}
Idx(role) == CHOOSE i \in HonestIdx(role) : TRUE
HR == IF \E i \in Idxs : ~bun[i].forged /\ bun[i].retires
      THEN CHOOSE i \in Idxs : ~bun[i].forged /\ bun[i].retires ELSE 0
HoldsRet(r) == HR # 0 /\ FC(r, HR)
HeadH == CHOOSE i \in Idxs : ~bun[i].forged /\ \A j \in Idxs : ~bun[j].forged => j <= i

(* ---- counting a row ------------------------------------------------------------------------- *)
Cl1(S) == S \cup UNION {Names(x) : x \in S \cap made}
Cl(S) == Cl1(Cl1(S))

AlgOK(r, id, anc) ==
  LET a == Alg(id) IN
  /\ a \in known[r] /\ Active(r, a)
  /\ (~RetiredFor(r, a) \/ Eff(r, a) \/ id \in anc)
RotOK(r, id, heldr, anc) == id \in made /\ id \in heldr /\ AlgOK(r, id, anc)
KeyOK(r, id, heldr, anc) ==
  CASE Key(id) = "u1" -> RotOK(r, "uRot", heldr, anc) /\ ~RotOK(r, "fRot", heldr, anc)
    [] Key(id) = "x"  -> RotOK(r, "fRot", heldr, anc) /\ ~RotOK(r, "uRot", heldr, anc)
    [] OTHER -> TRUE

Acked(r) == {id \in Slots : ackAt[r][id] # NoAck
                            /\ (~AckClock \/ \A q \in RetSet(r, "old") : ackAt[r][id] < bun[q].at)}
BundleAnc(r) == UNION {bun[j].cites : j \in UNION {LinPast(q) : q \in {q2 \in RetSet(r, "old") : FC(r, q2)}}}
NewOK(r, q, heldr) == q \in made /\ q \in heldr /\ AlgOK(r, q, {})
Anc0(r, heldr) ==
  Cl(BundleAnc(r) \cup Acked(r) \cup
     UNION {Names(q) : q \in {s \in Reatt : NewOK(r, s, heldr) /\ Key(s) \in Trust(r)}})
SameAnc(r, heldr) ==
  LET a0 == Anc0(r, heldr) IN
  UNION {Names(q) : q \in {s \in {"uRe", "xRe"} :
           NewOK(r, s, heldr) /\ KeyOK(r, s, heldr, IF GreatestFixpoint THEN a0 \cup Names(s) ELSE a0)}}
CiteAnc(r, heldr) ==
  IF CitationAnchors THEN UNION {Names(q) : q \in {s \in {"uB", "xCite"} : NewOK(r, s, heldr)}} ELSE {}
AncH(r, heldr) == IF NoAnchors THEN {} ELSE Cl(Anc0(r, heldr) \cup SameAnc(r, heldr) \cup CiteAnc(r, heldr))
Anc(r) == AncH(r, held[r])

CountsH(r, id, heldr) == LET anc == AncH(r, heldr) IN
  id \in made /\ id \in heldr /\ AlgOK(r, id, anc) /\ KeyOK(r, id, heldr, anc)
Counts(r, id) == CountsH(r, id, held[r])
\* the steward's admission rule: a row is held only when it verifies and counts as it arrives
Admit(r, id) == CountsH(r, id, held[r] \cup {id})
V(r, id) == IF id \notin held[r] THEN "none" ELSE IF Counts(r, id) THEN "valid" ELSE "notcounted"

(* ---- honest bundles ------------------------------------------------------------------------- *)
NewBundle(p, ch, seat, rec, kind, valg, forged, cites, t, role, adv) ==
  [prev |-> p, charter |-> ch, seat |-> seat, rec |-> rec, kind |-> kind, valg |-> valg,
   forged |-> forged, retires |-> (bun[p].charter \ ch # {}), cites |-> cites, at |-> t, role |-> role, adv |-> adv]

MkHonest(role, ch, seat, rec, cites) ==
  LET p == HeadH IN
  /\ Len(bun) < MaxBundles
  /\ bun' = Append(bun, NewBundle(p, ch, seat, rec, "change", [h \in Holders |-> bun[p].seat[h]],
                                  FALSE, cites, now + 1, role, {}))
  /\ now' = now + 1
  /\ lastAct' = role
  /\ UNCHANGED <<made, at, treNames, broken, held, hb, ackAt, known, unver>>

AllNew == [h \in Holders |-> "new"]
Add == /\ ~Has("add")
       /\ MkHonest("add", IF AddRetires THEN {"new"} ELSE bun[HeadH].charter \cup {"new"},
                   bun[HeadH].seat, bun[HeadH].rec, {})
Rot == /\ Has("add") /\ ~Has("rot") /\ "new" \in bun[HeadH].charter
       /\ MkHonest("rot", bun[HeadH].charter, AllNew, IF RetireOldRec THEN bun[HeadH].rec ELSE AllNew, {})
Retire == /\ HR = 0 /\ "old" \in bun[HeadH].charter
          /\ Has("rot") \/ RetireUnrotated
          /\ Has("add") \/ RetireEmpty
          /\ MkHonest("retire", bun[HeadH].charter \ {"old"}, bun[HeadH].seat, bun[HeadH].rec,
                      IF RetCites THEN made \cap {"uRot", "halt"} ELSE {})

(* ---- forged bundles ------------------------------------------------------------------------- *)
NForged == Cardinality({i \in Idxs : bun[i].forged})
SeatX(p) == [h \in Holders |-> IF h = H1 THEN "X" ELSE bun[p].seat[h]]
\* a forged change on predecessor p: every holder whose seat is forgeable or coerced speaks; it seats
\* the adversary's key for H1 and, where ret, retires the old suite and cites the forged rows
FSeat(p, ret) ==
  LET Sp == {h \in Holders : (bun[p].seat[h] \in Algs /\ Forgeable(bun[p].seat[h])) \/ h \in Coerced \/ h \in bun[p].adv}
      ch == IF ret THEN bun[p].charter \ {"old"} ELSE bun[p].charter IN
  /\ Len(bun) < MaxBundles /\ NForged < MaxForged
  /\ Sp # {} /\ ch # {}
  /\ (~ForgeAfterRet \/ HR # 0)
  /\ bun' = Append(bun, NewBundle(p, ch, IF AdvNewSeats /\ "new" \in ch THEN [h \in Holders |-> "new"] ELSE SeatX(p), bun[p].rec, "change",
                   [h \in Holders |-> IF h \in Sp THEN bun[p].seat[h] ELSE "none"], TRUE,
                   IF ret THEN made \cap Forged ELSE {}, now, "fseat", IF AdvNewSeats /\ "new" \in ch THEN Holders ELSE {}))
  /\ lastAct' = "forge"
  /\ UNCHANGED <<made, at, treNames, broken, now, held, hb, ackAt, known, unver>>
\* a forged recovery of H1 on predecessor p, under H1's committed recovery key
FRec(p, ret) ==
  /\ Len(bun) < MaxBundles /\ NForged < MaxForged
  /\ bun[p].rec[H1] \in Algs /\ (Forgeable(bun[p].rec[H1]) \/ H1 \in Coerced)
  /\ bun' = Append(bun, NewBundle(p, IF ~ret THEN bun[p].charter
                                     ELSE IF "new" \in bun[p].charter THEN bun[p].charter \ {"old"}
                                     ELSE bun[p].charter \cup {"new"},
                   SeatX(p), bun[p].rec, "recovery",
                   [h \in Holders |-> IF h = H1 THEN bun[p].rec[H1] ELSE "none"], TRUE, {}, now, "frec", {}))
  /\ lastAct' = "forge"
  /\ UNCHANGED <<made, at, treNames, broken, now, held, hb, ackAt, known, unver>>

(* ---- rows ----------------------------------------------------------------------------------- *)
MkRow(id, cond) ==
  /\ id \in ActiveSlots /\ id \notin made /\ cond
  /\ made' = made \cup {id} /\ at' = [at EXCEPT ![id] = now]
  /\ lastAct' = "row"
  /\ UNCHANGED <<bun, treNames, broken, now, held, hb, ackAt, known, unver>>
OldInWorld == "old" \in bun[HeadH].charter
HonestRow ==
  \/ MkRow("uA", OldInWorld)
  \/ MkRow("uRot", Has("add") /\ OldInWorld)
  \/ MkRow("halt", ~Has("rot"))
  \/ MkRow("uB", "uRot" \in made)
  \/ MkRow("uRe", {"uA", "uRot"} \subseteq made)
MkTRe ==
  LET S == {s \in {"uA", "uRot", "fA", "fRot"} : Counts("r1", s)} IN
  /\ "tRe" \in ActiveSlots /\ "tRe" \notin made /\ S # {}
  /\ HoldsRet("r1") \/ ReattLagging
  /\ made' = made \cup {"tRe"} /\ at' = [at EXCEPT !["tRe"] = now] /\ treNames' = S
  /\ lastAct' = "row"
  /\ UNCHANGED <<bun, broken, now, held, hb, ackAt, known, unver>>
AdvRow ==
  \/ MkRow("fA", Forgeable("old"))
  \/ MkRow("fRot", Forgeable("old"))
  \/ MkRow("xRe", "fRot" \in made)
  \/ MkRow("xCite", "fRot" \in made)

(* ---- the adversary breaks a scheme ---------------------------------------------------------- *)
Break == (~ForgeAfterRet \/ HoldsRet("r1")) /\ \E s \in Breakable \ broken :
           /\ broken' = broken \cup {s} /\ lastAct' = "break"
           /\ UNCHANGED <<bun, made, at, treNames, now, held, hb, ackAt, known, unver>>

(* ---- readers -------------------------------------------------------------------------------- *)
\* one or two rows arrive together (a row and the proof that travels with it), or are pulled again:
\* admitted only when each verifies and counts with the others; otherwise refused and not held
AdmitSet(r, S) == \A id \in S : CountsH(r, id, held[r] \cup S)
DeliverRows(r, S) ==
  /\ S # {} /\ S \subseteq made \ held[r] /\ Cardinality(S) <= 2
  /\ AdmitSet(r, S) \/ HoldUnverified
  /\ held' = [held EXCEPT ![r] = held[r] \cup S]
  /\ unver' = IF AdmitSet(r, S) THEN unver ELSE [unver EXCEPT ![r] = unver[r] \cup S]
  /\ lastAct' = "deliverRow"
  /\ UNCHANGED <<bun, made, at, treNames, broken, now, hb, ackAt, known>>
\* a bundle arrives: admitted only when it counts on the statements the reader can verify
DeliverBundle(r, i) ==
  /\ i \notin hb[r] /\ PreC(r, i, hb[r] \cup {i})
  /\ hb' = [hb EXCEPT ![r] = hb[r] \cup {i}]
  /\ lastAct' = IF bun[i].charter \ bun[bun[i].prev].charter # {} THEN "deliverAdd" ELSE "deliverBundle"
  /\ UNCHANGED <<bun, made, at, treNames, broken, now, held, ackAt, known, unver>>
Ack(r, id) ==
  /\ id \in OldRows /\ id \in held[r] /\ ackAt[r][id] = NoAck /\ Counts(r, id)
  /\ ackAt' = [ackAt EXCEPT ![r][id] = now]
  /\ lastAct' = "ack"
  /\ UNCHANGED <<bun, made, at, treNames, broken, now, held, hb, known, unver>>
Upgrade(r) ==
  /\ r \in Upgradable /\ "new" \notin known[r]
  /\ known' = [known EXCEPT ![r] = known[r] \cup {"new"}]
  /\ lastAct' = "upgrade"
  /\ UNCHANGED <<bun, made, at, treNames, broken, now, held, hb, ackAt, unver>>

Init == /\ bun = << [prev |-> 0, charter |-> {"old"}, seat |-> [h \in Holders |-> "old"],
                     rec |-> [h \in Holders |-> "old"], kind |-> "genesis", valg |-> [h \in Holders |-> "none"],
                     forged |-> FALSE, retires |-> FALSE, cites |-> {}, at |-> 0, role |-> "genesis", adv |-> {}] >>
        /\ made = {} /\ at = [s \in Slots |-> 0] /\ treNames = {} /\ broken = InitBroken /\ now = 0
        /\ held = [r \in R |-> {}] /\ hb = [r \in R |-> {1}]
        /\ ackAt = [r \in R |-> [s \in Slots |-> NoAck]] /\ known = [r \in R |-> InitKnown]
        /\ unver = [r \in R |-> {}] /\ lastAct = "init"

Next == \/ Add \/ Rot \/ Retire
        \/ \E p \in Idxs, ret \in BOOLEAN : FSeat(p, ret)
        \/ \E p \in Idxs, ret \in BOOLEAN : FRec(p, ret)
        \/ HonestRow \/ MkTRe \/ AdvRow \/ Break
        \/ \E r \in R : \/ \E a \in made, b \in made : b \in {a} \cup Names(a) /\ DeliverRows(r, {a, b})
                        \/ \E id \in Slots : Ack(r, id)
                        \/ \E i \in Idxs : DeliverBundle(r, i)
                        \/ Upgrade(r)
Spec == Init /\ [][Next]_vars

(* ---- properties ----------------------------------------------------------------------------- *)
AfterRet(f) == f \in made /\ HR # 0 /\ at[f] >= bun[HR].at

\* 1. A row forged after the retirement under the retired suite never counts for a reader holding it.
Inv_NoForgedCounts == \A r \in R : HoldsRet(r) => \A f \in Forged : AfterRet(f) => ~Counts(r, f)

\* 2. An honest old-suite row in an anchored past keeps counting after the retirement.
\*    The anchor here is the rule's own (the retiring bundle's past and the reader's acknowledgement),
\*    computed apart from the reader's code, so a reader that drops anchors is caught.
Inv_HonestKept == \A r \in R : HoldsRet(r) =>
  \A id \in {"uA", "uRot", "halt"} : (id \in held[r] /\ id \in Cl(BundleAnc(r) \cup Acked(r))) => Counts(r, id)

\* 3. Adding a suite (the add bundle, its delivery, a reader's upgrade) changes no held row's verdict.
AddStep == lastAct' \in {"add", "deliverAdd", "upgrade"}
Prop_AddNoVerdict ==
  [][AddStep => \A r \in R, id \in Slots : id \in held[r] => V(r, id)' = V(r, id)]_vars

\* The flood rule: no reader holds a row it did not verify and count under a suite in force.
Inv_NoUnverifiedHeld == \A r \in R : unver[r] = {}

\* 4. After the retirement nobody extends, forks or recovers the lineage by the break.
Inv_NoCapture == \A r \in R : HoldsRet(r) => \A i \in Idxs : bun[i].forged => ~FC(r, i)
\* 4(a) a reader that holds the honest retirement and its past, and implements the new suite, counts it
Inv_NoFreeze == \A r \in R : (HR # 0 /\ LinPast(HR) \subseteq hb[r] /\ "new" \in known[r]) => FC(r, HR)
\* 4(c) the retirement leaves every holder seated at a key of a suite in force
Inv_LineageLive == HR # 0 => \A h \in Holders : bun[HR].seat[h] \in bun[HR].charter
\* 4(b) and every recovery commitment at a key of a suite in force
Inv_RecoveryLive == HR # 0 => \A h \in Holders : bun[HR].rec[h] \in bun[HR].charter
\* 4(b) a recovery moves no suite: no counted recovery changes the charter
Inv_RecoveryKeepsSuites == \A r \in R, i \in Idxs :
  (bun[i].kind = "recovery" /\ FC(r, i)) => bun[i].charter = bun[bun[i].prev].charter
\* 4(d) an honest pre-signed halt still counts after the retirement
Inv_HaltKept == \A r \in R : (HoldsRet(r) /\ "halt" \in made) => Admit(r, "halt")
\* 4(e), 5. a rotation forged by an old-suite key after the retirement never moves the identity
Inv_NoTakeover == \A r \in R : (HoldsRet(r) /\ AfterRet("fRot")) => ~KeyOK(r, "xRe", held[r], Anc(r))

\* 5. A person whose key rotated before the retirement keeps it, for a reader that holds the rotation.
Inv_IdentityKept == \A r \in R :
  (HoldsRet(r) /\ "uRot" \in held[r] /\ ~("fRot" \in made /\ ~AfterRet("fRot")))
    => KeyOK(r, "uB", held[r], Anc(r))

\* 6. No bundle leaves the suites empty; no suite counts unanchored on fewer than two schemes.
Inv_NeverEmpty == \A i \in Idxs : bun[i].charter # {}
AccSch(r, a) == IF ~RetiredFor(r, a) THEN Sch(a)
                ELSE IF Eff(r, a) THEN Sch(a) \cap InForceSchH(r, hb[r]) ELSE {}
Inv_TwoAssumptions == \A r \in R, a \in Algs :
  (a \in known[r] /\ Active(r, a) /\ AccSch(r, a) # {}) => Cardinality(AccSch(r, a)) >= 2

\* (b) a refused honest new-suite row is admitted once the reader holds the add and the new software
Inv_RefusalTemporary == \A r \in R :
  (\E i \in Idxs : FC(r, i) /\ "new" \in bun[i].charter) /\ "new" \in known[r] /\ "uRot" \in held[r]
    /\ "fRot" \notin held[r] /\ "uB" \in made => ("uB" \in held[r] \/ Admit(r, "uB"))

\* Witnesses, each required to FAIL: the path is reached.
W_NoHonestLoss == \A r \in R : HoldsRet(r) => \A id \in {"uA", "uRot"} \cap made : Admit(r, id)
W_LagForged == \A r \in R : ~(HR # 0 /\ ~HoldsRet(r) /\ AfterRet("fA") /\ Counts(r, "fA"))
W_BehindStuck == \A r \in R : ~(HR # 0 /\ LinPast(HR) \subseteq hb[r] \cup {HR} /\ ~FC(r, HR)
                                  /\ "new" \notin known[r] /\ Counts(r, "fA") /\ AfterRet("fA"))
W_PreRetireKept == \A r \in R : ~(HoldsRet(r) /\ Counts(r, "fA"))
W_CaptureBeforeRet == \A r \in R, i \in Idxs : ~(bun[i].forged /\ FC(r, i))
W_Retired == HR = 0
=============================================================================
