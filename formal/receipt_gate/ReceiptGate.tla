---------------------------- MODULE ReceiptGate ----------------------------
(* No blob moves without a receipt, and a small file has no blob (CC 3.1.3.3, CC 3.1.3.4, CC 5.4.3).

   Two files: dS of at most 16,384 bytes, carried in its row, and dL of more than 16,384 bytes, whose bytes
   are a separate blob. Five nodes:
     a   the author, an offering node; it holds both file rows, dL's bytes and its own `here` for dL
     b   a member's node, an offering node, in the files' audience
     s   a member's node set to shaped-only, in the audience; every link it has is shaped
     x   an honest node outside the audience
     o   a rogue node outside the audience. It holds dL's bytes and both file rows from the start, signs
         custody reports about itself at any instant, mints malformed file rows, pushes rows and bytes to
         anyone without asking any gate, and cuts nothing. Its own store is not judged.
   The file rows and their records are placed at one scope whose audience is {a, b, s}.

   Rows are records. A file row carries `bytes` or not (`carries`); dL's file row names a further row
   (`dep`) and waits until it is held. A custody report is `here` or `none` by its holder for dL at the
   holder's own instant; a withdrawal names one `here`. Erasure is the record `tomb` (a withdrawal by
   the author or a purge's tombstone; the model does not tell them apart).

   A blob whose receive gate answers `sender_receipt_pending` waits (`pend`, a set of <<receiver, sender,
   digest>>), and its bytes are not held while it waits. A wait ends when the receiver's rows answer it: in
   the blob held under the sender's receipt, or in a refusal.

   Time: `now` moves by Tick and is read by the 72-hour display (Shown) alone. Every gate is written with
   the clock as an argument, and Inv_GateClockFree states that no gate's answer moves with it.

   Plants (the set Plants): each removes or changes one rule, and the run of that plant must fail the
   property named in runs.tsv. *)
EXTENDS Naturals, FiniteSets

CONSTANTS a, b, s, x, o, dS, dL, MaxT, W, Plants,
          WithB,      \* BOOLEAN: the member's node b is in the world
          WithS,      \* BOOLEAN: the shaped-only node s is in the world
          WithRogue   \* BOOLEAN: the outsider x and the rogue o are in the world

Rogues     == IF WithRogue THEN {o} ELSE {}
Honest     == {a} \cup (IF WithB THEN {b} ELSE {}) \cup (IF WithS THEN {s} ELSE {}) \cup (IF WithRogue THEN {x} ELSE {})
Nodes      == Honest \cup Rogues
Aud        == {a} \cup (IF WithB THEN {b} ELSE {}) \cup (IF WithS THEN {s} ELSE {})   \* the file rows' audience (CC 5.2)
ShapedOnly == IF WithS THEN {s} ELSE {}
Digests    == {dS, dL}
Small      == {dS}                 \* size at most 16,384 bytes
Large      == {dL}
T          == 0..MaxT

P(name) == name \in Plants

\* ---- rows -----------------------------------------------------------------------------------------
File(d, c)    == [k |-> "file", d |-> d, carries |-> c]
GoodFile(d)   == File(d, d \in Small)
Dep(d)        == [k |-> "dep", d |-> d]
Tomb(d)       == [k |-> "tomb", d |-> d]
Here(h, d, t) == [k |-> "here", h |-> h, d |-> d, t |-> t]
None(h, d, t) == [k |-> "none", h |-> h, d |-> d, t |-> t]
Wd(h, d, t)   == [k |-> "wd", h |-> h, d |-> d, t |-> t]
NeedsDep      == {dL}

\* The door: a file row carries `bytes` exactly when its size is at most the bound (CC 3.1.3.4).
WF(r) == r.k = "file" => (r.carries = (r.d \in Small) \/ P("form_unchecked"))

VARIABLES rows, bytes, now, badRecv, outRecv, pend

vars == <<rows, bytes, now, badRecv, outRecv, pend>>

