------------------------- MODULE TrustRootVerdict -------------------------
(***************************************************************************)
(* CC 3.2 T8: the standing verdict V(rows, t) as a state machine.           *)
(*                                                                          *)
(* One evaluating node and one root. The root is the lineage of a genesis   *)
(* bundle (T5). Its head is the bundle in force, and a later bundle naming  *)
(* `prev` moves it (T6). There is no separate head object and nothing       *)
(* cosigns one. The rows the node holds:                                    *)
(*                                                                          *)
(*   - the lineage's bundles: g (version 1), a2 and b2 (version 2, both on  *)
(*     g: the one fork), and with Deep a3 (version 3, on a2). A later       *)
(*     bundle is an amend carrying the statements of some holders, or one   *)
(*     holder's recovery under its recovery key (CC 4.2.6, CC 2.6.1.11);    *)
(*   - the Receipts held for each bundle: how many distinct services'       *)
(*     Receipts count, up to the quorum, and the instant of the newest (T6);*)
(*   - key revocations with their `revoked_after` bound: of each holder's   *)
(*     genesis key and of the acceptance edge's signer; and a service's,    *)
(*     as a Receipt that falls out of the count;                            *)
(*   - a holder's genesis key revoked by its own row with no bound, and a   *)
(*     revocation of a holder's key signed by another key (CC 2.6.1.11);    *)
(*   - the acceptance edge: none, present (naming a head and carrying its   *)
(*     own signed instant), withdrawn, recanted or tombstoned (T3).         *)
(*                                                                          *)
(* The bundles in force at the node are the tips of its line (T6): the      *)
(* counted bundles it holds with their predecessors that are not void and   *)
(* not behind the head its edge names. A later bundle is in force on its    *)
(* count alone. A Receipt gates the edge and nothing after it. Two counted  *)
(* bundles on one predecessor are both tips, and V reads the holders of     *)
(* their fold.                                                              *)
(*                                                                          *)
(* The verdict is VAt(t) below, for every signer-stamped instant t. The     *)
(* evaluating clock is the variable `clock`; VAt never reads it.            *)
(*                                                                          *)
(* Five things T6 and T8 say the bundle in force and V do not read are      *)
(* arguments here, and an invariant quantifies over the values of each: the *)
(* halt latch (v), the founder margin of an `infrastructure` room (T7), the *)
(* evaluating clock (ii), the bundles a node-bearing seat has signed (i),   *)
(* and the Receipts held, once the edge is written (T6). A planted fault    *)
(* makes the machine read one of them and the invariant then fails.         *)
(*                                                                          *)
(* The fork bundle b2 always carries a charter that names services of its   *)
(* own, and those services have always issued their Receipts for it: a fork *)
(* chooses its own charter, and Receipts from services the forker runs cost *)
(* it nothing. The machine never counts them (the predecessor rule, T6).    *)
(*                                                                          *)
(* Plant = "none" is the machine. Every other value of Plant is one         *)
(* deliberately wrong reading, named in the README beside the invariant     *)
(* that must catch it.                                                      *)
(***************************************************************************)
EXTENDS Naturals, FiniteSets, TLC

CONSTANTS
    Holders,        \* the holders every bundle of the lineage lists
    NServices,      \* how many Transparency Services issue Receipts
    Named,          \* TRUE: the genesis charter names those services; FALSE: it names none
    Faulty,         \* how many of them may issue a Receipt for two bundles at one version
    Uncountable,    \* TRUE: a service's key may be revoked below a Receipt it issued
    Fork,           \* TRUE: a second bundle at version 2, b2 on g beside a2
    Deep,           \* TRUE: a third version, a3 on a2
    MaxT,           \* last instant
    AttachWindow,   \* attach_window_secs, in ticks
    Skew,           \* the skew tolerance an edge's own instant is held to at admission
    MaxRevs,        \* bound: key revocation rows of holders and of the edge's signer, lowerings included
    Anchors,        \* the heads a consumer may hold out of band, where no services are named (T4a, T5)
    Plant           \* "none", or the name of one planted fault

ASSUME NServices >= 2 /\ Faulty \in 0..NServices
ASSUME Named \in BOOLEAN /\ Uncountable \in BOOLEAN /\ Fork \in BOOLEAN /\ Deep \in BOOLEAN
ASSUME Cardinality(Holders) >= 3 /\ MaxT >= 2 /\ AttachWindow >= 1
ASSUME Anchors \subseteq {"g", "a2", "b2", "a3"}

G == "g"
A2 == "a2"
B2 == "b2"
A3 == "a3"
NoHead == "none"

HeadIds == {G, A2} \cup (IF Fork THEN {B2} ELSE {}) \cup (IF Deep THEN {A3} ELSE {})
NonG == HeadIds \ {G}
Prev(b) == CASE b = A2 -> G [] b = B2 -> G [] b = A3 -> A2 [] OTHER -> NoHead
Ver(b) == CASE b = G -> 1 [] b = A2 -> 2 [] b = B2 -> 2 [] b = A3 -> 3 [] OTHER -> 0
Chain(b) == CASE b = G -> {G} [] b = A2 -> {G, A2} [] b = B2 -> {G, B2}
              [] b = A3 -> {G, A2, A3} [] OTHER -> {}
Past(b) == Chain(b) \ {b}
(* A bundle's own asserted_at. It is fixed by the version, so that a bound  *)
(* of 0 or 1 unmakes every statement over version 2, and 2 leaves version   *)
(* 2. No bound unmakes the first bundle (CC 2.6.1.11).                      *)
HAt(b) == Ver(b) - 1

Instants == 0..MaxT
Never == MaxT + 1                \* no revocation; no Receipt
Bounds == 0..Never
Quorum == (NServices \div 2) + 1                      \* receipt_quorum = floor(n/2) + 1
Maj(S) == 2 * Cardinality(S) > Cardinality(Holders)   \* a strict majority of the holders
Ended == {"withdrawn", "recanted", "tombstoned"}

Rooted == "Rooted"
Stalled == "Stalled"
NotRooted == "NotRooted"

VARIABLES
    clock,      \* the evaluating node's clock
    held,       \* the bundles of the lineage the node holds
    sig,        \* [NonG -> SUBSET Holders]: whose statements over an amend are held
    rec,        \* [NonG -> SUBSET Holders]: the holder a recovery bundle recovers, or {}
    krev,       \* [Holders -> Bounds]: revoked_after of each holder's genesis key
    unb,        \* the holders whose genesis key its own row revoked with no bound
    fx,         \* the holders whose genesis key a row signed by another key revoked
    nrev,       \* how many key revocation rows of holders and the edge's signer were admitted
    rN,         \* [HeadIds -> 0..Quorum]: distinct services whose Receipt for a bundle counts
    rAt,        \* [HeadIds -> Bounds]: issue instant of the newest such Receipt
    uncount,    \* history: a Receipt once counted fell out of the count
    orev,       \* revoked_after of the key that signed the acceptance edge
    edge,       \* "none", "present", or how the edge ended
    edgeHead,   \* attached_head_digest: the bundle the edge names
    edgeAt,     \* the edge's own signed instant
    endAt,      \* read by one plant only: the instant the edge was ended
    cur         \* the bundles in force for this node: the tips of its line

rows == << clock, held, sig, rec, krev, unb, fx, nrev, rN, rAt, uncount, orev >>
vars == << clock, held, sig, rec, krev, unb, fx, nrev, rN, rAt, uncount, orev,
           edge, edgeHead, edgeAt, endAt, cur >>

-----------------------------------------------------------------------------
(* The count of a bundle, read at read time (CC 2.6.1.11, T8 viii).          *)
(* H is the set of bundles read; X is the set of bundles a node-bearing     *)
(* seat has signed, which nothing here may read (i).                        *)

(* h was recovered at b or at an ancestor of b: the bundle seats a new key for it. *)
RecBy(h, b, H) == \E a \in (Chain(b) \cap H) \ {G} : h \in rec[a]

(* A statement under a genesis key stands iff the bundle's instant precedes the
   key's revoked_after (CC 2.4.1.1), and no row of the key itself revoked it
   with no bound. *)
KeyGood(h, at) ==
    /\ h \notin unb
    /\ IF Plant = "revocation_reaches_behind" THEN krev[h] = Never ELSE at < krev[h]

(* h's statement over b counts, under the key b's predecessor seats for h. *)
StmtOK(h, b, H) == h \in sig[b] /\ (RecBy(h, Prev(b), H) \/ KeyGood(h, HAt(b)))

(* The count of a later bundle (CC 2.6.1.11), over the seats its predecessor
   lists. `out` are the seats whose key its own row revoked with no bound,
   `foreign` the seats whose key a row signed by another key revoked, and n
   the statements that count. The base is the live holders: the seats less
   `out` (R1). A revocation signed by another key takes nobody out (R2). The
   floor is min(2, seats), the seats being those listed, whether or not their
   keys stand (R3). *)
Base(seats, out, foreign) ==
    CASE Plant = "revoked_in_base"      -> seats
      [] Plant = "foreign_shrinks_base" -> seats \ (out \cup foreign)
      [] OTHER                          -> seats \ out
Floor(seats) ==
    IF Plant = "one_voice_concludes" \/ Cardinality(seats) < 2 THEN 1 ELSE 2
MeetsN(seats, base, n) == 2 * n > Cardinality(base) /\ n >= Floor(seats)
Meets(seats, out, foreign, voices) ==
    LET base == Base(seats, out, foreign) IN MeetsN(seats, base, Cardinality(voices \cap base))

(* The seats of b's predecessor whose key stands revoked with no bound, by its
   own row or by another's: a recovered holder is seated at a new key. *)
OutOf(b, H) == { h \in unb : ~RecBy(h, Prev(b), H) }
ForeignOf(b, H) == { h \in fx : ~RecBy(h, Prev(b), H) }

(* The first bundle counts once every holder it lists has made a valid
   statement over it, and a bound on a holder's key never unmakes that count
   (CC 2.6.1.11). The node holds g from the first state with every holder's
   statement made under a key with no bound, so its count stands. A recovery
   is one statement, the recovery key's, outside the count and its floor. *)
Counted(b, H, X) ==
    IF b = G THEN Plant = "bound_unmakes_first" => \A h \in Holders : KeyGood(h, HAt(G))
    ELSE IF rec[b] # {} THEN TRUE                               \* one statement, the recovery key's
    ELSE LET base == Base(Holders, OutOf(b, H), ForeignOf(b, H))
             v == {h \in Holders : StmtOK(h, b, H)} \cap base
         IN  MeetsN(Holders, base, Cardinality(v) + (IF Plant = "seat_counts" /\ b \in X THEN 1 ELSE 0))

Verifies(b, H, X) == \A a \in Chain(b) : a \in H /\ Counted(a, H, X)

-----------------------------------------------------------------------------
(* Receipted (T6). A Receipt for a head is verified against the services of
   that head's predecessor, and for the first bundle against its own charter.
   R is the Receipts read: how many count for each bundle. *)

OwnSvc(b) == IF b = B2 THEN "own" ELSE IF Named THEN "named" ELSE "none"
JudgeSvc(b) == IF Plant = "own_charter" THEN OwnSvc(b)
               ELSE IF b = G THEN OwnSvc(G) ELSE OwnSvc(Prev(b))
ByReceipt(b) == JudgeSvc(b) # "none"

ReceiptedR(b, R) ==
    CASE JudgeSvc(b) = "named" -> R[b] >= Quorum
      [] JudgeSvc(b) = "own"   -> TRUE          \* the fork's own services have issued for it
      [] OTHER                 -> Plant = "unnamed_receipts_count" /\ R[b] >= Quorum
Receipted(b) == ReceiptedR(b, rN)

(* The same, written from the text alone, for the invariants to compare against. *)
RefReceipted(b) == Named /\ rN[b] >= Quorum

(* Fresh: the newest counted Receipt was issued within the window before the
   attaching edge's own signed instant e (T4a). *)
FreshAt(b, e) == rAt[b] <= e /\ e <= rAt[b] + AttachWindow
FreshGate(b, e) ==
    IF JudgeSvc(b) = "own" THEN TRUE
    ELSE IF Plant = "fresh_by_clock" THEN rAt[b] <= clock /\ clock <= rAt[b] + AttachWindow
    ELSE FreshAt(b, e)

(* The two hard cases of T6. Each is a record the substrate raises, and it
   moves no head. Equivocation: two heads at one version, neither descending
   from the other, each receipted. A fork attempt: a head counted by the
   holders that does not descend from the receipted head. *)
BothVerify(H, X) == A2 \in H /\ B2 \in H /\ Verifies(A2, H, X) /\ Verifies(B2, H, X)
Equivocation(H, X, R) == BothVerify(H, X) /\ ReceiptedR(A2, R) /\ ReceiptedR(B2, R)
ForkAttempt(H, X, R) == BothVerify(H, X) /\ (ReceiptedR(A2, R) # ReceiptedR(B2, R))
RefEquivocation == BothVerify(held, {}) /\ RefReceipted(A2) /\ RefReceipted(B2)
RefForkAttempt == BothVerify(held, {}) /\ (RefReceipted(A2) # RefReceipted(B2))

-----------------------------------------------------------------------------
(* Which bundles stand for the node (T6, CC 2.7.7, CC 2.7.8). P is the plant
   read: the machine passes Plant, and the invariants pass "none", which is
   the text.

   A bundle's counted voices are the holders whose statements count in it. A
   recovery's one voice is the holder it recovers, under either of its keys
   (CC 2.6.1.11). *)
Voices(b, H) ==
    IF rec[b] # {} THEN rec[b]
    ELSE {h \in Holders : StmtOK(h, b, H)} \cap Base(Holders, OutOf(b, H), ForeignOf(b, H))

(* A bundle is behind another where it is not in the other's past and every
   bundle it names is strictly in the past of the bundles the other names
   (CC 2.7.8). In this lineage the one such pair is the fork b2 behind the
   third version a3; a2 and b2 name the same bundle, so neither is behind the
   other. *)
Behind(b, c) ==
    /\ b \notin Chain(c)
    /\ Prev(b) # NoHead /\ Prev(c) # NoHead
    /\ Prev(b) \in Past(Prev(c))

(* A fork its own voices left (T6). The fork is self-forked where every
   holder whose statement counts in it also has a counted statement in a
   bundle it is behind. It is then void for every reader where, of the live
   holders at its predecessor, more have counted statements only on the other
   line than only on its own. A tie voids nothing. `made` is the set of
   bundles counted with their chains. *)
SelfForkedIn(made, H) ==
    /\ B2 \in made /\ A3 \in made
    /\ Voices(B2, H) # {} /\ Voices(B2, H) \subseteq Voices(A3, H)
SelfForked(H, X) == SelfForkedIn({ b \in H : Verifies(b, H, X) }, H)
Outnumbered(P, H) ==
    LET live == Holders \ OutOf(B2, H)
        own == Voices(B2, H) \cap live
        other == (Voices(A2, H) \cup Voices(A3, H)) \cap live
    IN  IF P = "tie_voids" THEN Cardinality(other \ own) >= Cardinality(own \ other)
        ELSE Cardinality(other \ own) > Cardinality(own \ other)

LeftVoid(P, H, X) == P # "self_fork_stands" /\ SelfForked(H, X) /\ Outnumbered(P, H)

(* Counted with its chain, and not void for every reader. *)
Valid(P, b, H, X) == Verifies(b, H, X) /\ ~(b = B2 /\ LeftVoid(P, H, X))

(* The node's line. e is the head its edge names: its one acknowledgement,
   which closes what is behind it while that head is valid. *)
LineVoid(P, b, e, H, X) ==
    /\ P # "behind_line_moves"
    /\ e # NoHead /\ Behind(b, e) /\ Valid(P, e, H, X)

(* One say (CC 2.7.7 rule 6). A holder is one voice under either of its keys.
   Where its recovery on a bundle stands beside another successor of that
   bundle in which its own statement counts, it has voiced both, and one
   replaces the key the other keeps. It has no say at that bundle: the
   recovery does not count there, and the other successor is counted on the
   statements that remain. *)
NoSay(P, e, H, X) ==
    IF /\ P # "double_signer_counts"
       /\ A2 \in H /\ B2 \in H /\ rec[A2] # {}
       /\ rec[A2] \subseteq Voices(B2, H)
       /\ Valid(P, A2, H, X) /\ Valid(P, B2, H, X) /\ ~LineVoid(P, B2, e, H, X)
    THEN rec[A2] ELSE {}

Counts(P, b, e, H, X) ==
    /\ Valid(P, b, H, X) /\ ~LineVoid(P, b, e, H, X)
    /\ b = A2 => NoSay(P, e, H, X) = {}
    /\ (b = B2 /\ NoSay(P, e, H, X) # {}) =>
           MeetsN(Holders, Base(Holders, OutOf(B2, H), ForeignOf(B2, H)),
                  Cardinality(Voices(B2, H) \ NoSay(P, e, H, X)))

(* b stands for the node: it and every bundle it is built on count there. The
   rules are read in the order T6 gives: the count, self-forking, the node's
   line, then one say over what the line leaves. *)
Stands(P, b, e, H, X) == \A a \in Chain(b) : a \in H /\ Counts(P, a, e, H, X)
StandSet(P, e, H, X) == { b \in H : Stands(P, b, e, H, X) }

(* The bundles in force for the node (T6).

   A head that no longer stands is read as its nearest ancestor that does
   (viii). Every bundle that stands for the node and whose predecessor is on
   its line joins the line, with no Receipt and no acknowledgement of its
   own. The bundles in force are the tips of the line. *)
TipsOf(S) == { b \in S : ~\E o \in S : b \in Past(o) }

Pick(T, R) ==
    IF Plant = "receipt_picks_tip" /\ (\E b \in T : ReceiptedR(b, R))
    THEN { b \in T : ReceiptedR(b, R) } ELSE T

(* The node's own step, from the bundles S it stands on, over the set st of
   bundles that stand for it. Each bundle falls back to its nearest ancestor
   that still stands, the line grows (twice: the lineage is three versions
   deep), and the tips are taken. eqv says two receipted heads at one version
   are held, and R is the Receipts read: one planted fault reads each. *)
Near(c, st) ==
    IF Plant = "unmade_head_stays" THEN c
    ELSE IF Chain(c) \cap st = {} THEN NoHead
    ELSE CHOOSE a \in Chain(c) \cap st : \A o \in Chain(c) \cap st : Ver(o) <= Ver(a)

JoinOn(T, st, eqv, R) ==
    IF Plant = "equivocation_freezes" /\ eqv THEN T
    ELSE T \cup { b \in st :
                    /\ \E c \in T : IF Plant = "first_seen_wins" THEN Prev(b) = c ELSE Prev(b) \in Chain(c)
                    /\ Plant = "later_needs_receipt" => (ByReceipt(b) => ReceiptedR(b, R)) }

SettleOn(S, st, eqv, R) ==
    Pick(TipsOf(JoinOn(JoinOn({ Near(c, st) : c \in S \ {NoHead} } \ {NoHead}, st, eqv, R), st, eqv, R)), R)

(* The stand set is bound once, as a value, before the step is taken. *)
Settle(S, e, H, X, R) ==
    CHOOSE T \in { SettleOn(S, st, Equivocation(H, X, R), R) : st \in { StandSet(Plant, e, H, X) } } : TRUE

(* The same as a fold over the rows alone, from the head the edge names. *)
FoldTips(H, X, R) == Settle({edgeHead}, edgeHead, H, X, R)

-----------------------------------------------------------------------------
(* The verdict. E carries what V must not read. *)

BaseE == [halt |-> FALSE, room |-> TRUE, clk |-> clock]

(* The edge counts iff its own instant precedes its signer's revoked_after. *)
EdgeLive(t) ==
    \/ edge = "present" /\ edgeAt < orev
    \/ Plant = "end_by_instant" /\ edge \in Ended /\ t < endAt /\ edgeAt < orev

(* The holders of the fold of the tips T (T6, T8). Every bundle of this
   lineage lists the same holders, so they are common to any tips. A holder
   is live while a key a tip seats for it has no revocation in effect: its
   genesis key, or the key a recovery on a tip's line seated. A recovery
   retires the key it replaces, and no revocation of a recovered key is
   modelled. *)
LiveHolders(T, t) ==
    { h \in Holders : (\E c \in T : RecBy(h, c, held)) \/ (h \notin unb /\ t < krev[h]) }

Verdict(T, t, E) ==
    IF ~EdgeLive(t) \/ T = {} THEN NotRooted
    ELSE IF Plant = "halt_folds" /\ E.halt THEN NotRooted
    ELSE IF Plant = "aging_detaches" /\ (\E c \in T : ByReceipt(c) /\ rAt[c] + AttachWindow < E.clk)
         THEN NotRooted
    ELSE IF Maj(LiveHolders(T, t)) /\ (Plant = "founder_margin" => E.room) THEN Rooted
    ELSE Stalled

VAt(t) == Verdict(cur, t, BaseE)

-----------------------------------------------------------------------------
Init ==
    /\ clock = 0
    /\ held = {G}
    /\ sig = [b \in NonG |-> {}]
    /\ rec = [b \in NonG |-> {}]
    /\ krev = [h \in Holders |-> Never]
    /\ unb = {} /\ fx = {}
    /\ nrev = 0
    /\ rN = [b \in HeadIds |-> 0]
    /\ rAt = [b \in HeadIds |-> Never]
    /\ uncount = FALSE
    /\ orev = Never
    /\ edge = "none" /\ edgeHead = NoHead /\ edgeAt = 0 /\ endAt = 0
    /\ cur = {}

(* After any row lands, the node's bundles in force are settled again on the rows it now holds. *)
Fix == IF edge = "present"
       THEN \E st \in { StandSet(Plant, edgeHead, held, {})' } :
                cur' = SettleOn(cur, st, Equivocation(held, {}, rN)', rN')
       ELSE cur' = cur
EdgeSame == UNCHANGED << edge, edgeHead, edgeAt, endAt >>

Tick ==
    /\ clock < MaxT /\ clock' = clock + 1
    /\ UNCHANGED << held, sig, rec, krev, unb, fx, nrev, rN, rAt, uncount, orev >>
    /\ EdgeSame /\ Fix

(* A later bundle: an amend, carrying the statements of some holders. Whether
   it counts is read at read time. *)
Amend(b, S) ==
    /\ b \in NonG \ held /\ Prev(b) \in held /\ clock >= HAt(b)
    /\ S # {}
    /\ held' = held \cup {b}
    /\ sig' = [sig EXCEPT ![b] = S]
    /\ UNCHANGED << clock, rec, krev, unb, fx, nrev, rN, rAt, uncount, orev >>
    /\ EdgeSame /\ Fix

(* A later bundle: one holder's recovery, under its recovery key. It changes
   that holder's seat only. Bounded to a holder whose key has a revocation. *)
Recover(b, h) ==
    /\ b \in (NonG \ {B2}) \ held /\ Prev(b) \in held /\ clock >= HAt(b)
    /\ (krev[h] < Never \/ h \in unb) /\ ~RecBy(h, Prev(b), held)
    /\ held' = held \cup {b}
    /\ rec' = [rec EXCEPT ![b] = {h}]
    /\ UNCHANGED << clock, sig, krev, unb, fx, nrev, rN, rAt, uncount, orev >>
    /\ EdgeSame /\ Fix

(* A key revocation of a holder's genesis key, or a lowering of its bound. *)
RevokeKey(h, r) ==
    /\ r \in Instants /\ r < krev[h] /\ nrev < MaxRevs
    /\ krev' = [krev EXCEPT ![h] = r]
    /\ nrev' = nrev + 1
    /\ UNCHANGED << clock, held, sig, rec, unb, fx, rN, rAt, uncount, orev >>
    /\ EdgeSame /\ Fix

(* A holder's genesis key revoked by its own row with no bound: every
   statement it made over a later bundle is void, and the holder leaves the
   live holders (CC 2.4.1.1, CC 2.6.1.11). *)
RevokeAll(h) ==
    /\ h \notin unb /\ nrev < MaxRevs
    /\ unb' = unb \cup {h}
    /\ nrev' = nrev + 1
    /\ UNCHANGED << clock, held, sig, rec, krev, fx, rN, rAt, uncount, orev >>
    /\ EdgeSame /\ Fix

(* A revocation of a holder's genesis key signed by another key, with no
   bound. It is admitted and moves nothing here (CC 2.4.1.1, CC 2.6.1.11). *)
RevokeForeign(h) ==
    /\ h \notin fx /\ nrev < MaxRevs
    /\ fx' = fx \cup {h}
    /\ nrev' = nrev + 1
    /\ UNCHANGED << clock, held, sig, rec, krev, unb, rN, rAt, uncount, orev >>
    /\ EdgeSame /\ Fix

(* A key revocation of the key that signs the acceptance edge. *)
RevokeOwner(r) ==
    /\ r \in Instants /\ r < orev /\ nrev < MaxRevs
    /\ orev' = r
    /\ nrev' = nrev + 1
    /\ UNCHANGED << clock, held, sig, rec, krev, unb, fx, rN, rAt, uncount >>
    /\ EdgeSame /\ Fix

(* One more service issues a Receipt for a bundle, or, at the quorum, a
   service issues again. A service that is not faulty registers one bundle
   for each version, so the counts at one version sum to no more than the
   services and the faulty ones. Where no services are named the model lets
   Receipts be issued for the genesis only: they count on no head. *)
Issue(b) ==
    /\ b \in held /\ (Named \/ b = G)
    /\ ~(rN[b] = Quorum /\ rAt[b] = clock)
    /\ LET n == IF rN[b] < Quorum THEN rN[b] + 1 ELSE Quorum IN
       /\ \A o \in held \ {b} : Ver(o) = Ver(b) => n + rN[o] <= NServices + Faulty
       /\ rN' = [rN EXCEPT ![b] = n]
    /\ rAt' = [rAt EXCEPT ![b] = clock]
    /\ UNCHANGED << clock, held, sig, rec, krev, unb, fx, nrev, uncount, orev >>
    /\ EdgeSame /\ Fix

(* A service's key is revoked below a Receipt it issued for b, and the Receipt
   falls out of the count. The bundle's newest instant is then unknown until
   a service issues again (the model keeps one instant for each bundle).
   Bounded to one such row. *)
Uncount(b) ==
    /\ Uncountable /\ ~uncount /\ b \in held /\ rN[b] > 0
    /\ rN' = [rN EXCEPT ![b] = @ - 1]
    /\ rAt' = [rAt EXCEPT ![b] = Never]
    /\ uncount' = TRUE
    /\ UNCHANGED << clock, held, sig, rec, krev, unb, fx, nrev, orev >>
    /\ EdgeSame /\ Fix

(* T4a: a new acceptance edge, naming head b and carrying its own instant e.
   Where b's predecessor names services, b holds a quorum of their Receipts,
   the newest inside the window before e. Where none are named, b is a head
   the consumer holds out of band. The model lets the edge name any valid
   bundle the gate admits, the newest the node holds or an older one. *)
Attach(b, e) ==
    /\ edge # "present"
    /\ b \in held /\ Valid(Plant, b, held, {})
    /\ e \in Instants /\ e <= clock + Skew /\ clock <= e + Skew /\ e < orev
    /\ IF ByReceipt(b)
       THEN /\ Plant = "attach_under_quorum" \/ Receipted(b)
            /\ FreshGate(b, e)
       ELSE b \in Anchors
    /\ edge' = "present" /\ edgeHead' = b /\ edgeAt' = e /\ endAt' = 0
    /\ \E st \in { StandSet(Plant, b, held, {}) } :
           cur' = SettleOn({b}, st, Equivocation(held, {}, rN), rN)
    /\ UNCHANGED rows

(* T3: the edge deleted, one row. *)
EndEdge(k) ==
    /\ edge = "present" /\ k \in Ended
    /\ edge' = k
    /\ IF Plant = "end_by_instant"
       THEN endAt' = clock /\ UNCHANGED << edgeHead, edgeAt, cur >>
       ELSE endAt' = 0 /\ edgeHead' = NoHead /\ edgeAt' = 0 /\ cur' = {}
    /\ UNCHANGED rows

Next ==
    \/ Tick
    \/ \E b \in NonG, S \in SUBSET Holders : Amend(b, S)
    \/ \E b \in NonG, h \in Holders : Recover(b, h)
    \/ \E h \in Holders, r \in Instants : RevokeKey(h, r)
    \/ \E h \in Holders : RevokeAll(h)
    \/ \E h \in Holders : RevokeForeign(h)
    \/ \E r \in Instants : RevokeOwner(r)
    \/ \E b \in HeadIds : Issue(b)
    \/ \E b \in HeadIds : Uncount(b)
    \/ \E b \in HeadIds, e \in Instants : Attach(b, e)
    \/ \E k \in Ended : EndEdge(k)

Spec == Init /\ [][Next]_vars
Symm == Permutations(Holders)

-----------------------------------------------------------------------------
TypeOK ==
    /\ clock \in Instants /\ held \subseteq HeadIds /\ G \in held
    /\ krev \in [Holders -> Bounds] /\ orev \in Bounds
    /\ unb \subseteq Holders /\ fx \subseteq Holders
    /\ rN \in [HeadIds -> 0..Quorum] /\ rAt \in [HeadIds -> Bounds]
    /\ edge \in {"none", "present"} \cup Ended
    /\ cur \subseteq held
    /\ \A t \in Instants : VAt(t) \in {Rooted, Stalled, NotRooted}

(* (i) "A seat whose identity_type at seating includes node never moves a
   state by its own signature." Whatever bundles such a seat has signed, the
   count of every bundle is the same, and the count is the one place a
   statement is read. The bundles in force are compared where such a seat
   has signed every bundle and where it has signed none. *)
Inv_i ==
    /\ \A b \in held, X \in SUBSET held : Counted(b, held, X) = Counted(b, held, {})
    /\ Settle(cur, edgeHead, held, held, rN) = Settle(cur, edgeHead, held, {}, rN)

(* (ii) "V(rows, t) is constant on every interval of t that contains no
   effective_at and no revoked_after of any row -- a lapsed timer (drill
   staleness, an expired attach_window_secs, a missed receipt_cadence_secs)
   never moves Rooted or Stalled to NotRooted." Inv_ii is the first half and
   that V is the same whatever the evaluating clock reads; Prop_ii is the
   second half, on the step where only the clock moves. *)
Inv_ii ==
    /\ \A t \in 0..(MaxT - 1) :
          ((\A h \in Holders : krev[h] # t + 1) /\ orev # t + 1) => VAt(t) = VAt(t + 1)
    /\ \A t \in Instants, c \in Instants : Verdict(cur, t, [BaseE EXCEPT !.clk = c]) = VAt(t)
Prop_ii == [][ clock' # clock => \A t \in Instants : VAt(t)' = VAt(t) ]_vars

(* (iii), second sentence: "A key revocation reaches behind only through its
   revoked_after bound, per (viii)." A bundle whose every statement was made
   before its signer's bound keeps its count. *)
Inv_iii ==
    \A b \in held \ {G} :
        LET base == Holders \ OutOf(b, held)
            v == {h \in sig[b] \cap base : RecBy(h, Prev(b), held) \/ HAt(b) < krev[h]}
        IN  (rec[b] = {} /\ 2 * Cardinality(v) > Cardinality(base)
             /\ Cardinality(v) >= (IF Cardinality(Holders) >= 2 THEN 2 ELSE 1))
                => Counted(b, held, {})

(* (iv) "The edge-written transition is enabled only on a head whose counted
   Receipts are fresh and at least receipt_quorum, or, where the charter it
   is judged under names no services, on the head held out of band (T4a,
   T5). A stale or under-quorum head never yields Rooted on attach (a guard
   on the transition, with the served head as environment input)."
   Freshness is read against the edge's own signed instant. Where no
   services are named, the edge names a head held out of band. *)
Prop_iv ==
    [][ (edge # "present" /\ edge' = "present") =>
            LET b == edgeHead' e == edgeAt' IN
            IF Named THEN RefReceipted(b) /\ FreshAt(b, e)
            ELSE b \in Anchors ]_vars

(* (v) "A constitutional halt moves no state here: V at t is the same with
   and without a latched halt, whatever roster rows land between." *)
Inv_v == \A t \in Instants, hl \in BOOLEAN : Verdict(cur, t, [BaseE EXCEPT !.halt = hl]) = VAt(t)

(* (vi) "Deleting the acceptance edge is sufficient for NotRooted from any
   state, and from NotRooted for want of an edge nothing but a new edge
   naming a head re-enters Rooted." *)
Inv_vi ==
    /\ edge # "present" => \A t \in Instants : VAt(t) = NotRooted
    /\ \A t \in Instants : VAt(t) # NotRooted => (edge = "present" /\ edgeHead \in held)
    /\ edge = "present" => ENABLED EndEdge("withdrawn")
Prop_vi ==
    [][ \A t \in Instants :
            (edge # "present" /\ VAt(t)' # NotRooted) => (edge' = "present" /\ edgeHead' \in held') ]_vars

(* (vii) "V(rows, t) is independent of the order in which the rows arrived --
   the fold commutes -- so it is byte-equal on every node holding the same
   rows. It holds with no exception: a fork of a root's lineage is folded and
   never frozen (T6)." The bundles in force the node reached row by row are
   those a fold over the same rows gives, in every state. *)
Inv_vii == edge = "present" => cur = FoldTips(held, {}, rN)

(* (viii) "A revoked_after lowered below a head's asserted_at is applied at
   read time, fail-closed ... V(rows + {v}, t) then equals V over the rows
   with h and every head descending from h removed, for all t. An attached
   node reads the bundle in force over the bundles that still verify (T6)
   ... The signer leaves the live holders from the bound onward." *)
Made == { b \in held : Verifies(b, held, {}) }
Inv_viii ==
    /\ edge = "present" => cur \subseteq StandSet("none", edgeHead, held, {})
    /\ edge = "present" => cur = Settle(cur, edgeHead, Made, {}, rN)
    /\ \A h \in Holders, t \in Instants :
          (cur # {} /\ (\A c \in cur : ~RecBy(h, c, held)) /\ krev[h] <= t) => h \notin LiveHolders(cur, t)

(* CC 2.6.1.11: "A bound on a holder's key never unmakes the first bundle:
   its count stands once every holder it lists has made a valid statement
   over it." Whatever bounds are held, a node with a live edge stands on a
   bundle of the lineage and is Rooted or Stalled at every instant: a
   holder's key revoked with no bound moves Rooted to Stalled (T8) and never
   to NotRooted. The state it excludes is a live edge and no bundle in force. *)
Inv_FirstBundleStands ==
    (edge = "present" /\ edgeAt < orev) => (cur # {} /\ \A t \in Instants : VAt(t) # NotRooted)

(* T7: "It is no leg of any root's standing, and T8 never reads it." V is the
   same whatever the founder margin of an infrastructure room is. *)
Inv_T7 == \A t \in Instants, rm \in BOOLEAN : Verdict(cur, t, [BaseE EXCEPT !.room = rm]) = VAt(t)

(* "Stalled -- every leg of Rooted holds except the holders' margin." *)
Inv_Stalled ==
    \A t \in Instants :
        VAt(t) = Stalled <=>
            (edge = "present" /\ edgeAt < orev /\ cur # {}
             /\ ~Maj({h \in Holders : (\E c \in cur : RecBy(h, c, held)) \/ (h \notin unb /\ t < krev[h])}))

(* "a holder's recovery, a later bundle under its recovery key, that restores
   the majority (Stalled -> Rooted)": while a later bundle can still be made
   on a bundle in force, a recovery can be. *)
FreeSlot == \E b \in NonG \ {B2} : b \notin held /\ Prev(b) \in cur /\ clock >= HAt(b)
Inv_RecoverEnabled ==
    ((\E t \in Instants : VAt(t) = Stalled) /\ FreeSlot)
        => ENABLED (\E b \in NonG, h \in Holders : Recover(b, h))

(* T4: "Each attach-time clause is never a leg of V for a node already
   attached." A step that changes only the clock and the Receipts never moves
   Rooted or Stalled to NotRooted. *)
Prop_T4 ==
    [][ (edge = "present" /\ UNCHANGED << edge, edgeHead, edgeAt, orev, krev, unb, fx, held, sig, rec >>)
            => \A t \in Instants : VAt(t) # NotRooted => VAt(t)' # NotRooted ]_vars
Inv_T4 == (edge = "present" /\ edgeAt < orev /\ cur # {}) => \A t \in Instants : VAt(t) # NotRooted

(* "The end of a standing enters V by the head its row names, never by an
   instant": once the edge is ended, V is NotRooted at every t, the instants
   before the end among them. *)
Inv_EndNoInstant == edge \in Ended => \A t \in Instants : VAt(t) = NotRooted

(* "A Receipt for a head is verified against the transparency_services of
   that head's predecessor ... A later head is never verified against its own
   charter, which a fork head chooses." A head is receipted only on a quorum
   of the predecessor's set, and the edge is written on no other. *)
Inv_PredecessorSet == \A b \in held : Receipted(b) => RefReceipted(b)
Prop_PredecessorSet ==
    [][ (Named /\ edge # "present" /\ edge' = "present") => rN[edgeHead'] >= Quorum ]_vars

(* T6: "A later bundle is in force at an attached node once the node holds it
   with its predecessor, it is counted, and it is not behind that reader's
   line. No acceptance names each bundle, and no Receipt is needed, since
   Receipts gate attaching alone (T4a)." Every bundle that stands for the
   node by the text's rules is a bundle in force or in the past of one. *)
InForce(b) == \E c \in cur : b \in Chain(c)
Inv_InForceByCount ==
    edge = "present" => \A b \in StandSet("none", edgeHead, held, {}) : InForce(b)

(* T6: "The hard case is a record, and it moves no head"; "a Receipt gates
   attaching (T4a) and picks no tip". The bundles in force are the same
   whatever Receipts are held: with none at all they are what they are. *)
NoReceipts == [b \in HeadIds |-> 0]
Inv_ReceiptsMoveNoHead ==
    edge = "present" => cur = Settle(cur, edgeHead, held, {}, NoReceipts)

(* T6: "Holders revoked at head five can sign forks off head four forever,
   and none of them moves a reader that acknowledged head five." A bundle
   behind the head the edge names is never in force. *)
Inv_AckClosesBehind ==
    edge = "present" => \A b \in held : LineVoid("none", b, edgeHead, held, {}) => ~InForce(b)

(* T6: a self-forked bundle that more of the live holders left than kept is
   void for every reader, whatever head an edge names. *)
Inv_SelfForkVoid == (edge = "present" /\ LeftVoid("none", held, {})) => ~InForce(B2)

(* CC 2.7.7 rule 6, CC 2.6.1.11: a holder that voiced both successors of a
   bundle, one of them its own recovery, has no say there, and the recovery
   is not in force. *)
Inv_OneSay == (edge = "present" /\ NoSay("none", edgeHead, held, {}) # {}) => ~InForce(A2)

(* "A charter that carries none of them names no services, and no Receipt counts." *)
Inv_NoServicesNoReceipt == ~Named => \A b \in held : ~Receipted(b)

-----------------------------------------------------------------------------
(* The count of a later bundle (CC 2.6.1.11) on the named cases, through the
   operator Counted reads, over seats numbered from 1. *)
S2 == {1, 2}
S3 == {1, 2, 3}
S5 == {1, 2, 3, 4, 5}

(* R1, "A later bundle counts when a strict majority of its predecessor's live
   holders have valid statements over it": five seats, three self-revoked with
   no bound, the two that stand conclude; one self-revoked, two of four do not. *)
Inv_R1_LiveBase ==
    /\ Meets(S5, {3, 4, 5}, {}, {1, 2})
    /\ ~Meets(S5, {5}, {}, {1, 2})

(* R2, "A revocation of it signed by any other key takes nobody out of the
   live holders": five seats, three revoked by another key, two voices are two
   of five; three seats, two revoked by the third, its one voice is one of
   three; three seats, one revoked by another, two voices conclude. *)
Inv_R2_OwnRow ==
    /\ ~Meets(S5, {}, {3, 4, 5}, {1, 2})
    /\ ~Meets(S3, {}, {2, 3}, {1})
    /\ Meets(S3, {}, {3}, {1, 2})

(* R3, the floor: three seats with two self-revoked conclude nothing on the
   third; a genesis of two seats, one self-revoked, concludes nothing on the
   other; a predecessor seating one holder passes on its one voice. *)
Inv_R3_Floor ==
    /\ ~Meets(S3, {2, 3}, {}, {1})
    /\ ~Meets(S2, {2}, {}, {1})
    /\ Meets({1}, {}, {}, {1})

(* R3, its consequence: "a lineage worn down to one holder whose key stands, of
   several listed, concludes no later bundle but a holder's recovery." *)
Inv_WornDown ==
    \A b \in held \ {G} :
        (rec[b] = {} /\ Cardinality(Holders) >= 2 /\ Cardinality(Holders \ OutOf(b, held)) <= 1)
            => ~Counted(b, held, {})
=============================================================================
