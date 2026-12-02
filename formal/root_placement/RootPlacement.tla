--------------------------- MODULE RootPlacement ---------------------------
(***************************************************************************)
(* Rows that state no cohort_scope, placed by the genesis bundle that     *)
(* names them. The minted root's first bundle B1 names five rows (three   *)
(* holder records, a seat record and a seat binding) that state no        *)
(* placement; here H1..H3 and one seat row SR. The sentence to land in    *)
(* CC 2.6.1.11:                                                            *)
(*   S1 A row a genesis bundle names MAY state no cohort_scope.           *)
(*   S2 The bundle that names it places it, at federation, and a reader   *)
(*      reads it so wherever it holds that bundle.                         *)
(*   S3 A row that states no cohort_scope waits on a genesis bundle that  *)
(*      names it, and is read at federation once such a bundle is held.   *)
(*                                                                         *)
(* The objects are a fixed universe; a reader receives them one at a time *)
(* in any order, and its held set is the state. A verdict is an operator  *)
(* of the object and the held set. Each reader also records every final   *)
(* verdict it gave (Valid or Invalid), so a later change shows.           *)
(*                                                                         *)
(* Readings the text leaves open are constants:                           *)
(*   SeatBy    "key": a holder is seated by the key `holders` lists;      *)
(*             "row": by the row id the bundle cites for it, so a new     *)
(*             record is a new seat and its holder's statement must count. *)
(*   S1Scope   "any": S1 as written; "first": a row a later bundle names  *)
(*             and no bundle of its lineage named before states a         *)
(*             placement; "strict": every row a later bundle names states *)
(*             a placement.                                                *)
(*   Superseded "serves": a named record that a held record supersedes    *)
(*             still serves the bundle that names it; "void": it does not. *)
(*   Content   "wait": S3 read for every family; "invalid": a row of a    *)
(*             family no bundle can name fails the door.                   *)
(***************************************************************************)
EXTENDS Naturals, FiniteSets

CONSTANTS Plants,     \* the planted breaks this run carries
          Univ,       \* the objects that exist in this run
          Readers,    \* the readers
          SeatBy,     \* "key" or "row"
          S1Scope,    \* "any", "first" or "strict"
          Superseded, \* "serves" or "void"
          Content     \* "wait" or "invalid"

P(x) == x \in Plants
Anchor == "B1"   \* every reader's anchor: the object id of the minted first bundle

\* ---- Rows: family, author key, stated placement, the row it supersedes ("" for none).
\*   H1..H3, SR   the minted rows B1 names; no placement.
\*   H1p..SRp     each re-signed by its own key at federation, superseding the minted row.
\*   H1u          a further record of k1 that states no placement (named only by B3).
\*   AH           the adversary's own key record, no placement.
\*   X            a content row with no placement.
RowSet == {"H1", "H2", "H3", "SR", "H1p", "H2p", "H3p", "SRp", "H1u", "AH", "X"}
Row(o) == CASE o = "H1"  -> [fam |-> "keyrec",  auth |-> "k1", plc |-> "none",       sup |-> ""]
            [] o = "H2"  -> [fam |-> "keyrec",  auth |-> "k2", plc |-> "none",       sup |-> ""]
            [] o = "H3"  -> [fam |-> "keyrec",  auth |-> "k3", plc |-> "none",       sup |-> ""]
            [] o = "SR"  -> [fam |-> "seat",    auth |-> "ks", plc |-> "none",       sup |-> ""]
            [] o = "H1p" -> [fam |-> "keyrec",  auth |-> "k1", plc |-> "federation", sup |-> "H1"]
            [] o = "H2p" -> [fam |-> "keyrec",  auth |-> "k2", plc |-> "federation", sup |-> "H2"]
            [] o = "H3p" -> [fam |-> "keyrec",  auth |-> "k3", plc |-> "federation", sup |-> "H3"]
            [] o = "SRp" -> [fam |-> "seat",    auth |-> "ks", plc |-> "federation", sup |-> "SR"]
            [] o = "H1u" -> [fam |-> "keyrec",  auth |-> "k1", plc |-> "none",       sup |-> ""]
            [] o = "AH"  -> [fam |-> "keyrec",  auth |-> "ka", plc |-> "none",       sup |-> ""]
            [] o = "X"   -> [fam |-> "content", auth |-> "ka", plc |-> "none",       sup |-> ""]

\* ---- Bundles. `sigs` are statements carried with the bundle; B2's come as separate objects.
\* Every bundle carries the same recovery commitments for the holders it shares with B1 ("c1".."c3").
\*   B1   the minted first bundle, its three voices with it.
\*   B2   the healing bundle: prev B1, same holders, keys, seat and commitments, cites the re-signed rows.
\*   B2a  as B2 with holder 3 silent: it cites H3 itself, and only k1, k2 state over it.
\*   B3   prev B2, cites H1u (unplaced) in place of H1p; k1, k2 state over it.
\*   B3m  B3 with one statement held: its count is unmet.
\*   B3r  prev B2, cites the minted H1 in place of H1p; k1, k2 state over it.
\*   BX   prev B1, cites the minted rows and X; k1, k2 state over it.
\*   BA   prev B1, adds the adversary's key ka as a holder; only ka states over it.
\*   AB   the adversary's own first bundle: holder ka, cites AH; not the reader's anchor.
BundleSet == {"B1", "B2", "B2a", "B3", "B3m", "B3r", "BX", "BA", "AB"}
HK == {"k1", "k2", "k3"}
Com3 == [k \in HK |-> "c"]
Bun(o) ==
  CASE o = "B1"  -> [first |-> TRUE,  prev |-> "",   holders |-> HK, seats |-> {"ks"},
                     cites |-> {"H1", "H2", "H3", "SR"},     sigs |-> HK]
    [] o = "B2"  -> [first |-> FALSE, prev |-> "B1", holders |-> HK, seats |-> {"ks"},
                     cites |-> {"H1p", "H2p", "H3p", "SRp"}, sigs |-> {}]
    [] o = "B2a" -> [first |-> FALSE, prev |-> "B1", holders |-> HK, seats |-> {"ks"},
                     cites |-> {"H1p", "H2p", "H3", "SRp"},  sigs |-> {"k1", "k2"}]
    [] o = "B3"  -> [first |-> FALSE, prev |-> "B2", holders |-> HK, seats |-> {"ks"},
                     cites |-> {"H1u", "H2p", "H3p", "SRp"}, sigs |-> {"k1", "k2"}]
    [] o = "B3m" -> [first |-> FALSE, prev |-> "B2", holders |-> HK, seats |-> {"ks"},
                     cites |-> {"H1u", "H2p", "H3p", "SRp"}, sigs |-> {"k1"}]
    [] o = "B3r" -> [first |-> FALSE, prev |-> "B2", holders |-> HK, seats |-> {"ks"},
                     cites |-> {"H1", "H2p", "H3p", "SRp"},  sigs |-> {"k1", "k2"}]
    [] o = "BX"  -> [first |-> FALSE, prev |-> "B1", holders |-> HK, seats |-> {"ks"},
                     cites |-> {"H1", "H2", "H3", "SR", "X"}, sigs |-> {"k1", "k2"}]
    [] o = "BA"  -> [first |-> FALSE, prev |-> "B1", holders |-> HK \cup {"ka"}, seats |-> {"ks"},
                     cites |-> {"H1", "H2", "H3", "SR", "AH"}, sigs |-> {"ka"}]
    [] o = "AB"  -> [first |-> TRUE,  prev |-> "",   holders |-> {"ka"}, seats |-> {},
                     cites |-> {"AH"}, sigs |-> {"ka"}]
Commits(b) == IF b = "AB" THEN [k \in {"ka"} |-> "a"]
              ELSE IF b = "BA" THEN [k \in HK \cup {"ka"} |-> IF k = "ka" THEN "a" ELSE "c"]
              ELSE Com3

\* ---- Statements over B2, one per holder, each under the key B1 seats for it.
StmtSet == {"V2_1", "V2_2", "V2_3"}
Stmt(o) == CASE o = "V2_1" -> [over |-> "B2", by |-> "k1"]
             [] o = "V2_2" -> [over |-> "B2", by |-> "k2"]
             [] o = "V2_3" -> [over |-> "B2", by |-> "k3"]

IsRow(o) == o \in RowSet
IsBun(o) == o \in BundleSet

\* ---- Places. A named row is placed by its family and its author alone (CC 2.6.1.11).
\* The planted wide door places a row of any family.
PlaceOf(c, b) ==
  IF Row(c).fam = "keyrec" /\ Row(c).auth \in Bun(b).holders THEN <<"holder", Row(c).auth>>
  ELSE IF Row(c).fam = "seat" /\ Row(c).auth \in Bun(b).seats THEN <<"seat", Row(c).auth>>
  ELSE IF P("wide_door") THEN <<"any", c>>
  ELSE <<"none", c>>

\* The rows read as the bundle's: those it cites, or under the planted break every held row
\* of a place it names.
ReadRows(b, S) ==
  IF P("place_by_held")
  THEN Bun(b).cites \cup {r \in S \cap RowSet :
          \E c \in Bun(b).cites : PlaceOf(r, b) = PlaceOf(c, b) /\ PlaceOf(c, b)[1] # "none"}
  ELSE Bun(b).cites

Unplaced(b, S) ==
  \/ \E c \in ReadRows(b, S) : PlaceOf(c, b)[1] = "none"
  \/ \E c, d \in ReadRows(b, S) : c # d /\ PlaceOf(c, b) = PlaceOf(d, b)

\* The record a bundle cites for a holder key (one, where the bundle places).
CiteFor(b, k) == {c \in Bun(b).cites : PlaceOf(c, b) = <<"holder", k>>}

RECURSIVE Ancestors(_)
Ancestors(b) == IF Bun(b).first \/ Bun(b).prev = "" THEN {} ELSE {Bun(b).prev} \cup Ancestors(Bun(b).prev)
LineageCites(b) == UNION {Bun(a).cites : a \in Ancestors(b)}

\* A row's door as the bundle naming it checks it: alone, under S1 (CC 2.6.1.11 "Each is
\* checked by its own family's payload rule, as it is alone").
StructHead(b, S) == ~\E d \in S \cap BundleSet : Bun(d).prev = b
RowOK(c, b, S) ==
  /\ ~(Superseded = "void" /\ \E r \in S \cap RowSet : Row(r).sup = c)
  /\ \/ Row(c).plc # "none"
     \/ /\ ~P("no_sentence")
        /\ CASE S1Scope = "any"    -> TRUE
             [] S1Scope = "first"  -> Bun(b).first \/ c \in LineageCites(b)
             [] S1Scope = "strict" -> Bun(b).first
        \* planted: the sentence reaches only the bundle at the head of what is held
        /\ (P("in_force_only") => StructHead(b, S))

\* Statements held over a bundle, counted under the keys its predecessor seats.
Signers(b, S) == Bun(b).sigs \cup {Stmt(v).by : v \in {w \in S \cap StmtSet : Stmt(w).over = b}}

\* What a bundle retires and spends, read from its payload and its predecessor's.
RetiredBy(b) ==
  IF Bun(b).first THEN {} ELSE
  LET p == Bun(b).prev IN
  (Bun(p).holders \ Bun(b).holders)
  \cup (IF P("recite_retires")
        THEN {Row(c).auth : c \in {d \in Bun(p).cites : Row(d).fam = "keyrec" /\ d \notin Bun(b).cites}}
        ELSE {})
SpentBy(b) == {}   \* no bundle here is a recovery; a recovery is the one bundle that spends

\* The seat rule for a later bundle: under "row", a holder whose cited record differs from the
\* predecessor's is seated anew, and only where its own statement counts in the bundle.
SeatRuleOK(b, S) ==
  \/ Bun(b).first
  \/ SeatBy = "key"
  \/ \A k \in Bun(b).holders \cap Bun(Bun(b).prev).holders :
        CiteFor(b, k) = CiteFor(Bun(b).prev, k) \/ k \in Signers(b, S)

\* ---- A bundle's verdict on a held set: CC 2.6.1.11, the order of verification, steps 3, 4, 6.
RECURSIVE BV(_, _)
BV(b, S) ==
  LET B == Bun(b) IN
  IF B.first /\ b # Anchor THEN "NoConcl"                                 \* step 3, not anchored
  ELSE IF ~B.first /\ B.prev \notin S THEN "Waiting"                       \* step 3, prev not held
  ELSE IF ~B.first /\ BV(B.prev, S) # "Valid" THEN "NoConcl"               \* step 3, prev not Valid
  ELSE IF \E c \in B.cites : c \notin S THEN "Waiting"                     \* step 4, row not held
  ELSE IF P("recite_retires") /\ ~B.first /\ (B.holders \cap RetiredBy(b) # {}) THEN "Invalid"
  ELSE IF Unplaced(b, S) THEN "NoConcl"                                    \* step 4, unplaced
  ELSE IF \E c \in ReadRows(b, S) : ~RowOK(c, b, S) THEN "NoConcl"        \* step 4, row Invalid
  ELSE IF ~SeatRuleOK(b, S) THEN "NoConcl"                                 \* step 4, holder_not_genesis_key
  ELSE IF B.first /\ ~(B.holders \subseteq Signers(b, S)) THEN "NoConcl"  \* step 6, first count
  ELSE IF ~B.first /\
          ( 2 * Cardinality(Signers(b, S) \cap Bun(B.prev).holders) <= Cardinality(Bun(B.prev).holders)
            \/ ~((B.holders \ Bun(B.prev).holders) \subseteq Signers(b, S)) )
       THEN "NoConcl"                                                      \* step 6, later count
  ELSE "Valid"

ValidBundles(S) == {b \in S \cap BundleSet : BV(b, S) = "Valid"}
InForce(S) == {b \in ValidBundles(S) : ~\E d \in ValidBundles(S) : Bun(d).prev = b}

\* ---- A row's verdict on a held set.
Placers(r, S) ==
  {b \in S \cap BundleSet : r \in Bun(b).cites /\ (P("any_held") \/ BV(b, S) = "Valid")}
RV(r, S) ==
  IF Row(r).plc = "federation" THEN "ValidFed"
  ELSE IF P("no_sentence") THEN "Invalid"
  ELSE IF Placers(r, S) # {} THEN "ValidFed"
  ELSE IF P("refuse_wait") THEN "Invalid"
  ELSE IF P("refuse_unnamed") /\ InForce(S) # {} THEN "Invalid"
  ELSE IF Content = "invalid" /\ Row(r).fam \notin {"keyrec", "seat"} THEN "Invalid"
  ELSE "Waiting"

Verdict(o, S) == IF IsRow(o) THEN RV(o, S) ELSE IF IsBun(o) THEN BV(o, S) ELSE "Stmt"
Final == {"ValidFed", "Valid", "Invalid"}

VARIABLES held, given
vars == <<held, given>>

Init == held = [r \in Readers |-> {}] /\ given = [r \in Readers |-> {}]

Arrive(r, o) ==
  /\ o \notin held[r]
  /\ held' = [held EXCEPT ![r] = @ \cup {o}]
  /\ given' = [given EXCEPT ![r] = @ \cup {<<x, Verdict(x, held'[r])>> :
                   x \in {y \in held'[r] : Verdict(y, held'[r]) \in Final}}]