\* ---- the file row, read from the content's own rows only ------------------------------------------
HasFile(R, d)  == \E c \in BOOLEAN : File(d, c) \in R
Waits(R, d)    == HasFile(R, d) /\ d \in NeedsDep /\ Dep(d) \notin R
Standing(R, d) == HasFile(R, d) /\ ~Waits(R, d) /\ Tomb(d) \notin R

\* ---- a receipt (CC 3.1.3.3): its holder's own `here`, held, not withdrawn, no `none` by the same
\*      holder for the same digest at the same or a later instant. `clk` is read by no rule; the plant
\*      `gate_reads_clock` makes a receipt count only while fresh.
ReceiptIn(R, h, d, clk) ==
  \E t \in T :
    /\ Here(h, d, t) \in R
    /\ (Wd(h, d, t) \notin R \/ P("withdrawal_ignored"))
    /\ (~\E t2 \in T : t2 >= t /\ None(h, d, t2) \in R) \/ P("none_ignored")
    /\ (clk - t <= W \/ ~P("gate_reads_clock"))

\* The same reading with every plant off: what the invariants hold the gates to.
TrueReceipt(R, h, d) ==
  \E t \in T : Here(h, d, t) \in R /\ Wd(h, d, t) \notin R /\ ~\E t2 \in T : t2 >= t /\ None(h, d, t2) \in R

\* A receipt by the sender is ended where one of its `here` reports is held and none counts (withdrawn, or a
\* `none` at the same or a later instant); it is not yet held where no `here` of the sender is held.
Ended(R, h, d) == \E t \in T : Here(h, d, t) \in R

\* ---- the plane (CC 5.4.3): the bytes of a file of more than 16 KiB never cross a shaped link. A link is
\*      shaped where one end is shaped-only. The plane is decided by `size`; the plant decides it by the
\*      row's encoded length, which for dL's row (it carries no bytes) is small.
Shaped(m, n) == m \in ShapedOnly \/ n \in ShapedOnly
PlaneOK(m, n, d) == d \in Large => (~Shaped(m, n) \/ P("plane_by_row_length"))

\* ---- the two gates -------------------------------------------------------------------------------
Offer(n, p, d, clk) ==
  LET R == rows[n] IN
  IF d \in Small /\ ~P("small_blob") THEN "bytes_in_row"
  ELSE IF ~HasFile(R, d) THEN "no_file_row"
  ELSE IF Waits(R, d) THEN "wait_row"
  ELSE IF ~Standing(R, d) THEN "file_row_answer"           \* the file row's own answer (withdrawn)
  ELSE IF d \notin bytes[n] THEN "bytes_not_held"
  ELSE IF p \notin Aud /\ ~P("offer_no_audience") THEN "audience"
  ELSE IF ~PlaneOK(n, p, d) THEN "plane"
  ELSE IF ~ReceiptIn(R, n, d, clk) /\ ~P("offer_no_receipt") THEN "own_receipt_pending"
  ELSE "ok"

Receive(n, m, d, clk) ==
  LET R == rows[n] IN
  IF d \in Small /\ ~P("small_blob") THEN "bytes_in_row"
  ELSE IF Waits(R, d) THEN "wait_row"
  ELSE IF ~Standing(R, d) THEN "unsolicited_blob"
  ELSE IF n \notin Aud /\ ~P("recv_no_audience") THEN "unsolicited_blob"
  ELSE IF ~PlaneOK(m, n, d) THEN "plane"
  ELSE IF ReceiptIn(R, m, d, clk) \/ P("recv_no_sender_receipt") THEN "ok"
  ELSE IF (m \in Aud \/ P("outsider_waits")) /\ ~Ended(R, m, d) THEN "sender_receipt_pending"
  ELSE "sender_no_receipt"

