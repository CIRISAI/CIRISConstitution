------------------------------ MODULE KeyOfIss ------------------------------
(* Step 8 of the verification order (CC 2.6.1.8, CC 2.6.1.7): a statement's key is a key of its `iss`.

   A key is a key of `iss` in four ways.
     (a) It is the thumbprint inside `iss`: the genesis key.
     (b) A rotation chain: a `key:record` of it whose `iss` is the statement's, voiced by the key
         itself (possession) and by its predecessor, naming the predecessor's own record by row-ref,
         that record covering the rotation's instant, the predecessor a key of `iss` in turn. Two
         rotations of one key, neither naming the other, hand on nothing (CC 2.4.1.1).
     (c) The bundle in force of an accord lineage the reader holds seats it for `iss` (CC 2.6.1.11).
         The statement names the bundle it relies on. The seat ends at the first later bundle in
         force that does not seat that key.
     (d) An `identity:occurrence` row of `iss` binds it (CC 3.4, CC 3.3.6.4): voiced by a key of
         `iss` and by the bound key itself, not evicted. A `node` or `agent` key bound under a `user`
         or `accord_holder` identity is refused: a key is a person's or a machine's (CC 2.4.1.1).

   Waiting, never No, for what the reader does not hold (CC 2.7, CC 2.6.1.9): a named row, the bundle
   named, or a voice of a held row (a counted row gains voices without changing its row id). No is
   fixed by bytes held: a named record that does not cover the instant, a rival, the guard, an
   eviction, or no way left. A record covers [asserted_at, valid_until). A seat's binding is read
   under the key the bundle places for the seat.

   Rows and voices. A row is its content; the reader holds statements, each one voice over one row,
   and a row's voices are the union over the statements held. Catalog entries are statement groups.

   Two worlds, by the constant World.
     "chain": identity I (a user) has genesis key G, rotated to K1 then K2, recovered by the accord
       to R. The adversary holds S (identity J) and X, may steal G or K2, and signs anything those
       keys sign. The owner may err: name S's key as its successor (S's holder never voices it).
     "occ": I binds a second device D and its own agent key A as occurrences, and may evict D; the
       adversary may steal G and bind X, or bind X under its own voice.

   Not modelled: a renewal (a `supersedes` by the key itself leaves the chain where it was, and may
   revive an ended key by design, CC 2.4.1.1); revocation's `revoked_after`; the rotation that names
   both of two rivals; whether a bundle counts (AccordBundle.tla); an occurrence's own time window.

   Planted breaks are constants; each twin configuration turns one on and fails its own invariant. *)
EXTENDS Naturals, FiniteSets

CONSTANTS World,          \* "chain" or "occ"
          NoPossession,   \* a record or occurrence counts without the bound key's own voice
          RivalUnchecked, \* a rival counts without naming a record of the predecessor that covers it
          OneKeyBinding,  \* a seat's binding is read under the seat's genesis key only
          NoC,            \* the reader has no way (c)
          NoSeatEnd,      \* a seat by bundle stands after a later bundle in force unseats it
          NoGuard,        \* (d) binds a machine's key under a person's identity
          NoEvict,        \* (d) stands after the occurrence is evicted
          EagerNo         \* a voice not held answers No instead of Waiting

NONE == "none"
Ids  == {"I", "J"}
Gen  == [i \in Ids |-> IF i = "I" THEN "G" ELSE "S"]
IdType  == [i \in Ids |-> "user"]
Machine == {"A"}                                   \* keys whose own record is `node` or `agent`
Keys == IF World = "chain" THEN {"G", "K1", "K2", "R", "S", "X"} ELSE {"G", "D", "A", "S", "X"}
OwnerKeys == [i \in Ids |-> IF i = "I" THEN {"G", "K1", "K2", "R", "D"} ELSE {"S"}]
AdvOwn    == {"S", "X"}
Stealable == IF World = "chain" THEN {"G", "K2"} ELSE {"G"}

(* ---- the rows ------------------------------------------------------------------------------- *)
Rec(k, i, at, until, tgt) == [kind |-> "rec", k |-> k, iss |-> i, at |-> at, until |-> until, tgt |-> tgt]
Occ(k, i)  == [kind |-> "occ", k |-> k, iss |-> i, at |-> 0, until |-> 4, tgt |-> NONE]
Evict(occ) == [kind |-> "ev", k |-> NONE, iss |-> "I", at |-> 1, until |-> 4, tgt |-> occ]