Next == \E r \in Readers, o \in Univ : Arrive(r, o)
Spec == Init /\ [][Next]_vars

\* ---- Sets the invariants read.
RootRows == {"H1", "H2", "H3", "SR"}
Root == RootRows \cup {"B1"}
Healed == Root \cup {"H1p", "H2p", "H3p", "SRp", "B2"}

TypeOK == held \in [Readers -> SUBSET Univ]

\* 1. The minted root reads: B1 Valid and its rows at federation wherever they are held.
Inv_RootReads ==
  \A r \in Readers : Root \subseteq held[r] =>
    BV("B1", held[r]) = "Valid" /\ \A x \in RootRows : RV(x, held[r]) = "ValidFed"

\* 2. Order-free: two readers holding one set give one verdict, and no final verdict changes.
Inv_OrderFree ==
  /\ \A r, q \in Readers : held[r] = held[q] =>
       \A o \in held[r] : Verdict(o, held[r]) = Verdict(o, held[q])
  /\ \A r \in Readers : \A pr \in given[r] : Verdict(pr[1], held[r]) = pr[2]

\* 3. A row stating no placement is read at federation only where a bundle Valid under the
\*    reader's anchor names it.
Inv_NoBorrowedPlacement ==
  \A r \in Readers : \A x \in held[r] \cap RowSet :
    Row(x).plc = "none" /\ RV(x, held[r]) = "ValidFed" =>
      \E b \in held[r] \cap BundleSet : x \in Bun(b).cites /\ BV(b, held[r]) = "Valid"

