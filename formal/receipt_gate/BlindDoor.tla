---------------------------- MODULE BlindDoor ----------------------------
(* The door's blind check (CC 2.6.1.10, CC 2.7.1): for each member its family blinds, the caller states
   whether the row carries it absent, blind (its digest in `redacted_claim_keys`) or clear. A row that carries
   one clear is malformed, refused `blind_member_sealed`. No fold, verdict or admission reads a member that
   can be blinded, since a node that erased it and one that did not would otherwise disagree.

   Two nodes take in the same rows in any order. A row has a sealed member `kind` and, for each blinded
   member, a form and a value. A blind member's value is held only as a disclosure, on the bytes plane, which
   either node may hold, fetch or erase. The door is asked with the caller's statement of the forms. The fold
   is one answer over the admitted rows (here, how many admitted rows of each kind).

   Plants: door_admits_clear (the door admits a clear member), door_reads_disclosure (the door reads a
   disclosure the node holds in place of the caller's statement, so a blind member it can read counts as
   clear), fold_reads_blind (the fold counts a row by a blinded member's disclosed value). *)
EXTENDS Naturals, FiniteSets

CONSTANTS Ids, Members, Plants
N == {"n1", "n2"}
Forms == {"absent", "blind", "clear"}
P(x) == x \in Plants

Rows == [id : Ids, kind : {0, 1}, form : [Members -> Forms], val : [Members -> {0, 1}]]

VARIABLES written, held, disc
vars == <<written, held, disc>>

\* What the caller states to the door: the form of each blinded member, read from the row's own bytes.
Statement(r) == r.form

\* The door: a function of the statement alone (the plant reads the node's disclosures as well).
Door(n, r) ==
  LET clear == {m \in Members : Statement(r)[m] = "clear"
                 \/ (P("door_reads_disclosure") /\ <<r.id, m>> \in disc[n])}
  IN IF clear # {} /\ ~P("door_admits_clear") THEN "blind_member_sealed" ELSE "admitted"

Admitted(n) == {r \in held[n] : Door(n, r) = "admitted"}

\* The fold: how many admitted rows of each kind. It reads the sealed member `kind` only; the plant counts a
\* row as of kind 1 where a disclosed blinded member's value is 1.
KindOf(n, r) == IF P("fold_reads_blind") /\ \E m \in Members : <<r.id, m>> \in disc[n] /\ r.val[m] = 1
                THEN 1 ELSE r.kind
Fold(n) == [k \in {0, 1} |-> Cardinality({r \in Admitted(n) : KindOf(n, r) = k})]

Verdicts(n) == <<[r \in held[n] |-> Door(n, r)], Fold(n)>>

Init == written = {} /\ held = [n \in N |-> {}] /\ disc = [n \in N |-> {}]

\* A row is written, once per id, with any forms and values.
Write(r) ==
  /\ r.id \notin {w.id : w \in written}
  /\ written' = written \cup {r}
  /\ UNCHANGED <<held, disc>>

\* A node takes in a row (rows replicate without their disclosures).
Take(n, r) == r \in written /\ r \notin held[n] /\ held' = [held EXCEPT ![n] = @ \cup {r}] /\ UNCHANGED <<written, disc>>

\* A node fetches a blind member's disclosure, or erases it.
Fetch(n, r, m) ==
  /\ r \in held[n] /\ r.form[m] = "blind" /\ <<r.id, m>> \notin disc[n]
  /\ disc' = [disc EXCEPT ![n] = @ \cup {<<r.id, m>>}] /\ UNCHANGED <<written, held>>
Erase(n, r, m) ==
  /\ <<r.id, m>> \in disc[n]
  /\ disc' = [disc EXCEPT ![n] = @ \ {<<r.id, m>>}] /\ UNCHANGED <<written, held>>

Next ==
  \/ \E r \in Rows : Write(r)
  \/ \E n \in N, r \in Rows : Take(n, r)
  \/ \E n \in N, r \in Rows, m \in Members : Fetch(n, r, m) \/ Erase(n, r, m)

Spec == Init /\ [][Next]_vars

\* No row that carries a blinded member clear is admitted.
Inv_NoClearAdmitted == \A n \in N : \A r \in Admitted(n) : \A m \in Members : r.form[m] # "clear"
\* The door's answer is a function of the caller's statement: the same at both nodes for a row both hold,
\* whatever disclosures either holds.
Inv_DoorIsStatement == \A r \in held["n1"] \cap held["n2"] : Door("n1", r) = Door("n2", r)
\* Two nodes holding the same rows reach the same verdicts, one having erased what the other holds.
Inv_SameVerdict == held["n1"] = held["n2"] => Verdicts("n1") = Verdicts("n2")

\* Witnesses: a blind row is admitted at a node holding its disclosure and at one that erased it.
W_BlindAdmittedBothWays == ~\E r \in Rows, m \in Members :
  /\ r \in Admitted("n1") /\ r \in Admitted("n2") /\ r.form[m] = "blind"
  /\ <<r.id, m>> \in disc["n1"] /\ <<r.id, m>> \notin disc["n2"]
W_Sealed == ~\E n \in N, r \in Rows : r \in held[n] /\ Door(n, r) = "blind_member_sealed"
=============================================================================
