------------------------------ MODULE RowChurn ------------------------------
(* Rows across a signature-suite retirement, round two: the causal anchor (a log checkpoint the retiring
   bundle cites), two persons, removal rows, and the clock rule of round one kept as a plant.

   The lineage is honest and fixed: phase 1 {old}, phase 2 {old, new} (the add), phase 3 {new} (the
   retirement A). Each reader holds a prefix (delivery is the adversary's). The true instant `now`
   advances at the add and at the retirement; `retAt` is A's asserted_at.

   The log. A log under a kept suite and a kept digest (a Transparency Service log, CC 2.6.1.11) takes
   any row anyone registers while it is open, in order. A's charter is signed with the log's checkpoint
   as it stands at the retirement (`cp`): every row registered before A is in A's past by an inclusion
   proof. An owner registers its own rows as it makes them, or omits to; a reader registers a row when it
   acknowledges it (its acknowledgement enters the log only while the log is open); the adversary
   registers any row it has made. Registration is the owner's own act and the adversary cannot block it.

   The rows (U1 and U2 are persons; u10, u20 their genesis keys under old; u11, u21 their new keys):
     g      U1's grant under u10              w     U1's withdrawal of g under u10 (a removal)
     rot1   U1's rotation u10 -> u11          rot2  U2's rotation u20 -> u21
     reA    U1's re-attestation of g under u11 (same issuer, new suite)
     gN     U1's re-issue of g under u11
     fRot1  a rotation u10 -> x forged once old is broken
     fw     a withdrawal of g forged under u10        fRev1 a revocation of u10 forged under u10
   A retired-suite row counts for a reader that holds A only where it is anchored: in the checkpoint A
   cites (with what it names), or named by a same-issuer re-attestation under a key whose standing does
   not rest on what it re-attests. Rules (switches off where the configuration closes):
     fail closed: a retired-suite removal keeps its removal effect without an anchor (NoFailClosed off);
     immunity: a retired-suite revocation never voids an anchored rotation into a kept suite
       (NoImmunity off), and never voids a removal;
     first rotation: after the retirement a rotation of a retired-suite key is anchored only with a
       proof that it is the first rotation of that key in the checkpoint (NoFirstProof off); a later
       rotation of the same key is never anchored.
   Plants: ClockRule (round one: an acknowledgement anchors when the reader's own clock read before
   retAt; r1's clock is ClockR1 = "slow", "fast" or "true"), OracleCites (round one: A cites what the
   holders happen to hold, which the adversary feeds), NoFailClosed, NoImmunity, NoFirstProof (an
   inclusion proof alone anchors a rotation). *)
EXTENDS Naturals, FiniteSets

CONSTANTS OldSch, InitBroken, Breakable, ClockR1,
          Readers,       \* {"r1"} or {"r1", "r2"}
          ActiveSlots,   \* the rows a configuration lets exist (each property needs only some)
          ClockRule, OracleCites, NoFailClosed, NoImmunity,
          NoFirstProof,  \* an inclusion proof alone anchors a rotation (no proof it is the first)
          Logs,          \* the logs whose checkpoints the retirement cites, e.g. {"L1"} or {"L1", "L2"}
          AnyLogFirst,   \* a rotation is first if it is first in any one cited log
          GrantRule      \* round seven: "anchored" (round two: an anchored old-suite grant counts) |
                         \* "reattested" (it counts only through a registered kept-suite re-attestation)
FirstAnyway == OracleCites \/ NoFirstProof

R == Readers
Honest == {"g", "w", "rot1", "rot2", "reA", "gN"}
Forged == {"fRot1", "fw", "fRev1", "fg"}
Slots == Honest \cup Forged
OldRows == {"g", "w", "rot1", "rot2", "fRot1", "fw", "fRev1", "fg"}
Removals == {"w", "fw"}
Names(id) == IF id = "reA" THEN {"g"} ELSE {}
NoT == 9

VARIABLES phase, now, retAt, broken, made, mkAt, reg, logged, firstRot, cp, cpFirst, hk,
          ph, held, ackLocal, ackReal
vars == <<phase, now, retAt, broken, made, mkAt, reg, logged, firstRot, cp, cpFirst, hk,
          ph, held, ackLocal, ackReal>>

OldForgeable == OldSch \subseteq broken
Retired(r) == ph[r] = 3
OldIn(r) == ph[r] <= 2
LocalNow(r) == CASE r = "r1" /\ ClockR1 = "slow" -> IF now = 0 THEN 0 ELSE now - 1
                 [] r = "r1" /\ ClockR1 = "fast" -> now + 1
                 [] OTHER -> now

(* ---- what a reader holds as anchored ------------------------------------------------------- *)
Base(r) == IF ClockRule THEN {id \in Slots : ackLocal[r][id] < retAt} ELSE UNION {cp[L] : L \in Logs}
Cl(S) == S \cup UNION {Names(x) : x \in S}

\* a forged revocation of u10 counts: under old while old is in force, or as a fail-closed removal
RevEff(r, hr, anc) == "fRev1" \in hr /\ (OldIn(r) \/ "fRev1" \in anc \/ ~NoFailClosed)
\* after the retirement a rotation of u10 is anchored only with a proof that it is the first rotation
\* of u10 in the checkpoint (the log is indexed by the rotated key)
\* with several logs: first in a log that has it, and no cited log has another rotation of the key first
FirstOK(id) == \/ id \notin {"rot1", "fRot1"} \/ ClockRule \/ FirstAnyway
               \/ /\ \E L \in Logs : cpFirst[L] = id
                  /\ AnyLogFirst \/ \A L \in Logs : cpFirst[L] \in {"none", id}
AgreedFirst == IF \E id \in {"rot1", "fRot1"} : \A L \in Logs : cpFirst[L] \in {"none", id}
               THEN CHOOSE id \in {"rot1", "fRot1"} : \A L \in Logs : cpFirst[L] \in {"none", id} ELSE "none"
RotIn(r, id, hr, anc) == id \in made /\ id \in hr /\ (OldIn(r) \/ (id \in anc /\ FirstOK(id)))
RotStands(r, id, hr, anc) ==
  /\ RotIn(r, id, hr, anc)
  /\ (id = "rot1" \/ id = "fRot1") =>
       ~(RevEff(r, hr, anc) /\ ~(Retired(r) /\ id \in anc /\ ~NoImmunity))
\* which rotation of u10 hands on: both standing in the checkpoint, the earlier in the log; otherwise rivals
Winner(r, hr, anc) ==
  LET t == RotStands(r, "rot1", hr, anc)  f == RotStands(r, "fRot1", hr, anc) IN
  CASE t /\ ~f -> "rot1"
    [] f /\ ~t -> "fRot1"
    [] t /\ f /\ Retired(r) /\ ~ClockRule /\ {"rot1", "fRot1"} \subseteq UNION {cp[L] : L \in Logs} -> AgreedFirst
    [] OTHER -> "none"
U1New(r, hr, anc) == Winner(r, hr, anc) = "rot1"
XKey(r, hr, anc) == Winner(r, hr, anc) = "fRot1"
U2New(r, hr, anc) == RotStands(r, "rot2", hr, anc)

\* the anchor: the checkpoint, plus what a same-issuer re-attestation names, its key's standing
\* judged without it
Anc(r, hr) ==
  LET a0 == Cl(Base(r)) IN
  IF "reA" \in hr /\ "reA" \in made /\ ph[r] >= 2 /\ U1New(r, hr, a0) THEN a0 \cup Names("reA") ELSE a0

CountsH(r, id, hr) ==
  LET anc == Anc(r, hr) IN
  /\ id \in made /\ id \in hr
  /\ CASE id \in {"rot1", "rot2", "fRot1"} -> RotIn(r, id, hr, anc)
       [] id \in Removals \cup {"fRev1"} -> OldIn(r) \/ id \in anc \/ ~NoFailClosed
       [] id = "g" -> IF GrantRule = "reattested"
                      THEN OldIn(r) \/ ("reA" \in hr /\ "reA" \in UNION {cp[L] : L \in Logs} /\ U1New(r, hr, anc))
                      ELSE (OldIn(r) \/ id \in anc) /\ ~RevEff(r, hr, anc)
       \* a grant forged under u10 in the break window; under "reattested" nothing re-attests it
       [] id = "fg" -> IF GrantRule = "reattested" THEN OldIn(r) ELSE OldIn(r) \/ id \in anc
       [] OTHER -> ph[r] >= 2 /\ U1New(r, hr, anc)
Counts(r, id) == CountsH(r, id, held[r])
Admit(r, id) == CountsH(r, id, held[r] \cup {id})
RemovalEff(r, id) == id \in held[r] /\ Counts(r, id)
GrantViaG(r) == Counts(r, "g") /\ ~RemovalEff(r, "w") /\ ~RemovalEff(r, "fw")
GrantInForce(r) == GrantViaG(r) \/ Counts(r, "gN")

(* ---- actions ------------------------------------------------------------------------------- *)
Step(p) == /\ phase = p /\ phase' = p + 1 /\ now' = now + 1
           /\ retAt' = IF p = 2 THEN now + 1 ELSE retAt
           /\ cp' = IF p = 2 THEN [L \in Logs |-> IF OracleCites THEN hk ELSE logged[L]] ELSE cp
           /\ cpFirst' = IF p = 2 THEN [L \in Logs |-> IF OracleCites THEN "none" ELSE firstRot[L]] ELSE cpFirst
           /\ UNCHANGED <<broken, made, mkAt, reg, logged, firstRot, hk, ph, held, ackLocal, ackReal>>
\* registration of id in the logs S
Log(S, id) == /\ logged' = [L \in Logs |-> IF L \in S THEN logged[L] \cup {id} ELSE logged[L]]
              /\ firstRot' = [L \in Logs |-> IF L \in S /\ firstRot[L] = "none" /\ id \in {"rot1", "fRot1"}
                                              THEN id ELSE firstRot[L]]
