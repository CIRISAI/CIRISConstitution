------------------------------ MODULE KeyCommit ------------------------------
(* Round 3 (kernel team): the successor commitment, with the binding the lane's question 1 asks about.
   KeyStand's Rule="commit" is vacuous: CommitStands(id) = id in Reveals, and Reveals is the honest rows, so
   Successor subseteq Reveals holds by definition. Here a record carries what it commits to and the adversary
   may forge records and rows with whatever the broken suites let it sign.

   Records (name: key, committed successor):
     R0: k0 -> R1     R1: k1 -> R2 (or none, when NoRecommit)     R2: k2 -> none
     A0: k0 -> X      A1: k1 -> X      X: x -> none        (A0, A1 are the adversary's records for the honest keys)
   k0 is in the retired suite (broken at brk >= 1); k1 is in the kept suite, broken at brk >= 2 (the next retirement).
   Opens(r, t): the row from r to t reveals what r committed to.
     Pin: r commits to the successor RECORD (hash over key and its own commitment); else to the successor KEY.
     none-committed: any row signed by the key stands (the log race, abstracted as stands).
     Digest break: a second preimage lets the adversary open a commitment with a record of its own key x
     (DigA alone; Composite needs DigA and DigB).
   Bind = "bound": the identity is the whole record (key and commitment). Bind = "keyonly": the identity is the
   key; the commitment read is the first registered record of that key.
   Honest enrolls R0 at any time (Late: after the break). A row needs the signature of its from-key; a record
   needs its key's signature.
*)
EXTENDS Naturals, Sequences, FiniteSets
CONSTANTS Bind, Pin, NoRecommit, Composite, Late, DigOn, AllowB

Recs == {"R0","R1","R2","A0","A1","X"}
Key(r) == CASE r \in {"R0","A0"} -> "k0" [] r \in {"R1","A1"} -> "k1" [] r = "R2" -> "k2" [] OTHER -> "x"
Nxt(r) == CASE r = "R0" -> "R1" [] r = "R1" -> IF NoRecommit THEN "none" ELSE "R2"
            [] r \in {"A0","A1"} -> "X" [] OTHER -> "none"
Honest == {"R0","R1","R2"}

VARIABLES brk, digA, digB, regseq, rows, rot1, rot2
vars == <<brk, digA, digB, regseq, rows, rot1, rot2>>
Can(k) == k = "x" \/ (k = "k0" /\ brk >= 1) \/ (k = "k1" /\ brk >= 2)
InSeq(r) == \E i \in 1..Len(regseq) : regseq[i] = r
Registered == {r \in Recs : InSeq(r)}

Init == brk = 0 /\ digA = FALSE /\ digB = FALSE /\ regseq = <<>> /\ rows = {} /\ rot1 = FALSE /\ rot2 = FALSE

Enroll == /\ ~InSeq("R0") /\ (Late \/ brk = 0)
          /\ regseq' = Append(regseq, "R0") /\ UNCHANGED <<brk, digA, digB, rows, rot1, rot2>>
HonestRot1 == /\ InSeq("R0") /\ ~rot1 /\ rot1' = TRUE /\ rows' = rows \cup {<<"R0","R1">>}
              /\ regseq' = IF InSeq("R1") THEN regseq ELSE Append(regseq, "R1")
              /\ UNCHANGED <<brk, digA, digB, rot2>>
HonestRot2 == /\ rot1 /\ ~rot2 /\ Nxt("R1") = "R2" /\ rot2' = TRUE /\ rows' = rows \cup {<<"R1","R2">>}
              /\ regseq' = IF InSeq("R2") THEN regseq ELSE Append(regseq, "R2")
              /\ UNCHANGED <<brk, digA, digB, rot1>>
BreakSig == brk < 2 /\ brk' = brk + 1 /\ UNCHANGED <<digA, digB, regseq, rows, rot1, rot2>>
BreakDig == DigOn /\ ~digA /\ digA' = TRUE /\ UNCHANGED <<brk, digB, regseq, rows, rot1, rot2>>
BreakDigB == DigOn /\ AllowB /\ ~digB /\ digB' = TRUE /\ UNCHANGED <<brk, digA, regseq, rows, rot1, rot2>>
AdvReg(r) == /\ r \notin Honest /\ ~InSeq(r) /\ Can(Key(r))
             /\ regseq' = Append(regseq, r) /\ UNCHANGED <<brk, digA, digB, rows, rot1, rot2>>
Next == Enroll \/ HonestRot1 \/ HonestRot2 \/ BreakSig \/ BreakDig \/ BreakDigB
        \/ \E r \in Recs : AdvReg(r)
Spec == Init /\ [][Next]_vars

DigBreak == IF Composite THEN digA /\ digB ELSE digA
Opens(r, t) == IF Nxt(r) = "none" THEN TRUE
               ELSE \/ IF Pin THEN t = Nxt(r) ELSE Key(t) = Key(Nxt(r))
                    \/ (DigBreak /\ Key(t) = "x")
FirstOf(k) == LET S == {i \in 1..Len(regseq) : Key(regseq[i]) = k} IN
              IF S = {} THEN "none" ELSE regseq[CHOOSE i \in S : \A j \in S : i <= j]
Resolve(f) == IF Bind = "bound" THEN f ELSE FirstOf(Key(f))
\* the successors the reader finds for the honest person, read at generation 0 (U0) and 1 (U1)
\* standing is monotone in the rows, so the adversary is given every row it can sign
AllRows == rows \cup {p \in Recs \X Recs : Can(Key(p[1])) /\ (Can(Key(p[2])) \/ p[2] \in Registered)}
Succ0 == {t \in Recs : \E f \in Recs : <<f,t>> \in AllRows /\ (IF Bind = "bound" THEN f = "R0" ELSE Key(f) = "k0")
                         /\ Resolve(f) # "none" /\ Opens(Resolve(f), t) /\ t \in Registered \cup {"X"}}
Succ1 == {t \in Recs : \E f \in Recs : <<f,t>> \in AllRows /\ (IF Bind = "bound" THEN f = "R1" ELSE Key(f) = "k1")
                         /\ Resolve(f) # "none" /\ Opens(Resolve(f), t) /\ t \in Registered \cup {"X"}}
Inv_NoTakeover0 == InSeq("R0") => Succ0 \subseteq {"R1"}
Inv_NoTakeover1 == InSeq("R1") => Succ1 \subseteq {"R2"}
Inv_Kept0 == rot1 => Succ0 = {"R1"}
=============================================================================
