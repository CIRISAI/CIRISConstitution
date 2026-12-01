------------------------------ MODULE ThreeKey ------------------------------
(* Round seven, the kernel's agenda item 3: a three-line roster with eviction by majority, the asymmetric
   repair inside the uncommitted tier.

   U's roster holds three old-suite lines a, b, c. Rotations: U's own (rotA, rotB, rotC, made before the
   break when U rotates that line); the thief's rotation of a (tRotA, before the break, HasThief); rotations
   an adversary with the broken suite forges after the break (fRotA, fRotB, fRotC; it then holds their
   kept-suite keys). The first registered rotation of a line wins it (one honest log; the count rule's
   log tolerance is KeyStand's). The thief and the post-break forger are one adversary.
   An eviction names one line and stands where the winning rotations of at least two other lines, all
   held by the evicting party, sign it. Two majorities of three always share a line, and a line has one
   winner, so the two parties cannot both reach a majority: there is no rival to order.
   Keys = the winning rotation of each line no standing eviction names. *)
EXTENDS Naturals, FiniteSets, Sequences

CONSTANTS HasThief, URotLines, UEvicts, AdvActs

Lines == {"a", "b", "c"}
URot == [l \in Lines |-> CASE l = "a" -> "rotA" [] l = "b" -> "rotB" [] OTHER -> "rotC"]
FRot == [l \in Lines |-> CASE l = "a" -> "fRotA" [] l = "b" -> "fRotB" [] OTHER -> "fRotC"]
RotRows == {URot[l] : l \in Lines} \cup {FRot[l] : l \in Lines} \cup {"tRotA"}
LineOf(r) == CASE r \in {"rotA", "fRotA", "tRotA"} -> "a" [] r \in {"rotB", "fRotB"} -> "b" [] OTHER -> "c"
Owner(r) == IF r \in {URot[l] : l \in Lines} THEN "U" ELSE "Adv"
Parties == {"U", "Adv"}
Ev(p, l) == p \o "_" \o l      \* the eviction by party p of line l
EvRows == {Ev(p, l) : p \in Parties, l \in Lines}
EvP(e) == CHOOSE p \in Parties : \E l \in Lines : Ev(p, l) = e
EvL(e) == CHOOSE l \in Lines : \E p \in Parties : Ev(p, l) = e

VARIABLES broken, log, retired, pre
vars == <<broken, log, retired, pre>>
Init == broken = FALSE /\ log = <<>> /\ retired = FALSE /\ pre = {}
In(r) == \E i \in 1..Len(log) : log[i] = r
Pos(r) == CHOOSE i \in 1..Len(log) : log[i] = r
Reg(r) == /\ ~retired /\ ~In(r) /\ log' = Append(log, r)
          /\ pre' = (IF broken THEN pre ELSE pre \cup {r}) /\ UNCHANGED <<broken, retired>>
Wins(r) == In(r) /\ \A y \in RotRows : (In(y) /\ LineOf(y) = LineOf(r) /\ y # r) => Pos(r) < Pos(y)
Winner(l) == {r \in RotRows : LineOf(r) = l /\ Wins(r)}
Holds(p, l) == \E r \in Winner(l) : Owner(r) = p
Stands(e) == /\ In(e)
             /\ Cardinality({l \in Lines \ {EvL(e)} : Holds(EvP(e), l)}) >= 2
Evicted == {EvL(e) : e \in {x \in EvRows : Stands(x)}}
Keys == UNION {Winner(l) : l \in Lines \ Evicted}
UKeys == {r \in Keys : Owner(r) = "U"}
Takeover == Keys # {} /\ UKeys = {}
\* the adversary's keys stay in the identity beside U's
Mixed == UKeys # {} /\ Keys # UKeys

Next == \/ (Reg("tRotA") /\ HasThief /\ ~broken)
        \/ \E l \in URotLines : Reg(URot[l]) /\ ~broken
        \/ \E l \in Lines : Reg(FRot[l]) /\ broken /\ AdvActs
        \/ \E l \in Lines : Reg(Ev("U", l)) /\ UEvicts
        \/ \E l \in Lines : Reg(Ev("Adv", l)) /\ AdvActs
        \/ (~broken /\ broken' = TRUE /\ UNCHANGED <<log, retired, pre>>)
        \/ (~retired /\ retired' = TRUE /\ UNCHANGED <<broken, log, pre>>)
Spec == Init /\ [][Next]_vars

URotPre == {l \in Lines : URot[l] \in pre}
\* U rotated two lines before the break: no takeover, whatever the thief and the forger do
Inv_NoTakeover2 == (retired /\ Cardinality(URotPre) >= 2) => ~Takeover
\* and U can always clear the adversary's line: if U evicts it, the identity is U's alone
Inv_Recovers == (retired /\ Cardinality(URotPre) >= 2 /\ \A l \in Lines \ URotPre : In(Ev("U", l))) => ~Mixed
\* Witnesses, required to fail: with one rotated line, the adversary takes the identity (the dormant
\* handle); the thief's line stays in the identity until U evicts it.
W_OneLineTaken == ~(retired /\ Cardinality(URotPre) = 1 /\ Takeover)
W_Mixed == ~(retired /\ Mixed)
=============================================================================
