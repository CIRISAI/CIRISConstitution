---------------------------- MODULE MlsCommit ----------------------------
(***************************************************************************)
(* The MLS commit rule, read on rows. A Commit names in refs.head the     *)
(* roster head it is counted over and in refs.prev the Commit it extends, *)
(* with further Commits in refs.further_prev. Two Commits on one          *)
(* predecessor both stand, as two branches; a later Commit naming both    *)
(* decides. A Commit stands only where it realises every removal          *)
(* concluded in the past of its roster head, and only where every Commit  *)
(* it names stands. A call key is derived only from a standing branch.    *)
(*                                                                         *)
(* The Commits are a fixed universe; a node receives them in any order,   *)
(* and the order is the state. Each Commit carries an instant and a       *)
(* digest that no rule reads; two of the invariants ask that the heads    *)
(* stay the same when the arrival order is permuted, or when the instants *)
(* and digests are assigned the other way round.                          *)
(***************************************************************************)
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS Plants, \* the planted breaks this run carries
          Univ    \* the Commits that exist in this run (a subset of AllC)

P(x) == x \in Plants

\* ---- The roster: two heads, R1 after R0, and R1 concludes the removal of l2.
Leaves0 == {"l1", "l2"}
RPast(r) == IF r = "R1" THEN {"R0", "R1"} ELSE {"R0"}
RemovedAt(r) == IF r = "R1" THEN {"l2"} ELSE {}
Removed(r) == UNION {RemovedAt(q) : q \in RPast(r)}

\* ---- The Commits. g is the group's first epoch and stands by itself.
\*   c1, c2  two Commits on g, both at R0: a fork.
\*   c3      a Commit on g at R1 that does not remove l2: it skips a concluded removal.
\*   c4      a Commit at R1 naming c1 and c2 and removing l2: it decides the fork.
\*   c5      a Commit at R1 naming c1 and c2 without removing l2: it decides nothing.
\*   c6      a Commit on c3 that removes l2: it stands on a Commit that does not.
AllC == {"c1", "c2", "c3", "c4", "c5", "c6"}
Prev(c)    == CASE c = "c4" -> "c1" [] c = "c5" -> "c1" [] c = "c6" -> "c3" [] OTHER -> "g"
Further(c) == IF c \in {"c4", "c5"} THEN {"c2"} ELSE {}
Names(c)   == {Prev(c)} \cup Further(c)
RHead(c)    == IF c \in {"c1", "c2"} THEN "R0" ELSE "R1"
Removes(c) == IF c \in {"c4", "c6"} THEN {"l2"} ELSE {}

\* Two assignments of instants and digests; no rule may read either.
InstA == [c \in AllC |-> CASE c = "c1" -> 1 [] c = "c2" -> 2 [] OTHER -> 3]
InstB == [c \in AllC |-> CASE c = "c1" -> 2 [] c = "c2" -> 1 [] OTHER -> 3]
DigA  == [c \in AllC |-> CASE c = "c1" -> 7 [] c = "c2" -> 9 [] OTHER -> 5]
DigB  == [c \in AllC |-> CASE c = "c1" -> 9 [] c = "c2" -> 7 [] OTHER -> 5]

\* The leaves of a Commit's tree: the union of the trees it names, less what it removes.
RECURSIVE LeavesOf(_)
LeavesOf(c) == IF c = "g" THEN Leaves0
               ELSE (UNION {LeavesOf(p) : p \in Names(c)}) \ Removes(c)

\* It realises every removal concluded in the past of its roster head.
Realises(c) == P("skip_removal") \/ LeavesOf(c) \cap Removed(RHead(c)) = {}

\* Standing over a held set: every Commit it names stands, and it realises its head's removals.
RECURSIVE StandsIn(_, _)
\* The plant asks only that what it names is held, not that it stands.
StandsIn(c, H) == c = "g" \/ ( c \in H /\ Realises(c) /\
                               \A p \in Names(c) : IF P("names_need_not_stand") THEN p \in H \cup {"g"}
                                                   ELSE StandsIn(p, H) )
Standing(H) == {c \in H \cup {"g"} : StandsIn(c, H)}

\* The heads: standing Commits that no standing Commit names. The plant reads only refs.prev,
\* so a Commit that names two leaves the branch under refs.further_prev standing as a head.
Shadows(d) == IF P("join_reads_prev_only") THEN {Prev(d)} ELSE Names(d)
CanonHeads(H) == LET S == Standing(H) IN
                 {c \in S : ~\E d \in S : c \in Shadows(d)}