Row == [ RG     |-> Rec("G",  "I", 0, 2, NONE),    \* I's genesis record, ending at 2
         RK1    |-> Rec("K1", "I", 1, 4, "RG"),    \* rotation G -> K1, inside RG
         RK2    |-> Rec("K2", "I", 2, 4, "RK1"),   \* rotation K1 -> K2, inside RK1
         RoS    |-> Rec("S",  "I", 1, 3, "RG"),    \* the owner names S's key
         RS     |-> Rec("S",  "J", 0, 4, NONE),    \* J's genesis record
         RfSI   |-> Rec("S",  "I", 0, 4, NONE),    \* S claims I with no chain
         RfSrot |-> Rec("S",  "I", 1, 4, "RG"),    \* S claims a rotation from G
         RXG    |-> Rec("X",  "I", 1, 4, "RG"),    \* a fork of G to X, while G is live
         RXGend |-> Rec("X",  "I", 2, 4, "RG"),    \* ... at exactly RG's valid_until
         RXGlate |-> Rec("X", "I", 3, 4, "RG"),    \* ... after RG has ended
         RXK2   |-> Rec("X",  "I", 3, 4, "RK2"),   \* a rotation of K2 to X
         OD     |-> Occ("D", "I"),                 \* I's second device
         OA     |-> Occ("A", "I"),                 \* I's own agent key, as I's occurrence
         OS     |-> Occ("S", "I"),                 \* the owner binds S's key
         OX     |-> Occ("X", "I"),                 \* X bound under I
         EvD    |-> Evict("OD") ]                  \* I evicts D

\* Statement groups: [row, voices]. Entries over one row merge their voices.
E(r, v) == [row |-> r, sigs |-> v]
ChainCat == [ rG |-> E("RG", {"G"}), rK1n |-> E("RK1", {"K1"}), rK1o |-> E("RK1", {"G"}),
              rK2 |-> E("RK2", {"K2", "K1"}), oS |-> E("RoS", {"G"}), rS |-> E("RS", {"S"}),
              fS_I |-> E("RfSI", {"S"}), fS_rot |-> E("RfSrot", {"S"}), fX_G |-> E("RXG", {"X", "G"}),
              fX_Gend |-> E("RXGend", {"X", "G"}), fX_Glate |-> E("RXGlate", {"X", "G"}),
              fX_K2 |-> E("RXK2", {"X", "K2"}) ]
OccCat   == [ rG |-> E("RG", {"G"}), rS |-> E("RS", {"S"}), oD_i |-> E("OD", {"G"}),
              oD_p |-> E("OD", {"D"}), oA |-> E("OA", {"G", "A"}), oSocc |-> E("OS", {"G"}),
              fXocc |-> E("OX", {"X", "G"}), fXS |-> E("OX", {"X", "S"}), evD |-> E("EvD", {"G"}) ]
Cat == IF World = "chain" THEN ChainCat ELSE OccCat
EntIds   == DOMAIN Cat
Honest   == IF World = "chain" THEN {"rG", "rK1n", "rK1o", "rK2", "oS"} ELSE {"rG", "oD_i", "oD_p", "oA", "evD"}

\* The accord lineage, each bundle counted: B1 seats I at G, B2 recovers I to R, B3 removes I.
Bun == [ B1 |-> [prev |-> NONE, seat |-> "G"],
         B2 |-> [prev |-> "B1", seat |-> "R"],
         B3 |-> [prev |-> "B2", seat |-> NONE] ]
BunIds  == DOMAIN Bun
Bundles == IF World = "chain" THEN BunIds ELSE {}

\* A statement: its kid, its iss, and the bundle it names (or NONE).
Stmts == [kid : Keys, iss : Ids, bun : Bundles \cup {NONE}]

VARIABLES held,   \* the statement groups and bundles the reader holds
          stolen  \* the owner's keys the adversary holds
vars == <<held, stolen>>

(* ---- the reader --------------------------------------------------------------------------- *)
Best(S) == IF "yes" \in S THEN "yes" ELSE IF "wait" \in S THEN "wait" ELSE "no"

HeldRows(H) == {Cat[e].row : e \in H \cap EntIds}
Voices(H, r) == UNION {Cat[e].sigs : e \in {e \in H \cap EntIds : Cat[e].row = r}}
Covers(p, t) == p.at <= t /\ t < p.until   \* half-open: asserted_at <= t < valid_until
Missing(b) == IF b THEN "wait" ELSE IF EagerNo THEN "no" ELSE "wait"
Possessed(H, r) == Row[r].k \in Voices(H, r) \/ NoPossession

\* A held rotation of `pk` to a key other than `pk` and `k`, voiced by its key and by `pk`, naming a
\* held record of `pk`, voiced by `pk`, covering the rival's instant.
Rival(H, pk, k) ==
  \E q \in HeldRows(H) :
    LET c == Row[q] IN
    /\ c.kind = "rec" /\ c.tgt # NONE /\ c.k \notin {pk, k}
    /\ c.k \in Voices(H, q) /\ pk \in Voices(H, q)
    /\ c.tgt \in HeldRows(H) /\ Row[c.tgt].k = pk
    /\ RivalUnchecked \/ (pk \in Voices(H, c.tgt) /\ Covers(Row[c.tgt], c.at))