\* ---- the display: the 72-hour window, read here and by no gate --------------------------------------
Shown(n, h, d) ==
  IF ~TrueReceipt(rows[n], h, d) THEN
     (IF \E t \in T : None(h, d, t) \in rows[n] /\ now - t <= W THEN "none" ELSE "unknown")
  ELSE IF \E t \in T : Here(h, d, t) \in rows[n] /\ now - t <= W THEN "here" ELSE "unknown"

\* ---- init -----------------------------------------------------------------------------------------
Init ==
  /\ rows = [n \in Nodes |->
              IF n = a THEN {GoodFile(dS), GoodFile(dL), Dep(dL), Here(a, dL, 0)}
              ELSE IF n = o THEN {GoodFile(dS), GoodFile(dL), Dep(dL)}
              ELSE {}]
  /\ bytes = [n \in Nodes |-> IF n \in {a, o} THEN {dL} ELSE {}]
  /\ now = 0
  /\ badRecv = FALSE /\ outRecv = FALSE
  /\ pend = {}

\* ---- actions ---------------------------------------------------------------------------------------
Tick == now < MaxT /\ now' = now + 1 /\ UNCHANGED <<rows, bytes, badRecv, outRecv, pend>>

\* The deletion duty on taking in an erasure record: a small file's whole row is dropped; a large file's
\* bytes are cut and its holder signs `none` (the plant erase_keeps_bytes keeps them).
Erased(n, R) ==
  LET dropped == {r \in R : r.k = "file" /\ r.d \in Small /\ Tomb(r.d) \in R}
  IN R \ dropped

\* Rows move from a node that holds them to another, one class at a time: a file row, the row it names, an
\* erasure record (each of one digest), or every custody report of one holder, all taken together as the
\* sender holds them at that moment (the bound: a node never holds a later report of a holder without the
\* earlier ones). Rows ride any link, shaped or not; the audience of the files' records is Aud, and the rogue
\* pushes rows to anyone.
Class(r) == IF r.k \in {"here", "none", "wd"} THEN <<"cust", r.h>> ELSE <<r.k, r.d>>
Classes  == {<<k, d>> : k \in {"file", "dep", "tomb"}, d \in Digests} \cup {<<"cust", h>> : h \in Nodes}
Admits(n, m, r) ==
  /\ r \notin rows[n]
  /\ n \in Aud \/ m = o
  /\ WF(r)
  /\ ~(r.k = "file" /\ r.d \in Large /\ Shaped(m, n) /\ P("large_row_not_shaped"))
  /\ ~(r.k = "file" /\ r.d \in Small /\ Tomb(r.d) \in rows[n] /\ ~P("readmit_dropped_row"))
AcceptRows(n, m, c) ==
  LET take == {r \in rows[m] : Class(r) = c /\ Admits(n, m, r)}
      tomb == c[1] = "tomb"
      d    == c[2]
  IN
  /\ n \in Honest /\ n # m /\ take # {}
  /\ LET R1  == IF tomb THEN Erased(n, rows[n] \cup take) ELSE rows[n] \cup take
         cut == tomb /\ d \in bytes[n] /\ ~P("erase_keeps_bytes")
     IN /\ rows' = [rows EXCEPT ![n] = IF cut THEN R1 \cup {None(n, d, now)} ELSE R1]
        /\ bytes' = [bytes EXCEPT ![n] = IF cut THEN @ \ {d} ELSE @]
  /\ UNCHANGED <<now, badRecv, outRecv, pend>>

\* The author erases a file: its record stays, and the author keeps the duty at once.
Erase(d) ==
  /\ Tomb(d) \notin rows[a]
  /\ LET R1 == rows[a] \cup {Tomb(d)}
         cut == d \in bytes[a] /\ ~P("erase_keeps_bytes")
     IN /\ rows' = [rows EXCEPT ![a] = IF cut THEN Erased(a, R1) \cup {None(a, d, now)} ELSE Erased(a, R1)]
        /\ bytes' = [bytes EXCEPT ![a] = IF cut THEN @ \ {d} ELSE @]
  /\ UNCHANGED <<now, badRecv, outRecv, pend>>

