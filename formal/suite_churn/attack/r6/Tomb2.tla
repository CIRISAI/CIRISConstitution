------------------------------ MODULE Tomb2 ------------------------------
(* ROUND 6 (kernel). Tomb.tla with the log as an order, to test the repair the Tomb runs point to:
     grant: counts after the retirement only if re-attested under a kept suite (reA);
     old-suite removal: ends the grant only where it precedes the re-attestation in the log (or no reA is in the log);
     kept-suite removal (wN): ends any re-attested grant.
   Rows as in Tomb. The log is a sequence; `pre` holds the rows registered before the break. *)
EXTENDS Naturals, FiniteSets, Sequences
CONSTANTS RemRule        \* "precedes" | "anchored" (an old-suite removal counts if it is in the log at all)
VARIABLES broken, made, log, retired, pre
vars == <<broken, made, log, retired, pre>>
Init == broken = FALSE /\ made = {} /\ log = <<>> /\ retired = FALSE /\ pre = {}
In(r) == \E i \in 1..Len(log) : log[i] = r
Pos(r) == CHOOSE i \in 1..Len(log) : log[i] = r
Mk(id, cond, doreg) == /\ id \notin made /\ cond /\ made' = made \cup {id}
                       /\ IF doreg /\ ~retired THEN log' = Append(log, id) /\ pre' = IF broken THEN pre ELSE pre \cup {id}
                          ELSE UNCHANGED <<log, pre>>
                       /\ UNCHANGED <<broken, retired>>
Next == \/ Mk("g", ~broken, TRUE) \/ Mk("g", ~broken, FALSE)
        \/ Mk("w", ~broken /\ "g" \in made /\ "reA" \notin made, TRUE) \/ Mk("w", ~broken /\ "g" \in made /\ "reA" \notin made, FALSE)
        \/ Mk("rot1", ~broken, TRUE)
        \/ Mk("reA", "rot1" \in made /\ "g" \in made /\ "w" \notin made /\ "wN" \notin made, TRUE)
        \/ Mk("reA", "rot1" \in made /\ "g" \in made /\ "w" \notin made /\ "wN" \notin made, FALSE)
        \/ Mk("wN", "rot1" \in made /\ "g" \in made, FALSE)
        \/ Mk("fw", broken /\ "g" \in made, TRUE) \/ Mk("fw", broken /\ "g" \in made, FALSE)
        \/ Mk("fg", broken, TRUE) \/ Mk("fg", broken, FALSE)
        \/ (~broken /\ broken' = TRUE /\ UNCHANGED <<made, log, retired, pre>>)
        \/ (~retired /\ retired' = TRUE /\ UNCHANGED <<broken, made, log, pre>>)
Spec == Init /\ [][Next]_vars
OldRem(x) == In(x) /\ (IF RemRule = "precedes" THEN (~In("reA") \/ Pos(x) < Pos("reA")) ELSE TRUE)
RemEnds == OldRem("w") \/ OldRem("fw") \/ ("wN" \in made /\ "rot1" \in made)
GrantStands == "g" \in made /\ "reA" \in made
InForce == GrantStands /\ ~RemEnds
Inv_NoRevival == retired => (("w" \in made \/ "wN" \in made) => ~InForce)

Inv_NoForgedKillReg == retired => (("reA" \in pre /\ "wN" \notin made) => InForce)
Inv_NoForgedKillAny == retired => (("reA" \in made /\ "w" \notin made /\ "wN" \notin made) => InForce)
Inv_Withdrawable == retired => ("wN" \in made => ~InForce)
=============================================================================