\* 4. No wider door: a bundle that names a row with no place concludes nothing, and a row of a
\*    family no bundle names is never read at federation unless it states it.
Inv_NoWiderDoor ==
  \A r \in Readers :
    /\ \A b \in held[r] \cap BundleSet :
         (\E c \in Bun(b).cites : Row(c).fam \notin {"keyrec", "seat"}) => BV(b, held[r]) # "Valid"
    /\ \A x \in held[r] \cap RowSet :
         Row(x).fam \notin {"keyrec", "seat"} /\ Row(x).plc = "none" => RV(x, held[r]) # "ValidFed"

\* 6. A reader holding the healed set and every statement over B2 the run has roots on B2,
\*    through B1, under the sentence that places B1's rows.
Inv_PastStillReads ==
  \A r \in Readers : (Healed \cup (StmtSet \cap Univ)) \subseteq held[r] =>
    BV("B2", held[r]) = "Valid" /\ BV("B1", held[r]) = "Valid"
    /\ \A x \in RootRows : RV(x, held[r]) = "ValidFed"

\* Addition (1): a bundle that keeps its predecessor's holders, keys and commitments and changes
\* only the row ids it cites retires no key and spends no commitment.
Inv_NoSpend ==
  \A r \in Readers : \A b \in held[r] \cap BundleSet :
    (~Bun(b).first /\ Bun(b).holders = Bun(Bun(b).prev).holders /\ Commits(b) = Commits(Bun(b).prev))
      => RetiredBy(b) = {} /\ SpentBy(b) = {}