MkRow(id, cond, S) ==
  /\ id \in ActiveSlots /\ id \notin made /\ cond /\ (S # {} => phase <= 2)
  /\ made' = made \cup {id} /\ mkAt' = [mkAt EXCEPT ![id] = now]
  /\ IF S # {} THEN reg' = reg \cup {id} /\ Log(S, id) ELSE UNCHANGED <<reg, logged, firstRot>>
  /\ UNCHANGED <<phase, now, retAt, broken, cp, cpFirst, hk, ph, held, ackLocal, ackReal>>
Make(id, register) ==
  CASE id = "g" -> MkRow(id, phase <= 2, register)
    [] id = "w" -> MkRow(id, phase <= 2 /\ "g" \in made, register)
    [] id \in {"rot1", "rot2"} -> MkRow(id, phase = 2, register)
    [] id = "reA" -> MkRow(id, phase >= 2 /\ {"g", "rot1"} \subseteq made, register)
    [] id = "gN" -> MkRow(id, phase >= 2 /\ "rot1" \in made /\ "w" \notin made, register)
    [] id = "fRot1" -> MkRow(id, OldForgeable, register)
    [] id \in {"fw", "fRev1"} -> MkRow(id, OldForgeable /\ (id = "fw" => "g" \in made), register)
    [] id = "fg" -> MkRow(id, OldForgeable, register)
\* the adversary registers a forged row it made while the log is open, or feeds a row to the holders
AdvLog(L, id) == /\ id \in made \cap Forged /\ id \notin logged[L] /\ phase <= 2 /\ Log({L}, id)
              /\ UNCHANGED <<phase, now, retAt, broken, made, mkAt, reg, cp, cpFirst, hk, ph, held, ackLocal, ackReal>>
FeedHolders(id) == /\ id \in made \ hk /\ phase <= 2 /\ hk' = hk \cup {id}
                   /\ UNCHANGED <<phase, now, retAt, broken, made, mkAt, reg, logged, firstRot, cp, cpFirst, ph, held, ackLocal, ackReal>>
Break == \E s \in Breakable \ broken : broken' = broken \cup {s}
           /\ UNCHANGED <<phase, now, retAt, made, mkAt, reg, logged, firstRot, cp, cpFirst, hk, ph, held, ackLocal, ackReal>>
DeliverPhase(r) == /\ ph[r] < phase /\ ph' = [ph EXCEPT ![r] = ph[r] + 1]
                   /\ UNCHANGED <<phase, now, retAt, broken, made, mkAt, reg, logged, firstRot, cp, cpFirst, hk, held, ackLocal, ackReal>>
DeliverRow(r, id) == /\ id \in made \ held[r] /\ Admit(r, id) /\ held' = [held EXCEPT ![r] = held[r] \cup {id}]
                     /\ UNCHANGED <<phase, now, retAt, broken, made, mkAt, reg, logged, firstRot, cp, cpFirst, hk, ph, ackLocal, ackReal>>
\* an acknowledgement: recorded by the reader's own clock, and registered while the log is open
Ack(r, id, L) ==
  /\ id \in held[r] /\ id \in OldRows /\ ackReal[r][id] = NoT /\ Counts(r, id)
  /\ ackLocal' = [ackLocal EXCEPT ![r][id] = LocalNow(r)] /\ ackReal' = [ackReal EXCEPT ![r][id] = now]
  /\ IF phase <= 2 THEN Log({L}, id) ELSE UNCHANGED <<logged, firstRot>>
  /\ UNCHANGED <<phase, now, retAt, broken, made, mkAt, reg, cp, cpFirst, hk, ph, held>>

Init == /\ phase = 1 /\ now = 0 /\ retAt = NoT /\ broken = InitBroken /\ made = {}
        /\ mkAt = [s \in Slots |-> NoT] /\ reg = {} /\ logged = [L \in Logs |-> {}] /\ firstRot = [L \in Logs |-> "none"]
        /\ cp = [L \in Logs |-> {}] /\ cpFirst = [L \in Logs |-> "none"] /\ hk = {} /\ ph = [r \in R |-> 1] /\ held = [r \in R |-> {}]
        /\ ackLocal = [r \in R |-> [s \in Slots |-> NoT]] /\ ackReal = [r \in R |-> [s \in Slots |-> NoT]]

Next == \/ Step(1) \/ Step(2) \/ Break
        \/ \E id \in Slots, S \in SUBSET Logs : Make(id, S)
        \/ \E id \in Slots : (\E L \in Logs : AdvLog(L, id)) \/ (OracleCites /\ FeedHolders(id))
        \/ \E r \in R : DeliverPhase(r) \/ \E id \in Slots : DeliverRow(r, id) \/ \E L \in Logs : Ack(r, id, L)
Spec == Init /\ [][Next]_vars

(* ---- properties ---------------------------------------------------------------------------- *)
After(id) == id \in made /\ mkAt[id] >= retAt
Before(id) == id \in made /\ mkAt[id] < retAt
H(r) == held[r]

\* 1, 5. A rotation forged after the retirement never moves U1's identity for a reader holding it.
Inv_NoForgedStanding == \A r \in R : (Retired(r) /\ After("fRot1")) => ~XKey(r, H(r), Anc(r, H(r)))
\* F3 (ii). Unless the forgery entered the log before U1's own rotation, it never takes U1's identity.
AdvFirstAll == (\A L \in Logs : firstRot[L] \in {"none", "fRot1"}) /\ \E L \in Logs : firstRot[L] = "fRot1"
TrueFirstAll == (\A L \in Logs : firstRot[L] \in {"none", "rot1"}) /\ \E L \in Logs : firstRot[L] = "rot1"
Inv_NoTakeover == \A r \in R : (Retired(r) /\ ~(AdvFirstAll /\ Before("fRot1")))
                                 => ~XKey(r, H(r), Anc(r, H(r)))
\* F3 (i). A person who registered its rotation keeps its new key for every reader holding the retirement,
\* including one that never saw the rotation before it.
Inv_U2Kept == \A r \in R : (Retired(r) /\ "rot2" \in reg)
                             => IF "rot2" \in H(r) THEN U2New(r, H(r), Anc(r, H(r))) ELSE Admit(r, "rot2")
\* 5. U1 keeps its new key: rotation registered, not first forged, no revocation forged before A.
Inv_U1Kept == \A r \in R : (Retired(r) /\ "rot1" \in reg /\ "rot1" \in H(r) /\ TrueFirstAll
                            /\ ~Before("fRev1")) => U1New(r, H(r), Anc(r, H(r)))
\* F4. A removal made before the retirement still takes effect: no revival of what it removed.
\*    A reader that holds the withdrawal never counts the grant; a reader that counts the grant can still
\*    take the withdrawal up, so that delivering it ends the grant.
Inv_NoRevival == \A r \in R : (Retired(r) /\ Before("w"))
                   => /\ ("w" \in H(r) => ~GrantViaG(r))
                      /\ (("w" \notin H(r) /\ GrantViaG(r)) => Admit(r, "w"))
\* F2. An honest row the reader acknowledged before the retirement (true time) keeps counting.
Inv_AckedKept == \A r \in R : (Retired(r) /\ "g" \in H(r) /\ ackReal[r]["g"] < retAt
                               /\ ~("fRev1" \in made)) => Counts(r, "g")

\* Witnesses, each required to fail: a forged removal kills U1's grant (the fail-closed cost); U1's
\* re-issue under its new key brings the grant back; a forgery made before the retirement and logged
\* first takes U1's identity.
\* Round seven: a grant forged in the break window never counts for a reader holding the retirement.
Inv_NoForgedGrant == \A r \in R : Retired(r) => ~Counts(r, "fg")
W_ForgedRemovalKills == \A r \in R : ~(Retired(r) /\ "fw" \in H(r) /\ Counts(r, "g") /\ ~GrantViaG(r))
W_Recovered == \A r \in R : ~(Retired(r) /\ RemovalEff(r, "fw") /\ GrantInForce(r))
\* With two logs, the true rotation first in one and the forgery first in the other: U1 loses its new key
\* and nobody takes it (a loss, not a takeover).
W_LogConflictLoss == \A r \in R : ~(Retired(r) /\ "rot1" \in H(r) /\ (\E L \in Logs : firstRot[L] = "rot1")
                                    /\ (\E L \in Logs : firstRot[L] = "fRot1") /\ ~U1New(r, H(r), Anc(r, H(r))))
W_PreRetTakeover == \A r \in R : ~(Retired(r) /\ XKey(r, H(r), Anc(r, H(r))))
=============================================================================
