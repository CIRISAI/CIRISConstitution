------------------------------ MODULE Chain6 ------------------------------
(* ROUND 5 (kernel). Two consecutive rotations of one person under the count rule, a void that ends
   and never enables. Suite A breaks and retires, then suite B (the kept suite of hop 1) breaks and retires.
     hop 1  key k0 (suite A):  honest rot1 (k0 -> k1), forged f1 (k0 -> x), forged void fv1 of rot1 (under k0)
     hop 2  key k1 (suite B):  honest rot2 (k1 -> k2), forged f2 (k1 -> y)
   Each log keeps one append-only order. The reader evaluates hop 1 at the checkpoint of the A retirement
   (cpA) and hop 2 at the checkpoint of the B retirement (cpB). An equivocating log chooses what it shows
   at each retirement independently. A log whose receipt contradicts either checkpoint is void once the
   evidence arrives (EvidenceStep: a step after the last retirement; invariants also checked before it).
   The count rule per hop: first in >= Q live checkpoints and no rival first in Q. A void is in no race:
   it ends the winner it names when it is in >= Q live cpA checkpoints. Hop 2 stands only on a standing hop 1. *)
EXTENDS Naturals, FiniteSets
CONSTANTS Logs, Q, R, Withhold, Equiv, ActiveRows, EvidenceStep, MixedLie, NonAtomic, NonAtomicHop2Only
ASSUME Q * 2 > Cardinality(Logs)
Honest == {"rot1", "rot2"}
Forged == {"f1", "f2", "fv1"}
Rows == Honest \cup Forged
Hop(id) == IF id \in {"rot2", "f2"} THEN 2 ELSE 1
Absent == 99
None == "none"
VARIABLES bA, rA, bB, rB, made, pos, next, receipts, cpA, cpB, qA, qB, evid
vars == <<bA, rA, bB, rB, made, pos, next, receipts, cpA, cpB, qA, qB, evid>>
Init == /\ bA = FALSE /\ rA = FALSE /\ bB = FALSE /\ rB = FALSE /\ made = {}
        /\ pos = [L \in Logs |-> [id \in Rows |-> Absent]] /\ next = [L \in Logs |-> 1]
        /\ receipts = [L \in Logs |-> {}]
        /\ cpA = [L \in Logs |-> [id \in Rows |-> Absent]] /\ cpB = cpA
        /\ qA = FALSE /\ qB = FALSE /\ evid = ~EvidenceStep
RegAt(S, id) == /\ pos' = [L \in Logs |-> IF L \in S THEN [pos[L] EXCEPT ![id] = next[L]] ELSE pos[L]]
                /\ next' = [L \in Logs |-> IF L \in S THEN next[L] + 1 ELSE next[L]]
\* an honest row is made before the break of its hop's suite, registered at every log that accepts, receipted
MakeHonest(id, S) ==
  /\ id \in Honest \cap ActiveRows /\ id \notin made /\ (id = "rot2" => "rot1" \in made)
  /\ IF Hop(id) = 1 THEN ~bA /\ ~rA ELSE ~bB /\ ~rB
  /\ IF NonAtomic /\ (Hop(id) = 2 \/ ~NonAtomicHop2Only)
     THEN S \subseteq Logs \ Withhold /\ Cardinality(S) >= R
     ELSE (Logs \ Withhold) \subseteq S /\ S \subseteq Logs
  /\ made' = made \cup {id} /\ RegAt(S, id)
  /\ receipts' = [L \in Logs |-> IF L \in S THEN receipts[L] \cup {id} ELSE receipts[L]]
  /\ UNCHANGED <<bA, rA, bB, rB, cpA, cpB, qA, qB, evid>>
MakeForged(id) ==
  /\ id \in Forged \cap ActiveRows /\ id \notin made
  /\ IF Hop(id) = 1 THEN bA ELSE bB
  /\ made' = made \cup {id} /\ UNCHANGED <<bA, rA, bB, rB, pos, next, receipts, cpA, cpB, qA, qB, evid>>
AdvReg(L, id) == /\ id \in made \cap Forged /\ pos[L][id] = Absent
                 /\ IF Hop(id) = 1 THEN ~rA ELSE ~rB
                 /\ RegAt({L}, id) /\ UNCHANGED <<bA, rA, bB, rB, made, receipts, cpA, cpB, qA, qB, evid>>
BreakA == /\ ~bA /\ bA' = TRUE /\ qA' = (Cardinality({L \in Logs : "rot1" \in receipts[L]}) >= R /\ "rot1" \in made)
          /\ UNCHANGED <<rA, bB, rB, made, pos, next, receipts, cpA, cpB, qB, evid>>
