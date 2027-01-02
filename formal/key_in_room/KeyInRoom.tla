---------------------------- MODULE KeyInRoom ----------------------------
(* Who a key is in a room (CC 4.5.4): what its signature gives, what a seat *)
(* in its name is worth in a base, what it is owed, and what ends its seat. *)
(*                                                                          *)
(* The state S is the causal past of one row of the room. A step adds one   *)
(* row to that past, so every past is reached and every property is read at *)
(* every row. A row here is already typed by the row that places it: a seat *)
(* in a person's place, a machine's seat the key consented to, a seat       *)
(* placed with no consent of its key, an add to a person's device list, and *)
(* an owner's add to the machine's own set.                                 *)
(*                                                                          *)
(* Not modelled: a second room, a seat given twice, an eviction from a      *)
(* list, a later admission after a lone removal (CC 4.5.13 counts it        *)
(* without the remover), a vote that is a row of its own, and the shape of  *)
(* any row.                                                                 *)
EXTENDS Naturals, FiniteSets

CONSTANT Plant        \* "none", or the one departure from the rule a twin plants
VARIABLE S

Persons == {"p1", "p2"}          \* a person is named by their first key
Extra   == {"a", "b"}            \* "a" is the key the room may seat as a machine; "b" is a further key
Keys    == Persons \cup Extra
NoParty == "nobody"
Ends    == {"lone", "counted", "own", "owner"}   \* one member's removal, the room's count, the key's own leaving, its owner's withdrawal

Row(kind, key, who, how) == <<kind, key, who, how>>
Rows ==
       { Row("seatP", k, "-", "-") : k \in Keys }                  \* the room's count seats k in a person's place
  \cup { Row("endP",  k, "-", "-") : k \in Keys }                  \* that seat ends
  \cup { Row("seatM", "a", "-", "-") }                             \* the room seats a as a machine, with a's consent
  \cup { Row("endM",  "a", "-", h) : h \in Ends }                  \* that seat ends
  \cup { Row("seatN", "a", "-", "-") }                             \* a seat placed on a with no consent of a
  \cup { Row("list",  "a", o, "-") : o \in Persons }               \* o's device list names a
  \cup { Row("list",  "b", o, "-") : o \in Persons \cup {"a"} }    \* o's device list names b
  \cup { Row("set",   "b", "a", "-") }                             \* the owner of a adds b to the machine's own set

Has(T, kind, k) == \E r \in T : r[1] = kind /\ r[2] = k

MayAdd(T, r) ==
  /\ r \notin T
  /\ (r[1] = "endP" => Has(T, "seatP", r[2]))
  /\ (r[1] = "endM" => Has(T, "seatM", r[2]) /\ ~Has(T, "endM", r[2]))

Init == S = {}
Next == \E r \in Rows : MayAdd(S, r) /\ S' = S \cup {r}
Spec == Init /\ [][Next]_S

--------------------------------------------------------------------------
(* The lists and the seats, as the rows give them. *)

Owners(T, k) == { o \in Keys : Row("list", k, o, "-") \in T }
Listed(T, k) == Owners(T, k) # {}

\* The person a key belongs to by the list. A key no list names is its own name. A key two lists name speaks for no party.
Name(T, k) ==
  IF k \in Persons THEN k
  ELSE IF Owners(T, k) = {} THEN k
  ELSE IF Cardinality(Owners(T, k)) > 1 THEN NoParty
  ELSE LET o == CHOOSE x \in Owners(T, k) : TRUE
       IN  IF o \in Persons THEN o
           ELSE IF Owners(T, o) = {} THEN o ELSE NoParty

LiveP(T, k)     == Has(T, "seatP", k) /\ ~Has(T, "endP", k)
LeftByOwn(T, k) == Row("endM", k, "-", "own") \in T
Seated(T)       == { Name(T, k) : k \in { j \in Keys : LiveP(T, j) } } \ {NoParty}    \* the persons seated in persons' places

\* The room has seated k as a machine, whether or not that seat stands.
SeatedM(T, k) ==
  \/ Has(T, "seatM", k) /\ ~(Plant = "end_speaks" /\ LeftByOwn(T, k))
  \/ Plant = "unconsented" /\ Has(T, "seatN", k)
\* ... or it has seated so the machine whose own set names k.
OfMachine(T, k) == \E m \in Keys : Row("set", k, m, "-") \in T /\ SeatedM(T, m)
Machine(T, k)   == SeatedM(T, k) \/ (Plant # "set_unread" /\ OfMachine(T, k))

\* A machine's seat that stands.
Holds(T, k) ==
  /\ Has(T, "seatM", k) /\ ~Has(T, "endM", k)
  /\ ~(Plant = "consent_by_list" /\ Name(T, k) = NoParty)
  /\ ~(Plant = "person_leaves" /\ Listed(T, k) /\ \E j \in Keys : Has(T, "endP", j) /\ Name(T, j) = Name(T, k))
SetHolds(T, k) == Holds(T, k) \/ \E m \in Keys : Row("set", k, m, "-") \in T /\ Holds(T, m)

--------------------------------------------------------------------------
(* The rule. *)

\* What a signature gives: the person's voice, or nobody's where the key is a machine's in this room.
Voice(T, k) == IF Plant # "list_voice" /\ Machine(T, k) THEN NoParty ELSE Name(T, k)

\* The base of a count: the persons seated in persons' places.
Base(T) ==
  CASE Plant = "own_member" ->        \* a key no list names drops out of the base while its machine's seat stands
         { Name(T, k) : k \in { j \in Keys : LiveP(T, j) /\ ~(Holds(T, j) /\ ~Listed(T, j)) } } \ {NoParty}
    [] Plant = "leaves_for_lister" -> \* the key's own leaving is read as the leaving of the person whose list names it
         Seated(T) \ { Name(T, k) : k \in { j \in Keys : Listed(T, j) /\ LeftByOwn(T, j) } }
    [] OTHER -> Seated(T)

Voices(T, G) == { Voice(T, k) : k \in G } \cap Base(T)

\* Who is owed the room's keys.
Owed(T) ==
  CASE Plant = "owed_by_list" ->      \* the roster read as persons by the list, the machine's seat among them
         { k \in Keys : Name(T, k) \in ({ Name(T, j) : j \in { i \in Keys : LiveP(T, i) \/ Holds(T, i) } } \ {NoParty}) }
    [] Plant = "owed_after" ->        \* once its machine's seat has ended the key is read by the list again
         { k \in Keys : SetHolds(T, k) } \cup { k \in Keys : ~SetHolds(T, k) /\ Name(T, k) \in Seated(T) }
    [] OTHER ->
         { k \in Keys : SetHolds(T, k) } \cup { k \in Keys : ~Machine(T, k) /\ Name(T, k) \in Seated(T) }

--------------------------------------------------------------------------
(* The properties. They read the rows, never the plant. *)

Added(kinds) == \E r \in S' \ S : r[1] \in kinds
WasSeated(T, k)  == Has(T, "seatM", k)
WasOfSet(T, k)   == \E m \in Keys : Row("set", k, m, "-") \in T /\ WasSeated(T, m)
Stands(T, k)     == Has(T, "seatM", k) /\ ~Has(T, "endM", k)
SetStands(T, k)  == Stands(T, k) \/ \E m \in Keys : Row("set", k, m, "-") \in T /\ Stands(T, m)

\* 1. A key the room has seated as a machine adds no voice to any count.
Inv_MachineNoVoice ==
  \A k \in Keys : WasSeated(S, k) => \A G \in SUBSET Keys : Voices(S, G) = Voices(S, G \ {k})
\* 2. No seating and no end of a machine's seat moves the base.
Prop_MachineSeatMovesNoBase == [][Added({"seatM", "endM"}) => Base(S') = Base(S)]_S
\* 3. No end of a machine's seat changes which persons a set of signatures gives a voice.
Prop_EndGivesNoVoice == [][Added({"endM"}) => \A G \in SUBSET Keys : Voices(S', G) = Voices(S, G)]_S
\* 4. A key that holds a machine's seat, or is of the set of one that does, is owed the room's keys.
Inv_OwedBySeat == \A k \in Keys : SetStands(S, k) => k \in Owed(S)
\* 5. Nobody else is owed but a key of a person seated in a person's place.
Inv_NobodyElseOwed == \A k \in Owed(S) : SetStands(S, k) \/ Name(S, k) \in Seated(S)
\* 6. Once that seat has ended the key is owed nothing.
Inv_NothingAfterEnd == \A k \in Keys : ((WasSeated(S, k) \/ WasOfSet(S, k)) /\ ~SetStands(S, k)) => k \notin Owed(S)
\* 7. The end takes the room's keys from that key and its own set, and from no other.
Prop_EndTakesItsOwn ==
  [][\A r \in S' \ S : r[1] = "endM" =>
       Owed(S') = Owed(S) \ ({r[2]} \cup { k \in Keys : Row("set", k, r[2], "-") \in S })]_S
\* 8. A seat placed on a key with no consent of it changes nothing the key gives or is owed.
Prop_UnconsentedChangesNothing ==
  [][Added({"seatN"}) => /\ Base(S') = Base(S)
                         /\ Owed(S') = Owed(S)
                         /\ \A G \in SUBSET Keys : Voices(S', G) = Voices(S, G)]_S
\* 9. No add to a person's list gives or takes a machine's seat.
Prop_ListMovesNoSeat == [][Added({"list"}) => \A k \in Keys : SetHolds(S', k) = SetHolds(S, k)]_S
\* 10. No end of a person's seat ends a machine's seat.
Prop_PersonLeavesMachineStays == [][Added({"endP"}) => \A k \in Keys : SetHolds(S', k) = SetHolds(S, k)]_S
\* 11. A further key of a seated machine adds no voice to any count.
Inv_FurtherKeyNoVoice ==
  \A k \in Keys : WasOfSet(S, k) => \A G \in SUBSET Keys : Voices(S, G) = Voices(S, G \ {k})

\* A member's seat in the name of a person's device is one member with that person's own seat.
Inv_OneMember ==
  (LiveP(S, "p1") /\ LiveP(S, "a") /\ Owners(S, "a") = {"p1"}) => Base(S) \cap {"p1", "a"} = {"p1"}
\* A person whose one key the room seated as a machine keeps their place and speaks under a further key of their list.
Inv_SpeaksUnderAnother ==
  (LiveP(S, "a") /\ WasSeated(S, "a") /\ Owners(S, "a") = {} /\ Owners(S, "b") = {"a"} /\ ~WasOfSet(S, "b"))
    => /\ "a" \in Base(S)
       /\ Voices(S, {"a"}) = {}
       /\ Voices(S, {"b"}) = {"a"}
==========================================================================
