------------------------------ MODULE TwoKey ------------------------------
(* Round six, the kernel's agenda item 4: recovery from a stolen key in the uncommitted tier when the
   identity (its roster), not the key, is the unit of standing.

   U's roster holds two old-suite keys, a and b. A thief steals a before the break and rotates it into its
   own kept-suite key t (tRot). U rotates b into its kept-suite key b2 (rotB). Each key's rotation is its
   own race; the thief's rotation of a does not touch b's.
   A roster eviction removes the other line from the identity. It is signed by a kept-suite key of the
   roster (the new-key rule), so only t can sign evT (evicting b's line) and only b2 can sign evB
   (evicting a's line). Two evictions between the same lines are rivals, so the log orders them: the
   first registered stands and the later one does not (an evicted key evicts nothing). The logs are honest
   here; the count rule's log tolerance is KeyStand's.
   An adversary that has broken the old suite after the break can forge rotations of a or b (fRotA, fRotB),
   which race with the honest ones per key; it holds no kept-suite key of the roster unless it is the thief.

   Plants: OldSigEvict (an eviction may be signed by an old-suite roster key, so a forger can evict). *)
EXTENDS Naturals, FiniteSets, Sequences

CONSTANTS ThiefEvicts, OldSigEvict

Rows == {"tRot", "rotB", "fRotA", "fRotB", "evT", "evB", "fEv"}
KeyOf(r) == IF r \in {"tRot", "fRotA"} THEN "a" ELSE IF r \in {"rotB", "fRotB"} THEN "b" ELSE "roster"

VARIABLES broken, log, retired
vars == <<broken, log, retired>>
Init == broken = FALSE /\ log = <<>> /\ retired = FALSE

In(r) == \E i \in 1..Len(log) : log[i] = r
Pos(r) == CHOOSE i \in 1..Len(log) : log[i] = r
Reg(r) == /\ ~retired /\ ~In(r) /\ log' = Append(log, r) /\ UNCHANGED <<broken, retired>>
\* the first registered rotation of a key wins its race
Wins(r) == In(r) /\ \A y \in Rows : (In(y) /\ KeyOf(y) = KeyOf(r) /\ y # r) => Pos(r) < Pos(y)
Line(k) == {r \in Rows : KeyOf(r) = k /\ Wins(r)}
\* the evictions, and who may sign them
CanSign(e) == CASE e = "evT" -> Wins("tRot") \* t is the thief's kept-suite key
              [] e = "evB" -> Wins("rotB")
              [] OTHER -> OldSigEvict /\ broken \* a forged eviction under an old-suite roster key
Evicts(e) == CASE e = "evT" -> "b" [] e = "evB" -> "a" [] OTHER -> "b"
StandsEv(e) == In(e) /\ CanSign(e) /\ \A y \in {"evT", "evB", "fEv"} \ {e} : (In(y) /\ CanSign(y)) => Pos(e) < Pos(y)
Evicted == {Evicts(e) : e \in {x \in {"evT", "evB", "fEv"} : StandsEv(x)}}
\* the identity's keys: the winning rotation of each line not evicted
Keys == UNION {{r} : r \in UNION {Line(k) : k \in {"a", "b"} \ Evicted}}

Next == \/ (Reg("tRot") /\ ~broken)
        \/ Reg("rotB")
        \/ (Reg("fRotA") /\ broken)
        \/ (Reg("fRotB") /\ broken)
        \/ (Reg("evT") /\ ThiefEvicts /\ In("tRot"))
        \/ (Reg("evB") /\ In("rotB"))
        \/ (Reg("fEv") /\ OldSigEvict /\ broken)
        \/ (~broken /\ broken' = TRUE /\ UNCHANGED <<log, retired>>)
        \/ (~retired /\ retired' = TRUE /\ UNCHANGED <<broken, log>>)
Spec == Init /\ [][Next]_vars

\* A passive thief: U's eviction ends the stolen line, and U's identity is its own rotation of b alone.
Inv_PassiveRecovered == (retired /\ ~ThiefEvicts /\ Wins("rotB") /\ StandsEv("evB")) => Keys = {"rotB"}
\* No forger, without a kept-suite roster key, removes U's rotated line.
Inv_NoForgedEviction == retired => ~(Wins("rotB") /\ "b" \in Evicted /\ ~StandsEv("evT"))
\* Witness, required to fail: an active thief that evicts first takes the identity.
W_ActiveThiefWins == ~(retired /\ Keys = {"tRot"} /\ In("rotB"))
=============================================================================
