------------------------------ MODULE KeyStand ------------------------------
(* Who a person's key is after a signature-suite retirement: the uncommitted (quorum) tier. Round six:
   the kernel's KS6 (round five: R, RevRule, VoidSigner) taken in, plus the adversary's void of its own
   forged rotation (xVoid) and a successor naming it (xRotN).
   The committed tier is the kernel's KeyCommit (attack/r3) and KeyCommit2 (attack/r4); this spec no
   longer carries a commit branch (round three showed it vacuous).

   Persons. U1 holds two old-suite keys, u10 and u12, on one self roster. U2 rotates u20 -> u21. U3 is
   dormant. A thief may steal u10 before the break.

   Rows, all signed under the old suite, indexed by the key whose standing they change. A rotation names
   nothing (generation 0) or names a void it follows (generation 1). A void names the rotation it ends.
     rot1, rot2   honest rotations (generation 0)          tRot   the thief's rotation of u10, before the break
     hVoid        U1's own void of rot1 (under u12)         hVoidT U1's void of the thief's rotation (under u12)
     rot1n        U1's re-rotation, naming hVoidT (generation 1)
     fRot1        a rotation u10 -> x forged after the break
     fRot3        a rotation of the dormant U3's key forged after the break
     fVoid        a void of rot1 forged under u12 after the break
     fRotN        a rotation forged after the break, naming fVoid (generation 1)
     fRev1        a revocation of u10 forged after the break

   Logs. Each log takes registrations in order while it is open. An honest registrant submits to every log
   and holds a receipt, with its position, from each log that accepts. A log in Withhold may refuse any
   registration. A log in Equiv accepts, then shows the retirement a checkpoint that drops honest entries
   or shows a forged entry first. Its checkpoint is void where it contradicts an honest receipt, once the
   receipt (the evidence) reaches the reader; with EvidenceStep the evidence arrives by its own step after
   the retirement, and the reader's evaluation is checked before and after it.

   The count rule: among generation-0 rotations of a key, a rotation wins where it is first in at least Q
   live checkpoints and no rival is first in Q (Q > n/2 is assumed).
   VoidRule = "removes" (the round-five rule): a void is not in the race; it ends the winner it names when
   it is in at least Q live checkpoints (a revocation of the key ends the winner whatever it is), and
   nothing takes the ended rotation's place. VoidRule = "race" (round four): voids race with rotations,
   first wins (F-Q). VoidRule = "enables" (plant): an ended winner's place goes to the generation-1 rotation
   that wins among those naming the void.
   Plants: RotOnly (round two), AnyLogFirst, NoEquivVoid, CountFork FALSE (the fork clause). *)
EXTENDS Naturals, FiniteSets