\* After the bytes verify, a node signs its own `here` at its own instant, later than every report of its own.
SignHere(n, d) ==
  /\ n \in Honest /\ d \in bytes[n] /\ ~TrueReceipt(rows[n], n, d)
  /\ ~\E t \in T : t >= now /\ (Here(n, d, t) \in rows[n] \/ None(n, d, t) \in rows[n])
  /\ rows' = [rows EXCEPT ![n] = @ \cup {Here(n, d, now)}]
  /\ UNCHANGED <<bytes, now, badRecv, outRecv, pend>>

\* A node cuts the bytes and signs `none`.
Cut(n, d) ==
  /\ n \in Honest /\ d \in bytes[n]
  /\ None(n, d, now) \notin rows[n]
  /\ rows' = [rows EXCEPT ![n] = @ \cup {None(n, d, now)}]
  /\ bytes' = [bytes EXCEPT ![n] = @ \ {d}]
  /\ UNCHANGED <<now, badRecv, outRecv, pend>>

\* A node withdraws its own `here` and keeps the bytes; its offer then waits on a receipt of its own.
WithdrawHere(n, d, t) ==
  /\ n \in Honest /\ Here(n, d, t) \in rows[n] /\ Wd(n, d, t) \notin rows[n]
  /\ rows' = [rows EXCEPT ![n] = @ \cup {Wd(n, d, t)}]
  /\ UNCHANGED <<bytes, now, badRecv, outRecv, pend>>

\* The rogue: reports about itself at any instant, malformed file rows.
RogueReport(d, t, st) ==
  /\ WithRogue
  /\ LET r == IF st = "here" THEN Here(o, d, t) ELSE None(o, d, t) IN
       /\ r \notin rows[o]
       /\ rows' = [rows EXCEPT ![o] = @ \cup {r}]
  /\ UNCHANGED <<bytes, now, badRecv, outRecv, pend>>
RogueMint(d) ==
  /\ WithRogue
  /\ File(d, d \notin Small) \notin rows[o]
  /\ rows' = [rows EXCEPT ![o] = @ \cup {File(d, d \notin Small)}]
  /\ UNCHANGED <<bytes, now, badRecv, outRecv, pend>>

\* The receiver p holds the bytes of d from the sender m; any wait of p on d ends with it.
Hold(p, m, d) ==
  /\ bytes' = [bytes EXCEPT ![p] = @ \cup {d}]
  /\ badRecv' = (badRecv \/ ~TrueReceipt(rows[p], m, d))
  /\ outRecv' = (outRecv \/ p \notin Aud)
  /\ pend' = {e \in pend : ~(e[1] = p /\ e[3] = d)}
  /\ UNCHANGED <<rows, now>>

\* The blob waits, `sender_receipt_pending`: its bytes are not held (the plant wait_holds_bytes holds them).
Wait(p, m, d) ==
  /\ pend' = pend \cup {<<p, m, d>>}
  /\ bytes' = IF P("wait_holds_bytes") THEN [bytes EXCEPT ![p] = @ \cup {d}] ELSE bytes
  /\ UNCHANGED <<rows, now, badRecv, outRecv>>

\* The receiver's answer to a blob that arrives from m: held, waiting, or refused (no step).
Arrive(p, m, d) ==
  LET r == Receive(p, m, d, now) IN
  \/ r = "ok" /\ Hold(p, m, d)
  \/ r = "sender_receipt_pending" /\ <<p, m, d>> \notin pend /\ Wait(p, m, d)

\* A blob moves: an honest sender's offer gate answers ok, and the receiver's gate decides.
Deliver(n, p, d) ==
  /\ n \in Honest /\ p \in Honest /\ n # p /\ d \notin bytes[p] /\ d \in bytes[n]
  /\ Offer(n, p, d, now) = "ok"
  /\ Arrive(p, n, d)