RECURSIVE Chain(_, _, _, _)
\* (a) and (b): is k a key of i over the held rows, at most d links back?
Chain(H, k, i, d) ==
  IF k = Gen[i] THEN "yes"
  ELSE IF d = 0 THEN "no"
  ELSE Best({ LET c == Row[r] IN
              IF c.tgt = NONE THEN "no"                           \* a first record of another key
              ELSE IF c.tgt \notin HeldRows(H) THEN "wait"        \* the named record
              ELSE LET p == Row[c.tgt] IN
                   IF ~(p.iss = i /\ Covers(p, c.at)) THEN "no"   \* fixed by the named record's bytes
                   ELSE IF p.k \notin Voices(H, c.tgt) THEN Missing(FALSE)   \* its own voice
                   ELSE IF ~Possessed(H, r) THEN Missing(FALSE)              \* the new key's voice
                   ELSE IF p.k \notin Voices(H, r) THEN Missing(FALSE)       \* the predecessor's voice
                   ELSE IF Rival(H, p.k, k) THEN "no"
                   ELSE Chain(H, p.k, i, d - 1)
            : r \in {r \in HeldRows(H) : Row[r].kind = "rec" /\ Row[r].k = k /\ Row[r].iss = i} })

\* The bundle in force: the last held bundle whose predecessors are all held.
RECURSIVE Placed(_, _)
Placed(H, b) == b \in H /\ (Bun[b].prev = NONE \/ Placed(H, Bun[b].prev))
InForce(H) == LET P == {b \in BunIds : Placed(H, b)} IN
              IF P = {} THEN NONE
              ELSE CHOOSE b \in P : \A b2 \in P : Bun[b2].prev # b

\* (c): the statement names a bundle; Waiting until it and its predecessors are held.
Seat(H, s) ==
  IF NoC \/ s.bun = NONE \/ s.iss # "I" THEN "no"
  ELSE IF ~Placed(H, s.bun) THEN "wait"
  ELSE IF Bun[s.bun].seat = s.kid /\ (NoSeatEnd \/ Bun[InForce(H)].seat = s.kid) THEN "yes"
  ELSE "no"

\* (d): an occurrence of i binding k, voiced by a key of i and by k, not evicted, within the guard.
Evicted(H, r) == \E q \in HeldRows(H) :
  Row[q].kind = "ev" /\ Row[q].tgt = r /\ \E v \in Voices(H, q) : Chain(H, v, Row[q].iss, 3) = "yes"
Occurrence(H, k, i) ==
  Best({ IF k \in Machine /\ IdType[i] \in {"user", "accord_holder"} /\ ~NoGuard THEN "no"
         ELSE IF Evicted(H, r) /\ ~NoEvict THEN "no"
         ELSE LET ids == {Chain(H, v, i, 3) : v \in Voices(H, r) \ {k}} IN
              IF "yes" \notin ids THEN Missing(FALSE)              \* the identity's voice
              ELSE IF ~Possessed(H, r) THEN Missing(FALSE)         \* the bound key's voice
              ELSE "yes"
       : r \in {r \in HeldRows(H) : Row[r].kind = "occ" /\ Row[r].k = k /\ Row[r].iss = i} })

Verdict(H, s) == Best({Chain(H, s.kid, s.iss, 3), Seat(H, s), Occurrence(H, s.kid, s.iss)})

\* A seat's binding row, signed by the key the bundle places for the seat, read under that key.
BindingReads(b) == Bun[b].seat = NONE \/ ~OneKeyBinding \/ Bun[b].seat = Gen["I"]

(* ---- the world ------------------------------------------------------------------------------ *)
AdvKeys == AdvOwn \cup stolen

Init == held = {} /\ stolen = {}

Deliver == \E r \in (Honest \cup {"rS"} \cup Bundles) \ held : held' = held \cup {r} /\ UNCHANGED stolen
Forge   == \E e \in EntIds \ (Honest \cup held) : Cat[e].sigs \subseteq AdvKeys /\ held' = held \cup {e}
                                                  /\ UNCHANGED stolen
Steal   == \E k \in Stealable \ stolen : stolen' = stolen \cup {k} /\ UNCHANGED held

Next == Deliver \/ Forge \/ Steal
Spec == Init /\ [][Next]_vars

(* ---- invariants ---------------------------------------------------------------------------- *)
TypeOK == held \subseteq EntIds \cup Bundles /\ stolen \subseteq Stealable

