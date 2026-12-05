------------------------------ MODULE KeyCommit2 ------------------------------
(* Round 4 (kernel team): KeyCommit at depth. Honest records <<g,s>>: generation g in 0..G, key in suite s.
   R0 = <<0,1>>. Commit(r) = the successor records <<g+1,t>> for t in Cs (a Merkle root over those options);
   the last generation G commits to nothing (uncommitted tier: any row signed by its key stands).
   A suite s is broken at brk >= s (break = retirement, simplified); the adversary signs for any key in a
   broken suite and for its own key X. An honest rotation R -> T needs T in Commit(R) and suite(T) > brk.
   Pop: the successor key must also sign the row (proof of possession), so the adversary needs Can(suite T)
   to name T in a row. Hidden: unchosen options are Merkle leaves nobody but the person knows; the adversary
   can only name a successor the person has already revealed. Digests: DigA (and DigB, Composite) let the
   adversary open a commitment with its own record X.  Bound identity throughout (a row names the record). *)
EXTENDS Naturals, FiniteSets
CONSTANTS G, Cs, MaxBrk, Pop, Hidden, Composite, DigOn, AllowB

Suites == 1..3
Recs == {<<g,s>> : g \in 0..G, s \in Suites}
R0 == <<0,1>>
X == <<9,9>>
Suite(r) == r[2]
Commit(r) == IF r[1] = G THEN {} ELSE {<<r[1]+1, t>> : t \in Cs}
None == <<7,7>>

VARIABLES brk, digA, digB, cur, rows
vars == <<brk, digA, digB, cur, rows>>
Can(s) == brk >= s
Init == brk = 0 /\ digA = FALSE /\ digB = FALSE /\ cur = None /\ rows = {}

Enroll == cur = None /\ brk = 0 /\ cur' = R0 /\ UNCHANGED <<brk, digA, digB, rows>>
Rot == \E t \in Commit(cur) :
         /\ cur # None /\ Suite(t) > brk /\ cur' = t /\ rows' = rows \cup {<<cur,t>>}
         /\ UNCHANGED <<brk, digA, digB>>
Brk == brk < MaxBrk /\ brk' = brk + 1 /\ UNCHANGED <<digA, digB, cur, rows>>
BrkA == DigOn /\ ~digA /\ digA' = TRUE /\ UNCHANGED <<brk, digB, cur, rows>>
BrkB == DigOn /\ AllowB /\ ~digB /\ digB' = TRUE /\ UNCHANGED <<brk, digA, cur, rows>>
Next == Enroll \/ Rot \/ Brk \/ BrkA \/ BrkB
Spec == Init /\ [][Next]_vars

DigBreak == IF Composite THEN digA /\ digB ELSE digA
Revealed == {p[2] : p \in rows}
Visited == {p[1] : p \in rows} \cup (IF cur = None THEN {} ELSE {cur})
\* what the adversary can make stand as the successor of honest record r
AdvSucc(r) ==
  IF ~Can(Suite(r)) THEN {}
  ELSE (IF Commit(r) = {} \/ DigBreak THEN {X} ELSE {})
       \cup {t \in Commit(r) : (~Hidden \/ t \in Revealed) /\ (~Pop \/ Can(Suite(t)))}
Succ(r) == {p[2] : p \in {q \in rows : q[1] = r}} \cup AdvSucc(r)
Chain == Visited
Inv_NoTakeover == \A r \in Chain : r[1] < G => X \notin Succ(r)
Inv_NoTakeoverEnd == \A r \in Chain : r[1] = G => X \notin Succ(r)
Inv_NoFork == \A r \in Chain : (\E p \in rows : p[1] = r) => Cardinality(Succ(r)) = 1
Inv_CanRotate == (cur # None /\ cur[1] < G) => \E t \in Commit(cur) : Suite(t) > brk
=============================================================================
