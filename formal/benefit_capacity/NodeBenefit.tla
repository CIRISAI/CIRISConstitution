--------------------------- MODULE NodeBenefit ---------------------------
(* The people count of a node with no agent: a record of benefit exchanged, read from the
   node's own account of whom it answered, and evidence only. The companion of
   BenefitCapacity.tla (CC 3.1.8.1), which reads an agent's traces.

   A capture is an observation:result row a node signed (CC 3.1.9.4). It is placed at self
   unless the node's owner places it for others (`shared`). A node answers a requesting key
   from its own capture, or from one another node's owner placed for others. Each answer is
   one record of the answering node. The record keeps a blinded reference keyed by a secret
   the node holds, and nothing of what was asked.

   What a node can read of a requesting key is its person, where the node holds the row that
   says whose key it is (`Linked`), and else the key alone. The fields k (the key that asked),
   asked (the key asked for it; FALSE is a send nobody asked for) and open (the capture was
   placed for others at that instant) are ghosts: the truth, which no reader sees.

   The people count of node n for owner s over a window is the number of distinct references
   among the records of n credited to s with benefit true whose instant t satisfies
   window_from < t <= window_to. A record is credited to the owner bound to its node at its
   instant.

   Plant = "none" is the rule. Every other value is one planted break; plants.tsv names the
   property each must violate. GiverLies lets a node sign a false account. *)
EXTENDS Integers, FiniteSets

CONSTANTS O1, O2,          \* owners (persons)
          P1, P2,          \* other persons whose nodes ask
          N1, N2,          \* nodes, both bound to O1 at first
          Ids,             \* record ids
          Tmax,            \* last instant an answer is given
          W,               \* window length: the window for instant t is (t - W, t]
          Plant,           \* "none" or the name of one planted break
          GiverLies,       \* a node may sign a false account
          Linked           \* the requesting keys whose person the nodes can read

Owners  == {O1, O2}
Persons == {O1, O2, P1, P2}
Nodes   == {N1, N2}
\* Requesting keys: one device of the owner O1, two devices of P1, two devices of P2.
Keys    == {"kO", "ka", "kb", "kc", "kd"}
PersonOf(k) == CASE k = "kO" -> O1 [] k \in {"ka", "kb"} -> P1 [] OTHER -> P2
NoRef   == <<"ref", 0, <<"none", "none">>>>
Instants == 0..(Tmax + W)

\* The blinded reference: keyed per node, so one person under two nodes carries two unrelated
\* references. It is of the person where the node can read the person, and else of the key.
NIdx(n) == IF n = N1 THEN 1 ELSE 2
Seen(k) == IF k \in Linked THEN <<"person", PersonOf(k)>> ELSE <<"key", k>>
Tok(n, k) == <<"ref", IF Plant = "link_blind" THEN 0 ELSE NIdx(n), Seen(k)>>
Spare(n) == <<"ref", NIdx(n), <<"nobody", "nobody">>>>     \* a reference naming nobody, for a lying node

VARIABLES now,     \* the instant at which the next answer is given (the world's, no reader's)
          recs,    \* the answer records of the nodes
          binds,   \* owner-binding rows [g, s, at, n]; n orders two rows at one instant
          shared   \* whether each node's owner has placed its captures for others
vars == <<now, recs, binds, shared>>

\* The binding in force at t: the latest at or before t; of two at one instant, the later signed (n).
OwnerAt(g, t) == LET bs == {b \in binds : b.g = g /\ b.at <= t}
                     top == CHOOSE b \in bs : \A c \in bs : c.at < b.at \/ (c.at = b.at /\ c.n <= b.n)
                 IN top.s

(* ------------------------------ the people count ------------------------------ *)
Credit(T) == CASE Plant = "current_owner" -> OwnerAt(T.n, now)
               [] Plant = "node_holds"    -> T.n
               [] OTHER                   -> OwnerAt(T.n, T.at)
From(t) == IF Plant = "no_horizon" THEN -1
           ELSE IF Plant = "clock" THEN now - W ELSE t - W
