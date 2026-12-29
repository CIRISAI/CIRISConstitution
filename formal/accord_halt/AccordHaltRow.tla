--------------------------- MODULE AccordHaltRow ---------------------------
(* The halt as a row of the signed object (CC 4.2.1.1, CC 4.2.1.3, CC 2.6.1.9, CC 2.6.1.11).

   A halt is an ordinary row with ONE statement: its holder's composite signature over the row's
   payload, verified against the holders of the bundle in force at the node. A key that is not among
   them (a stranger, or a holder a later bundle removed) yields no halt while it is not among them. Its
   row is never discarded: a reader cannot tell a stranger from a holder seated by a bundle it does not
   hold yet, so the row waits, and it latches once a bundle in force seats its signer. The lifecycle rows,
   `confirmed` and `active`, are counted rows: several statements over one payload, each naming the
   halt it confirms or ends by row id in `refs.target`, counted at a strict majority of the holders of
   the bundle in force. A statement naming another halt counts for that halt only. The fuse is the
   charter's `halt_fuse_secs` of the bundle in force (`Fuse` ticks here), counted from receipt.

   Each halt latches by itself, at its own admission, and runs its own fuse (CC 4.2.1.1): the node is paused
   while any halt stands. So no halt is lost behind another, and several rows admitted together buy one fuse.
   A resumption counted before its halt arrives keeps that halt from latching, and a confirmation counted
   before its halt arrives confirms it when it latches (CC 4.2.1.3). A count, once made, stays: a later
   bundle neither undoes a confirmation nor latches a resumed halt again. The node keeps each halt's latch,
   lapse and resumption as a record for as long as it holds the row, so a halt never latches there twice;
   a latch that keeps no record of a lapse is a planted reading, and under it one lone halt latches again.
   A halt is known by its row id. Its invocation_id and its nonce are the signer's to write and anybody's to
   copy, so a row that shares one with another row is still a halt of its own (CC 4.2.1.1). Two readings that
   read a shared id are planted: one joins the two rows into one halt, and one ranks them and clears the latch
   of the row it ranks later.

   One node; three holders h1, h2, h3 at the genesis, a later bundle that removes h3, and a later bundle
   that seats a new holder h4, whose halt can arrive before that bundle does; a stranger x. At most two halt rows exist, by any key. Every key may sign lifecycle statements naming any halt
   row that exists, so a stockpiled statement naming an earlier halt is in the world. At most four
   lifecycle statements exist (enough for a confirmation and a resumption), which bounds the state.

   Planted breaks are constants; each twin configuration turns one on and fails its own invariant. *)
EXTENDS Naturals, FiniteSets

CONSTANTS Fuse,
          CountStranger,   \* a halt is counted from a statement by a key not among the bundle's holders
          AnyTarget,       \* a lifecycle statement counts whatever halt it names
          DiscardStranger, \* the refusal reading: a halt by a key not in the roster held is discarded
          Chained,         \* the earlier reading: a halt admitted while another stands latches when that one ends
          DropSecond,      \* a latch that keeps one halt: a halt admitted while another stands is dropped
          NoRecord,        \* a latch that keeps no record of a lapse: the held row can latch again
          JoinReplay,      \* the two rows share an id or nonce and are read as one halt: the later row changes nothing,
                           \* and a lifecycle row that names either counts for both
          CutReplay        \* the two rows share an id or nonce and a store ranks row 1 earlier: row 2 changes nothing
                           \* where row 1 is held, and its latch is cleared when row 1 arrives

Keys     == {"h1", "h2", "h3", "h4", "x"}
Genesis  == {"h1", "h2", "h3"}
Speakers == Keys \ {"x"}   \* who writes lifecycle statements: every holder past, present and to come
Ids      == {1, 2}