BreakB == /\ bA /\ ~bB /\ bB' = TRUE /\ qB' = (Cardinality({L \in Logs : "rot2" \in receipts[L]}) >= R /\ "rot2" \in made)
          /\ UNCHANGED <<bA, rA, rB, made, pos, next, receipts, cpA, cpB, qA, evid>>
RetireA == /\ ~rA /\ rA' = TRUE
           /\ \E drop \in [Equiv -> SUBSET Honest], lead \in [Equiv -> Rows \cup {None}] :
                /\ \A L \in Equiv : lead[L] \in {None} \cup {id \in Forged : pos[L][id] # Absent}
                /\ cpA' = [L \in Logs |-> IF L \notin Equiv THEN pos[L]
                      ELSE [id \in Rows |-> IF id \in drop[L] THEN Absent ELSE IF id = lead[L] THEN 0 ELSE pos[L][id]]]
           /\ UNCHANGED <<bA, bB, rB, made, pos, next, receipts, cpB, qA, qB, evid>>
RetireB == /\ rA /\ ~rB /\ rB' = TRUE
           /\ \E drop \in [Equiv -> SUBSET Honest], lead \in [Equiv -> Rows \cup {None}] :
                /\ \A L \in Equiv : lead[L] \in {None} \cup {id \in Forged : pos[L][id] # Absent}
                /\ cpB' = [L \in Logs |-> IF L \notin Equiv THEN pos[L]
                      ELSE [id \in Rows |-> IF id \in drop[L] THEN Absent ELSE IF id = lead[L] THEN 0 ELSE pos[L][id]]]
           /\ UNCHANGED <<bA, rA, bB, made, pos, next, receipts, cpA, qA, qB, evid>>
Deliver == /\ rB /\ ~evid /\ evid' = TRUE /\ UNCHANGED <<bA, rA, bB, rB, made, pos, next, receipts, cpA, cpB, qA, qB>>
Next == BreakA \/ BreakB \/ RetireA \/ RetireB \/ Deliver
        \/ (\E id \in Rows : MakeForged(id) \/ (\E S \in SUBSET Logs : MakeHonest(id, S)))
        \/ (\E L \in Logs, i3 \in Rows : AdvReg(L, i3))
Spec == Init /\ [][Next]_vars

(* ---- the reader ---- *)
InA(L, id) == cpA[L][id] # Absent
InB(L, id) == cpB[L][id] # Absent
\* a log is void once the evidence is in and a receipt it holds contradicts what it showed
BadAt(cp, L) == (\E i1 \in receipts[L] : cp[L][i1] = Absent)
                \/ (\E i2 \in receipts[L], x \in Rows : pos[L][i2] < pos[L][x] /\ cp[L][x] < cp[L][i2])
Void(L) == evid /\ L \in Equiv /\ (BadAt(cpA, L) \/ BadAt(cpB, L))
Live == {L \in Logs : ~Void(L)}
FirstIn(In(_, _), cp, L, S) ==
  LET T == {id \in S : In(L, id)} IN IF T = {} THEN None ELSE CHOOSE id \in T : \A y \in T : cp[L][id] <= cp[L][y]
S1 == {id \in made : id \in {"rot1", "f1"}}
S2 == {id \in made : id \in {"rot2", "f2"}}
W1 == {id \in S1 : Cardinality({L \in Live : FirstIn(InA, cpA, L, S1) = id}) >= Q
                   /\ ~\E y \in S1 \ {id} : Cardinality({L \in Live : FirstIn(InA, cpA, L, S1) = y}) >= Q}
W2 == {id \in S2 : Cardinality({L \in Live : FirstIn(InB, cpB, L, S2) = id}) >= Q
                   /\ ~\E y \in S2 \ {id} : Cardinality({L \in Live : FirstIn(InB, cpB, L, S2) = y}) >= Q}
Ends1 == "fv1" \in made /\ Cardinality({L \in Live : InA(L, "fv1")}) >= Q
Succ1 == IF Ends1 THEN {} ELSE W1
\* hop 2 stands only on the honest key k1, i.e. on a standing rot1
Succ2 == IF "rot1" \in Succ1 THEN W2 ELSE {}
Done == rB
Inv_NoTakeover == Done => ((qA => Succ1 \subseteq {"rot1"}) /\ (qA /\ qB => Succ2 \subseteq {"rot2"}))
Inv_Kept == Done => ((qA /\ qB /\ "fv1" \notin made) => ("rot1" \in Succ1 /\ "rot2" \in Succ2))
Inv_NoTakeoverW == (Done /\ evid) => ((qA => Succ1 \subseteq {"rot1"}) /\ (qA /\ qB => Succ2 \subseteq {"rot2"}))
Inv_KeptAny == Done => ((qA /\ qB) => ("rot1" \in Succ1 /\ "rot2" \in Succ2))
Inv_Kept1 == Done => ((qA /\ "fv1" \notin made) => "rot1" \in Succ1)
=============================================================================
