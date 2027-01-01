----------------------------- MODULE GoneRows -----------------------------
(* What a row leaves behind when every holder drops it whole (CC 2.7.3,     *)
(* CC 2.7.10). Most rows keep their signed statement when they are          *)
(* withdrawn. A row of some families goes whole, and whoever comes later    *)
(* never gets it. A row that names it is still to be read by them, and read *)
(* as everybody else reads it.                                              *)
(*                                                                          *)
(* N rows, each of which names any of the rows before it, so every such     *)
(* graph is reached. Each is kept or goes whole. The withdrawal of a row    *)
(* that goes whole is a row of its own, which stays. Two readers are handed *)
(* what there is to have, in any order, and drop a row that goes whole once *)
(* they hold its withdrawal.                                                *)
(*                                                                          *)
(* Not modelled: what any row says, who may withdraw one, and a rule that   *)
(* has to read the gone row itself (CC 4.5.9 states that one).              *)
EXTENDS Naturals, FiniteSets

CONSTANTS N, Plant     \* Plant: "none", or the one departure from the rule a twin plants
VARIABLES names, whole, gone, held, ends

Rows    == 1..N
Readers == {"early", "late"}
vars    == <<names, whole, gone, held, ends>>

Init == /\ names \in { f \in [Rows -> SUBSET Rows] : \A x \in Rows : f[x] \subseteq 1..(x - 1) }
        /\ whole \in SUBSET Rows
        /\ gone = {}
        /\ held = [r \in Readers |-> {}]
        /\ ends = [r \in Readers |-> {}]             \* the withdrawals each reader holds

\* A row that goes whole is withdrawn.
Withdraw == \E x \in whole \ gone : gone' = gone \cup {x} /\ UNCHANGED <<names, whole, held, ends>>
\* A reader is handed a row that somebody still has, or the withdrawal of one.
Learn == \E r \in Readers :
  \/ \E x \in Rows \ held[r] :
       /\ x \notin ends[r]
       /\ x \in gone => \E q \in Readers : x \in held[q]
       /\ held' = [held EXCEPT ![r] = @ \cup {x}] /\ UNCHANGED <<names, whole, gone, ends>>
  \/ \E x \in gone \ ends[r] :
       /\ ends' = [ends EXCEPT ![r] = @ \cup {x}]
       /\ held' = [held EXCEPT ![r] = @ \ {x}]       \* and drops the row whole
       /\ UNCHANGED <<names, whole, gone>>
Next == Withdraw \/ Learn
Spec == Init /\ [][Next]_vars

--------------------------------------------------------------------------
(* The rule: a row that goes whole carries nothing into another row's past, *)
(* and no row waits for it once its withdrawal is held.                     *)

\* Does the past of y come with y into the past of a row that names it, at reader r?
Carries(r, y) ==
  CASE Plant = "holder_carries"  -> TRUE                              \* whoever holds it reads on through it
    [] Plant = "until_withdrawn" -> y \notin whole \/ y \notin gone   \* it carries its past until it is withdrawn
    [] OTHER                     -> y \notin whole

RECURSIVE Reads(_, _), Past(_, _)
Reads(r, x) ==
  /\ x \in held[r]
  /\ \A y \in names[x] : IF y \in held[r] THEN (Carries(r, y) => Reads(r, y))
                                        ELSE y \in whole /\ y \in ends[r] /\ Plant # "waits"
\* What the rules find in the past of x: each row that x names and the reader holds, with the past that comes with it.
Past(r, x) ==
  UNION { IF y \notin held[r] THEN {}
          ELSE (IF Plant = "in_no_past" /\ y \in whole THEN {} ELSE {y}) \cup (IF Carries(r, y) THEN Past(r, y) ELSE {}) : y \in names[x] }

--------------------------------------------------------------------------
(* The properties. *)

Kept == Rows \ whole
\* 1. Two readers that read a row find the same kept rows in its past.
Inv_SamePast ==
  \A x \in Kept : (Reads("early", x) /\ Reads("late", x)) => Past("early", x) \cap Kept = Past("late", x) \cap Kept
\* 2. Once read, a row stays read, with the kept rows its past had: no withdrawal and no arrival changes it.
Prop_Settled ==
  [][\A r \in Readers, x \in Kept : Reads(r, x) => (Reads(r, x)' /\ (Past(r, x) \cap Kept)' = Past(r, x) \cap Kept)]_vars
\* 3. Whoever holds all there is to have reads every row that is kept, whenever they came.
Inv_EverybodyReads ==
  \A r \in Readers : (Kept \subseteq held[r] /\ whole \subseteq (held[r] \cup ends[r])) => \A x \in Kept : Reads(r, x)
\* 4. A row that goes whole is in the past of the row that names it while it is held, so an end that names it still reaches it.
Inv_StillReached == \A r \in Readers, x \in Kept : Reads(r, x) => (names[x] \cap held[r]) \subseteq Past(r, x)
===========================================================================