CONSTANTS Logs, Q, Withhold, Equiv, ThiefCase, RotOnly, AnyLogFirst, NoEquivVoid,
          ActiveRows,   \* the rows a configuration lets exist (each property needs only some)
          CountFork,    \* the count rule (FALSE: the fork clause of round three)
          NonAtomic,    \* an honest row reaches the logs one at a time, before or after the break
          VoidRule,     \* "removes" | "race" | "enables"
          EvidenceStep, \* the equivocation evidence reaches the reader by a step after the retirement
          R,            \* ROUND 5: receipts the person holds before it counts itself protected (R >= Q)
          RevRule,      \* ROUND 5: "whatever" (lane) | "precedes" (a revocation ends w only if it precedes w in Q live checkpoints)
          VoidSigner    \* ROUND 5: "old" (void signed under the broken suite; forgeable) | "new" (signed by the rotation's kept-suite key)

ASSUME Q * 2 > Cardinality(Logs) /\ Q <= Cardinality(Logs) /\ R >= Q /\ R <= Cardinality(Logs)

Keys == {"u10", "u20", "u30"}
KeyOf(id) == CASE id = "rot2" -> "u20"
               [] id = "fRot3" -> "u30"
               [] OTHER -> "u10"
HonestRows == {"rot1", "rot2", "hVoid", "hVoidT", "rot1n"}
ForgedRows == {"fRot1", "fRot3", "fVoid", "fRotN", "fRev1", "xVoid", "xRotN"}
Rows == HonestRows \cup ForgedRows \cup {"tRot"}
Gen0 == {"rot1", "rot2", "fRot1", "fRot3", "tRot"}
Gen1 == {"rot1n", "fRotN", "xRotN"}
Rotations == Gen0 \cup Gen1
HonestRotations == {"rot1", "rot2", "rot1n"}
Voids == {"hVoid", "hVoidT", "fVoid", "fRev1", "xVoid"}
Target(v) == CASE v \in {"hVoid", "fVoid"} -> "rot1" [] v = "hVoidT" -> "tRot" [] v = "xVoid" -> "fRot1"
                [] OTHER -> "any"
Names(r) == CASE r = "rot1n" -> "hVoidT" [] r = "fRotN" -> "fVoid" [] r = "xRotN" -> "xVoid" [] OTHER -> "none"
None == "none"
Absent == 99

VARIABLES phase, broken, made, before, pos, next, receipts, cpPos, qBefore, evid
vars == <<phase, broken, made, before, pos, next, receipts, cpPos, qBefore, evid>>

Init == /\ phase = 1 /\ broken = FALSE /\ made = {} /\ before = {}
        /\ pos = [L \in Logs |-> [id \in Rows |-> Absent]] /\ next = [L \in Logs |-> 1]
        /\ receipts = [L \in Logs |-> {}] /\ cpPos = [L \in Logs |-> [id \in Rows |-> Absent]]
        /\ qBefore = {} /\ evid = ~EvidenceStep

RegAt(S, id) == /\ pos' = [L \in Logs |-> IF L \in S THEN [pos[L] EXCEPT ![id] = next[L]] ELSE pos[L]]
                /\ next' = [L \in Logs |-> IF L \in S THEN next[L] + 1 ELSE next[L]]

\* what must exist before a row is made
Prereq(id) == CASE id = "hVoid" -> "rot1" \in made
                [] id = "hVoidT" -> "tRot" \in made
                [] id = "rot1n" -> "hVoidT" \in made
                [] id = "fRotN" -> "fVoid" \in made
                [] id = "xVoid" -> "fRot1" \in made
                [] id = "xRotN" -> "xVoid" \in made
                [] OTHER -> TRUE

MakeHonest(id, S) ==
  /\ id \in HonestRows \cap ActiveRows /\ id \notin made /\ Prereq(id)
  /\ IF NonAtomic THEN S # {} /\ S \subseteq Logs ELSE (Logs \ Withhold) \subseteq S /\ S \subseteq Logs
  /\ made' = made \cup {id} /\ before' = IF broken \/ phase = 2 THEN before ELSE before \cup {id}
  /\ IF phase = 1
     THEN RegAt(S, id) /\ receipts' = [L \in Logs |-> IF L \in S THEN receipts[L] \cup {id} ELSE receipts[L]]
     ELSE UNCHANGED <<pos, next, receipts>>
  /\ UNCHANGED <<phase, broken, cpPos, qBefore, evid>>
HonestLateReg(L, id) == /\ NonAtomic /\ phase = 1 /\ id \in made \cap HonestRows /\ pos[L][id] = Absent
                        /\ L \notin Withhold
                        /\ RegAt({L}, id) /\ receipts' = [receipts EXCEPT ![L] = @ \cup {id}]
                        /\ UNCHANGED <<phase, broken, made, before, cpPos, qBefore, evid>>
MakeForged(id) ==
  /\ id \in ActiveRows /\ id \notin made /\ Prereq(id)
  /\ IF id = "tRot" THEN ThiefCase /\ ~broken ELSE id \in ForgedRows /\ broken /\ (id = "fVoid" => VoidSigner = "old")
  /\ made' = made \cup {id} /\ UNCHANGED <<phase, broken, before, pos, next, receipts, cpPos, qBefore, evid>>
AdvReg(L, id) == /\ phase = 1 /\ id \in made \ HonestRows /\ pos[L][id] = Absent /\ RegAt({L}, id)
                 /\ UNCHANGED <<phase, broken, made, before, receipts, cpPos, qBefore, evid>>
Break == /\ ~broken /\ broken' = TRUE
         /\ qBefore' = {id \in made \cap HonestRows : Cardinality({L \in Logs : id \in receipts[L]}) >= R}
         /\ UNCHANGED <<phase, made, before, pos, next, receipts, cpPos, evid>>
Retire ==
  /\ phase = 1 /\ phase' = 2
  /\ \E drop \in [Equiv -> SUBSET HonestRows], lead \in [Equiv -> Rows \cup {None}] :
       /\ \A L \in Equiv : lead[L] \in {None} \cup {id \in Rows \ HonestRows : pos[L][id] # Absent}
       /\ cpPos' = [L \in Logs |-> IF L \notin Equiv THEN pos[L]
                     ELSE [id \in Rows |-> IF id \in drop[L] THEN Absent
                                           ELSE IF id = lead[L] THEN 0 ELSE pos[L][id]]]
  /\ UNCHANGED <<broken, made, before, pos, next, receipts, qBefore, evid>>
\* the equivocation evidence (a receipt and the checkpoint that contradicts it) reaches the reader
DeliverEvidence == /\ phase = 2 /\ ~evid /\ evid' = TRUE
                   /\ UNCHANGED <<phase, broken, made, before, pos, next, receipts, cpPos, qBefore>>

Next == Break \/ Retire \/ DeliverEvidence
        \/ (\E id \in Rows : MakeForged(id) \/ \E S \in SUBSET Logs : MakeHonest(id, S))
        \/ \E L \in Logs, id \in Rows : AdvReg(L, id) \/ HonestLateReg(L, id)
Spec == Init /\ [][Next]_vars

(* ---- the reader, after the retirement -------------------------------------------------------- *)
In(L, id) == cpPos[L][id] # Absent
Void(L) == /\ ~NoEquivVoid /\ evid /\ L \in Equiv
           /\ \/ \E id \in receipts[L] : ~In(L, id)
              \/ \E id \in receipts[L], x \in Rows : pos[L][id] < pos[L][x] /\ cpPos[L][x] < cpPos[L][id]
Live == {L \in Logs : ~Void(L)}
InQ(id) == id \in made /\ Cardinality({L \in Live : In(L, id)}) >= Q

\* the race set of a key
RotOnlyEnds == {v \in Voids : v \in made /\ \E L \in Live : In(L, v)}
Race(k, gen) == {id \in made : KeyOf(id) = k /\
                   IF VoidRule = "race" /\ ~RotOnly THEN id \in gen \cup Voids
                   ELSE IF RotOnly THEN id \in gen /\ ~(id = "rot1" /\ "fVoid" \in RotOnlyEnds)
                   ELSE id \in gen}
FirstIn(L, S) == LET T == {id \in S : In(L, id)} IN
                 IF T = {} THEN None ELSE CHOOSE id \in T : \A y \in T : cpPos[L][id] <= cpPos[L][y]
Wins(id, S) ==
  /\ id \in S
  /\ IF CountFork
     THEN /\ Cardinality({L \in Live : FirstIn(L, S) = id}) >= Q
          /\ ~\E y \in S \ {id} : Cardinality({L \in Live : FirstIn(L, S) = y}) >= Q
     ELSE /\ Cardinality({L \in Live : In(L, id)}) >= Q
          /\ \A L \in Live : In(L, id) => FirstIn(L, S) = id
          /\ AnyLogFirst \/ \A L \in Live : FirstIn(L, S) \in {None, id}
Winner0(k) == {id \in Race(k, Gen0) : Wins(id, Race(k, Gen0))}
\* a winner is ended by a void that names it and is in Q live checkpoints, or by a revocation of its key
EndOK(v, w) == IF RotOnly THEN v \in RotOnlyEnds
               ELSE IF v = "fRev1" /\ RevRule = "precedes"
                    THEN Cardinality({L \in Live : In(L, v) /\ (~In(L, w) \/ cpPos[L][v] < cpPos[L][w])}) >= Q
               ELSE IF VoidSigner = "new" /\ v = "hVoidT" THEN FALSE
               ELSE IF v = "xVoid" \/ (VoidSigner = "new" /\ v = "hVoid") THEN TRUE
               ELSE InQ(v)
Ending(w) == {v \in Voids \cap made : (Target(v) = w \/ (v = "fRev1" /\ KeyOf(w) = "u10")) /\ EndOK(v, w)}
Ended(w) == IF VoidRule = "race" THEN FALSE ELSE Ending(w) # {}
Gen1Race(k, w) == {id \in Gen1 \cap made : KeyOf(id) = k /\ Names(id) \in Ending(w)}
Successor(k) ==
  LET W == {w \in Winner0(k) : w \in Rotations} IN
  IF VoidRule = "enables"
  THEN UNION {IF Ended(w) THEN {g \in Gen1Race(k, w) : Wins(g, Gen1Race(k, w))} ELSE {w} : w \in W}
  ELSE {w \in W : ~Ended(w)}

Done == phase = 2
QB(id) == IF broken THEN id \in qBefore ELSE Cardinality({L \in Logs : id \in receipts[L]}) >= R
\* No forged or stolen rotation stands for a person with a Q-receipted honest row; for anyone at all.
Inv_QNoTakeover == Done => \A k \in {"u10", "u20"} :
  (\E id \in HonestRows : KeyOf(id) = k /\ id \in made /\ QB(id)) => Successor(k) \subseteq HonestRotations
Inv_NoTakeover == Done => \A k \in Keys : Successor(k) \subseteq HonestRotations
\* A Q-receipted rotation that nothing names keeps its standing.
Inv_QKept == Done => \A id \in {"rot1", "rot2"} :
  (id \in made /\ QB(id) /\ ~\E v \in Voids \cap made : Target(v) \in {id, "any"} /\ KeyOf(v) = KeyOf(id))
    => id \in Successor(KeyOf(id))
\* ROUND 5: a Q-receipted rotation stands unless the person's own void names it (forged voids and revocations included)
Inv_QKeptAll == Done => \A id \in {"rot1", "rot2"} :
  (id \in made /\ QB(id) /\ ~("hVoid" \in made /\ Target("hVoid") = id)) => id \in Successor(KeyOf(id))
Inv_QNoTakeoverW == (Done /\ evid) => \A k \in {"u10", "u20"} :
  (\E id \in HonestRows : KeyOf(id) = k /\ id \in made /\ QB(id)) => Successor(k) \subseteq HonestRotations
Inv_VoidWorksNew == Done => (("hVoid" \in made /\ "rot1" \in made) => "rot1" \notin Successor("u10"))
\* F-Q: U1's own Q-receipted void of rot1 takes effect.
Inv_VoidWorks == Done => (("hVoid" \in made /\ QB("hVoid") /\ "rot1" \in made) => "rot1" \notin Successor("u10"))
\* The thief's rotation, voided by U1 under its other key with Q receipts, does not stand.
Inv_ThiefVoided == Done => (("hVoidT" \in made /\ QB("hVoidT")) => "tRot" \notin Successor("u10"))
\* Required to fail under "removes": U1's re-rotation after voiding the thief stands.
Inv_RecoveryRotates == Done => (("rot1n" \in made /\ QB("rot1n") /\ QB("hVoidT") /\ Winner0("u10") = {"tRot"})
                                  => "rot1n" \in Successor("u10"))
\* Witness, required to fail: a void forged in the break window ends a Q-receipted rotation.
W_ForgedVoidEnds == ~(Done /\ "rot1" \in made /\ QB("rot1") /\ "fVoid" \in made /\ "rot1" \notin Successor("u10")
                      /\ "hVoid" \notin made)
=============================================================================
