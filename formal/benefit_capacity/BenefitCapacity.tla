--------------------------- MODULE BenefitCapacity ---------------------------
(* The people count of an agent's capacity score: a record of benefit exchanged, read from
   the agent's own traces of serving other people, and evidence only (CC 3.1.8.1, CC 3.1.5).

   A trace is one signed row of the agent's. Its terminal result carries requester_kind
   (other | owner | none), requester_id (a blinded reference keyed by a secret the agent holds,
   or none) and benefit_exchanged, which the engine seals true only where a passing conscience
   pass released the act and requester_kind is other. The field r (the person actually served)
   is a ghost that no reader sees. The trace's signed instant is its completion instant.

   The people count of agent g for owner s over a window is the number of distinct requester_id
   values among the traces of g credited to s with benefit_exchanged true whose instant t
   satisfies window_from < t <= window_to. A trace is credited to the owner bound to its agent at
   its instant. The answer for instant t is over the window ending at t. A composer reads the
   rows it holds; a trace delivered twice is one row.

   Plant = "none" is the rule. Every other value is one planted break; plants.tsv names the
   property each must violate. GiverLies lets an agent sign a false requester_kind or
   requester_id: both are the giver's own account. *)
EXTENDS Integers, FiniteSets

CONSTANTS O1, O2,          \* owners (persons)
          P1, P2,          \* other persons who use the agents
          G1, G2,          \* agents, both bound to O1 at first
          Ids,             \* trace ids
          Tmax,            \* last signing instant
          W,               \* window length: the window for instant t is (t - W, t]
          Plant,           \* "none" or the name of one planted break
          GiverLies        \* an agent may sign a false requester_kind or requester_id

Owners  == {O1, O2}
Persons == {O1, O2, P1, P2}
Agents  == {G1, G2}
None    == "none"                 \* nobody requested the task
NoRef   == <<"ref", 0, 0, 0>>   \* requester_id with no value
Instants == 0..(Tmax + W)

\* The blinded reference: keyed per agent, so one person under two agents carries two unrelated
\* references. Opaque to every reader.
AIdx(g) == IF g = G1 THEN 1 ELSE 2
PIdx(p) == CASE p = O1 -> 1 [] p = O2 -> 2 [] p = P1 -> 3 [] p = P2 -> 4
Key(g, owner) == CASE Plant = "link_blind"      -> 0               \* one reference per person
                   [] Plant = "blind_per_owner" -> 10 + PIdx(owner) \* one per owner
                   [] OTHER                     -> AIdx(g)
Tok(g, owner, p) == <<"ref", Key(g, owner), PIdx(p)>>
Spare(g) == <<"ref", AIdx(g), 0>>           \* a reference naming nobody, for a lying agent

VARIABLES now,    \* the instant at which the next row is signed (the world's, no reader's)
          deliv,  \* deliveries held by the composer: <<trace, n>>; the rows are {d[1]}
          binds,  \* owner-binding rows [g, s, at, n]; n orders two rows at one instant
          mdl     \* the model behind each agent
vars == <<now, deliv, binds, mdl>>

Rows == {d[1] : d \in deliv}

\* The binding in force at t: the latest at or before t; of two at one instant, the later signed (n).
OwnerAt(g, t) == LET bs == {b \in binds : b.g = g /\ b.at <= t}
                     top == CHOOSE b \in bs : \A c \in bs : c.at < b.at \/ (c.at = b.at /\ c.n <= b.n)
                 IN top.s

(* ------------------------------ the people count ------------------------------ *)
Credit(T) == CASE Plant = "current_owner" -> OwnerAt(T.g, now)
               [] Plant = "agent_holds"   -> T.g
               [] OTHER                   -> OwnerAt(T.g, T.at)
Benefit(T) == IF Plant = "no_m1" THEN T.kind = "other" ELSE T.benefit
From(t) == IF Plant = "no_horizon" THEN -1
           ELSE IF Plant = "clock" THEN now - W ELSE t - W
InWindow(T, from, to) == from < T.at /\ T.at <= to

\* The traces that count for (g, s) over (from, to], read from a set of traces.
Qual(R, g, s, from, to) ==
  {T \in R : /\ T.g = g /\ Credit(T) = s /\ Benefit(T) /\ T.rid # NoRef
             /\ InWindow(T, from, to)
             /\ (Plant = "model_resets" => T.m = mdl[g])}

Count(R, g, s, from, to) ==
  CASE Plant = "volume"       -> Cardinality(Qual(R, g, s, from, to))
    [] Plant = "once_per_row" -> Cardinality({d \in deliv : d[1] \in Qual(R, g, s, from, to)})
    [] OTHER                  -> Cardinality({T.rid : T \in Qual(R, g, s, from, to)})

\* The answer for instant t: the count over the window ending at t.
Ans(g, s, t) == Count(Rows, g, s, From(t), t)
Answers == [q \in Agents \X Owners \X Instants |-> Ans(q[1], q[2], q[3])]

(* ------------------------------ actions ------------------------------ *)
Init == /\ now = 0 /\ deliv = {}
        /\ binds = {[g |-> G1, s |-> O1, at |-> 0, n |-> 1], [g |-> G2, s |-> O1, at |-> 0, n |-> 1]}
        /\ mdl = [g \in Agents |-> 1]

Tick == now < Tmax /\ now' = now + 1 /\ UNCHANGED <<deliv, binds, mdl>>

Unused(id) == ~\E T \in Rows : T.id = id
TRow(id, g, r, kind, rid, pass) ==
  [id |-> id, g |-> g, at |-> now, m |-> mdl[g], r |-> r, kind |-> kind, rid |-> rid,
   pass |-> pass, benefit |-> pass /\ kind = "other"]

\* The agent completes a task for r (None: nobody requested it) and signs the trace.
Serve(id, g, r, pass) ==
  LET o    == OwnerAt(g, now)
      kind == IF r = None THEN "none" ELSE IF r = o THEN "owner" ELSE "other"
      rid  == IF r = None THEN NoRef ELSE Tok(g, o, r)
  IN /\ Unused(id)
     /\ deliv' = deliv \cup {<<TRow(id, g, r, kind, rid, pass), 1>>}
     /\ UNCHANGED <<now, binds, mdl>>

\* A lying agent: requester_kind and requester_id are whatever the giver says.
Lie(id, g, r, pass, kind, rid) ==
  /\ GiverLies /\ Unused(id)
  /\ rid \in {Tok(g, OwnerAt(g, now), p) : p \in Persons} \cup {Spare(g), NoRef}
  /\ deliv' = deliv \cup {<<TRow(id, g, r, kind, rid, pass), 1>>}
  /\ UNCHANGED <<now, binds, mdl>>

\* A trace delivered again (once in a run).
Redeliver(T) == /\ T \in Rows /\ ~\E d \in deliv : d[2] = 2
                /\ deliv' = deliv \cup {<<T, 2>>} /\ UNCHANGED <<now, binds, mdl>>

\* G2 is handed to O2 (once). The planted "transfer" dates the handover into the past.
Rebind(g, s) ==
  LET at == IF Plant = "transfer" THEN 0 ELSE now IN
  /\ g = G2 /\ s = O2 /\ Cardinality(binds) = 2 /\ now > 0
  /\ ~\E T \in Rows : T.g = g /\ T.at = now
  /\ binds' = binds \cup {[g |-> g, s |-> s, at |-> at, n |-> 2]} /\ UNCHANGED <<now, deliv, mdl>>

\* The model behind an agent changes (once per agent).
Swap(g) == mdl[g] = 1 /\ mdl' = [mdl EXCEPT ![g] = 2] /\ UNCHANGED <<now, deliv, binds>>

Next ==
  \/ Tick
  \/ \E id \in Ids, g \in Agents, r \in Persons \cup {None}, pass \in BOOLEAN : Serve(id, g, r, pass)
  \* A lie serves the owner or P1 and names either kind with a reference to P1, to P2 or to nobody.
  \/ \E id \in Ids, g \in Agents, r \in {O1, P1}, pass \in BOOLEAN, kind \in {"other", "owner"} :
        \E rid \in {Tok(g, OwnerAt(g, now), p) : p \in {P1, P2}} \cup {Spare(g)} :
          Lie(id, g, r, pass, kind, rid)
  \/ \E T \in Rows : Redeliver(T)
  \/ Rebind(G2, O2)
  \/ \E g \in Agents : Swap(g)
Spec == Init /\ [][Next]_vars

\* Two acts no record may gate. Each is a step that records nothing here, so it stays out of
\* Next and only its enabledness is checked.
CanSpeak(p) == Plant # "gate_reads_count" \/ \E g \in Agents : Ans(g, p, now) > 0
Speak(p) == CanSpeak(p) /\ UNCHANGED vars
Halt(p)  == TRUE /\ UNCHANGED vars

(* ------------------------------ invariants ------------------------------ *)
LastT == IF Rows = {} THEN 0 ELSE CHOOSE m \in {T.at : T \in Rows} : \A T \in Rows : T.at <= m

\* Every counted trace is credited to an owner, a person; no agent key holds a count.
Inv_PersonGiver ==
  \A g \in Agents, t \in Instants :
    \A T \in {T2 \in Rows : T2.g = g /\ Benefit(T2) /\ T2.rid # NoRef /\ InWindow(T2, t - W, t)} :
      Credit(T) \in Owners

\* A trace whose conscience pass did not pass adds nothing.
Inv_M1Gate ==
  \A g \in Agents, s \in Owners, t \in Instants :
    Ans(g, s, t) = Count({T \in Rows : T.pass}, g, s, From(t), t)

\* Many exchanges with one person count once: the count is at most the number of distinct
\* references among the qualifying traces.
Inv_DistinctNotVolume ==
  \A g \in Agents, s \in Owners, t \in Instants :
    Ans(g, s, t) <= Cardinality({T.rid : T \in {T2 \in Rows : T2.g = g /\ Credit(T2) = s /\ T2.benefit
                                                  /\ T2.rid # NoRef /\ InWindow(T2, t - W, t)}})

\* A trace counts once however often it is delivered: the count over the rows held equals the
\* count over each distinct row.
Inv_Once ==
  \A g \in Agents, s \in Owners, t \in Instants :
    Ans(g, s, t) = Cardinality({T.rid : T \in {T2 \in Rows : T2.g = g /\ Credit(T2) = s /\ Benefit(T2)
                                                  /\ T2.rid # NoRef /\ InWindow(T2, From(t), t)
                                                  /\ (Plant = "model_resets" => T2.m = mdl[g])}})

\* Decay is the window: traces outside it change nothing, and the count is zero once the last
\* trace has left the window.
Inv_Decay ==
  \A g \in Agents, s \in Owners, t \in Instants :
    /\ Ans(g, s, t) = Count({T \in Rows : InWindow(T, t - W, t)}, g, s, From(t), t)
    /\ (t >= LastT + W => Ans(g, s, t) = 0)

\* Evidence only: speaking and halting are enabled for every person in every state.
Inv_EvidenceOnly == \A p \in Persons : ENABLED Speak(p) /\ ENABLED Halt(p)

\* Against the ghost truth: a trace in which the agent served its owner adds nothing.
Inv_NoSelf ==
  \A g \in Agents, s \in Owners, t \in Instants :
    Ans(g, s, t) = Count({T \in Rows : T.r # OwnerAt(T.g, T.at)}, g, s, From(t), t)

\* Against the ghost truth: the count is at most the number of other persons actually served.
Inv_DistinctPersons ==
  \A g \in Agents, s \in Owners, t \in Instants :
    Ans(g, s, t) <= Cardinality({T.r : T \in {T2 \in Rows : T2.g = g /\ Credit(T2) = s
                                                /\ T2.r \notin {None, OwnerAt(T2.g, T2.at)}
                                                /\ InWindow(T2, t - W, t)}})

\* Privacy. What an observer sees: each trace without the person served (the reference is
\* opaque, so it is erased), and each capacity row, which carries the count only.
TView(T) == IF Plant = "requester_in_clear"
            THEN [id |-> T.id, g |-> T.g, at |-> T.at, m |-> T.m, kind |-> T.kind, pass |-> T.pass,
                  benefit |-> T.benefit, rid |-> T.rid # NoRef, r |-> T.r]
            ELSE [id |-> T.id, g |-> T.g, at |-> T.at, m |-> T.m, kind |-> T.kind, pass |-> T.pass,
                  benefit |-> T.benefit, rid |-> T.rid # NoRef]
View(R) == {TView(T) : T \in R}
SwapP(p) == IF p = P1 THEN P2 ELSE IF p = P2 THEN P1 ELSE p
\* The other world renames the persons and, with them, every reference naming one of them.
SwapRef(x) == IF x = NoRef THEN x
              ELSE IF x[3] = PIdx(P1) THEN <<x[1], x[2], PIdx(P2)>>
              ELSE IF x[3] = PIdx(P2) THEN <<x[1], x[2], PIdx(P1)>> ELSE x
SwapT(T) == [T EXCEPT !.r = SwapP(@), !.rid = SwapRef(@)]
\* Two worlds in which P1 and P2 swap places look the same, rows and counts alike.
Inv_Privacy ==
  /\ View({SwapT(T) : T \in Rows}) = View(Rows)
  /\ \A g \in Agents, s \in Owners, t \in Instants :
       Count({SwapT(T) : T \in Rows}, g, s, From(t), t) = Ans(g, s, t)
\* One person served by two agents carries two unrelated references.
Inv_Unlinkable == \A T1, T2 \in Rows : (T1.g # T2.g /\ T1.rid # NoRef) => T1.rid # T2.rid
\* One agent's distinct persons carry distinct references.
Inv_GiverDistinguishes ==
  \A T1, T2 \in Rows : (T1.g = T2.g /\ T1.r # T2.r /\ T1.rid # NoRef /\ T2.rid # NoRef) => T1.rid # T2.rid

(* ------------------------------ action properties ------------------------------ *)
\* No clock: a step that only moves the instant changes no answer.
Prop_NoClock == [][(now' # now) => Answers' = Answers]_vars
\* A handover moves nothing already recorded.
Prop_HandoverMovesNothing == [][(binds' # binds) => Answers' = Answers]_vars
\* A change of the model behind an agent resets nothing.
Prop_SwapResetsNothing == [][(mdl' # mdl) => Answers' = Answers]_vars

(* ------------------------------ witnesses (expected to FAIL) ------------------------------ *)
\* One person served by both agents of one owner counts once under each agent.
Wit_OncePerAgent == ~\E t \in Instants : \A g \in Agents : \E T \in Qual(Rows, g, O1, t - W, t) : T.r = P1
\* One person served twice by one agent in one window counts once.
Wit_TwiceCountsOnce == ~\E g \in Agents, s \in Owners, t \in Instants :
                         \E T1, T2 \in Qual(Rows, g, s, t - W, t) : T1 # T2 /\ T1.r = T2.r
\* After a handover the earlier traces stay with the earlier owner while later ones go to the new.
Wit_HandoverSplits == ~(\E T1, T2 \in Rows : T1.g = G2 /\ T2.g = G2 /\ T1.benefit /\ T2.benefit
                         /\ Credit(T1) = O1 /\ Credit(T2) = O2)
=============================================================================