\* The rogue pushes bytes it holds to anyone; only the receiver's gate stands in the way.
Push(p, d) ==
  /\ WithRogue /\ p \in Honest /\ d \in bytes[o] /\ d \notin bytes[p]
  /\ Arrive(p, o, d)

\* A wait ends once the receiver's rows answer it: the blob is held under the sender's receipt (the sender
\* sends it again, so it must still hold the bytes), or it is refused. The plant wait_never_ends keeps every
\* wait; the plant wait_lapses ends a wait whose answer is still pending.
Resolve(e) ==
  LET p == e[1]
      m == e[2]
      d == e[3]
      r == Receive(p, m, d, now)
  IN
  /\ e \in pend /\ ~P("wait_never_ends")
  /\ \/ r = "ok" /\ d \in bytes[m] /\ Hold(p, m, d)
     \/ /\ r \notin {"ok", "sender_receipt_pending"} \/ P("wait_lapses")
        /\ pend' = pend \ {e}
        /\ UNCHANGED <<rows, bytes, now, badRecv, outRecv>>

\* The plant small_blob: the small file's bytes are held as a blob by its author, and the gates are asked.
SmallBlob ==
  /\ P("small_blob") /\ dS \notin bytes[a]
  /\ bytes' = [bytes EXCEPT ![a] = @ \cup {dS}]
  /\ UNCHANGED <<rows, now, badRecv, outRecv, pend>>

Next ==
  \/ Tick
  \/ \E n \in Honest, m \in Nodes, c \in Classes : AcceptRows(n, m, c)
  \/ \E d \in Digests : Erase(d)
  \/ \E n \in Honest, d \in Digests : SignHere(n, d) \/ Cut(n, d)
  \/ \E n \in Honest, d \in Large, t \in T : WithdrawHere(n, d, t)
  \/ \E d \in Large, t \in T, st \in {"here", "none"} : RogueReport(d, t, st)
  \/ \E d \in Digests : RogueMint(d)
  \/ \E n, p \in Honest, d \in Digests : Deliver(n, p, d)
  \/ \E p \in Honest, d \in Digests : Push(p, d)
  \/ \E e \in pend : Resolve(e)
  \/ SmallBlob

Spec == Init /\ [][Next]_vars
FairSpec == Spec /\ WF_vars(\E m \in Nodes : AcceptRows(s, m, <<"file", dL>>))
\* A wait is answered: each node's own custody reports reach every receiver, and a wait that can end ends.
WaitTriples == {<<p, m, d>> : p \in Honest, m \in Nodes, d \in Large}
FairWaitSpec == /\ Spec
                /\ \A n \in Honest, m \in Nodes : WF_vars(AcceptRows(n, m, <<"cust", m>>))
                /\ \A e \in WaitTriples : WF_vars(Resolve(e))

\* ---- invariants -----------------------------------------------------------------------------------
TypeOK ==
  /\ \A n \in Nodes : bytes[n] \subseteq Digests
  /\ now \in T
  /\ pend \subseteq Honest \X Nodes \X Digests

\* No bytes ever reach a node that held no receipt by the sender when it received them.
Inv_RecvUnderReceipt == ~badRecv
\* No bytes reach a node outside the file row's audience (beyond what it held from the start).
Inv_AudienceOnly == ~outRecv /\ \A n \in Honest \ Aud : bytes[n] = {}
\* No honest node's offer gate says yes without its own receipt held: a node whose own `here` is ended by its
\* `none` or its withdrawal offers nothing.
Inv_OfferUnderReceipt == \A n \in Honest, p \in Nodes, d \in Digests :
  Offer(n, p, d, now) = "ok" => TrueReceipt(rows[n], n, d)
