---------------------------- MODULE SeatOfName ----------------------------
(* Whose seat a row gives (CC 4.5.4). A room seats a name, and the seat is  *)
(* a machine's or a person's by the first records of that name's first key. *)
(*                                                                          *)
(* One name, its first key, and every record its holder may sign: two first *)
(* records, one that says the key is a machine's and one that does not, and *)
(* two later records after each, one of either word. One row of the room    *)
(* gives the name a seat, with any past that was there to have. Two readers *)
(* are handed the records and the row in any order; a reader that holds a   *)
(* row holds what it has in its past, since a row waits for what it names.  *)
(*                                                                          *)
(* Not modelled: the key's consent, a second seat of the name, a private    *)
(* room's voice, and the shape of any row.                                  *)
EXTENDS Naturals, FiniteSets

CONSTANT Plant         \* "none", or the one departure from the rule a twin plants
VARIABLES made, past, held

Readers == {"r1", "r2"}
Words   == {"machine", "clean"}                        \* clean: the record does not say the key is a machine's
First   == { <<"first", w, "-">> : w \in Words }       \* a record the key signed as itself that names no earlier one
Later   == { <<"later", w, f>> : w \in Words, f \in Words }   \* a record after the first record whose word is f
Records == First \cup Later
Before(x) == IF x[1] = "later" THEN { <<"first", x[3], "-">> } ELSE {}
Closed(T) == \A x \in T : Before(x) \subseteq T
NoRow   == {<<"none", "-", "-">>}                      \* the seating row is not signed yet
Row     == <<"row", "-", "-">>
Signed  == past # NoRow
Word(x) == x[2]

Init == /\ made = {}
        /\ past = NoRow
        /\ held = [r \in Readers |-> {}]

\* The key's holder signs a record, at any time and with either word.
Sign == \E x \in Records \ made :
          /\ Before(x) \subseteq made
          /\ made' = made \cup {x}
          /\ UNCHANGED <<past, held>>
\* The seating row is signed, with any of those records in its past.
Seat == /\ ~Signed
        /\ \E P \in SUBSET made : Closed(P) /\ past' = P
        /\ UNCHANGED <<made, held>>
\* A reader is handed a record, or the row, once it holds what that names.
Learn == \E r \in Readers :
           /\ \/ \E x \in made \ held[r] : Before(x) \subseteq held[r] /\ held' = [held EXCEPT ![r] = @ \cup {x}]
              \/ Signed /\ Row \notin held[r] /\ past \subseteq held[r] /\ held' = [held EXCEPT ![r] = @ \cup {Row}]
           /\ UNCHANGED <<made, past>>
Next == Sign \/ Seat \/ Learn
Spec == Init /\ [][Next]_<<made, past, held>>

--------------------------------------------------------------------------
(* The rule. *)

AllSay(T)  == \A x \in T : Word(x) = "machine"
SomeSays(T) == \E x \in T : Word(x) = "machine"

\* The kind of the seat at a reader that holds the row. Q is the past of the row that asks, read by one twin alone.
KindAsked(r, Q) ==
  LET P == (IF Plant = "held_always" THEN held[r] ELSE past) \cap (IF Plant = "later_read" THEN Records ELSE First)
      H == (IF Plant = "asker_past" THEN Q ELSE held[r]) \cap First
      Says(T) == IF Plant = "one_word" THEN SomeSays(T) ELSE AllSay(T)
  IN  IF P # {} THEN (IF Says(P) THEN "machine" ELSE "person")
      ELSE IF Plant = "silent_person" THEN "person"
      ELSE IF H = {} THEN "not counted"                \* no reader counts a seat whose key's record it does not hold (CC 2.6.1.8)
      ELSE IF Says(H) THEN "machine" ELSE "person"
Kind(r) == KindAsked(r, held[r] \cap Records)

--------------------------------------------------------------------------
(* The properties. They read the rows, never the plant. *)

Reads(r) == Signed /\ Row \in held[r]
Named    == past \cap First                            \* the first records the row has in its past
Holds(r) == held[r] \cap First

\* 1. A row that has a first record in its past gives one seat to every reader.
Inv_OneSeat == \A r, s \in Readers : (Reads(r) /\ Reads(s) /\ Named # {}) => Kind(r) = Kind(s)
\* 2. Nothing signed or held afterwards changes it.
Prop_Settled == [][\A r \in Readers : (Reads(r) /\ Named # {}) => Kind(r)' = Kind(r)]_<<made, past, held>>
\* 3. It is a person's where a first record there does not say the key is a machine's, and a machine's where every one says so.
Inv_ByItsFirstRecords ==
  \A r \in Readers : (Reads(r) /\ Named # {}) => (Kind(r) = "machine" <=> \A x \in Named : Word(x) = "machine")
\* 4. A seat whose row names none is a machine's at a reader that holds a machine's word and no other first record.
Inv_SilentMachine ==
  \A r \in Readers : (Reads(r) /\ Named = {} /\ Holds(r) # {} /\ \A x \in Holds(r) : Word(x) = "machine") => Kind(r) = "machine"
\* 5. A reader that holds a first record without that word never reads such a seat as a machine's.
Inv_CleanIsAPerson ==
  \A r \in Readers : (Reads(r) /\ Named = {} /\ \E x \in Holds(r) : Word(x) = "clean") => Kind(r) = "person"
\* 6. So it moves one way only, from a machine's to a person's.
Prop_SilentOneWay == [][\A r \in Readers : (Reads(r) /\ Kind(r) = "person") => Kind(r)' = "person"]_<<made, past, held>>
\* 7. Two readers that hold the same rows read the same seat.
Inv_SameRowsSameSeat == \A r, s \in Readers : (Reads(r) /\ held[r] = held[s]) => Kind(r) = Kind(s)
\* 8. A reader has one answer for the seat, whatever row asks.
Inv_OneAnswer ==
  \A r \in Readers : Reads(r) => \A Q1, Q2 \in SUBSET (held[r] \cap Records) :
    (Closed(Q1) /\ Closed(Q2)) => KindAsked(r, Q1) = KindAsked(r, Q2)
\* 9. A seat nobody holds a first record for is not counted, and is no person's by silence.
Inv_NoneHeldNotCounted == \A r \in Readers : (Reads(r) /\ Named = {} /\ Holds(r) = {}) => Kind(r) = "not counted"
============================================================================