Range(s) == {s[i] : i \in DOMAIN s}
Pos(s, c) == CHOOSE i \in DOMAIN s : s[i] = c

\* The heads a node reads, given what arrived, in what order, under which instants and digests.
\* The planted ranks keep one head of several: the first to arrive, the earliest instant, the least digest.
Pick(S, key(_)) == {CHOOSE c \in S : \A d \in S : key(c) <= key(d)}
HeadsBy(s, inst, dig) ==
  LET Hs == CanonHeads(Range(s))
      Cs == Hs \ {"g"}
  IN IF Cardinality(Cs) <= 1 THEN Hs
     ELSE CASE P("rank_by_arrival") -> LET k(c) == Pos(s, c) IN Pick(Cs, k)
            [] P("rank_by_instant") -> LET k(c) == inst[c] IN Pick(Cs, k)
            [] P("rank_by_digest")  -> LET k(c) == dig[c] IN Pick(Cs, k)
            [] OTHER -> Hs

VARIABLES order, keyed
vars == <<order, keyed>>
held == Range(order)

Init == order = <<>> /\ keyed = {}

\* A Commit arrives, in any order, before or after what it names.
Arrive(c) == c \notin held /\ order' = Append(order, c) /\ UNCHANGED keyed

\* A call key is derived from a branch head; the plant derives it from any Commit held.
DeriveKey(c) == /\ c \notin keyed
                /\ IF P("key_from_held") THEN c \in held
                   ELSE c \in HeadsBy(order, InstA, DigA) \ {"g"}
                /\ keyed' = keyed \cup {c} /\ UNCHANGED order

Next == \E c \in Univ : Arrive(c) \/ DeriveKey(c)
Spec == Init /\ [][Next]_vars

\* ---- Invariants.
TypeOK == order \in Seq(Univ) /\ keyed \subseteq Univ

\* No standing branch holds a removed leaf: no head of the canonical read keeps a leaf
\* whose removal is concluded in the past of any roster head named in its lineage.
RECURSIVE Lineage(_)
Lineage(c) == IF c = "g" THEN {} ELSE {c} \cup UNION {Lineage(p) : p \in Names(c)}
Inv_NoRemovedLeaf ==
  \A c \in Standing(held) \ {"g"} :
    LeavesOf(c) \cap UNION {Removed(RHead(d)) : d \in Lineage(c)} = {}

\* No arrival order changes which branch stands: swapping any two neighbours in the arrival
\* order leaves the heads the same (the swaps generate every permutation).
Swap(s, i) == [s EXCEPT ![i] = s[i+1], ![i+1] = s[i]]
Inv_OrderFree ==
  \A i \in 1..(Len(order) - 1) :
    HeadsBy(Swap(order, i), InstA, DigA) = HeadsBy(order, InstA, DigA)

\* No instant and no digest changes which branch stands.
Inv_InstantFree == HeadsBy(order, InstB, DigA) = HeadsBy(order, InstA, DigA)
Inv_DigestFree  == HeadsBy(order, InstA, DigB) = HeadsBy(order, InstA, DigA)

\* A decided fork leaves exactly one head: where a standing Commit names two or more
\* Commits, none of them is a head, and the heads at or below it are one.
Inv_DecidedOneHead ==
  \A j \in Standing(held) :
    j # "g" /\ Cardinality(Names(j)) >= 2 =>
      /\ Names(j) \cap HeadsBy(order, InstA, DigA) = {}
      /\ Cardinality({h \in HeadsBy(order, InstA, DigA) : Names(j) \cap Lineage(h) # {}}) = 1

\* A call key is derived only from a standing branch.
Inv_KeyFromStanding == keyed \subseteq Standing(held)

\* A standing branch is clean all the way down: no Commit in its lineage skipped a removal
\* concluded in the past of the roster head it names.
Inv_LineageClean ==
  \A c \in Standing(held) \ {"g"} :
    \A d \in Lineage(c) : LeavesOf(d) \cap Removed(RHead(d)) = {}

\* ---- Witnesses: TLC must report each violated, so the run reaches the case it names.
W_TwoBranches == ~(Cardinality(HeadsBy(order, InstA, DigA) \ {"g"}) = 2)
W_Decided     == ~("c4" \in HeadsBy(order, InstA, DigA))
W_KeyOnFork   == ~({"c1", "c2"} \subseteq keyed)
=============================================================================
