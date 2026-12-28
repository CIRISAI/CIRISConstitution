------------------------- MODULE TrustRootWitness -------------------------
(* Reachability witnesses for TrustRootVerdict. Each Wit_X is the negation of
   a state the machine is meant to reach; run.sh checks that TLC reports each
   one violated under the configuration named beside it, so no invariant of
   the model holds only because its corner is never reached. *)
EXTENDS TrustRootVerdict

(* Rooted, and Stalled, at some instant. *)
Wit_Rooted == ~(\E t \in Instants : VAt(t) = Rooted)
Wit_Stalled == ~(\E t \in Instants : VAt(t) = Stalled)

(* Stalled -> Rooted by a holder's recovery: Rooted at an instant where the
   genesis keys alone would leave fewer live holders than a strict majority. *)
Wit_RecoveredRooted ==
    ~(\E t \in Instants : VAt(t) = Rooted /\ ~Maj({h \in Holders : h \notin unb /\ t < krev[h]}))

(* The node followed the lineage to a later bundle than the one its edge names. *)
Wit_Adopted == ~(edge = "present" /\ \E c \in cur : edgeHead \in Past(c))

(* T6, "no Receipt is needed": services are named, and a later bundle is in
   force with fewer counted Receipts than the quorum. *)
Wit_AdoptedUnreceipted ==
    ~(edge = "present" /\ Named /\ \E c \in cur : edgeHead \in Past(c) /\ rN[c] < Quorum)

(* (viii): the head the edge names no longer verifies and the node stands on an ancestor. *)
Wit_FellBack ==
    ~(edge = "present" /\ ~Verifies(edgeHead, held, {}) /\ \E c \in cur : c \in Past(edgeHead))

(* The edge's signer's revoked_after does not follow the edge's own instant. *)
Wit_SignerRevoked == ~(edge = "present" /\ ~(edgeAt < orev))

(* Equivocation, two receipted heads at one version: the record is raised,
   both heads are tips in force, and the node still stands. *)
Wit_EquivocationFolded ==
    ~(edge = "present" /\ RefEquivocation /\ cur = {A2, B2} /\ VAt(0) # NotRooted)

(* A fork attempt beside a receipted head: both are tips in force. *)
Wit_ForkAttemptFolded == ~(edge = "present" /\ RefForkAttempt /\ cur = {A2, B2})

(* At two tips, a holder is live by the key its recovery on one of them
   seated: Rooted where the genesis keys alone would not give a majority. *)
Wit_TipsRecovered ==
    ~(edge = "present" /\ cur = {A2, B2} /\ rec[A2] # {}
      /\ \E t \in Instants : VAt(t) = Rooted /\ ~Maj({h \in Holders : h \notin unb /\ t < krev[h]}))

(* An attached node whose head's Receipts are older than the window, Rooted. *)
Wit_StaleStillRooted ==
    ~(edge = "present" /\ cur # {} /\ ByReceipt(edgeHead) /\ rAt[edgeHead] + AttachWindow < clock
      /\ VAt(clock) = Rooted)

(* An attached node whose head has lost its receipt quorum, Rooted. *)
Wit_UnreceiptedStillRooted ==
    ~(edge = "present" /\ cur = {edgeHead} /\ Named /\ ~RefReceipted(edgeHead) /\ VAt(clock) = Rooted)

(* Stalled at the edge's own instant: the edge is written into Stalled, or a
   bound lowered to that instant leaves it there. *)
Wit_StalledAtEdge == ~(edge = "present" /\ VAt(edgeAt) = Stalled)

(* No services named: two counted bundles on the genesis are both in force. *)
Wit_TipsFold == ~(~Named /\ edge = "present" /\ cur = {A2, B2})

(* No services named: Receipts are held and do not count. *)
Wit_ReceiptsHeldUnnamed == ~(~Named /\ \E b \in held : rN[b] >= Quorum)

(* The fork is held and counted behind the head the edge names, and is not in force. *)
Wit_BehindVoid ==
    ~(edge = "present" /\ edgeHead = A3 /\ B2 \in held /\ Verifies(B2, held, {}) /\ cur = {A3})

(* The edge names the second version; the fork beside it and the third
   version after it are both in force. *)
Wit_SiblingBesideLater == ~(edge = "present" /\ edgeHead = A2 /\ cur = {A3, B2})

(* The fork was void behind the third version until that version's count was
   unmade; it is then a tip beside the second. *)
Wit_BehindThenTip ==
    ~(edge = "present" /\ edgeHead = A3 /\ ~Verifies(A3, held, {}) /\ cur = {A2, B2})

(* A fork its own voices left: it is void for every reader, and the node at
   its anchor stands on the third version alone. *)
Wit_SelfForkVoid == ~(edge = "present" /\ LeftVoid("none", held, {}) /\ cur = {A3})

(* A self-forked bundle at a tie: nothing is void, and both are in force. *)
Wit_SelfForkTie ==
    ~(edge = "present" /\ SelfForked(held, {}) /\ ~LeftVoid("none", held, {}) /\ cur = {A3, B2})

(* One say: a holder voiced the fork and recovered beside it. Its recovery is
   not in force, and the fork stands on the statements that remain. *)
Wit_RecoveryNoSay ==
    ~(edge = "present" /\ NoSay("none", edgeHead, held, {}) # {} /\ cur = {B2})

(* One say: the fork does not meet its count without that holder, so neither
   successor is in force. *)
Wit_NoSayBothOut ==
    ~(edge = "present" /\ NoSay("none", edgeHead, held, {}) # {} /\ cur = {G})

(* The holder signed the fork, a bound voids that statement, and its recovery
   is in force beside the fork. *)
Wit_BoundFreesRecovery ==
    ~(edge = "present" /\ rec[A2] # {} /\ rec[A2] \subseteq sig[B2] /\ cur = {A2, B2})

(* The edge names the third version, so the fork is behind the node's line and
   contests nothing: the recovery its holder voiced beside it is in force. *)
Wit_LineSparesRecovery ==
    ~(edge = "present" /\ edgeHead = A3 /\ rec[A2] # {} /\ rec[A2] \subseteq Voices(B2, held)
      /\ Verifies(B2, held, {}) /\ cur = {A3})

(* A later bundle held on a lineage worn down to one holder whose key stands
   (the premise of Inv_WornDown). *)
Wit_WornDownHeld ==
    ~(\E b \in held \ {G} : rec[b] = {} /\ Cardinality(Holders \ OutOf(b, held)) <= 1)

(* A later bundle counted with the statement of a holder whose key another
   key revoked: that revocation took nobody out of the count. *)
Wit_ForeignVoiceCounts ==
    ~(\E b \in held \ {G} : rec[b] = {} /\ Counted(b, held, {}) /\ sig[b] \cap fx # {})

(* A holder whose key its own row revoked with no bound recovers its seat:
   a recovery stands outside the count and its floor. *)
Wit_RecoveredFromUnbounded == ~(\E b \in held \ {G} : rec[b] \cap unb # {})

(* The third version is in force. *)
Wit_ThirdVersion == ~(edge = "present" /\ A3 \in cur)
=============================================================================
