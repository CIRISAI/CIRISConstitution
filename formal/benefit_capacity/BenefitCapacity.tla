--------------------------- MODULE BenefitCapacity ---------------------------
(* Benefit capacity: "if someone runs a bot and it helps people, it gets recorded without
   exposing information." Not a currency: a tracking of capacity that decays unless refreshed.

   Rows (short labels, not wire names):
     T  the agent's sealed trace of one helped request, signed by an agent key. The agent key
        resolves to one person, its steward, by the owner-binding in force at the trace's
        instant. Carries a result id, a per-giver blinded receiver reference, the agent's
        M-1 evaluation (pass), and a self mark (the user is the steward). The giver's word.
        The field r (the receiver actually served) is a ghost: no reader sees it.
     A  the receiver's acknowledgement naming a result id, signed by the receiver's person key.
        Only a keyed receiver can sign one. The field by (who performed the act) is a ghost.
     W  the acknowledger's withdrawal of its A on one result id.
     F  a finding against a result id by a seated authority.
   A reader x holds the rows, has a trust set Trust(x), and asks "capacity of steward s as of
   instant t". Two grades: acknowledged (T and a live A) and requested (T with no live A).

   Plant = "none" is the reading. Every other value is one planted break; the README names the
   invariant each must violate. GiverLies lets a giver's agent sign a trace whose blinded
   reference and self mark are false: the giver's word can be wrong. *)
EXTENDS Naturals, FiniteSets

CONSTANTS S1, S2,          \* stewards (persons); S2 is also a receiver
          R1, R2, R3,      \* receivers (persons); R3 has a stable id and no key
          G1, G2,          \* agents
          Rids,            \* result ids
          Tmax,            \* last signing instant
          H,               \* horizon: an exchange weighs H at age 0 and nothing at age >= H
          Plant,           \* "none" or the name of one planted break
          GiverLies        \* a giver's agent may sign a false blinded reference or self mark

Stewards  == {S1, S2}
Persons   == {S1, S2, R1, R2, R3}
Keyed     == {S1, S2, R1, R2}
Receivers == {S2, R1, R2, R3}
Agents    == {G1, G2}
TT        == Tmax + H          \* the instants a reader may ask about
Instants  == 0..TT

\* Who each person trusts. A reader counts an acknowledgement only from a person in its trust
\* set; a receiver discloses who it is (its A in clear) only to the persons it trusts.
Trust(p) == CASE p = S1 -> {S2, R1, R2}
              [] p = S2 -> {S1, R1}
              [] p = R1 -> {S1, S2, R2}
              [] p = R2 -> {R1}          \* R2 discloses to R1 only: S1 trusts R2 but cannot count it
              [] p = R3 -> {S1}

\* Per-giver blinded receiver references: opaque tokens, distinct per (giver, receiver).
SIdx(s) == IF s = S1 THEN 1 ELSE 2
RIdx(r) == CASE r = S2 -> 1 [] r = R1 -> 2 [] r = R2 -> 3 [] r = R3 -> 4 [] r = S1 -> 5
Tok(s, r) == <<"tok", IF Plant = "link_blind" THEN 0 ELSE SIdx(s), RIdx(r)>>
Spare(s)  == <<"tok", SIdx(s), 0>>     \* a reference that names nobody, for a lying giver

Max(S) == IF S = {} THEN 0 ELSE CHOOSE m \in S : \A y \in S : y <= m
Min(S) == CHOOSE m \in S : \A y \in S : m <= y
RECURSIVE SumF(_, _)
SumF(f, D) == IF D = {} THEN 0 ELSE LET e == CHOOSE e \in D : TRUE IN f[e] + SumF(f, D \ {e})

VARIABLES now,    \* the instant at which the next row is signed (the world's, not any reader's)
          sent,   \* every row signed so far
          binds   \* owner-binding rows: [g, s, at]
vars == <<now, sent, binds>>

OwnerAt(g, t) == LET bs == {b \in binds : b.g = g /\ b.at <= t}
                     last == Max({b.at : b \in bs})
                 IN (CHOOSE b \in bs : b.at = last).s

(* ------------------------------ capacity ------------------------------ *)
\* Every operator below is a function of (R, x, TS, s, t): the rows, the reader, its trust set,
\* the steward and the instant asked about. Only the planted breaks read `now` or `binds`.

Wt(d) == IF d >= H THEN (IF Plant = "no_horizon" THEN 1 ELSE 0) ELSE H - d
Age(st, t) == IF Plant = "clock" THEN (IF now > t THEN now ELSE t) - st ELSE t - st

Giver(T) == CASE Plant = "current_owner" -> OwnerAt(T.g, now)
              [] Plant = "agent_holds"   -> T.g
              [] OTHER                   -> T.s
Ts(R, t) == {r \in R : r.k = "T" /\ r.at <= t}
Found(R, rid, t) == Plant # "no_finding" /\ \E f \in R : f.k = "F" /\ f.rid = rid /\ f.at <= t
\* A result id belongs to its earliest trace; a later trace of the same result (a replay, or the
\* agent signing it again after a handover) is a duplicate (once_per_row: the latest trace is taken).
Lead(R, T, t) == IF Plant = "once_per_row"
                 THEN ~\E T2 \in Ts(R, t) : T2.rid = T.rid /\ T2.at > T.at
                 ELSE ~\E T2 \in Ts(R, t) : T2.rid = T.rid /\ T2.at < T.at
GoodT(R, s, t) == {T \in Ts(R, t) : Lead(R, T, t) /\ Giver(T) = s /\ (T.pass \/ Plant = "no_m1")
                                   /\ ~Found(R, T.rid, t)}
RidsOf(R, s, t) == {T.rid : T \in GoodT(R, s, t)}
\* The exchange's instant: its leading trace's. A replay never refreshes.
Start(R, s, rid, t) == Max({T.at : T \in {T2 \in GoodT(R, s, t) : T2.rid = rid}})

LiveAck(R, a, rid, t) ==
  \E A \in R : /\ A.k = "A" /\ A.a = a /\ A.rid = rid /\ A.at <= t
               /\ (Plant = "no_withdraw" \/
                   ~\E W \in R : W.k = "W" /\ W.a = a /\ W.rid = rid /\ A.at <= W.at /\ W.at <= t)

Sees(x, a)    == x = a \/ x \in Trust(a) \/ Plant = "global_total"
Counts(TS, a) == a \in TS \/ Plant = "global_total"

AckUnits(R, x, TS, s, t) ==
  {u \in RidsOf(R, s, t) \X Persons :
     LET rid == u[1]  a == u[2] IN
     \/ /\ a \in Keyed /\ (a # s \/ Plant = "self_ack")
        /\ Counts(TS, a) /\ Sees(x, a) /\ LiveAck(R, a, rid, t)
     \/ /\ Plant = "keyless_ack" /\ a \notin Keyed /\ a # s
        /\ \E T \in GoodT(R, s, t) : T.rid = rid /\ T.r = a}   \* the giver vouches the stable id
UW(R, s, u, t) == Wt(Age(Start(R, s, u[1], t), t))
Ackers(R, x, TS, s, t) == {u[2] : u \in AckUnits(R, x, TS, s, t)}
PerA(R, x, TS, s, t, a) ==
  LET us == {u \in AckUnits(R, x, TS, s, t) : u[2] = a}
  IN IF Plant = "refresh_adds" THEN SumF([u \in us |-> UW(R, s, u, t)], us)
                               ELSE Max({UW(R, s, u, t) : u \in us})

CapAck(R, x, TS, s, t) ==
  IF Plant = "volume"
  THEN LET D == AckUnits(R, x, TS, s, t) IN SumF([u \in D |-> UW(R, s, u, t)], D)
  ELSE LET D == Ackers(R, x, TS, s, t) IN SumF([a \in D |-> PerA(R, x, TS, s, t, a)], D)

\* Requested grade: the giver's word alone. Counted by a reader that trusts the giver, per
\* distinct blinded reference, for traces not marked self and with no live acknowledgement.
ReqT(R, TS, s, t) ==
  {T \in GoodT(R, s, t) : ~T.self /\ s \in TS /\ ~\E a \in Keyed \ {s} : LiveAck(R, a, T.rid, t)}
PerB(R, TS, s, t, b) ==
  Max({Wt(Age(Start(R, s, T.rid, t), t)) : T \in {T2 \in ReqT(R, TS, s, t) : T2.b = b}})
CapReq(R, TS, s, t) ==
  LET D == {T.b : T \in ReqT(R, TS, s, t)} IN SumF([b \in D |-> PerB(R, TS, s, t, b)], D)

\* What reader x answers.
Ack(x, s, t) == CapAck(sent, x, Trust(x), s, t)
Req(x, s, t) == CapReq(sent, Trust(x), s, t)

(* ------------------------------ actions ------------------------------ *)
Init == /\ now = 0 /\ sent = {}
        /\ binds = {[g |-> G1, s |-> S1, at |-> 0], [g |-> G2, s |-> S2, at |-> 0]}

Tick == now < Tmax /\ now' = now + 1 /\ UNCHANGED <<sent, binds>>

Unused(rid) == ~\E r \in sent : r.k = "T" /\ r.rid = rid
TRow(g, s, rid, r, b, pass, self) ==
  [k |-> "T", g |-> g, s |-> s, rid |-> rid, r |-> r, b |-> b, pass |-> pass, self |-> self, at |-> now]

\* An agent helps receiver r and signs the trace; its steward is its owner now.
Help(g, r, rid, pass) ==
  LET s == OwnerAt(g, now) IN
  /\ Unused(rid)
  /\ sent' = sent \cup {TRow(g, s, rid, r, Tok(s, r), pass, r = s)}
  /\ UNCHANGED <<now, binds>>

\* A lying agent: the blinded reference and the self mark are whatever the giver says.
Lie(g, r, rid, pass, b, self) ==
  LET s == OwnerAt(g, now) IN
  /\ GiverLies /\ Unused(rid)
  /\ b \in {Tok(s, q) : q \in Receivers} \cup {Spare(s)}
  /\ sent' = sent \cup {TRow(g, s, rid, r, b, pass, self)}
  /\ UNCHANGED <<now, binds>>

\* The agent signs a trace of the same result again later (a replay or a duplicate), under the
\* steward it is bound to then and with that steward's reference for the same receiver.
Replay(T) == LET s == OwnerAt(T.g, now)
                 T2 == [T EXCEPT !.at = now, !.s = s, !.b = <<"tok", IF T.b[2] = 0 THEN 0 ELSE SIdx(s), T.b[3]>>]
             IN /\ T \in sent /\ T.k = "T" /\ T.at # now
                /\ Cardinality({T3 \in sent : T3.k = "T"}) = Cardinality(Rids)   \* one replay in a run, once every result is traced
                /\ sent' = sent \cup {T2} /\ UNCHANGED <<now, binds>>

ARow(by, a, rid) == [k |-> "A", by |-> by, a |-> a, rid |-> rid, at |-> now]
WRow(by, a, rid) == [k |-> "W", by |-> by, a |-> a, rid |-> rid, at |-> now]

\* A keyed receiver acknowledges a result it received.
Acknowledge(a, rid) ==
  /\ a \in Keyed /\ \E T \in sent : T.k = "T" /\ T.rid = rid /\ T.r = a
  /\ ~\E A \in sent : A.k = "A" /\ A.a = a /\ A.rid = rid   \* one acknowledgement per person and result
  /\ sent' = sent \cup {ARow(a, a, rid)} /\ UNCHANGED <<now, binds>>

\* The acknowledger withdraws.
Withdraw(a, rid) ==
  /\ \E A \in sent : A.k = "A" /\ A.a = a /\ A.rid = rid /\ A.at <= now
  /\ ~\E W \in sent : W.k = "W" /\ W.a = a /\ W.rid = rid
  /\ sent' = sent \cup {WRow(a, a, rid)} /\ UNCHANGED <<now, binds>>

\* A seated authority finds against a result.
Find(rid) == /\ ~Unused(rid) /\ ~\E f \in sent : f.k = "F"   \* one finding in a run
             /\ sent' = sent \cup {[k |-> "F", rid |-> rid, at |-> now]} /\ UNCHANGED <<now, binds>>

\* An agent is handed to another steward (one handover in a run).
Rebind(g, s) ==
  /\ s # OwnerAt(g, now) /\ Cardinality(binds) = 2
  /\ ~\E T \in sent : T.k = "T" /\ T.g = g /\ T.at = now
  /\ binds' = binds \cup {[g |-> g, s |-> s, at |-> now]} /\ UNCHANGED <<now, sent>>

\* Planted: the giver signs an acknowledgement in its receiver's name.
Mint(g, rid) ==
  /\ Plant = "giver_mint"
  /\ \E T \in sent : /\ T.k = "T" /\ T.g = g /\ T.rid = rid /\ T.r \in Keyed
                     /\ ARow(OwnerAt(g, now), T.r, rid) \notin sent
                     /\ sent' = sent \cup {ARow(OwnerAt(g, now), T.r, rid)}
  /\ UNCHANGED <<now, binds>>

\* Planted: capacity handed from one steward to another.
Transfer(T, s2) == /\ Plant = "transfer" /\ T \in sent /\ T.k = "T" /\ T.s # s2
                   /\ sent' = sent \cup {[T EXCEPT !.s = s2]} /\ UNCHANGED <<now, binds>>

\* Two rights that capacity must never gate. Each is a step that records nothing here, so it is
\* left out of Next (a stutter) and only its enabledness is checked.
CanSpeak(p) == Plant # "cap_gates_speak" \/ \E x \in Persons : Ack(x, p, now) > 0
Speak(p) == CanSpeak(p) /\ UNCHANGED vars
Halt(p)  == TRUE /\ UNCHANGED vars

Next ==
  \/ Tick
  \/ \E g \in Agents, r \in Receivers, rid \in Rids, pass \in BOOLEAN : Help(g, r, rid, pass)
  \/ \E g \in Agents, r \in Receivers, rid \in Rids, pass \in BOOLEAN, self \in BOOLEAN,
        b \in {Tok(s, q) : s \in Stewards, q \in Receivers} \cup {Spare(s) : s \in Stewards} :
        Lie(g, r, rid, pass, b, self)
  \/ \E T \in sent : Replay(T)
  \/ \E a \in Keyed, rid \in Rids : Acknowledge(a, rid) \/ Withdraw(a, rid)
  \/ \E rid \in Rids : Find(rid)
  \/ \E g \in Agents, s \in Stewards : Rebind(g, s)
  \/ \E g \in Agents, rid \in Rids : Mint(g, rid)
  \/ \E T \in sent, s2 \in Stewards : Transfer(T, s2)
Spec == Init /\ [][Next]_vars

(* ------------------------------ invariants ------------------------------ *)
TRowsOf(R) == {r \in R : r.k = "T"}
ARowsOf(R) == {r \in R : r.k = "A"}

\* 1. Every trace resolves to the steward bound to its agent at its instant; an agent key holds
\*    no capacity of its own. (Moving an agent moves nothing: Prop_RebindMovesNothing.)
Inv_PersonGiver ==
  /\ \A T \in TRowsOf(sent) : T.s = OwnerAt(T.g, T.at)
  /\ \A x \in Persons, g \in Agents, t \in Instants : CapAck(sent, x, Trust(x), g, t) = 0

\* 2. Acknowledged needs both rows: no A, or no T, gives no acknowledged capacity; a trace with a
\*    live acknowledgement is not also counted as requested.
Inv_TwoSided ==
  \A x \in Persons, s \in Stewards, t \in Instants :
    /\ CapAck(sent \ ARowsOf(sent), x, Trust(x), s, t) = 0
    /\ CapAck(sent \ TRowsOf(sent), x, Trust(x), s, t) = 0
    /\ CapReq(sent, Trust(x), s, t) =
       CapReq(sent \ {T \in TRowsOf(sent) : \E a \in Keyed \ {s} : LiveAck(sent, a, T.rid, t)},
              Trust(x), s, t)

\* 3. The steward's own acknowledgement adds nothing.
Inv_NoSelf ==
  \A x \in Persons, s \in Stewards, t \in Instants :
    Ack(x, s, t) = CapAck(sent \ {A \in ARowsOf(sent) : A.a = s}, x, Trust(x), s, t)
\* 3 at the requested grade, against the ghost truth: traces where the giver served itself add nothing.
Inv_NoSelfRequested ==
  \A x \in Persons, s \in Stewards, t \in Instants :
    Req(x, s, t) = CapReq(sent \ {T \in TRowsOf(sent) : T.r = T.s}, Trust(x), s, t)

\* 4. Replayed or duplicate traces add nothing: keeping only each result's earliest trace changes no answer.
Dedup(R) == R \ {T \in TRowsOf(R) : \E T2 \in TRowsOf(R) : T2.rid = T.rid /\ T2.at < T.at}
Inv_Once ==
  \A x \in Persons, s \in Stewards, t \in Instants :
    /\ Ack(x, s, t) = CapAck(Dedup(sent), x, Trust(x), s, t)
    /\ Req(x, s, t) = CapReq(Dedup(sent), Trust(x), s, t)

\* 5. Capacity is bounded by distinct receivers, not by exchanges: at most H per acknowledger.
AckSpec(s, t) == {A.a : A \in {A2 \in ARowsOf(sent) : A2.at <= t /\
                                \E T \in TRowsOf(sent) : T.rid = A2.rid /\ T.s = s}}
Inv_DistinctNotVolume ==
  \A x \in Persons, s \in Stewards, t \in Instants : Ack(x, s, t) <= H * Cardinality(AckSpec(s, t))
\* 5 at the requested grade, against the ghost truth: at most H per receiver actually served.
Inv_DistinctRequested ==
  \A x \in Persons, s \in Stewards, t \in Instants :
    Req(x, s, t) <= H * Cardinality({T.r : T \in {T2 \in TRowsOf(sent) : T2.s = s /\ T2.r # s}})

\* 6. A trace that failed M-1, or one found against by t, contributes nothing at either grade.
Bad(t) == {T \in TRowsOf(sent) : ~T.pass \/ \E f \in sent : f.k = "F" /\ f.rid = T.rid /\ f.at <= t}
Inv_M1Gate ==
  \A x \in Persons, s \in Stewards, t \in Instants :
    /\ Ack(x, s, t) = CapAck(sent \ Bad(t), x, Trust(x), s, t)
    /\ Req(x, s, t) = CapReq(sent \ Bad(t), Trust(x), s, t)

\* 7. Decay: zero from H after the last trace; with no new trace or acknowledgement, the
\*    acknowledged grade never rises (with no new trace or withdrawal, the requested grade never rises);
\*    each acknowledger contributes at most H (refresh never above the single-exchange maximum).
LastT == Max({T.at : T \in TRowsOf(sent)})
Inv_Decay ==
  \A x \in Persons, s \in Stewards :
    /\ \A t \in Instants : t >= LastT + H => Ack(x, s, t) = 0 /\ Req(x, s, t) = 0
    /\ \A t \in 0..(TT - 1) :
         /\ (~\E r \in sent : r.k \in {"T", "A"} /\ r.at = t + 1) => Ack(x, s, t + 1) <= Ack(x, s, t)
         \* a withdrawal returns its exchange to the requested grade, so W can raise Req
         /\ (~\E r \in sent : r.k \in {"T", "W"} /\ r.at = t + 1) => Req(x, s, t + 1) <= Req(x, s, t)
    /\ \A t \in Instants, a \in Persons : PerA(sent, x, Trust(x), s, t, a) <= H

\* 9. Reader-relative: removing a trusted person from the reader's trust set removes exactly
\*    that person's contribution.
Inv_ReaderRelative ==
  \A x \in Persons, s \in Stewards, t \in Instants : \A p \in Trust(x) :
    Ack(x, s, t) - CapAck(sent, x, Trust(x) \ {p}, s, t) = PerA(sent, x, Trust(x), s, t, p)

\* 10. Not a currency: speaking and halting are enabled for every person in every state.
\*     (No action transfers capacity: Inv_PersonGiver catches the planted Transfer.)
Inv_NotCurrency == \A p \in Persons : ENABLED Speak(p) /\ ENABLED Halt(p)

\* 11. Privacy. What an observer outside the receiver's trust sees of each row.
Proj(row) == CASE row.k = "T" -> [k |-> "T", g |-> row.g, s |-> row.s, rid |-> row.rid, b |-> row.b,
                                  pass |-> row.pass, self |-> row.self, at |-> row.at]
               [] row.k \in {"A", "W"} ->
                    IF Plant = "ack_in_clear" THEN [k |-> row.k, rid |-> row.rid, at |-> row.at, a |-> row.a]
                                              ELSE [k |-> row.k, rid |-> row.rid, at |-> row.at]
               [] OTHER -> row
Erase(pr) == IF pr.k = "T" THEN [pr EXCEPT !.b = "?"] ELSE pr
View(R) == {Erase(Proj(row)) : row \in R}
SwapP(p, p1, p2) == IF p = p1 THEN p2 ELSE IF p = p2 THEN p1 ELSE p
SwapRow(row, p1, p2) ==
  CASE row.k = "T" -> [row EXCEPT !.r = SwapP(@, p1, p2), !.b = Tok(row.s, SwapP(row.r, p1, p2))]
    [] row.k \in {"A", "W"} -> [row EXCEPT !.a = SwapP(@, p1, p2), !.by = SwapP(@, p1, p2)]
    [] OTHER -> row
\* Two worlds that differ only in which of two keyed non-steward receivers was helped look the same.
Inv_Privacy == View({SwapRow(row, R1, R2) : row \in sent}) = View(sent)
\* The same receiver helped by two givers is two unrelated references.
Inv_Unlinkable == \A T1, T2 \in TRowsOf(sent) : T1.s # T2.s => T1.b # T2.b
\* An honest giver's references keep its distinct receivers distinct.
Inv_GiverDistinguishes ==
  \A T1, T2 \in TRowsOf(sent) : (T1.s = T2.s /\ T1.r # T2.r) => T1.b # T2.b

\* 12. Only the receiver signs or withdraws its acknowledgement, and a withdrawal removes its
\*     contribution from its instant.
WithdrawnA(t) == {A \in ARowsOf(sent) : \E W \in sent : W.k = "W" /\ W.a = A.a /\ W.rid = A.rid
                                                        /\ A.at <= W.at /\ W.at <= t}
Inv_ReceiverOwnsAck ==
  /\ \A r \in sent : r.k \in {"A", "W"} => r.by = r.a
  /\ \A x \in Persons, s \in Stewards, t \in Instants :
       Ack(x, s, t) = CapAck(sent \ WithdrawnA(t), x, Trust(x), s, t)

(* ------------------------------ action properties ------------------------------ *)
Answers == [q \in Persons \X Stewards \X Instants |-> <<Ack(q[1], q[2], q[3]), Req(q[1], q[2], q[3])>>]
\* 8. No reader's clock: a step that adds no row (a tick) changes no answer.
Prop_NoClock == [][(sent' = sent /\ binds' = binds) => Answers' = Answers]_vars
\* 1. Handing an agent to another steward moves no capacity.
Prop_RebindMovesNothing == [][(sent' = sent) => Answers' = Answers]_vars

(* ------------------------------ witnesses (expected to FAIL) ------------------------------ *)
\* A person the reader trusts acknowledged, and the reader cannot count it because that person
\* does not disclose to the reader: the cost of 11 to 9.
Wit_HiddenAck ==
  ~\E x \in Persons, s \in Stewards, a \in Keyed, rid \in Rids :
     /\ a \in Trust(x) /\ a # s /\ ~Sees(x, a)
     /\ rid \in RidsOf(sent, s, now) /\ LiveAck(sent, a, rid, now)
\* Two readers holding the same rows answer differently for one steward: there is no total.
Wit_OneTotal == \A x, y \in Persons, s \in Stewards : Ack(x, s, now) = Ack(y, s, now)
\* One receiver, two exchanges, acknowledged, counts once.
Wit_NoRefresh == ~\E s \in Stewards, a \in Keyed, r1, r2 \in Rids :
                    r1 # r2 /\ {r1, r2} \subseteq RidsOf(sent, s, now)
                    /\ LiveAck(sent, a, r1, now) /\ LiveAck(sent, a, r2, now)
=============================================================================
