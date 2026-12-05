--------------------------- MODULE ElectionSeat ---------------------------
(* Which candidate a locked room seats, read on two nodes (CC 4.5.13, "One result on every node").

   The count has given three candidates in runoff order. The ballot window and each candidate's
   grace close by rows of `window:{state}`: a landing that names its signer's held row. Here a
   landing is one row: `close` closes the ballot window, <<"lnd", c>> closes candidate c's
   grace. A candidate answers by its own rows: <<"acc", c>> accepts, <<"dec", c>> declines.
   <<"late", c>> is an acceptance that has the landing of c's grace in its past, so a node
   holds it only after that landing, and it counts for nothing. An acceptance without the
   landing in its past is counted with the landing, as every answer concurrent with a landing is.

   A node seats, in runoff order, the first candidate whose acceptance it holds, passing over
   a candidate who declined or whose grace a held landing closed. It seats nobody until it
   holds the landing that closes the ballot window.

   Clock = FALSE: the rule. A pass-over is a row.
   Clock = TRUE:  the planted break. A node reads a candidate's grace on its own clock: once
     it has held the ballot's close and no acceptance of that candidate, its grace may lapse
     there at any step, and a later acceptance of that candidate is not counted at that node.
     Two nodes then hold the same rows and seat different members (Inv_SameRowsSameSeat fails). *)
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS Nodes, C1, C2, C3, Clock
Order == <<C1, C2, C3>>   \* runoff order
Cands == {C1, C2, C3}
Graced == {C1, C2}        \* whose grace a landing may close; closing the last one's seats nobody either way
Decliners == {C1}         \* who may decline
Latecomers == {C1}        \* who may answer after its grace's landing

None == "none"
Close == <<"close", "ballot">>   \* the landing that closes the ballot window
Rows == {Close} \cup {<<"acc", c>> : c \in Cands} \cup {<<"lnd", c>> : c \in Graced}
        \cup {<<"dec", c>> : c \in Decliners} \cup {<<"late", c>> : c \in Latecomers}

VARIABLES sent,   \* the rows signed anywhere
          held,   \* held[n]: the rows node n holds
          lapsed  \* lapsed[n]: candidates whose grace node n read as lapsed on its own clock (Clock only)
vars == <<sent, held, lapsed>>

Init == sent = {} /\ held = [n \in Nodes |-> {}] /\ lapsed = [n \in Nodes |-> {}]

\* Any row may be signed, a grace's landing once the ballot window has closed, and a late
\* acceptance only by a candidate that holds its grace's landing.
Sign(r) == /\ r \in Rows \ sent
           /\ (r \in {<<"lnd", c>> : c \in Graced} => Close \in sent)
           /\ (\A c \in Latecomers : r = <<"late", c>> => <<"lnd", c>> \in sent)
           /\ sent' = sent \cup {r} /\ UNCHANGED <<held, lapsed>>

\* A node takes any signed row; a row waits for the rows in its past.
Receive(n, r) == /\ r \in sent \ held[n]
                 /\ (\A c \in Latecomers : r = <<"late", c>> => <<"lnd", c>> \in held[n])
                 /\ held' = [held EXCEPT ![n] = @ \cup {r}] /\ UNCHANGED <<sent, lapsed>>

\* The planted break: the node's own clock passes a silent candidate over.
Lapse(n, c) == /\ Clock /\ c \in Graced \ lapsed[n]
               /\ Close \in held[n] /\ <<"acc", c>> \notin held[n]
               /\ lapsed' = [lapsed EXCEPT ![n] = @ \cup {c}] /\ UNCHANGED <<sent, held>>

Next == \/ \E r \in Rows : Sign(r)
        \/ \E n \in Nodes, r \in Rows : Receive(n, r)
        \/ \E n \in Nodes, c \in Cands : Lapse(n, c)
Spec == Init /\ [][Next]_vars

(* ---- the seat, read on one node ---- *)
Declined(n, c) == <<"dec", c>> \in held[n]
PassedOver(n, c) == IF Clock THEN c \in lapsed[n] ELSE <<"lnd", c>> \in held[n]
Accepted(n, c) == /\ <<"acc", c>> \in held[n] /\ ~Declined(n, c)
                  /\ (Clock => c \notin lapsed[n])
Out(n, c) == Declined(n, c) \/ PassedOver(n, c)

RECURSIVE SeatFrom(_, _)
SeatFrom(n, i) == IF i > Len(Order) THEN None
                  ELSE LET c == Order[i] IN
                       IF Accepted(n, c) THEN c
                       ELSE IF Out(n, c) THEN SeatFrom(n, i + 1) ELSE None
Seat(n) == IF Close \in held[n] THEN SeatFrom(n, 1) ELSE None

(* ---- properties ---- *)
\* Two nodes that hold the same rows seat the same member.
Inv_SameRowsSameSeat == \A m, n \in Nodes : held[m] = held[n] => Seat(m) = Seat(n)
\* Nobody is seated before the node holds the landing that closes the ballot window.
Inv_SeatAfterClose == \A n \in Nodes : Seat(n) # None => Close \in held[n]
\* The seated member accepted by its own row and did not decline.
Inv_SeatAccepted == \A n \in Nodes : Seat(n) # None =>
                      <<"acc", Seat(n)>> \in held[n] /\ <<"dec", Seat(n)>> \notin held[n]
\* Every candidate ahead of the seated one in runoff order declined, or a held landing closed its grace.
Inv_PassedByRow == \A n \in Nodes : \A i, j \in 1..Len(Order) :
                     (i < j /\ Seat(n) = Order[j]) =>
                        (<<"dec", Order[i]>> \in held[n] \/ <<"lnd", Order[i]>> \in held[n])

\* Witness, expected to FAIL: a pass-over by a landing seats the second candidate.
Wit_NeverSecond == \A n \in Nodes : Seat(n) # Order[2]
=============================================================================