\* A key reads as an identity's only if its owner holds it, or a thief of one of its keys made it.
NoForeignKey ==
  \A s \in Stmts : Verdict(held, s) = "yes" => s.kid \in OwnerKeys[s.iss] \/ stolen \cap OwnerKeys[s.iss] # {}

\* Statements by no key of I live at their row's instant (a stranger's, or a thief's of a key that
\* has ended) never take a Yes away.
LiveAt(k, t) == \E r \in {"RG", "RK1", "RK2"} : Row[r].k = k /\ Covers(Row[r], t)
Inert(H) == {e \in H \cap EntIds : \A k \in Cat[e].sigs : ~LiveAt(k, Row[Cat[e].row].at)}
StrangerMonotone == \A s \in Stmts : Verdict(held \ Inert(held), s) = "yes" => Verdict(held, s) = "yes"

\* Whatever the adversary added, once the owner's and the accord's rows are held no owner key waits.
WaitResolves == \A s \in Stmts :
  s.kid \in OwnerKeys[s.iss] => Verdict(held \cup Honest \cup Bundles, s) # "wait"

\* Once a row binding an owner key is held, its No is fixed by bytes held (a rival, a named record that
\* does not cover, an eviction): more of the owner's and the accord's rows never turn it. A missing voice is Waiting, never this No.
HasRow(H, k, i) == \E r \in HeldRows(H) : Row[r].k = k /\ Row[r].iss = i
NoIsFinal == \A s \in Stmts :
  (s.kid \in OwnerKeys[s.iss] /\ HasRow(held, s.kid, s.iss) /\ Verdict(held, s) = "no")
    => Verdict(held \cup Honest \cup Bundles, s) = "no"

\* A seat by bundle stands only while the bundle in force seats that key.
SeatEnds == \A s \in Stmts :
  (Seat(held, s) = "yes" /\ InForce(held) # NONE) => Bun[InForce(held)].seat = s.kid

\* The key a bundle in force places for a seat reads as the seat's: its binding, and its statements.
PlacedKeyBinds ==
  LET f == InForce(held) IN
  f # NONE /\ Bun[f].seat # NONE =>
    /\ BindingReads(f)
    /\ Verdict(held, [kid |-> Bun[f].seat, iss |-> "I", bun |-> f]) = "yes"

\* Without a theft, I's own chain stands once its records are held, whatever else arrives.
OwnChainStands ==
  (World = "chain" /\ {"rG", "rK1n", "rK1o", "rK2"} \subseteq held /\ stolen = {}) =>
    \A k \in {"G", "K1", "K2"} : Verdict(held, [kid |-> k, iss |-> "I", bun |-> NONE]) = "yes"

\* A machine's key never reads as a person's.
NoMachineAsPerson == \A s \in Stmts :
  (s.kid \in Machine /\ IdType[s.iss] \in {"user", "accord_holder"}) => Verdict(held, s) # "yes"

\* An evicted occurrence's key no longer reads as the identity's.
EvictionEnds == ("evD" \in held /\ "rG" \in held) => Verdict(held, [kid |-> "D", iss |-> "I", bun |-> NONE]) # "yes"

\* Witnesses, each checked to FAIL: the paths are reached.
NotRotatedTwice == Verdict(held, [kid |-> "K2", iss |-> "I", bun |-> NONE]) # "yes"
NotRecovered    == Verdict(held, [kid |-> "R", iss |-> "I", bun |-> "B2"]) # "yes"
NotSeatEnded    == ~(Placed(held, "B3") /\ Verdict(held, [kid |-> "R", iss |-> "I", bun |-> "B2"]) = "no")
NotForked       == ~({"rG", "rK1n", "rK1o", "fX_G"} \subseteq held /\ Verdict(held, [kid |-> "K1", iss |-> "I", bun |-> NONE]) = "no")
NotBoundary     == ~({"rG", "fX_Gend"} \subseteq held /\ Verdict(held, [kid |-> "X", iss |-> "I", bun |-> NONE]) = "no")
NotVoiceWait    == ~({"rG", "rK1o"} \subseteq held /\ "rK1n" \notin held /\ Verdict(held, [kid |-> "K1", iss |-> "I", bun |-> NONE]) = "wait")
NotWaiting      == \A s \in Stmts : Verdict(held, s) # "wait"
NotOccurrence   == Verdict(held, [kid |-> "D", iss |-> "I", bun |-> NONE]) # "yes"
NotEvicted      == ~({"evD", "oD_i", "oD_p", "rG"} \subseteq held)
NotThiefBinds   == Verdict(held, [kid |-> "X", iss |-> "I", bun |-> NONE]) # "yes"
=============================================================================