VARIABLES inForce,   \* the holders of the bundle in force at the node
          signerOf,  \* [Ids -> Keys \cup {"none"}]: the halt rows that exist, by their one signer
          st,        \* [Ids -> out | latched | lapsed | resumed]: the node's record of each halt. The planted
                     \* readings add held (waits behind another), ignored (dropped), cleared (no record kept),
                     \* same (kept as another row's halt) and cut (a latch cleared because another row ranks earlier)
          confirmed, \* the halts a confirmation was counted for, while they are not resumed
          resumed,   \* the halts a resumption was counted for
          clock,     \* [Ids -> ticks since that halt latched], on the node's own clock, while its fuse runs
          since,     \* ticks since the node last admitted a halt, while a halt is pending
          stmts,     \* lifecycle statements: <<signer, kind, the halt named in refs.target>>
          dropped    \* the halt rows the node discarded (only the refusal reading does)
vars == <<inForce, signerOf, st, confirmed, resumed, clock, since, stmts, dropped>>

Init == /\ inForce = Genesis /\ signerOf = [i \in Ids |-> "none"] /\ st = [i \in Ids |-> "out"]
        /\ confirmed = {} /\ resumed = {} /\ clock = [i \in Ids |-> 0] /\ since = 0
        /\ stmts = {} /\ dropped = {}

Majority(S) == Cardinality(S) * 2 > Cardinality(inForce)
\* the holders of the bundle in force with a statement of this kind naming halt h
Naming(kind, h) == {k \in inForce : <<k, kind, h>> \in stmts}
\* the voices a lifecycle count reads for halt h: the same, unless the planted reading counts any target
Voices(kind, h) == {k \in inForce : \E t \in Ids : <<k, kind, t>> \in stmts /\ (t = h \/ AnyTarget)}
\* the rows a lifecycle row for halt i counts for: i alone. The planted joining counts it for both rows.
Rows(i)  == IF JoinReplay THEN Ids ELSE {i}
Other(i) == CHOOSE j \in Ids : j # i
ConfirmedFor(i) == Rows(i) \cap confirmed
ResumedFor(i)   == Rows(i) \cap resumed
Lone(i)    == st[i] = "latched" /\ ConfirmedFor(i) = {}
Pending(i) == st[i] \in {"latched", "held"} /\ ConfirmedFor(i) = {}
Paused     == \E i \in Ids : st[i] = "latched"
\* the count since the last admitted halt is kept only while some other halt is still pending
SinceAfter(i) == IF \E j \in Ids \ {i} : Pending(j) THEN since ELSE 0

\* any key signs a halt row; it is sealed or published at once (the reach model is AccordHaltReach)
Sign(k, i) == /\ signerOf[i] = "none" /\ (i = 1 \/ signerOf[1] # "none")
              /\ signerOf' = [signerOf EXCEPT ![i] = k]
              /\ UNCHANGED <<inForce, st, confirmed, resumed, clock, since, stmts, dropped>>

\* the node admits halt row i: one statement, verified against the holders of the bundle in force. It latches
\* at once, whatever else stands and whatever id or nonce it shares. The planted readings make it wait behind
\* another halt, drop it, keep it as another row's halt, or clear the other row's latch for it.
Receive(i) == /\ signerOf[i] # "none" /\ ResumedFor(i) = {} /\ i \notin dropped
              /\ st[i] = "out" \/ (NoRecord /\ st[i] = "cleared")
              /\ signerOf[i] \in inForce \/ CountStranger
              /\ IF JoinReplay /\ st[Other(i)] # "out"
                 THEN st' = [st EXCEPT ![i] = "same"] /\ UNCHANGED <<clock, since>>
                 ELSE IF CutReplay /\ i = 2 /\ st[1] # "out"
                 THEN st' = [st EXCEPT ![2] = "ignored"] /\ UNCHANGED <<clock, since>>
                 ELSE IF CutReplay /\ i = 1 /\ st[2] = "latched"
                 THEN st' = [st EXCEPT ![2] = "cut", ![1] = "latched"] /\ clock' = [j \in Ids |-> 0] /\ since' = 0
                 ELSE /\ LET other == \E j \in Ids \ {i} : st[j] = "latched"
                             to == IF other /\ Chained THEN "held" ELSE IF other /\ DropSecond THEN "ignored" ELSE "latched"
                         IN  st' = [st EXCEPT ![i] = to]
                      /\ clock' = [clock EXCEPT ![i] = 0] /\ since' = 0
              /\ UNCHANGED <<inForce, signerOf, confirmed, resumed, stmts, dropped>>
\* the earlier reading only: a held halt latches when no other stands, and its fuse counts from then
LatchHeld(i) == /\ Chained /\ st[i] = "held" /\ ~Paused /\ i \notin resumed
                /\ st' = [st EXCEPT ![i] = "latched"]
                /\ UNCHANGED <<inForce, signerOf, confirmed, resumed, clock, since, stmts, dropped>>

\* a lifecycle statement over the payload naming halt t
State(k, kind, t) == /\ signerOf[t] # "none" /\ <<k, kind, t>> \notin stmts /\ Cardinality(stmts) < 4
                     /\ stmts' = stmts \cup {<<k, kind, t>>}
                     /\ UNCHANGED <<inForce, signerOf, st, confirmed, resumed, clock, since, dropped>>

\* a confirmation is counted for halt i: before it arrives, or while it stands and its fuse has not run out
Confirm(i) == /\ i \notin confirmed /\ ResumedFor(i) = {} /\ Majority(Voices("confirmed", i))
              /\ \A j \in Rows(i) : st[j] \in {"out", "held", "same", "cut", "ignored"} \/ (st[j] = "latched" /\ clock[j] < Fuse)
              /\ confirmed' = confirmed \cup {i}
              /\ clock' = [j \in Ids |-> IF j \in Rows(i) THEN 0 ELSE clock[j]]
              /\ since' = IF \E j \in Ids \ Rows(i) : Pending(j) THEN since ELSE 0
              /\ UNCHANGED <<inForce, signerOf, st, resumed, stmts, dropped>>
\* a resumption is counted for halt i: it ends that halt and no other, and keeps it from latching if it has not
Resume(i) == /\ i \notin resumed /\ Majority(Voices("active", i))
             /\ \E j \in Rows(i) : st[j] \in {"out", "held", "latched"}
             /\ resumed' = resumed \cup {i} /\ confirmed' = confirmed \ Rows(i)
             /\ st' = [j \in Ids |-> IF j \in Rows(i) /\ st[j] = "latched" THEN "resumed" ELSE st[j]]
             /\ clock' = [j \in Ids |-> IF j \in Rows(i) THEN 0 ELSE clock[j]]
             /\ since' = IF \E j \in Ids \ Rows(i) : Pending(j) THEN since ELSE 0
             /\ UNCHANGED <<inForce, signerOf, stmts, dropped>>
\* one tick of the node's clock: every lone halt's fuse runs, side by side
Tick == /\ \E i \in Ids : Lone(i)
        /\ \A i \in Ids : Lone(i) => clock[i] < Fuse
        /\ clock' = [i \in Ids |-> IF Lone(i) THEN clock[i] + 1 ELSE clock[i]]
        /\ since' = IF since <= Fuse THEN since + 1 ELSE since
        /\ UNCHANGED <<inForce, signerOf, st, confirmed, resumed, stmts, dropped>>
\* a lone halt lapses at the fuse, and the node keeps that as a record. The planted reading keeps none.
Lapse(i) == /\ Lone(i) /\ clock[i] = Fuse
            /\ st' = [st EXCEPT ![i] = IF NoRecord THEN "cleared" ELSE "lapsed"]
            /\ clock' = [clock EXCEPT ![i] = 0] /\ since' = SinceAfter(i)
            /\ UNCHANGED <<inForce, signerOf, confirmed, resumed, stmts, dropped>>
\* a later bundle, counted, removes h3 (AccordBundle checks the count)
RemoveH3 == /\ "h3" \in inForce /\ inForce' = inForce \ {"h3"}
            /\ UNCHANGED <<signerOf, st, confirmed, resumed, clock, since, stmts, dropped>>
\* a later bundle, counted, seats a new holder h4 (AccordBundle checks the count)
SeatH4 == /\ "h4" \notin inForce /\ inForce' = inForce \cup {"h4"}
          /\ UNCHANGED <<signerOf, st, confirmed, resumed, clock, since, stmts, dropped>>
\* the refusal reading only: a halt by a key not in the roster the node holds is discarded
Discard(i) == /\ DiscardStranger /\ signerOf[i] # "none" /\ signerOf[i] \notin inForce /\ i \notin dropped
              /\ dropped' = dropped \cup {i}
              /\ UNCHANGED <<inForce, signerOf, st, confirmed, resumed, clock, since, stmts>>

Next == \/ \E k \in Keys, i \in Ids : Sign(k, i)
        \/ \E i \in Ids : Receive(i) \/ LatchHeld(i) \/ Confirm(i) \/ Resume(i) \/ Lapse(i) \/ Discard(i)
        \/ \E k \in Speakers, kind \in {"confirmed", "active"}, t \in Ids : State(k, kind, t)
        \/ Tick \/ RemoveH3 \/ SeatH4
Spec == Init /\ [][Next]_vars

(* ---- properties ---------------------------------------------------------------------------- *)
\* W1 A halt is admitted only on the one statement of a holder of the bundle in force at that step.
Prop_HaltFromHolder ==
  [][\A i \in Ids : (st[i] \in {"out", "cleared"} /\ st'[i] \notin {"out", "cleared"}) => signerOf[i] \in inForce]_vars
\* W2 A confirmation or resumption is counted only on a majority of holders whose statements name that halt.
Prop_LifecycleNamesHalt ==
  [][\A i \in Ids : /\ (i \in confirmed' /\ i \notin confirmed) => Majority(Naming("confirmed", i))
                    /\ (i \in resumed' /\ i \notin resumed) => Majority(Naming("active", i))]_vars
\* W3 A lone halt lapses at the charter's fuse.
Inv_LoneBounded == \A i \in Ids : Lone(i) => clock[i] <= Fuse
\* W4 A held halt by a holder of the bundle in force can always latch while it is not resumed, whatever else
\*    stands: a halt that arrived before the bundle seating its signer waits, and the wait resolves.
Inv_HolderHaltLatchable == \A i \in Ids : (signerOf[i] \in inForce /\ st[i] = "out" /\ i \notin resumed) => ENABLED Receive(i)
\* W5 No halt is lost: every halt the node admits latches at its own admission. None waits behind another,
\*    none is dropped because another stands, and none is kept as another row's halt.
Inv_NoHaltLost == \A i \in Ids : st[i] \notin {"held", "ignored", "same"}
\* W6 With no confirmation, the node is paused no longer than one fuse after the last halt it admitted: the
\*    fuses of several halts run side by side, so rows that arrive together buy one fuse and never their sum.
Inv_PauseBounded == (Paused /\ \A i \in Ids : st[i] = "latched" => i \notin confirmed) => since <= Fuse
\* W7 A halt that lapsed or was resumed never latches again at the node: its record is kept while the row is.
Prop_LatchOnce ==
  [][\A i \in Ids : st[i] \in {"lapsed", "resumed", "cleared"} => st'[i] \notin {"latched", "held", "ignored"}]_vars
\* W8 A halt that a majority confirmed never lapses, and no latch is cleared: only a halt's own lapse or a
\*    counted resumption ends its latch.
Prop_ConfirmedStands ==
  [][\A i \in Ids : st[i] = "latched" =>
        /\ st'[i] \in {"latched", "lapsed", "cleared", "resumed"}
        /\ (st'[i] \in {"lapsed", "cleared"} => i \notin confirmed)]_vars
\* W9 A halt is resumed only by a counted resumption that names it.
Prop_ResumedByName ==
  [][\A i \in Ids : (st[i] = "latched" /\ st'[i] = "resumed") => i \in resumed']_vars

\* Witnesses, each checked to FAIL: a confirmation is counted; two halts stand side by side; the new holder's
\* halt latches; a resumption is counted before its halt arrives (and W1 to W7 hold of what follows).
NeverConfirmed == confirmed = {}
NeverTwoStanding == ~(st[1] = "latched" /\ st[2] = "latched")
NeverLatchedOnH4 == \A i \in Ids : ~(st[i] = "latched" /\ signerOf[i] = "h4")
NeverResumedBeforeArrival == \A i \in Ids : ~(i \in resumed /\ st[i] = "out")
\* ... a halt is resumed after the roster change; a halt whose confirmation was counted before it arrived
\* latches, and stands confirmed from that step.
NeverResumedAfterRemoval ==
  [][~(\E i \in Ids : st[i] = "latched" /\ st'[i] = "resumed" /\ "h3" \notin inForce)]_vars
NeverEarlyConfirmLatches ==
  [][~(\E i \in Ids : st[i] = "out" /\ i \in confirmed /\ st'[i] = "latched")]_vars
=============================================================================