\* Addition (2): two records of one key held at once change no bundle's verdict. Taking away
\* every held record of a place the bundle names that neither it nor its lineage cites leaves
\* its verdict, and so which keys it seats and its count, as it is.
Extra(b, S) == {x \in S \cap RowSet :
                  x \notin Bun(b).cites \cup LineageCites(b) /\
                  \E c \in Bun(b).cites : Row(c).fam = Row(x).fam /\ Row(c).auth = Row(x).auth}
Inv_TwoRecords ==
  \A r \in Readers : \A b \in held[r] \cap BundleSet :
    BV(b, held[r]) = BV(b, held[r] \ Extra(b, held[r]))

\* 7. No new unplaced row: a row stating no placement is read at federation only where the
\*    anchored first bundle names it, so the set of such rows is the minted set.
Inv_NoNewUnplaced ==
  \A r \in Readers : \A x \in held[r] \cap RowSet :
    Row(x).plc = "none" /\ RV(x, held[r]) = "ValidFed" => x \in Bun(Anchor).cites

\* 7. Health once reached stays: a Valid bundle whose lineage holds a healthy bundle is healthy.
Healthy(b) == \A c \in Bun(b).cites : Row(c).plc = "federation"
Inv_HealthStays ==
  \A r \in Readers : \A b \in ValidBundles(held[r]) :
    (\E a \in Ancestors(b) : Healthy(a)) => Healthy(b)

\* ---- Witnesses: TLC must report each violated, so the run reaches the case it names.
\* 5. Health: B2 in force and every row it names at federation.
W_Healthy == ~\E r \in Readers : InForce(held[r]) = {"B2"} /\ Healthy("B2")
\* B2a in force: holder 3 silent throughout, the bundle in force still cites H3.
W_SilentInForce == ~\E r \in Readers : InForce(held[r]) = {"B2a"}
\* 7. A later bundle in force names an unplaced row again, after B2.
W_Undo == ~\E r \in Readers : \E b \in InForce(held[r]) : "B2" \in Ancestors(b) /\ ~Healthy(b)
=============================================================================
