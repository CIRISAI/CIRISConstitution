------------------------------ MODULE Tomb ------------------------------
(* ROUND 6 (kernel). Sentence 20 (removals) and the grants beside it, after the suite retires.
   One honest issuer U1 (key u10 under the old suite, rotates to u11 under a kept suite), one adversary that
   holds the old suite's forgery after the break. One log; the reader holds every row that exists (the most
   delivery a removal could ask for) and decides at the retirement, which freezes the log.
     g     U1's grant, old suite, before the break          w    U1's removal of g under u10 (old), before the break
     rot1  U1's rotation u10 -> u11 (standing: first in the log, as KS6 closes it)
     reA   U1's re-attestation of g under u11               wN   U1's removal of g under u11 (kept suite)
     fw    a removal of g forged under u10, after the break   fg   a grant forged in U1's name under u10, after the break
   Owners register their own honest rows or omit to; the adversary registers its forged rows any time before the
   retirement (the break window), so a forged row can be in the checkpoint like an honest one.
   Rules:  GrantRule "anchored" (sentence 21: a retired-suite row counts where the checkpoint holds it)
                     "reattest" (a grant counts after the retirement only if re-attested under a kept suite)
           RemRule   "failclosed" (round two: any retired-suite removal ends its grant, anchored or not)
                     "s20a" (sentence 20: a removal under the old suite counts only if anchored; one under the grantor's kept-suite key counts)
                     "s20b" (sentence 20 read literally: a grant never re-attested cannot be removed after the break) *)
EXTENDS Naturals, FiniteSets
CONSTANTS GrantRule, RemRule
Rows == {"g", "w", "rot1", "reA", "wN", "fw", "fg"}
VARIABLES broken, made, reg, retired
vars == <<broken, made, reg, retired>>
Init == broken = FALSE /\ made = {} /\ reg = {} /\ retired = FALSE
Mk(id, cond, doreg) == /\ id \notin made /\ cond /\ made' = made \cup {id}
                       /\ reg' = IF doreg /\ ~retired THEN reg \cup {id} ELSE reg
                       /\ UNCHANGED <<broken, retired>>
Next == \/ Mk("g", ~broken, TRUE) \/ Mk("g", ~broken, FALSE)
        \/ Mk("w", ~broken /\ "g" \in made /\ "reA" \notin made, TRUE) \/ Mk("w", ~broken /\ "g" \in made /\ "reA" \notin made, FALSE)
        \/ Mk("rot1", ~broken, TRUE)
        \/ Mk("reA", "rot1" \in made /\ "g" \in made /\ "w" \notin made /\ "wN" \notin made, FALSE)
        \/ Mk("wN", "rot1" \in made /\ "g" \in made, FALSE)
        \/ Mk("fw", broken /\ "g" \in made, TRUE) \/ Mk("fw", broken /\ "g" \in made, FALSE)
        \/ Mk("fg", broken, TRUE) \/ Mk("fg", broken, FALSE)
        \/ (~broken /\ broken' = TRUE /\ UNCHANGED <<made, reg, retired>>)
        \/ (~retired /\ retired' = TRUE /\ UNCHANGED <<broken, made, reg>>)
Spec == Init /\ [][Next]_vars

Anch(x) == x \in reg
\* a grant of U1's in force at the reader
GrantStands(x) ==
  CASE x = "g" -> /\ x \in made
                  /\ IF GrantRule = "anchored" THEN Anch("g") \/ "reA" \in made ELSE "reA" \in made
    [] OTHER -> /\ "fg" \in made /\ IF GrantRule = "anchored" THEN Anch("fg") ELSE FALSE
RemEnds(x) ==
  CASE x = "w"  -> "w" \in made /\ IF RemRule = "failclosed" THEN TRUE ELSE Anch("w")
    [] x = "fw" -> "fw" \in made /\ IF RemRule = "failclosed" THEN TRUE ELSE Anch("fw")
    [] x = "wN" -> "wN" \in made /\ ("rot1" \in made) /\ IF RemRule = "s20b" THEN "reA" \in made ELSE TRUE
InForce == GrantStands("g") /\ ~RemEnds("w") /\ ~RemEnds("fw") /\ ~RemEnds("wN")
Inv_NoRevival == retired => (("w" \in made \/ "wN" \in made) => ~InForce)
Inv_NoForgedGrant == retired => ~GrantStands("fg")
Inv_NoForgedKill == retired => (("reA" \in made /\ "w" \notin made /\ "wN" \notin made) => InForce)
Inv_Withdrawable == retired => ("wN" \in made => ~InForce)
W_DormantGrantDies == ~(retired /\ "g" \in made /\ "rot1" \notin made /\ ~GrantStands("g"))
=============================================================================