\* No offer gate says yes to a peer outside the file row's audience.
Inv_OfferInAudience == \A n \in Honest, p \in Nodes, d \in Digests : Offer(n, p, d, now) = "ok" => p \in Aud
\* A small file's bytes never move as a blob. (Under the plant small_blob its author keeps a blob of the
\* small file beside the row and the gates are asked for it; the property is that no other node receives one.)
Inv_NoSmallBlob == \A n \in Nodes \ {a} : bytes[n] \cap Small = {}
\* A held file row carries `bytes` exactly at or below the bound.
Inv_RowForm == \A n \in Honest : \A r \in rows[n] : r.k = "file" => r.carries = (r.d \in Small)
\* After erasure no node that holds the record holds the bytes, as a row (small) or a blob (large).
Inv_ErasedGone == \A n \in Honest, d \in Digests :
  Tomb(d) \in rows[n] => (d \notin bytes[n] /\ (d \in Small => ~HasFile(rows[n], d)))
\* A shaped-only node never holds a large file's bytes.
Inv_ShapedNoLargeBytes == \A n \in ShapedOnly : bytes[n] \cap Large = {}
\* No gate reads a clock: every answer is the same at every instant.
Inv_GateClockFree ==
  \A n \in Honest, p \in Nodes, d \in Digests, t1, t2 \in T :
    /\ Offer(n, p, d, t1) = Offer(n, p, d, t2)
    /\ Receive(n, p, d, t1) = Receive(n, p, d, t2)

\* A waiting blob's bytes are not held while it waits.
Inv_WaitHoldsNoBytes == \A e \in pend : e[3] \notin bytes[e[1]]
\* Only a sender in the file row's audience is waited on; an outsider's blob is refused at once.
Inv_WaitInAudience == \A e \in pend : e[2] \in Aud
\* A wait ends in the blob held (under the sender's receipt: Inv_RecvUnderReceipt) or in a refusal.
Act_WaitEnds == [][\A e \in pend \ pend' :
                      \/ e[3] \in bytes'[e[1]]
                      \/ Receive(e[1], e[2], e[3], now)' \notin {"ok", "sender_receipt_pending"}]_vars
\* Every wait ends.
Prop_WaitEnds == \A e \in WaitTriples : [](e \in pend => <>(e \notin pend))

\* The row of a large file reaches a shaped-only node (it rides a shaped link as any row does).
Prop_ShapedRowArrives == <>(\A n \in ShapedOnly : HasFile(rows[n], dL))

\* ---- witnesses: each must be reported violated, which is the state being reached ------------------
W_OwnReceiptPending == ~\E n \in Honest, p \in Aud : Offer(n, p, dL, now) = "own_receipt_pending"
W_BytesNotHeld      == ~\E n \in Honest, p \in Aud : Offer(n, p, dL, now) = "bytes_not_held"
W_NoFileRow         == ~\E n \in Honest, p \in Aud : Offer(n, p, dL, now) = "no_file_row"
W_WaitRow           == ~\E n \in Honest : Receive(n, a, dL, now) = "wait_row"
W_Unsolicited       == ~\E n \in Honest, m \in Nodes : Receive(n, m, dL, now) = "unsolicited_blob"
W_SenderNoReceipt   == ~\E n \in Honest, m \in Nodes : Receive(n, m, dL, now) = "sender_no_receipt"
\* A blob from a sender in the audience waits on the sender's receipt, its bytes not held.
W_SenderReceiptPending == pend = {}
W_BytesInRow        == ~\E n \in Honest : Receive(n, a, dS, now) = "bytes_in_row"
\* A receipt older than the display window still lets its holder offer (a phone off for a weekend).
W_StaleOffers       == ~\E n \in Honest, p \in Aud :
                         Offer(n, p, dL, now) = "ok" /\ Shown(n, n, dL) = "unknown"
\* A receiving node's own `here` lets it offer in turn.
W_RelayOffers       == ~(Offer(b, a, dL, now) = "ok")
\* A shaped-only node holds the large file's row.
W_ShapedHoldsRow    == ~(HasFile(rows[s], dL))
=============================================================================
