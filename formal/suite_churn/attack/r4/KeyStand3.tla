------------------------------ MODULE KeyStand3 ------------------------------
(* Who a person's key is after a signature-suite retirement, round three: standing-changer rows of every
   kind, several logs with a receipt quorum, an equivocating log and a withholding log, a dormant person,
   a thief, and a successor commitment on the person's key record.

   Persons. U1 holds two old-suite keys, u10 and u12, on one self roster; it may rotate u10 -> u11 (rot1).
   U2 rotates u20 -> u21 (rot2). U3 is dormant: it never rotates before the retirement. A thief may steal
   u10 before the break and rotate it to its own key (tRot).

   The standing-changers (all signed under the old suite), indexed by the key whose standing they change:
     rot1, rot2  honest rotations              tRot   the thief's rotation of u10 (before the break)
     fRot1       a rotation u10 -> x forged after the break
     fRot3       a rotation of U3's key u30 forged after the break
     fVoid       a void of rot1 forged under u12 after the break (it restores u10)
     fRev1       a revocation of u10 forged after the break

   Logs. Each log takes registrations in order while it is open. An honest registrant submits to every log
   and holds a receipt, with its position, from each log that accepts. A log in Withhold may refuse any
   registration. A log in Equiv accepts as an honest log does, then shows the retirement a checkpoint that
   drops honest entries or shows a forged entry first. Its checkpoint is void where it contradicts an
   honest receipt. The retirement cites every log. Rows made after the retirement are registered nowhere.

   The reader evaluates standing after the retirement, holding every row and every proof.

   Rule = "quorum" (the kernel's proposal): a changer stands only where it is in at least Q non-void cited
   checkpoints, first for its key in each that holds it, and no other changer of its key is first in any
   non-void checkpoint; changers first in different logs are a fork and none stands.
   Rule = "commit": a person's key record carries a commitment to its successor key; a rotation of a
   retired-suite key stands only where it reveals that successor, and nothing signed under a retired-suite
   key ends such a rotation, in its past or not. The logs decide nothing about standing.
   Plants: RotOnly (round two: the first-rule orders rotations only; a void or revocation counts by
   inclusion in one checkpoint and removes what it names from the order), AnyLogFirst (no fork rule),
   NoEquivVoid, NoImmunity (under commit, a retired-suite revocation in the rotation's past stops it). *)
EXTENDS Naturals, FiniteSets

CONSTANTS Logs, Q, Withhold, Equiv, Rule, ThiefCase, RotOnly, AnyLogFirst, NoEquivVoid, NoImmunity,
          ActiveRows,  \* the rows a configuration lets exist (each property needs only some)
          AdvReveals,  \* vacuity check: the adversary can reveal U1's committed successor
          CountFork,   \* the fork clause counts: a rival forks only where it is first in at least Q live logs
          Backdate,    \* r4: a voided log also counts for a forged row (it issues a backdated receipt)
          ReceiptCount,\* r4: a void log still counts for a row it receipted first (the receipt is the evidence)
          NonAtomic    \* an honest row reaches the logs one at a time, before or after the break

Keys == {"u10", "u20", "u30"}
KeyOf(id) == CASE id \in {"rot1", "fRot1", "fVoid", "fRev1", "tRot", "hVoid"} -> "u10"
               [] id = "rot2" -> "u20"
               [] OTHER -> "u30"
HonestRows == {"rot1", "rot2", "hVoid"}
ForgedRows == {"fRot1", "fRot3", "fVoid", "fRev1"}
Rows == HonestRows \cup ForgedRows \cup {"tRot"}
Rotations == {"rot1", "rot2", "fRot1", "fRot3", "tRot"}
\* Under Rule = "commit" this set is an ASSUMPTION, not a mechanism: only the person holds the committed
\* successor key. The round-three check AdvReveals gives the adversary the successor of u10 too; the
\* invariants below are stated over HonestRows, so that plant fails them. KeyCommit.tla (the kernel's,
\* attack/r3) replaces the assumption with records, commitments and binding.
Reveals == IF AdvReveals THEN {"rot1", "rot2", "fRot1"} ELSE {"rot1", "rot2"}
Ends == {"fVoid", "fRev1", "hVoid"}
None == "none"
Absent == 99

VARIABLES phase, broken, made, before, pos, next, receipts, cpPos,
          qBefore   \* honest rows receipted by at least Q logs when the break came
vars == <<phase, broken, made, before, pos, next, receipts, cpPos, qBefore>>

Init == /\ phase = 1 /\ broken = FALSE /\ made = {} /\ before = {}
        /\ pos = [L \in Logs |-> [id \in Rows |-> Absent]] /\ next = [L \in Logs |-> 1]
        /\ receipts = [L \in Logs |-> {}] /\ cpPos = [L \in Logs |-> [id \in Rows |-> Absent]]
        /\ qBefore = {}

\* registration of id at the logs in S, each placing it next in its own order
RegAt(S, id) == /\ pos' = [L \in Logs |-> IF L \in S THEN [pos[L] EXCEPT ![id] = next[L]] ELSE pos[L]]
                /\ next' = [L \in Logs |-> IF L \in S THEN next[L] + 1 ELSE next[L]]

MakeHonest(id, S) ==
  /\ id \in HonestRows \cap ActiveRows /\ id \notin made /\ (id = "hVoid" => "rot1" \in made)
  /\ IF NonAtomic THEN S # {} /\ S \subseteq Logs ELSE (Logs \ Withhold) \subseteq S /\ S \subseteq Logs
  /\ made' = made \cup {id} /\ before' = IF broken \/ phase = 2 THEN before ELSE before \cup {id}
  /\ IF phase = 1
     THEN RegAt(S, id) /\ receipts' = [L \in Logs |-> IF L \in S THEN receipts[L] \cup {id} ELSE receipts[L]]
     ELSE UNCHANGED <<pos, next, receipts>>
  /\ UNCHANGED <<phase, broken, cpPos, qBefore>>
\* non-atomic registration: an honest row reaches a further log later, while the logs are open
HonestLateReg(L, id) == /\ NonAtomic /\ phase = 1 /\ id \in made \cap HonestRows /\ pos[L][id] = Absent
                        /\ L \notin Withhold
                        /\ RegAt({L}, id) /\ receipts' = [receipts EXCEPT ![L] = @ \cup {id}]
                        /\ UNCHANGED <<phase, broken, made, before, cpPos, qBefore>>
MakeForged(id) ==
  /\ id \in ActiveRows /\ id \notin made
  /\ IF id = "tRot" THEN ThiefCase /\ ~broken ELSE id \in ForgedRows /\ broken
  /\ made' = made \cup {id} /\ UNCHANGED <<phase, broken, before, pos, next, receipts, cpPos, qBefore>>
AdvReg(L, id) == /\ phase = 1 /\ id \in made \ HonestRows /\ pos[L][id] = Absent /\ RegAt({L}, id)
                 /\ UNCHANGED <<phase, broken, made, before, receipts, cpPos, qBefore>>
Break == /\ ~broken /\ broken' = TRUE
         /\ qBefore' = {id \in made \cap HonestRows : Cardinality({L \in Logs : id \in receipts[L]}) >= Q}
         /\ UNCHANGED <<phase, made, before, pos, next, receipts, cpPos>>
\* the retirement; an equivocating log drops honest entries and may show one forged entry first
Retire ==
  /\ phase = 1 /\ phase' = 2
  /\ \E drop \in [Equiv -> SUBSET HonestRows], lead \in [Equiv -> Rows \cup {None}] :
       /\ \A L \in Equiv : lead[L] \in {None} \cup {id \in Rows \ HonestRows : pos[L][id] # Absent}
       /\ cpPos' = [L \in Logs |-> IF L \notin Equiv THEN pos[L]
                     ELSE [id \in Rows |-> IF id \in drop[L] THEN Absent
                                           ELSE IF id = lead[L] THEN 0 ELSE pos[L][id]]]
  /\ UNCHANGED <<broken, made, before, pos, next, receipts, qBefore>>

Next == Break \/ Retire \/ (\E id \in Rows : MakeForged(id) \/ \E S \in SUBSET Logs : MakeHonest(id, S))
        \/ \E L \in Logs, id \in Rows : AdvReg(L, id) \/ HonestLateReg(L, id)
Spec == Init /\ [][Next]_vars

(* ---- the reader, after the retirement -------------------------------------------------------- *)
In(L, id) == cpPos[L][id] # Absent
Void(L) == /\ ~NoEquivVoid /\ L \in Equiv
           /\ \/ \E id \in receipts[L] : ~In(L, id)
              \/ \E id \in receipts[L], x \in Rows : pos[L][id] < pos[L][x] /\ cpPos[L][x] < cpPos[L][id]
Live == {L \in Logs : ~Void(L)}

\* round two's rule (RotOnly): a void or revocation stands by inclusion; a voided rotation leaves the order
RotOnlyEnds == {v \in Ends : v \in made /\ \E L \in Live : In(L, v)}
Order(k) == {id \in Rows : KeyOf(id) = k /\ id \in made /\
               IF RotOnly THEN id \in Rotations /\ ~(id = "rot1" /\ "fVoid" \in RotOnlyEnds) ELSE TRUE}
FirstIn(L, k) == LET S == {id \in Order(k) : In(L, id)} IN
                 IF S = {} THEN None ELSE CHOOSE id \in S : \A y \in S : cpPos[L][id] <= cpPos[L][y]
Cnt(id) == Cardinality({L \in Live : FirstIn(L, KeyOf(id)) = id})
  + (IF ReceiptCount THEN Cardinality({L \in Logs \ Live : id \in receipts[L]
        /\ \A y \in Order(KeyOf(id)) \ {id} : pos[L][y] > pos[L][id]}) ELSE 0)
  + (IF Backdate /\ id \notin HonestRows THEN Cardinality({L \in Logs \ Live : pos[L][id] # Absent}) ELSE 0)
QuorumStands(id) ==
  /\ id \in Order(KeyOf(id))
  \* CountFork (the count rule): first in at least Q live logs, and no rival first in at least Q
  /\ IF CountFork
     THEN /\ Cnt(id) >= Q
          /\ ~\E y \in Order(KeyOf(id)) \ {id} : Cnt(y) >= Q
     ELSE /\ Cardinality({L \in Live : In(L, id)}) >= Q
          /\ \A L \in Live : In(L, id) => FirstIn(L, KeyOf(id)) = id
          /\ AnyLogFirst \/ \A L \in Live : FirstIn(L, KeyOf(id)) \in {None, id}
QuorumEnded(k) == IF RotOnly THEN \E v \in RotOnlyEnds : KeyOf(v) = k
                  ELSE \E v \in Ends : KeyOf(v) = k /\ QuorumStands(v)
CommitStands(id) ==
  /\ id \in made /\ id \in Reveals
  /\ NoImmunity => ~(id = "rot1" /\ "fRev1" \in made /\ "rot1" \notin before)
Stands(id) == IF Rule = "quorum" THEN id \in Rotations /\ QuorumStands(id) /\ ~(id = "rot1" /\ QuorumEnded("u10"))
              ELSE CommitStands(id)
Successor(k) == {id \in Rotations : KeyOf(id) = k /\ Stands(id)}

Done == phase = 2
\* No forged or stolen rotation ever stands, for any person, dormant or not.
Inv_NoTakeover == Done => \A k \in Keys : Successor(k) \subseteq HonestRows
\* What the quorum rule claims: a person whose rotation was registered before the break, and is in an
\* honest log, is never taken.
HonestLogs == Logs \ (Withhold \cup Equiv)
Inv_NoTakeoverRotatedFirst == Done => \A k \in {"u10", "u20"} :
  ((\E id \in HonestRows : KeyOf(id) = k /\ id \in before /\ \E L \in HonestLogs : pos[L][id] # Absent)
     => Successor(k) \subseteq HonestRows)
\* A person that rotated before the break keeps its new key.
Inv_RotatedKept == Done => \A id \in HonestRows : id \in before => id \in Successor(KeyOf(id))
\* A person that rotates late (after the break or after the retirement) keeps its new key.
\* F-N: "rotated before the break" read as receipted by Q logs before the break.
QB(id) == IF broken THEN id \in qBefore ELSE Cardinality({L \in Logs : id \in receipts[L]}) >= Q
Inv_QKept == Done => \A id \in HonestRows : (id \in made /\ QB(id)) => id \in Successor(KeyOf(id))
Inv_QNoTakeover == Done => \A k \in {"u10", "u20"} :
  (\E id \in HonestRows : KeyOf(id) = k /\ id \in made /\ QB(id)) => Successor(k) \subseteq HonestRows
Inv_LateKept == Done => \A id \in HonestRows : id \in made => id \in Successor(KeyOf(id))
\* r4: an honest void of rot1 (by U1 under its roster partner u12), made after rot1 and receipted by Q logs.
\* It must take effect: rot1 does not stand.
Inv_VoidWorks == Done => (("hVoid" \in made /\ QB("hVoid") /\ "rot1" \in made) => "rot1" \notin Successor("u10"))
=============================================================================
