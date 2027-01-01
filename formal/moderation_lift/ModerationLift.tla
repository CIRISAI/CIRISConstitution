--------------------------- MODULE ModerationLift ---------------------------
(* The members' check on a moderator's act (CC 4.5.13).

   One moderator's signature takes effect at once. The members may lift it: a strict majority
   of the roster AS IT STOOD AT THE INSTANT OF THE ACT, objecting inside the window, with a
   floor of two voices. A lifted item returns consent-gated and never to plain view. An act on
   an immediate-removal basis, or a ruling on a privately filed report, is not objectable. The
   moderator whose act was lifted does not take it again on the same item.

   Count = "at_act": the rule of the text.
   Count = "live":   the contrast. The count is taken over whoever is in the room when the
     objections are counted, so people who join after the act can carry the lift
     (Inv_SeatedMajority fails).

   Lock = "vote": the rule of the text. A moderator may lay the duty down, and a room with no
     moderator left is locked. "What the members' vote concludes takes effect while the room is
     locked", so the members' lift lands there as anywhere.
   Lock = "stopped": the reading not taken. The landing of the members' check concludes nothing
     in a locked room, so the last moderator acts, leaves, and the act cannot be lifted
     (Inv_NoEscape fails).

   Three members seated at the start, two of them moderators; two people who may join later;
   one item. *)
EXTENDS Naturals, FiniteSets

CONSTANTS Members, Late, Mods, Count, Lock
ASSUME Mods \subseteq Members /\ Members \cap Late = {}

None == "none"
VARIABLES roster,      \* who is in the room now
          item,        \* "visible" | "withheld" | "gated"
          actor,       \* the moderator whose act is in force, or None
          basis,       \* "ordinary" | "immediate" | "private"   (of the act in force)
          atAct,       \* the roster at the head the act names
          objections,  \* members who signed objection:raised naming the act
          open,        \* the window is open
          lifted,      \* moderators whose act on this item was lifted
          everActed,
          lastLift,    \* a record of the last lift: <<voices heard, the count's base, basis, the act's author, the room was locked>>
          seated       \* the moderators who still hold the duty; with none the room is locked
vars == <<roster, item, actor, basis, atAct, objections, open, lifted, everActed, lastLift, seated>>
Locked == seated = {}

Init == /\ roster = Members /\ item = "visible" /\ actor = None /\ basis = "ordinary"
        /\ atAct = {} /\ objections = {} /\ open = FALSE /\ lifted = {} /\ everActed = FALSE
        /\ lastLift = <<{}, {}, "none", None, FALSE>> /\ seated = Mods

Join(n) == /\ n \in Late /\ n \notin roster /\ roster' = roster \cup {n}
           /\ UNCHANGED <<item, actor, basis, atAct, objections, open, lifted, everActed, lastLift, seated>>

\* a moderator lays the duty down and stays a member; an act of theirs in force stands
Leave(m) == /\ m \in seated /\ seated' = seated \ {m}
            /\ UNCHANGED <<roster, item, actor, basis, atAct, objections, open, lifted, everActed, lastLift>>

\* a moderator acts alone, at once; never again on this item once their act was lifted
Act(m, b) == /\ m \in seated /\ actor = None /\ m \notin lifted
             /\ actor' = m /\ basis' = b /\ item' = "withheld"
             /\ atAct' = roster /\ objections' = {} /\ open' = TRUE /\ everActed' = TRUE
             /\ UNCHANGED <<roster, lifted, lastLift, seated>>

\* anyone in the room may sign an objection while the window is open; the count decides who is heard
Object(n) == /\ actor # None /\ open /\ n \in roster /\ n \notin objections
             /\ objections' = objections \cup {n}
             /\ UNCHANGED <<roster, item, actor, basis, atAct, open, lifted, everActed, lastLift, seated>>

\* The count is over the members seated when the moderator acted, less the act's author. The
\* author's own objection is no voice, and the author is not in the count it is measured against.
\* "author_votes" is the reading not taken: the author is counted and may object to its own act.
Heard == CASE Count = "at_act"       -> (objections \cap atAct) \ {actor}
           [] Count = "author_votes" -> objections \cap atAct
           [] OTHER                  -> objections \ {actor}
Base  == CASE Count = "at_act"       -> atAct \ {actor}
           [] Count = "author_votes" -> atAct
           [] OTHER                  -> roster \ {actor}
Carries == /\ Cardinality(Heard) * 2 > Cardinality(Base)
           /\ Cardinality(Heard) >= 2

\* Any member but the author lands the lift, and it needs no moderator: under "vote" the lock does not reach it.
Lift == /\ actor # None /\ open /\ basis = "ordinary" /\ Carries
        /\ (Lock = "vote" \/ ~Locked)
        /\ item' = "gated" /\ lifted' = lifted \cup {actor}
        /\ lastLift' = <<Heard, atAct \ {actor}, basis, actor, Locked>>
        /\ actor' = None /\ open' = FALSE /\ objections' = {}
        /\ UNCHANGED <<roster, basis, atAct, everActed, seated>>

Close == /\ actor # None /\ open /\ open' = FALSE
         /\ UNCHANGED <<roster, item, actor, basis, atAct, objections, lifted, everActed, lastLift, seated>>

Next == \/ \E n \in Late : Join(n)
        \/ \E m \in Mods, b \in {"ordinary", "immediate", "private"} : Act(m, b)
        \/ \E m \in Mods : Leave(m)
        \/ \E n \in Members \cup Late : Object(n)
        \/ Lift \/ Close
Spec == Init /\ [][Next]_vars

(* ---- properties ---------------------------------------------------------------------- *)
\* M1 A lift was carried by a strict majority of those seated when the moderator acted, the author apart.
Inv_SeatedMajority ==
  lastLift[3] # "none" =>
    Cardinality(lastLift[1] \cap lastLift[2]) * 2 > Cardinality(lastLift[2])
\* M2 Never one voice.
\* M1a The act's author is no voice in the lift of its own act, and is not in the count.
Inv_AuthorNoVoice == lastLift[3] # "none" => lastLift[4] \notin lastLift[1]
\* A reachability statement, false by design: it fails where two voices lift an act among four.
Inv_NoLiftByTwoOfFour == ~(lastLift[3] # "none" /\ Cardinality(lastLift[1]) = 2 /\ Cardinality(lastLift[2]) = 3)
Inv_TwoVoices == lastLift[3] # "none" => Cardinality(lastLift[1] \cap lastLift[2]) >= 2
\* M3 Only an ordinary act is lifted: an immediate-removal basis and a private-report ruling stand.
Inv_Untouchable == lastLift[3] \in {"none", "ordinary"}
\* M4 Once a moderator has acted on an item it never returns to plain view by a lift.
Inv_NeverPlain == everActed => item \in {"withheld", "gated"}
\* M5 No second bite: the moderator whose act was lifted is never the actor again on this item.
Inv_NoSecondBite == actor # None => actor \notin lifted
\* M6 An act not lifted inside its window stands.
Inv_StandsAfterWindow == (actor # None /\ ~open) => item = "withheld"
\* M7 The act takes effect at once: while an act is in force the item is withheld.
Inv_AtOnce == actor # None => item = "withheld"
\* M8 No escape by leaving: while the window is open and the count is carried, the lift can land,
\* whether or not a moderator is left.
Inv_NoEscape == (actor # None /\ open /\ basis = "ordinary" /\ Carries) => ENABLED Lift
\* A reachability statement, false by design under "vote": a lift lands in a locked room.
Inv_NoLiftWhileLocked == ~(lastLift[3] # "none" /\ lastLift[5])
=============================================================================