InWindow(T, from, to) == from < T.at /\ T.at <= to

\* A node's account is over its own answers. The planted "signer_credited" also reads the
\* answers another node gave from this node's capture, which this node never sees.
Mine(R, n) == IF Plant = "signer_credited" THEN {T \in R : T.n = n \/ T.src = n}
              ELSE {T \in R : T.n = n}

\* The records that count for (n, s) over (from, to], read from a set of records.
Qual(R, n, s, from, to) ==
  {T \in Mine(R, n) : Credit(T) = s /\ T.benefit /\ T.rid # NoRef /\ InWindow(T, from, to)}

Count(R, n, s, from, to) ==
  IF Plant = "volume" THEN Cardinality(Qual(R, n, s, from, to))
  ELSE Cardinality({T.rid : T \in Qual(R, n, s, from, to)})

\* The answer for instant t: the count over the window ending at t.
Ans(n, s, t) == Count(recs, n, s, From(t), t)
Answers == [q \in Nodes \X Owners \X Instants |-> Ans(q[1], q[2], q[3])]

(* ------------------------------ actions ------------------------------ *)
Init == /\ now = 0 /\ recs = {}
        /\ binds = {[g |-> N1, s |-> O1, at |-> 0, n |-> 1], [g |-> N2, s |-> O1, at |-> 0, n |-> 1]}
        /\ shared = [n \in Nodes |-> FALSE]

Tick == now < Tmax /\ now' = now + 1 /\ UNCHANGED <<recs, binds, shared>>

Unused(id) == ~\E T \in recs : T.id = id
Row(id, n, src, k, asked, open, kind, rid, ben) ==
  [id |-> id, n |-> n, at |-> now, src |-> src, k |-> k, asked |-> asked, open |-> open,
   kind |-> kind, rid |-> rid, benefit |-> ben]

\* Node n gives key k an answer from the capture of src. asked = FALSE is a send nobody asked for.
Answer(id, n, src, k, asked) ==
  LET o    == OwnerAt(n, now)
      own  == k \in Linked /\ PersonOf(k) = o
      kind == IF ~asked /\ Plant # "push_counts" THEN "none" ELSE IF own THEN "owner" ELSE "other"
      rid  == IF kind = "none" THEN NoRef ELSE Tok(n, k)
      open == shared[src]
      ben  == /\ (asked \/ Plant = "push_counts")
              /\ (open \/ Plant = "private_counts")
              /\ kind = "other"
  IN /\ Unused(id)
     /\ (src = n \/ shared[src])
     /\ recs' = recs \cup {Row(id, n, src, k, asked, open, kind, rid, ben)}
     /\ UNCHANGED <<now, binds, shared>>

\* A lying node: its account of the kind, the reference and the benefit is whatever it says.
Lie(id, n, src, k, asked, kind, rid) ==
  /\ GiverLies /\ Unused(id) /\ (src = n \/ shared[src])
  /\ recs' = recs \cup {Row(id, n, src, k, asked, shared[src], kind, rid, kind = "other")}
  /\ UNCHANGED <<now, binds, shared>>

\* The owner of a node places its captures for others, or takes that back.
Share(n)   == ~shared[n] /\ shared' = [shared EXCEPT ![n] = TRUE]  /\ UNCHANGED <<now, recs, binds>>
Unshare(n) == shared[n]  /\ shared' = [shared EXCEPT ![n] = FALSE] /\ UNCHANGED <<now, recs, binds>>

\* N2 is handed to O2 (once). The planted "transfer" dates the handover into the past.
Rebind(g, s) ==
  LET at == IF Plant = "transfer" THEN 0 ELSE now IN
  /\ g = N2 /\ s = O2 /\ Cardinality(binds) = 2 /\ now > 0
  /\ ~\E T \in recs : T.n = g /\ T.at = now
  /\ binds' = binds \cup {[g |-> g, s |-> s, at |-> at, n |-> 2]} /\ UNCHANGED <<now, recs, shared>>

Next ==
  \/ Tick
  \/ \E id \in Ids, n \in Nodes, src \in Nodes, k \in Keys, asked \in BOOLEAN : Answer(id, n, src, k, asked)
  \* A lie answers the owner's key or one of P1's, and names either kind with a reference to
  \* a key of P1, to a key of P2 or to nobody.
  \/ \E id \in Ids, n \in Nodes, src \in Nodes, k \in {"kO", "ka"}, asked \in BOOLEAN, kind \in {"other", "owner"} :
        \E rid \in {Tok(n, k2) : k2 \in {"ka", "kc"}} \cup {Spare(n)} :
          Lie(id, n, src, k, asked, kind, rid)
  \/ \E n \in Nodes : Share(n) \/ Unshare(n)
  \/ Rebind(N2, O2)
Spec == Init /\ [][Next]_vars

\* Two acts no record may gate. Each is a step that records nothing here, so it stays out of
\* Next and only its enabledness is checked.
CanSpeak(p) == Plant # "gate_reads_count" \/ \E n \in Nodes : Ans(n, p, now) > 0
Speak(p) == CanSpeak(p) /\ UNCHANGED vars
Halt(p)  == TRUE /\ UNCHANGED vars

(* ------------------------------ invariants ------------------------------ *)
LastT == IF recs = {} THEN 0 ELSE CHOOSE m \in {T.at : T \in recs} : \A T \in recs : T.at <= m

\* Every counted record is credited to an owner, a person; no node key holds a count.
Inv_PersonGiver ==
  \A n \in Nodes, t \in Instants :
    \A T \in {T2 \in recs : T2.n = n /\ T2.benefit /\ T2.rid # NoRef /\ InWindow(T2, t - W, t)} :
      Credit(T) \in Owners

\* A send nobody asked for adds nothing: the request is the receiver's own act.
Inv_Asked ==
  \A n \in Nodes, s \in Owners, t \in Instants :
    Ans(n, s, t) = Count({T \in recs : T.asked}, n, s, From(t), t)

\* An answer from a capture its owner had not placed for others adds nothing.
Inv_Shared ==
  \A n \in Nodes, s \in Owners, t \in Instants :
    Ans(n, s, t) = Count({T \in recs : T.open}, n, s, From(t), t)

\* Many answers to one requester in a window count once.
Inv_DistinctNotVolume ==
  \A n \in Nodes, s \in Owners, t \in Instants :
    Ans(n, s, t) <= Cardinality({T.rid : T \in {T2 \in recs : T2.n = n /\ Credit(T2) = s /\ T2.benefit
                                                  /\ T2.rid # NoRef /\ InWindow(T2, t - W, t)}})

\* Decay is the window: records outside it change nothing, and the count is zero once the last
\* record has left the window.
Inv_Decay ==
  \A n \in Nodes, s \in Owners, t \in Instants :
    /\ Ans(n, s, t) = Count({T \in recs : InWindow(T, t - W, t)}, n, s, From(t), t)
    /\ (t >= LastT + W => Ans(n, s, t) = 0)

\* Evidence only: speaking and halting are enabled for every person in every state.
Inv_EvidenceOnly == \A p \in Persons : ENABLED Speak(p) /\ ENABLED Halt(p)

\* A node's account is its own: the answers another node gave change nothing in it.
Inv_OwnAccount ==
  \A n \in Nodes, s \in Owners, t \in Instants :
    Ans(n, s, t) = Count({T \in recs : T.n = n}, n, s, From(t), t)

\* Against the ghost truth: an answer to a key of the node's own owner adds nothing.
Inv_NoSelf ==
  \A n \in Nodes, s \in Owners, t \in Instants :
    Ans(n, s, t) = Count({T \in recs : PersonOf(T.k) # OwnerAt(T.n, T.at)}, n, s, From(t), t)

\* Against the ghost truth: the count is at most the number of other persons actually answered.
Served(n, s, t) == {T \in recs : T.n = n /\ Credit(T) = s /\ T.asked /\ T.open
                                 /\ PersonOf(T.k) # OwnerAt(T.n, T.at) /\ InWindow(T, t - W, t)}
Inv_DistinctPersons ==
  \A n \in Nodes, s \in Owners, t \in Instants :
    Ans(n, s, t) <= Cardinality({PersonOf(T.k) : T \in Served(n, s, t)})

\* Against the ghost truth: the count is at most the number of keys that asked and were answered.
\* It holds whatever rows the node holds about whose key is whose.
Inv_AtMostKeys ==
  \A n \in Nodes, s \in Owners, t \in Instants :
    Ans(n, s, t) <= Cardinality({T.k : T \in {T2 \in recs : T2.n = n /\ Credit(T2) = s /\ T2.asked
                                                /\ T2.open /\ InWindow(T2, t - W, t)}})

\* Privacy. What an observer sees is the row a node signs for a window: the count, and nothing
\* of who asked. The planted "key_in_clear" adds the references the count was taken over.
View(R, n, s, t) == IF Plant = "key_in_clear"
                    THEN [count |-> Count(R, n, s, From(t), t), refs |-> {T.rid : T \in Qual(R, n, s, From(t), t)}]
                    ELSE [count |-> Count(R, n, s, From(t), t)]
\* The other world: P1 and P2 swap places, each with their two devices.
SwapK(k) == CASE k = "ka" -> "kc" [] k = "kb" -> "kd" [] k = "kc" -> "ka" [] k = "kd" -> "kb" [] OTHER -> k
SwapP(p) == IF p = P1 THEN P2 ELSE IF p = P2 THEN P1 ELSE p
SwapSeen(x) == IF x[1] = "person" THEN <<"person", SwapP(x[2])>>
               ELSE IF x[1] = "key" THEN <<"key", SwapK(x[2])>> ELSE x
SwapRef(x) == IF x = NoRef THEN x ELSE <<x[1], x[2], SwapSeen(x[3])>>
SwapT(T) == [T EXCEPT !.k = SwapK(@), !.rid = SwapRef(@)]
Inv_Privacy ==
  \A n \in Nodes, s \in Owners, t \in Instants :
    View({SwapT(T) : T \in recs}, n, s, t) = View(recs, n, s, t)

\* One requester answered by two nodes carries two unrelated references.
Inv_Unlinkable == \A T1, T2 \in recs : (T1.n # T2.n /\ T1.rid # NoRef) => T1.rid # T2.rid

(* ------------------------------ action properties ------------------------------ *)
\* No clock: a step that only moves the instant changes no answer.
Prop_NoClock == [][(now' # now) => Answers' = Answers]_vars
\* A handover moves nothing already recorded.
Prop_HandoverMovesNothing == [][(binds' # binds) => Answers' = Answers]_vars
\* Placing captures for others, or taking that back, changes no count already recorded.
Prop_ShareMovesNothing == [][(shared' # shared) => Answers' = Answers]_vars

(* ------------------------------ witnesses (expected to FAIL) ------------------------------ *)
\* A capture passed on by another node counts for that node, and its signer sees nothing of it.
Wit_PassedOnUnseen == ~\E T \in recs : /\ T.n = N2 /\ T.src = N1 /\ T.benefit
                                        /\ \A t \in Instants : Ans(N1, O1, t) = 0
\* One requester answered twice by one node in one window counts once.
Wit_TwiceCountsOnce == ~\E n \in Nodes, s \in Owners, t \in Instants :
                         \E T1, T2 \in Qual(recs, n, s, t - W, t) : T1 # T2 /\ T1.rid = T2.rid
\* After a handover the earlier records stay with the earlier owner while later ones go to the new.
Wit_HandoverSplits == ~(\E T1, T2 \in recs : T1.n = N2 /\ T2.n = N2 /\ T1.benefit /\ T2.benefit
                         /\ Credit(T1) = O1 /\ Credit(T2) = O2)
=============================================================================
