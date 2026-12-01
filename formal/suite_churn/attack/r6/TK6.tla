------------------------------ MODULE TK6 ------------------------------
(* ROUND 6 (kernel). The lane's TwoKey with the three things it left out.
   Lines a and b of U's roster. Rows (a row's log position is its place in one honest log; the logs' count rule
   is KS6's and is not repeated here):
     tRot  the thief's rotation of a (the thief stole a, registers before the break)     [HasThief]
     rotA  U's own rotation of a                                                          [URotA]
     rotB  U's rotation of b (always there)
     fRotA, fRotB  rotations an adversary with the broken suite forges after the break (it holds their kept keys)
   Evictions, each signed by the kept-suite key of the rotation that wins its line, naming the other line:
     evT (thief, key of tRot) evicts b      evB (U, key of rotB) evicts a
     fEvA (adversary, key of fRotA) evicts b   fEvB (adversary, key of fRotB) evicts a
   The first registered rotation of a key wins its line. An eviction is valid when its signer's rotation wins.
   Standing of an eviction, by Mode:
     "first"   valid, and no valid rival registered before it (the lane's rule 19)
     "annul"   valid, and no valid rival at all before the cut: rivals void each other and the roster stays whole
     "annulW"  as "annul", and it is also at least W ticks (checkpoints) old at the cut
   Keys = the winning rotation of each line no standing eviction names. Takeover = Keys nonempty, none of them U's. *)
EXTENDS Naturals, FiniteSets, Sequences
CONSTANTS HasThief, ThiefEvicts, URotA, UEvicts, Mode, W, MaxTick, AdvEvicts, UPre

Rows == {"tRot", "rotA", "rotB", "fRotA", "fRotB", "evT", "evB", "fEvA", "fEvB"}
RotRows == {"tRot", "rotA", "rotB", "fRotA", "fRotB"}
EvRows == {"evT", "evB", "fEvA", "fEvB"}
Line(r) == IF r \in {"tRot", "rotA", "fRotA"} THEN "a" ELSE "b"
Signer(e) == CASE e = "evT" -> "tRot" [] e = "evB" -> "rotB" [] e = "fEvA" -> "fRotA" [] OTHER -> "fRotB"
Evicts(e) == CASE e = "evT" -> "b" [] e = "fEvA" -> "b" [] OTHER -> "a"
UHonest == {"rotA", "rotB", "evB"}

VARIABLES broken, log, retired, pre
vars == <<broken, log, retired, pre>>
Init == broken = FALSE /\ log = <<>> /\ retired = FALSE /\ pre = {}
In(r) == \E i \in 1..Len(log) : log[i] = r
Pos(r) == CHOOSE i \in 1..Len(log) : log[i] = r
Ticks == Cardinality({i \in 1..Len(log) : log[i] = "tick"})
Reg(r) == /\ ~retired /\ ~In(r) /\ log' = Append(log, r) /\ retired' = retired
          /\ pre' = IF broken THEN pre ELSE pre \cup {r}
          /\ UNCHANGED broken
Wins(r) == In(r) /\ \A y \in RotRows : (In(y) /\ Line(y) = Line(r) /\ y # r) => Pos(r) < Pos(y)
Valid(e) == In(e) /\ Wins(Signer(e))
Rivals(e) == {y \in EvRows \ {e} : Valid(y) /\ Evicts(y) # Evicts(e)}
Age(e) == Cardinality({i \in Pos(e)..Len(log) : log[i] = "tick"})
Stands(e) == /\ Valid(e)
             /\ CASE Mode = "first" -> \A y \in Rivals(e) : Pos(e) < Pos(y)
                  [] Mode = "annul" -> Rivals(e) = {}
                  [] OTHER -> Rivals(e) = {} /\ Age(e) >= W
Evicted == {Evicts(e) : e \in {x \in EvRows : Stands(x)}}
Keys == {r \in RotRows : Wins(r) /\ Line(r) \notin Evicted}
Takeover == Keys # {} /\ Keys \cap UHonest = {}

Next == \/ (Reg("tRot") /\ HasThief /\ ~broken)
        \/ (Reg("rotA") /\ URotA /\ (~UPre \/ ~broken))
        \/ (Reg("rotB") /\ (~UPre \/ ~broken))
        \/ (Reg("fRotA") /\ broken /\ AdvEvicts) \/ (Reg("fRotB") /\ broken /\ AdvEvicts)
        \/ (Reg("evT") /\ ThiefEvicts /\ In("tRot"))
        \/ (Reg("evB") /\ UEvicts /\ In("rotB"))
        \/ ((Reg("fEvA") \/ Reg("fEvB")) /\ AdvEvicts /\ broken)
        \/ (~retired /\ Ticks < MaxTick /\ log' = Append(log, "tick") /\ UNCHANGED <<broken, retired, pre>>)
        \/ (~broken /\ broken' = TRUE /\ UNCHANGED <<log, retired, pre>>)
        \/ (~retired /\ retired' = TRUE /\ UNCHANGED <<broken, log, pre>>)
Spec == Init /\ [][Next]_vars

\* U rotated b before the break: nothing but U's own acts takes the identity
Inv_NoTakeoverU == (retired /\ "rotB" \in pre) => ~Takeover
\* U rotated both lines before the break (no thief): nothing takes the identity
Inv_NoTakeoverBoth == (retired /\ "rotB" \in pre /\ "rotA" \in pre) => ~Takeover
\* the same, for a U that also registered its eviction of a before the break
Inv_NoTakeoverUEv == (retired /\ "rotB" \in pre /\ "evB" \in pre) => ~Takeover
\* the same, for a U that registered its eviction at any time before the retirement
Inv_NoTakeoverAnyEv == (retired /\ "rotB" \in pre /\ In("evB")) => ~Takeover
\* takeover needs a U that never registered an eviction and a notice period it let pass
Inv_Notice == (retired /\ "rotB" \in pre /\ Takeover) => (~In("evB") /\ \E e \in EvRows : Stands(e) /\ Age(e) >= W)
\* passive thief: U's eviction recovers
Inv_Recovered == (retired /\ "rotB" \in pre /\ In("evB") /\ ~In("evT")) => Keys = {"rotB"}
\* the thief's line is still in the identity as a roster key (contested)
W_Recoverable == ~(retired /\ Keys = {"rotB"} /\ In("tRot"))
\* witness, required to fail: both lines evict, nothing stands, the roster stays contested (denied recovery, no takeover)
W_Contested == ~(retired /\ In("evB") /\ In("evT") /\ Keys = {"tRot", "rotB"})
W_Takeover == ~(retired /\ Takeover /\ In("rotB"))
=============================================================================
