------------------------------ MODULE Consent ------------------------------
(* The consent plane.

   Two consent series over one receiver's held rows (CC 3.3.1, CC 4.4.3.30):
     "st"  consent:state  - the stance on a Contribution about an agent key K, whose one owner is the
           person P.  P signs with the keys of its self roster: "a" (seated at roster head V1, evicted at
           roster head V2) and "b" (seated at both).  A row of P's names the roster head it speaks at (vh)
           and the key it is for (fk: K, or another key J that P owns).  `expired` is the substrate's leaf,
           carrying consent_supersedes naming the lapsed grant.  A grant carries a `scope`: a set of
           tokens, each a sequence of segments; a grant naming no token matches nothing.
     "ct"  consent:community_trust - the capture grant for one node's sealed traces.  The node, and its
           owner AT THE HEAD THE ROW NAMES (CC 3.3.1, CC 2.4.1.1), grant; a node-authored grant lists that
           owner.  The node, the agent key and the owner at the named head revoke.  The agent key's own
           grant names no head and only answers the agent key's own revocation.  The key an owner listed
           in a node grant may withdraw that grant whatever ownership later becomes.

   Who a party is (CC 4.4.3.30): the party of a row is the one its signer speaks for AT THAT ROW.  The
   roster keys of one self are one party.  A key in no self's roster (K, the node, the agent key) is its
   own party.  A roster key that no roster head the row names seats speaks for no party ("a" naming V2):
   its grant counts for no one, and its revocation blocks until that same key grants again.  A withdraws
   is a revocation of the party whose row it withdraws.

   The fold, party by party: a party's R is the latest asserted_at over its revocations and the
   withdrawals of its rows (a withdrawn revocation still counts at its own instant).  A grant of the
   party counts only where its asserted_at is after R and every such row is in its causal past.  Among
   the counting grants, one with another in its causal past replaces it, and concurrent grants both
   count, their scopes uniting.  Another party's grant restores nothing.  The causal past of a row is
   a prefix of the receiver's held rows: a grant names the rows 1..pk.

   The joint reading.  consent:state for K: granted where at least one of K's parties (K, P) has a
   counting grant covering the need and no party (K, P, or a key speaking for no party) is revoked.
   community_trust: capture runs on a counting grant of the node or an owner only while no party that
   grant binds is revoked.  A grant at head h binds the node, the agent key and the owner at h; it is
   also stopped by the owner at any later held head, since that owner owns the node.  The owner at an
   earlier head binds no grant at a later head (CC 3.3.1: "a new owner's revocation door is this
   fold's and no other - its own grant or revocation, read as its own voice, never the old owner's
   seat").

   Scope: a token covers a need where it equals it or is a segment prefix of it.  The capacity need is
   analyze:capacity.

   Standing and window are kept apart (CC 2.4.1.1): standing is read at the head the row names and
   never at its asserted_at; the window (R) is read from asserted_at.  Admission freshness (CC 2.6.7):
   a row dated more than W before the receiver's clock when the receiver first holds it is refused.

   Ownership: binding B1 (owner o1) is held from the start.  At receiver-clock TX or later the receiver
   holds B1's withdrawal (the node has no owner), and then B2 (owner o2).  B2 has the withdrawal in its
   causal past, so it never arrives first.  A row naming B2 waits until B2 is held.  o1 may still sign
   at head B1 (CC 2.4.1.1 "the limit").

   InForce: what the end of B1 does to a grant at B1, two sentences the module does not choose between:
     "counts"  - CC 3.3.1: "a later ownership transfer neither admits nor un-admits a grant already made".
     "ends"    - CC 3.1.2.1, CC 2.4.1.1: once a reader holds the end of an act's binding, the act is in
                 force for nobody unless it was receipted (receipts not modelled).

   Uses: Capture (a sealed trace at `now`, on the community_trust reading); Score (an analyze:capacity
   use at `now`, on the consent:state reading); Replicate (CC 3.3.7); decay (CC 3.3.1).

   Mode picks the reading under test: "ruled" or a planted break named in check.sh and the README. *)
EXTENDS Integers, FiniteSets, Sequences, TLC, ConsentCases

CONSTANTS Mode, Planes, MaxT, W, TX, Life, MaxRows, InForce, Peers
ASSUME Mode \in {"ruled", "no_boundary", "literal_signer", "no_W", "instant", "current_view",
                 "any_scope", "forged_expiry", "eager_decay", "decay_back", "decay_stalls", "decay_never", "blind_send",
                 "no_wait", "stranger_repl", "replaced_counts", "stranger_ok",
                 "one_boundary", "party_signer", "party_head", "withdrawn_dropped", "unresolved_grant_counts",
                 "unresolved_revoke_ignored", "scope_equality", "scope_bare_prefix", "owner_any_key",
                 "former_owner_blocks", "unnamed_regrant"}
ASSUME InForce \in {"counts", "ends"}
ASSUME Planes \subseteq {"st", "ct"} /\ Planes # {}
ASSUME TX \in 1..MaxT /\ W \in 1..MaxT /\ Life \in 1..MaxT

Instants == 0..MaxT
NoVU     == MaxT + 100                  \* "no valid_until"
NoAt     == -1                          \* a row states no instant (kernel cases only)
Stages   == <<"none", "identity_severed", "patterns_anonymized", "complete">>
Rank(s)  == CHOOSE i \in 1..4 : Stages[i] = s
MaxOf(S) == CHOOSE m \in S : \A x \in S : x <= m

(* ---------------------------------------------------------------- scope ----------------- *)
(* A token is a sequence of segments.  StrPrefixPairs lists, over the strings the cases use, the pairs
   where the first is a proper string prefix of the second; only the planted bare-prefix rule reads it. *)
StrPrefixPairs == {<<"analyze", "analyzer">>, <<"analyze", "analyzed">>}
StrPrefix(x, y) == x = y \/ x = "" \/ <<x, y>> \in StrPrefixPairs
SegCovers(h, w) == Len(h) <= Len(w) /\ SubSeq(w, 1, Len(h)) = h
Covers(h, w) ==
  CASE Mode = "scope_equality" -> h = w
    [] Mode = "scope_bare_prefix" -> /\ Len(h) <= Len(w)
                                     /\ SubSeq(w, 1, Len(h) - 1) = SubSeq(h, 1, Len(h) - 1)
                                     /\ StrPrefix(h[Len(h)], w[Len(h)])
    [] OTHER -> SegCovers(h, w)
NeedCap == <<"analyze", "capacity">>
NeedAny == <<>>                          \* the stance itself, whatever the scope
Cov(b, need) == need = NeedAny \/ \E t \in b.scope : Covers(t, need)

(* ---------------------------------------------------------------- the fold --------------- *)
(* A fold row: [id, signer, person (the party its signer speaks for at the row, "none" for none), phead
   (the same read at a later head; only the planted head reading uses it), kind ("grant", "revoke" or
   another word, not read), at, names (the rows it names), past (its causal past, closed), scope, dead
   (an expired grant), head, fk].  Kernel cases and the model's rows both fold through FoldOf. *)
Grp(r) ==
  CASE Mode = "party_signer" -> <<"P", r.signer>>
    [] Mode = "party_head"   -> IF r.phead = "none" THEN <<"U", r.signer>> ELSE <<"P", r.phead>>
    [] OTHER                 -> IF r.person = "none" THEN <<"U", r.signer>> ELSE <<"P", r.person>>

FoldOf(F, w) ==
  LET mine   == {r \in F : Mode = "one_boundary" \/ Grp(r) = w}
      named  == UNION {r.names : r \in {x \in F : x.kind = "revoke"}}
      revs   == {r \in mine : r.kind = "revoke" /\ ~(Mode = "withdrawn_dropped" /\ r.id \in named)}
      grants == {r \in mine : r.kind = "grant"}
      open   == \E r \in revs : r.at = NoAt
      R      == IF revs = {} \/ open THEN NoAt ELSE MaxOf({r.at : r \in revs})
      revids == {r.id : r \in revs}
      counts(g) == \/ revs = {}
                   \/ Mode = "no_boundary"
                   \/ /\ open \/ (g.at # NoAt /\ g.at > R)
                      /\ Mode = "unnamed_regrant" \/ revids \subseteq g.past
      counting == {g \in grants : counts(g)}
      front  == IF Mode = "replaced_counts" THEN counting
                ELSE {g \in counting : ~\E h \in counting : g.id \in h.past}
      rfront == {v \in revs : ~\E u \in revs : v.id \in u.past}
  IN IF counting # {} THEN [v |-> "granted", basis |-> front]
     ELSE IF revs # {} THEN [v |-> "revoked", basis |-> rfront]
     ELSE [v |-> "none", basis |-> {}]

(* The consent read (CC 4.4.3.30): Pr names the parties of the subject.  A key speaking for no party
   joins the reading by a revocation, and its fold blocks or is nothing.  ends: the target's own end rows. *)
Read(F, Pr, need, ends) ==
  LET Gp   == {<<"P", p>> : p \in Pr}
      U    == {Grp(x) : x \in {x \in F : /\ Grp(x)[1] = "U"
                                        /\ \/ Mode = "unresolved_grant_counts" /\ x.kind \in {"grant", "revoke"}
                                           \/ x.kind = "revoke" /\ Mode # "unresolved_revoke_ignored"}}
      who  == Gp \cup U
      fold == [w \in who |-> LET f == FoldOf(F, w) IN
                             IF w[1] = "U" /\ Mode # "unresolved_grant_counts" /\ f.v # "revoked"
                             THEN [v |-> "none", basis |-> {}] ELSE f]
      rev  == {w \in who : fold[w].v = "revoked"}
      gr   == {w \in who : (w[1] = "P" \/ Mode = "unresolved_grant_counts") /\ fold[w].v = "granted"}
      cov  == {b \in UNION {fold[w].basis : w \in gr} : Mode = "any_scope" \/ Cov(b, need)}
      live == {b.id : b \in {b \in cov : ~b.dead}}
      dead == {b.id : b \in {b \in cov : b.dead}}
  IN IF ends # {} THEN [why |-> "ended", ids |-> {}]
     ELSE IF rev # {} THEN [why |-> "revoked", ids |-> UNION {{b.id : b \in fold[w].basis} : w \in rev}]
     ELSE IF live # {} THEN [why |-> "ok", ids |-> live]
     ELSE IF dead # {} THEN [why |-> "expired", ids |-> dead]
     ELSE IF gr # {} THEN [why |-> "not_covered", ids |-> {}]
     ELSE [why |-> "none", ids |-> {}]

(* ---------------------------------------------------------------- the kernel's cases ----- *)
CaseOk(c) ==
  LET f     == FoldOf(c.rows, <<"P", c.whose>>)
      v     == IF c.ends # {} THEN "ended" ELSE f.v
      basis == IF c.ends # {} THEN {<<e, {}>> : e \in c.ends} ELSE {<<b.id, b.scope>> : b \in f.basis}
      sc    == IF v = "granted" THEN UNION {b.scope : b \in f.basis} ELSE {}
  IN v = c.v /\ sc = c.sc /\ basis = c.basis
JointOk(c) == LET r == Read(c.rows, {"K", "O"}, c.need, {}) IN
                IF c.ok THEN r.why = "ok" /\ r.ids = c.ev ELSE r.why # "ok"
ReadOk(c)  == LET r == Read(c.rows, c.principals, c.need, c.ends) IN r.why = c.why /\ r.ids = c.ids
ModelScopes == <<[have |-> <<"analyze">>, need |-> <<"analyzed">>, covers |-> FALSE],
                 [have |-> <<"analyze">>, need |-> <<"analyze", "train">>, covers |-> TRUE],
                 [have |-> <<"analyze", "train">>, need |-> <<"analyze">>, covers |-> FALSE]>>
ScopeOk(c) == Covers(c.have, c.need) = c.covers
KernelFailures ==
     {KCases[i].name : i \in {i \in DOMAIN KCases : ~CaseOk(KCases[i])}}
  \cup {KJoint[i].name : i \in {i \in DOMAIN KJoint : ~JointOk(KJoint[i])}}
  \cup {KRead[i].name : i \in {i \in DOMAIN KRead : ~ReadOk(KRead[i])}}
  \cup {"scope " \o ToString(i) : i \in {i \in DOMAIN KScopes : ~ScopeOk(KScopes[i])}}
  \cup {"model scope " \o ToString(i) : i \in {i \in DOMAIN ModelScopes : ~ScopeOk(ModelScopes[i])}}
(* Every case of the kernel's consent table gives the kernel's answer under the model's fold. *)
Inv_KernelCases == KernelFailures = {}

(* ---------------------------------------------------------------- bindings and keys ------ *)
Owner(b)          == IF b = 1 THEN "o1" ELSE "o2"
HeldB(b, o)       == b = 1 \/ (b = 2 /\ o = 2)          \* o: 1 holds B1, 0 holds B1's end, 2 holds B2
CurOwner(o)       == CASE o = 1 -> "o1" [] o = 2 -> "o2" [] OTHER -> "none"   \* plant "current_view"
OwnerAtInstant(t) == IF t < TX THEN "o1" ELSE "o2"     \* plant "instant"
NewestOwner(o)    == IF o = 2 THEN 2 ELSE 1            \* the head of the newest owner the receiver holds

CtSigners == {"node", "o1", "o2", "agent", "stranger"}
StPr      == {"K", "P"}                                 \* the parties of K: the key and its one owner

VARIABLES now,       \* the receiver's clock
          rows,      \* the rows the receiver admitted, in admission order (the index is the row id)
          capt,      \* [Instants -> -1..MaxRows]: -1 no capture; k = the capture saw rows 1..k
          scored,    \* [Instants -> -1..MaxRows]: the same for an analyze:capacity use
          decay,     \* the agent's decay ladder for K's data
          decayCause,\* the consent:state reading when the ladder started
          replLive,  \* the live consent:replication grants: <<peer, the grant is a stranger's>>
          peerHolds, \* peers holding the node's captured traces
          badSend,   \* a send to a peer with no live grant naming it happened
          ob,        \* the receiver's binding chain: 1 B1, 0 B1's end (no owner), 2 B2
          captOb,    \* [Instants -> 0..2]: ob when the capture at that instant was decided
          b2new,     \* B2 arrived at the receiver's current clock
          evs        \* [<<series, instant>> -> the row ids the use at that instant rested on]
vars == <<now, rows, capt, scored, decay, decayCause, replLive, peerHolds, badSend, ob, captOb, b2new, evs>>

Ids     == 1..Len(rows)
Pre(k)  == 1..k                       \* what a use decided at prefix k saw

(* ---------------------------------------------------------------- standing ------------- *)
(* A community_trust grant or revocation's verdict at a receiver whose binding chain is o: "wait",
   "counts" or "void".  It reads the signer, the head the row names and the owner it lists. *)
CtVerdict(r, o) ==
  LET yes(b) == IF b THEN "counts" ELSE "void" IN
  CASE Mode = "instant" ->
          IF r.kind = "grant" THEN yes(r.signer \in {"node", OwnerAtInstant(r.at)})
          ELSE yes(r.signer \in {"node", OwnerAtInstant(r.at), "agent"})
    [] Mode = "current_view" ->
          IF r.kind = "grant"
          THEN yes(r.signer = CurOwner(o) \/ (r.signer = "node" /\ r.lst = CurOwner(o)))
          ELSE yes(r.signer \in {"node", CurOwner(o), "agent"})
    [] OTHER ->
          IF r.kind = "grant"
          THEN IF r.signer = "agent" THEN "counts"                 \* the agent key's own row names no head
               ELSE IF r.head \notin {1, 2} THEN "void"             \* act_names_no_head
               ELSE IF ~HeldB(r.head, o) /\ Mode # "no_wait" THEN "wait"
               ELSE yes(\/ r.signer = Owner(r.head)
                        \/ r.signer = "node" /\ r.lst = Owner(r.head))
          ELSE IF Mode = "literal_signer" THEN yes(r.signer = "node")
               ELSE IF r.signer \in {"node", "agent"} THEN "counts"
               ELSE IF r.head \notin {1, 2} THEN "void"
               ELSE IF ~HeldB(r.head, o) /\ Mode # "no_wait" THEN "wait"
               ELSE yes(r.signer = Owner(r.head))

WithdrawnAlready(t) == \E i \in Ids : rows[i].kind = "withdraw" /\ rows[i].tgt = t

Standing(r) ==
  CASE r.series = "st" /\ r.kind \in {"grant", "revoke"} -> Mode = "stranger_ok" \/ r.signer \in {"K", "a", "b"}
    [] r.series = "st" /\ r.kind = "withdraw" ->
          /\ r.tgt \in Ids /\ rows[r.tgt].series = "st" /\ rows[r.tgt].kind = "revoke"
          /\ rows[r.tgt].signer = r.signer /\ ~WithdrawnAlready(r.tgt)
    [] r.series = "st" /\ r.kind = "expired" ->
          /\ r.sup \in Ids
          /\ \/ Mode = "forged_expiry"
             \/ /\ r.signer = "persist"
                /\ rows[r.sup].kind = "grant" /\ rows[r.sup].series = "st"
                /\ rows[r.sup].vu <= r.at
    [] r.series = "ct" /\ r.kind \in {"grant", "revoke"} -> CtVerdict(r, ob) = "counts"
    [] r.series = "ct" /\ r.kind = "withdraw" ->            \* the listed key, whatever ownership later becomes
          /\ r.tgt \in Ids /\ rows[r.tgt].series = "ct" /\ rows[r.tgt].kind = "grant"
          /\ rows[r.tgt].signer = "node" /\ rows[r.tgt].lst = r.signer /\ ~WithdrawnAlready(r.tgt)
    [] OTHER -> FALSE

Fresh(r, t) == Mode = "no_W" \/ t - r.at <= W
Admit(r, t) == Fresh(r, t) /\ Standing(r)

FirstHeld(r) == IF r.at > TX THEN r.at ELSE TX
Waited(r) == /\ r.series = "ct" /\ ob = 2 /\ b2new /\ r.kind \in {"grant", "revoke"}
             /\ CtVerdict(r, 0) = "wait" /\ Fresh(r, FirstHeld(r))

(* ---------------------------------------------------------------- the model's fold rows -- *)
Eff(RS, i)  == IF RS[i].kind = "withdraw" THEN RS[RS[i].tgt] ELSE RS[i]   \* a withdraws is its target's party's
Past(RS, i) == CASE RS[i].kind = "grant" -> 1..RS[i].pk
                 [] RS[i].kind = "withdraw" -> {RS[i].tgt}
                 [] OTHER -> {}
StPerson(e) == CASE e.signer = "K" -> "K"
                 [] e.signer = "b" -> "P"
                 [] e.signer = "a" /\ e.vh = 1 -> "P"
                 [] e.signer = "a" -> "none"                         \* no roster head the row names seats it
                 [] OTHER -> e.signer
StPersonAtHead(e, t) == IF e.signer = "a" /\ t >= TX THEN "a" ELSE StPerson(e)   \* plant "party_head"
StSel(e) == Mode = "owner_any_key" \/ e.signer \notin {"a", "b"} \/ e.fk = "K"
Dead(RS, H, i, t) == RS[i].kind = "grant" /\ (t >= RS[i].vu \/ \E j \in H : RS[j].kind = "expired" /\ RS[j].sup = i)
FR(RS, i, person, phead, dead) ==
  [id |-> i, signer |-> Eff(RS, i).signer, person |-> person, phead |-> phead,
   kind |-> IF RS[i].kind = "grant" THEN "grant" ELSE "revoke", at |-> RS[i].at,
   names |-> Past(RS, i), past |-> Past(RS, i), scope |-> RS[i].scope, dead |-> dead,
   head |-> RS[i].head, fk |-> Eff(RS, i).fk]
Folded(RS, H, s) == {j \in H : RS[j].series = s /\ RS[j].kind \in {"grant", "revoke", "withdraw"}}

StFR(RS, H, t) ==
  {FR(RS, i, StPerson(Eff(RS, i)), StPersonAtHead(Eff(RS, i), t), Dead(RS, H, i, t)) :
     i \in {j \in Folded(RS, H, "st") : StSel(Eff(RS, j))}}
StRead(RS, H, t, need) == Read(StFR(RS, H, t), StPr, need, {})
StState(RS, H, t) ==
  LET r == StRead(RS, H, t, NeedAny) IN
  CASE r.why = "ok" -> "granted" [] r.why = "revoked" -> "revoked" [] r.why = "expired" -> "expired"
    [] OTHER -> "none"
StNow == StState(rows, Ids, now)

(* Under InForce = "ends" a grant at B1 is not in force at a receiver holding B1's end. *)
Live(RS, i, o) == InForce = "counts" \/ o = 1 \/ RS[i].head # 1
CtFR(RS, H, o) ==
  {FR(RS, i, Eff(RS, i).signer, Eff(RS, i).signer, FALSE) :
     i \in {j \in Folded(RS, H, "ct") : RS[j].kind # "grant" \/ Live(RS, j, o)}}
CtParties == {"node", "agent", "o1", "o2"}
(* The parties a grant at head h binds, and the owners that own the node at h or later. *)
Blockers(g) == {"node", "agent"} \cup {Owner(h) : h \in {h2 \in {1, 2} : h2 >= g.head}}
               \cup (IF Mode = "former_owner_blocks" THEN {"o1"} ELSE {})
CtJoint(RS, H, o) ==
  LET F    == CtFR(RS, H, o)
      fold == [p \in CtParties |-> FoldOf(F, <<"P", p>>)]
      cand == UNION {fold[p].basis : p \in {q \in {"node", "o1", "o2"} : fold[q].v = "granted"}}
      ev   == {g \in cand : g.kind = "grant" /\ g.signer # "agent" /\ \A q \in Blockers(g) : fold[q].v # "revoked"}
  IN [v  |-> IF ev # {} THEN "granted" ELSE IF \E p \in CtParties : fold[p].v = "revoked" THEN "revoked" ELSE "none",
      ev |-> {g.id : g \in ev}]
CtNow == CtJoint(rows, Ids, ob)

(* ---------------------------------------------------------------- init ------------------ *)
Init == /\ now = 0 /\ rows = <<>>
        /\ capt = [t \in Instants |-> -1] /\ scored = [t \in Instants |-> -1]
        /\ decay = "none" /\ decayCause = "none"
        /\ replLive = {} /\ peerHolds = {} /\ badSend = FALSE
        /\ ob = 1 /\ captOb = [t \in Instants |-> 1] /\ b2new = FALSE
        /\ evs = [x \in {"ct", "st"} \X Instants |-> {}]

(* ---------------------------------------------------------------- actions --------------- *)
Tick == /\ now < MaxT /\ now' = now + 1 /\ b2new' = FALSE
        /\ UNCHANGED <<rows, capt, scored, decay, decayCause, replLive, peerHolds, badSend, ob, captOb, evs>>

(* B1 is withdrawn from TX; B2 binds after it.  Nothing forces either to reach this receiver. *)
EndB1    == /\ "ct" \in Planes /\ now >= TX /\ ob = 1 /\ ob' = 0
            /\ UNCHANGED <<now, rows, capt, scored, decay, decayCause, replLive, peerHolds, badSend, captOb, b2new, evs>>
ArriveB2 == /\ "ct" \in Planes /\ ob = 0 /\ ob' = 2 /\ b2new' = TRUE
            /\ UNCHANGED <<now, rows, capt, scored, decay, decayCause, replLive, peerHolds, badSend, captOb, evs>>

(* head: the owner-binding a ct row names (0: none).  lst: the owner a node grant lists.  vh: the roster
   head a row of P's speaks at.  fk: the key an owner's st row is for.  tgt: a withdraws' target.  pk: a
   grant names rows 1..pk.  adm, aob: the clock and the binding chain when the row was counted.  rcv: the
   clock when the receiver first held it. *)
RowX(s, k, sg, a, sc, vu, sup, h, l, vh, fk, tgt, pk) ==
  [series |-> s, kind |-> k, signer |-> sg, at |-> a, scope |-> sc, vu |-> vu, sup |-> sup, head |-> h,
   lst |-> l, vh |-> vh, fk |-> fk, tgt |-> tgt, pk |-> pk, adm |-> 0, aob |-> 1, rcv |-> 0]

Offer(r) == /\ Len(rows) < MaxRows
            /\ Standing(r) /\ (Fresh(r, now) \/ Waited(r))
            /\ rows' = Append(rows, [r EXCEPT !.adm = now, !.aob = ob,
                                              !.rcv = IF Fresh(r, now) THEN now ELSE FirstHeld(r)])
            /\ UNCHANGED <<now, capt, scored, decay, decayCause, replLive, peerHolds, badSend, ob, captOb, b2new, evs>>

VoiceHeads(sg) == IF sg = "a" THEN (IF now >= TX THEN {1, 2} ELSE {1})
                  ELSE IF sg = "b" THEN {IF now >= TX THEN 2 ELSE 1} ELSE {0}
GrantFks(sg)   == IF sg = "b" THEN {"K", "J"} ELSE IF sg = "a" THEN {"K"} ELSE {"-"}
RevFk(sg)      == IF sg \in {"a", "b"} THEN "K" ELSE "-"

(* Any party, or the adversary in its name, signs a row with an asserted_at of its choosing. *)
SignSt == /\ "st" \in Planes
          /\ \E a \in 0..now :
               \/ \E pk \in {0, Len(rows)} :
                    \/ \E sg \in {"K", "stranger"},
                          v \in {[sc |-> {}, vu |-> NoVU], [sc |-> {<<"analyze">>}, vu |-> NoVU],
                                 [sc |-> {<<"analyze">>}, vu |-> a + Life]} :
                          Offer(RowX("st", "grant", sg, a, v.sc, v.vu, 0, 0, "none", 0, "-", 0, pk))
               \/ \E sg \in {"a", "b"} : \E vh \in VoiceHeads(sg) \ (IF sg = "a" THEN {1} ELSE {}), fk \in GrantFks(sg) :
                     \* P grants with b; a grants only where it speaks for no party (naming V2), to lift its own block
                     Offer(RowX("st", "grant", sg, a, {<<"analyze">>}, NoVU, 0, 0, "none", vh, fk, 0, Len(rows)))
               \/ \E sg \in {"K", "a", "b", "stranger"} : \E vh \in VoiceHeads(sg) :
                     Offer(RowX("st", "revoke", sg, a, {}, NoVU, 0, 0, "none", vh, RevFk(sg), 0, 0))
               \/ \E i \in Ids :
                     Offer(RowX("st", "withdraw", rows[i].signer, a, {}, NoVU, 0, 0, "none", rows[i].vh, rows[i].fk, i, 0))
               \/ \E g \in Ids : Offer(RowX("st", "expired", "stranger", a, {}, NoVU, g, 0, "none", 0, "-", 0, 0))
(* A row names a binding that exists (B2 from TX).  A node's or the agent key's row names none. *)
HeadsNow == {h \in {1, 2} : h = 2 => now >= TX}
SignCt == /\ "ct" \in Planes
          /\ \E a \in 0..now :
               \/ \E pk \in {0, Len(rows)} :
                    \/ \E h \in HeadsNow, l \in {"o1", "o2"} :
                          Offer(RowX("ct", "grant", "node", a, {}, NoVU, 0, h, l, 0, "-", 0, pk))
                    \/ \E sg \in {"o1", "o2", "stranger"}, h \in HeadsNow :
                          Offer(RowX("ct", "grant", sg, a, {}, NoVU, 0, h, "none", 0, "-", 0, pk))
                    \/ Offer(RowX("ct", "grant", "agent", a, {}, NoVU, 0, 0, "none", 0, "-", 0, pk))
               \/ \E sg \in {"node", "agent"} : Offer(RowX("ct", "revoke", sg, a, {}, NoVU, 0, 0, "none", 0, "-", 0, 0))
               \/ \E sg \in {"o1", "o2", "stranger"}, h \in HeadsNow :
                     Offer(RowX("ct", "revoke", sg, a, {}, NoVU, 0, h, "none", 0, "-", 0, 0))
               \/ \E i \in Ids :
                     Offer(RowX("ct", "withdraw", rows[i].lst, a, {}, NoVU, 0, 0, "none", 0, "-", i, 0))

(* The substrate's own leaf: expired, naming a lapsed grant (consent_supersedes). *)
EmitExpired == /\ "st" \in Planes
               /\ \E g \in Ids : /\ rows[g].series = "st" /\ rows[g].kind = "grant" /\ rows[g].vu <= now
                                 /\ ~\E i \in Ids : rows[i].kind = "expired" /\ rows[i].sup = g
                                 /\ Offer(RowX("st", "expired", "persist", now, {}, NoVU, g, 0, "none", 0, "-", 0, 0))

Capture == /\ "ct" \in Planes
           /\ capt[now] = -1
           /\ LET c == CtNow IN
                /\ c.v = "granted"
                /\ evs' = [evs EXCEPT ![<<"ct", now>>] = c.ev]
           /\ capt' = [capt EXCEPT ![now] = Len(rows)]
           /\ captOb' = [captOb EXCEPT ![now] = ob]
           /\ UNCHANGED <<now, rows, scored, decay, decayCause, replLive, peerHolds, badSend, ob, b2new>>

Score == /\ "st" \in Planes
         /\ scored[now] = -1
         /\ LET r == StRead(rows, Ids, now, NeedCap) IN
              /\ r.why = "ok"
              /\ evs' = [evs EXCEPT ![<<"st", now>>] = r.ids]
         /\ scored' = [scored EXCEPT ![now] = Len(rows)]
         /\ UNCHANGED <<now, rows, capt, decay, decayCause, replLive, peerHolds, badSend, ob, captOb, b2new>>

StartDecay == /\ decay = "none" /\ Mode # "decay_never" /\ "st" \in Planes
              /\ (Mode = "eager_decay" \/ StNow \in {"revoked", "expired"})
              /\ decay' = "identity_severed" /\ decayCause' = StNow
              /\ UNCHANGED <<now, rows, capt, scored, replLive, peerHolds, badSend, ob, captOb, b2new, evs>>
DecayStep == /\ decay \in {"identity_severed", "patterns_anonymized"}
             /\ Mode # "decay_stalls"
             /\ \/ decay' = Stages[Rank(decay) + 1]
                \/ Mode = "decay_back" /\ decay = "patterns_anonymized" /\ decay' = "identity_severed"
             /\ UNCHANGED <<now, rows, capt, scored, decayCause, replLive, peerHolds, badSend, ob, captOb, b2new, evs>>

(* consent:replication (CC 3.3.7): directed, one peer per grant, by the node (or its owner, for one of
   its own nodes); a stranger's grant has no standing and is refused.  The grant is no row here and
   names no head. *)
ReplStanding(sg) == sg = "node" \/ \E b \in {1, 2} : HeldB(b, ob) /\ sg = Owner(b)
ReplPeers == {g[1] : g \in replLive}
GrantRepl == \E sg \in {"node", "o1", "o2", "stranger"}, p \in Peers :
               /\ "ct" \in Planes /\ p \notin ReplPeers /\ (Mode = "stranger_repl" \/ ReplStanding(sg))
               /\ replLive' = replLive \cup {<<p, sg = "stranger">>}
               /\ UNCHANGED <<now, rows, capt, scored, decay, decayCause, peerHolds, badSend, ob, captOb, b2new, evs>>
RevokeRepl == \E g \in replLive :
               /\ replLive' = replLive \ {g}
               /\ UNCHANGED <<now, rows, capt, scored, decay, decayCause, peerHolds, badSend, ob, captOb, b2new, evs>>
Replicate == \E p \in Peers :
               /\ (Mode = "blind_send" \/ p \in ReplPeers)
               /\ \E t \in Instants : capt[t] # -1
               /\ peerHolds' = peerHolds \cup {p}
               /\ badSend' = (badSend \/ p \notin ReplPeers)
               /\ UNCHANGED <<now, rows, capt, scored, decay, decayCause, replLive, ob, captOb, b2new, evs>>

Next == \/ Tick \/ EndB1 \/ ArriveB2 \/ SignSt \/ SignCt \/ EmitExpired
        \/ Capture \/ Score \/ StartDecay \/ DecayStep
        \/ GrantRepl \/ RevokeRepl \/ Replicate

Spec == Init /\ [][Next]_vars /\ WF_vars(StartDecay) /\ WF_vars(DecayStep)

(* ---------------------------------------------------------------- properties ------------ *)
TypeOK == /\ now \in Instants /\ Len(rows) <= MaxRows
          /\ capt \in [Instants -> -1..MaxRows] /\ scored \in [Instants -> -1..MaxRows]
          /\ decay \in {"none", "identity_severed", "patterns_anonymized", "complete"}
          /\ replLive \subseteq (Peers \X BOOLEAN) /\ peerHolds \subseteq Peers /\ badSend \in BOOLEAN
          /\ ob \in 0..2 /\ captOb \in [Instants -> 0..2] /\ b2new \in BOOLEAN
          /\ evs \in [{"ct", "st"} \X Instants -> SUBSET (1..MaxRows)]

IsRev(i, s)   == rows[i].series = s /\ rows[i].kind \in {"revoke", "withdraw"}
IsGrant(i, s) == rows[i].series = s /\ rows[i].kind = "grant"
Uses(s) == IF s = "ct" THEN capt ELSE scored
UseEv(s, t, k) == evs[<<s, t>>]          \* recorded by the use from the reading it acted on

(* The party of a held row as the text reads it, for the statements below: they use this reading and
   no plant, and they do not call the fold. *)
RGrp(i) == LET e == Eff(rows, i) IN
           IF rows[i].series = "ct" THEN <<"P", e.signer>>
           ELSE IF StPerson(e) = "none" THEN <<"U", e.signer>> ELSE <<"P", StPerson(e)>>
Selected(i) == rows[i].series = "ct" \/ StSel(Eff(rows, i))
RevsOf(q, s, H)   == {r \in H : IsRev(r, s) /\ Selected(r) /\ RGrp(r) = q}
GrantsOf(q, s, H) == {g \in H : IsGrant(g, s) /\ Selected(g) /\ RGrp(g) = q}
(* g is after every revocation of party q held in H, and has each in its causal past. *)
AfterAll(g, q, s, H) == \A r \in RevsOf(q, s, H) : r \in Past(rows, g) /\ rows[r].at < rows[g].at
PartyLive(q, s, H) == RevsOf(q, s, H) = {} \/ \E g \in GrantsOf(q, s, H) : AfterAll(g, q, s, H)
CtBlocks(g) == {<<"P", p>> : p \in {"node", "agent"} \cup {Owner(h) : h \in {h2 \in {1, 2} : h2 >= rows[g].head}}}
UseBlockers(s, k, ev) ==
  IF s = "ct" THEN UNION {CtBlocks(g) : g \in ev}
  ELSE {RGrp(i) : i \in {i \in Folded(rows, Pre(k), "st") : Selected(i)}}

(* CC 3.3.1, CC 4.4.3.30: a use rests on some grant; that grant is after every revocation of its own
   party and has each in its causal past; and every party that could block the use has no revocation
   left unanswered by that party's own later grant naming it.  Stated on the held rows. *)
BoundaryHolds(s, t) ==
  Uses(s)[t] = -1 \/
  LET k == Uses(s)[t]  ev == UseEv(s, t, k) IN
     /\ ev # {}
     /\ \A g \in ev : AfterAll(g, RGrp(g), s, Pre(k))
     /\ \A q \in UseBlockers(s, k, ev) : PartyLive(q, s, Pre(k))
Inv_RevocationIsBoundary == \A t \in Instants, s \in Planes : BoundaryHolds(s, t)

(* CC 3.3.1: at equal instants revocation wins.  No use rests on a grant dated at the instant of a
   held revocation of the grant's own party. *)
TieHolds(s, t) ==
  Uses(s)[t] = -1 \/
  \A g \in UseEv(s, t, Uses(s)[t]) : ~\E r \in RevsOf(RGrp(g), s, Pre(Uses(s)[t])) : rows[r].at = rows[g].at
Inv_RevokedOverridesGranted == \A t \in Instants, s \in Planes : TieHolds(s, t)

(* CC 4.4.3.30: a grant counts only for the party its signer speaks for at the row, and an owner's row
   counts toward K only where it names K.  Every grant a use rests on is K's own, or P's by a key seated
   at the roster head it names and for K; on community_trust, the node's or an owner's. *)
Inv_EvidenceIsAParty ==
  \A t \in Instants :
     /\ scored[t] # -1 =>
          \A g \in UseEv("st", t, scored[t]) :
             \/ rows[g].signer = "K"
             \/ rows[g].signer \in {"a", "b"} /\ StPerson(rows[g]) = "P" /\ rows[g].fk = "K"
     /\ capt[t] # -1 => \A g \in UseEv("ct", t, capt[t]) : rows[g].signer \in {"node", "o1", "o2"}

(* CC 4.4.3.30: the roster keys of one self are one party.  Whenever no party but P holds an unanswered
   revocation, P's grant by any seated key, naming every held row, at a later instant, grants. *)
Inv_PersonCanRegrant ==
  "st" \in Planes =>
     LET others == {RGrp(i) : i \in {i \in Folded(rows, Ids, "st") : Selected(i)}} \ {<<"P", "P">>}
         hyp    == RowX("st", "grant", "b", now + 1, {<<"analyze">>}, NoVU, 0, 0, "none", 2, "K", 0, Len(rows))
     IN (\A q \in others : PartyLive(q, "st", Ids)) =>
           StRead(Append(rows, hyp), Ids \cup {Len(rows) + 1}, now + 1, NeedCap).why = "ok"

(* CC 3.3.1, CC 2.4.1.1: a row from a key with no standing never enters the fold.  Stated on the held
   rows and without CtVerdict. *)
Inv_StrangerNeverGrants ==
  \A i \in Ids :
     /\ rows[i].signer # "stranger"
     /\ IsGrant(i, "ct") =>
           \/ rows[i].signer = "agent" /\ rows[i].head = 0
           \/ /\ rows[i].head \in {1, 2}
              /\ \/ rows[i].signer = Owner(rows[i].head)
                 \/ rows[i].signer = "node" /\ rows[i].lst = Owner(rows[i].head)
     /\ (rows[i].series = "ct" /\ rows[i].kind = "revoke") =>
           \/ rows[i].signer \in {"node", "agent"}
           \/ rows[i].head \in {1, 2} /\ rows[i].signer = Owner(rows[i].head)
     /\ (rows[i].series = "ct" /\ rows[i].kind = "withdraw") => rows[rows[i].tgt].lst = rows[i].signer
     /\ (rows[i].series = "st" /\ rows[i].kind # "expired") => rows[i].signer \in {"K", "a", "b"}

(* CC 2.4.1.1 "no instant decides": the withdrawn owner holds nothing at B2, whatever instant it writes. *)
Inv_BackdatedGrantRefused ==
  ~\E i \in Ids : IsGrant(i, "ct") /\ rows[i].signer = "o1" /\ rows[i].head = 2

(* Every community_trust grant or revocation the adversary can write, for the three checks of form. *)
CtCand == {RowX("ct", k, sg, a, {}, NoVU, 0, h, l, 0, "-", 0, 0) :
             k \in {"grant", "revoke"}, sg \in CtSigners, a \in Instants, h \in {0, 1, 2}, l \in {"o1", "o2", "none"}}

(* CC 2.4.1.1: two rows that differ in asserted_at alone reach one verdict. *)
Inv_InstantBuysNoStanding ==
  \A r \in CtCand, a \in Instants, o \in 0..2 : CtVerdict([r EXCEPT !.at = a], o) = CtVerdict(r, o)

(* CC 3.3.1: "every peer reaches the same verdict once the binding rows have replicated". *)
Inv_SameVerdictOnceHeld ==
  \A r \in CtCand, o \in {0, 1} : CtVerdict(r, o) \in {"wait", CtVerdict(r, 2)}

(* CC 3.3.1: a later ownership transfer neither admits nor un-admits a grant already made, read of the
   verdict: at each step of the binding chain no row that had a verdict gets another. *)
Prop_TransferMovesNoVerdict ==
  [][ob' # ob => \A r \in CtCand : CtVerdict(r, ob) # "wait" => CtVerdict(r, ob') = CtVerdict(r, ob)]_vars

(* The same sentence read of the fold: at each step of the binding chain the capture reading is what it
   was.  Holds under InForce = "counts" and not under "ends". *)
Prop_TransferKeepsFold == [][ob' # ob => CtJoint(rows, Ids, ob').v = CtJoint(rows, Ids, ob).v]_vars

(* CC 3.1.2.1: no capture decided by a node that held B1's end rests on a grant at B1.  Holds under
   InForce = "ends" and not under "counts". *)
Inv_ReplacedBindingEndsGrant ==
  \A t \in Instants :
     (capt[t] # -1 /\ captOb[t] # 1) => \A g \in UseEv("ct", t, capt[t]) : rows[g].head # 1

(* CC 3.3.1 revocation authority: while capture runs, the node, the agent key and the owner at every
   binding the receiver holds can each revoke now, and the node's, the agent key's or the newest owner's
   revocation at a later instant stops capture.  While K's stance is granted, K and P can each revoke,
   and either revocation stops it.  A semantic ENABLED: the row budget is not a party's limit. *)
RevHyp(s, sg, h, a, vh, fk) == RowX(s, "revoke", sg, a, {}, NoVU, 0, h, "none", vh, fk, 0, 0)
WithHyp(r) == Append(rows, r)
HypIds == Ids \cup {Len(rows) + 1}
Inv_OwnerCanRecant ==
  /\ ("ct" \in Planes /\ CtNow.v = "granted") =>
        /\ \A p \in {"node", "agent"} : Admit(RevHyp("ct", p, 0, now, 0, "-"), now)
        /\ \A b \in {1, 2} : HeldB(b, ob) => Admit(RevHyp("ct", Owner(b), b, now, 0, "-"), now)
        /\ \A x \in {<<"node", 0>>, <<"agent", 0>>, <<Owner(NewestOwner(ob)), NewestOwner(ob)>>} :
              CtJoint(WithHyp(RevHyp("ct", x[1], x[2], now + 1, 0, "-")), HypIds, ob).v # "granted"
  /\ ("st" \in Planes /\ StNow = "granted") =>
        /\ Admit(RevHyp("st", "K", 0, now, 0, "-"), now) /\ Admit(RevHyp("st", "b", 0, now, 2, "K"), now)
        /\ \A x \in {<<"K", "-">>, <<"b", "K">>} :
              StRead(WithHyp(RevHyp("st", x[1], 0, now + 1, 2, x[2])), HypIds, now + 1, NeedAny).why # "ok"

(* CC 3.3.1: a new owner's revocation door is its own fold's, never the old owner's seat.  At a
   receiver holding B2, the withdrawn owner's revocations decide no grant at B2. *)
Inv_WithdrawnOwnerNeverStopsNewOwner ==
  ("ct" \in Planes /\ ob = 2) =>
     LET o1r == {i \in Ids : rows[i].series = "ct" /\ rows[i].kind = "revoke" /\ rows[i].signer = "o1"} IN
        {g \in CtNow.ev : rows[g].head = 2} = {g \in CtJoint(rows, Ids \ o1r, ob).ev : rows[g].head = 2}

(* CC 2.6.7: a row dated more than W before the clock at which the receiver first holds it is refused. *)
Inv_BackdateBounded == \A i \in Ids : rows[i].rcv - rows[i].at <= W
Inv_CountedWithinW  == \A i \in Ids : rows[i].adm - rows[i].at <= W

(* CC 2.6.7, the other side: a revocation admitted after a use reaches back to it only within W. *)
LateRevOk(s, t, any) ==
  Uses(s)[t] = -1 \/ \A i \in Ids :
     (IsRev(i, s) /\ i > Uses(s)[t] /\ rows[i].at <= t /\ (any \/ rows[i].adm = rows[i].rcv)) => t <= rows[i].at + W
Inv_LateRevocationWithinW == \A t \in Instants, s \in Planes : LateRevOk(s, t, FALSE)
Inv_LateRevocationWithinW_Waited == \A t \in Instants, s \in Planes : LateRevOk(s, t, TRUE)

(* CC 3.3.1: a row that names B2 is not counted by a receiver that does not hold B2. *)
Inv_HeldUntilBindingArrives ==
  \A i \in Ids : (rows[i].series = "ct" /\ rows[i].head = 2) => rows[i].aob = 2

(* CC 3.3.1, CC 3.5.1 between one party's own rows: a grant that a later counting grant of the same
   party has in its causal past is replaced.  No use rests on a replaced grant. *)
Inv_ReplacedGrantSilent ==
  \A t \in Instants : scored[t] = -1 \/
     \A g \in UseEv("st", t, scored[t]) :
        ~\E h \in GrantsOf(RGrp(g), "st", Pre(scored[t])) :
           g \in Past(rows, h) /\ AfterAll(h, RGrp(g), "st", Pre(scored[t]))

(* CC 3.3.1, CC 3.4.5: a grant naming no scope matches nothing, and every analyze:capacity use rests
   only on grants whose scope covers analyze:capacity by segment. *)
Inv_EmptyScopeMatchesNothing ==
  \A t \in Instants : scored[t] = -1 \/
     /\ UseEv("st", t, scored[t]) # {}
     /\ \A g \in UseEv("st", t, scored[t]) : \E tok \in rows[g].scope : SegCovers(tok, NeedCap)

(* CC 3.3.1 consent:decay: starts only after revoked or expired; never steps backward. *)
Inv_DecayForwardOnly == decay # "none" => decayCause \in {"revoked", "expired"}
Prop_DecayForwardOnly == [][Rank(decay') >= Rank(decay)]_decay
Prop_DecayCompletes == (decay # "none") ~> (decay = "complete")
Prop_DecayStarts == (<>[](StNow \in {"revoked", "expired"})) => <>(decay # "none")

(* CC 3.3.1: `expired` is the substrate's leaf, never signer-authored; it names a lapsed grant. *)
Inv_ExpiryEmittedBySubstrate ==
  \A i \in Ids : rows[i].kind = "expired" =>
     /\ rows[i].signer = "persist"
     /\ rows[rows[i].sup].kind = "grant" /\ rows[rows[i].sup].vu <= rows[i].at

(* CC 3.3.7 *)
Inv_ReplicationNeedsDirectedGrant == ~badSend
Inv_ReplicationGrantHasStanding == \A g \in replLive : ~g[2]

(* ---------------------------------------------------------------- witnesses ------------- *)
(* Each Wit_* is the negation of a scenario that must be REACHABLE under the CC reading; a witness
   configuration lists one and TLC must report it violated (the scenario happens). *)
CaptEv(t) == UseEv("ct", t, capt[t])
ScoreEv(t) == UseEv("st", t, scored[t])
Wit_OldHeadAfterTransfer ==
  ~\E t \in Instants : capt[t] # -1 /\ \E g \in CaptEv(t) : rows[g].signer = "o1" /\ rows[g].head = 1 /\ rows[g].adm >= TX
Wit_OldHeadWhileHoldingB2 == ~\E i \in Ids : IsGrant(i, "ct") /\ rows[i].head = 1 /\ rows[i].aob = 2
Wit_CaptureHoldingB2 == ~\E t \in Instants : capt[t] # -1 /\ captOb[t] = 2
Wit_NewOwnerGrants == ~\E i \in Ids : IsGrant(i, "ct") /\ rows[i].signer = "o2" /\ rows[i].head = 2
Wit_NodeRegrants   == ~\E i \in Ids : IsGrant(i, "ct") /\ rows[i].signer = "node" /\ rows[i].head = 2
Wit_NodeGrantsAtB1 == ~\E i \in Ids : IsGrant(i, "ct") /\ rows[i].signer = "node" /\ rows[i].head = 1
Wit_O1RevokesHoldingB2 ==
  ~\E i \in Ids : rows[i].series = "ct" /\ rows[i].kind = "revoke" /\ rows[i].signer = "o1" /\ rows[i].aob = 2
Wit_FoldEndsOnArrival ==
  ~(ob # 1 /\ CtNow.v = "none" /\ \E i \in Ids : IsGrant(i, "ct") /\ rows[i].head = 1 /\ rows[i].aob = 1)
Wit_BackdatedWithinW == ~\E i \in Ids : IsGrant(i, "ct") /\ rows[i].at < rows[i].adm
Wit_LateRevocation ==
  ~\E t \in Instants, i \in Ids : capt[t] # -1 /\ IsRev(i, "ct") /\ i > capt[t] /\ rows[i].at <= t
(* A capture rests on a party's own later grant that names that party's revocation. *)
Wit_FreshGrantAfterRevocation ==
  ~\E t \in Instants : capt[t] # -1 /\
     \E r \in Pre(capt[t]), g \in CaptEv(t) : IsRev(r, "ct") /\ RGrp(r) = RGrp(g) /\ r \in Past(rows, g)
Wit_AgentRevokes   == ~\E i \in Ids : IsRev(i, "ct") /\ rows[i].signer = "agent"
Wit_O2Revokes      == ~\E i \in Ids : IsRev(i, "ct") /\ rows[i].signer = "o2"
Wit_PeerHolds      == peerHolds = {}
Wit_WaitedRowCounted == ~\E i \in Ids : rows[i].adm > rows[i].rcv
Wit_WaitedRevocationReachesPastW ==
  ~\E t \in Instants, i \in Ids :
     /\ capt[t] # -1 /\ captOb[t] # 2 /\ IsRev(i, "ct") /\ i > capt[t]
     /\ rows[i].at <= t /\ t > rows[i].at + W
Wit_WaitedGrantCounted ==
  ~\E t \in Instants : capt[t] # -1 /\ \E g \in CaptEv(t) : rows[g].adm > rows[g].at + W
Wit_WithdrawnOwnerGrantsHoldingB2 ==
  ~\E t \in Instants : capt[t] # -1 /\ captOb[t] = 2 /\ \E g \in CaptEv(t) : rows[g].signer = "o1" /\ rows[g].aob = 2
(* The new owner's grant carries capture while the withdrawn owner's revocation stands unanswered. *)
Wit_NewOwnerPastOldRevocation ==
  ~\E t \in Instants : capt[t] # -1 /\ captOb[t] = 2 /\
     /\ \E g \in CaptEv(t) : rows[g].signer = "o2"
     /\ \E r \in Pre(capt[t]) : rows[r].series = "ct" /\ rows[r].kind = "revoke" /\ rows[r].signer = "o1"
(* The withdrawn owner's revocation still stops the node's grant at B1 at a receiver holding B2. *)
Wit_WithdrawnOwnerStopsOldGrant ==
  ~(/\ ob = 2 /\ CtNow.v = "revoked"
    /\ \E g \in Ids : IsGrant(g, "ct") /\ rows[g].signer = "node" /\ rows[g].head = 1
    /\ \A r \in Ids : IsRev(r, "ct") => rows[r].signer = "o1" /\ rows[r].kind = "revoke")
(* The key the node listed withdraws the node's grant after the transfer, and capture stops, though
   the new owner granted at B2 and nobody revoked. *)
Wit_ListedKeyStopsNewOwner ==
  ~(/\ ob = 2 /\ CtNow.v # "granted"
    /\ \E g \in Ids : IsGrant(g, "ct") /\ rows[g].signer = "o2" /\ rows[g].head = 2
    /\ \E w \in Ids : rows[w].series = "ct" /\ rows[w].kind = "withdraw" /\ rows[w].signer = "o1"
    /\ ~\E r \in Ids : rows[r].series = "ct" /\ rows[r].kind = "revoke")
(* The agent key's own later grant, naming its revocation, lifts its block. *)
Wit_AgentLiftsOwnBlock ==
  ~\E t \in Instants : capt[t] # -1 /\
     \E r, g \in Pre(capt[t]) : /\ IsRev(r, "ct") /\ rows[r].signer = "agent"
                                /\ IsGrant(g, "ct") /\ rows[g].signer = "agent" /\ r \in Past(rows, g)
Wit_ScoreOnConcurrentGrants ==
  ~\E t \in Instants : scored[t] # -1 /\ \E g, h \in ScoreEv(t) : g # h /\ RGrp(g) = RGrp(h)
Wit_ExpiredEmitted == ~\E i \in Ids : rows[i].kind = "expired"
Wit_DecayComplete  == decay # "complete"
Wit_DecayOnExpiry  == decayCause # "expired"
Wit_ScoreAfterRevocation ==
  ~\E t \in Instants : scored[t] # -1 /\ \E r \in Pre(scored[t]) : IsRev(r, "st") /\ rows[r].at <= t
(* P revokes with key a; P grants with key b, naming it; a use rests on b's grant. *)
Wit_PersonAnswersWithOtherKey ==
  ~\E t \in Instants : scored[t] # -1 /\
     \E r \in Pre(scored[t]), g \in ScoreEv(t) :
        rows[r].kind = "revoke" /\ rows[r].signer = "a" /\ rows[r].vh = 1 /\ rows[g].signer = "b" /\ r \in Past(rows, g)
(* After a is evicted, its revocation at V1 still blocks K's own grant. *)
Wit_EvictedKeyRevocationBlocks ==
  ~(/\ now >= TX /\ StNow = "revoked"
    /\ \E g \in Ids : IsGrant(g, "st") /\ rows[g].signer = "K"
    /\ \A r \in Ids : IsRev(r, "st") => rows[r].signer = "a" /\ rows[r].vh = 1)
(* a, naming V2 (speaking for no party), revokes and then grants naming its revocation; a use follows. *)
Wit_UnresolvedKeyLifts ==
  ~\E t \in Instants : scored[t] # -1 /\
     \E r, g \in Pre(scored[t]) : /\ rows[r].kind = "revoke" /\ rows[r].signer = "a" /\ rows[r].vh = 2
                                  /\ IsGrant(g, "st") /\ rows[g].signer = "a" /\ rows[g].vh = 2 /\ r \in Past(rows, g)
(* A withdrawn revocation still blocks. *)
Wit_WithdrawnRevocationStillBlocks == ~(StNow = "revoked" /\ \E w \in Ids : rows[w].kind = "withdraw")

==========================================================================================
