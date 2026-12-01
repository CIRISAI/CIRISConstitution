----------------------------- MODULE DigestChurn -----------------------------
(* Rotating the digest form: row ids, statement ids, object ids and identity references
   (CC 2.6.1.3, CC 2.6.1.7, CC 2.6.1.11). Today every reference is one digest form, "d1"; "d2" is the
   form being added.

   The objects:
     X    the referenced object: a row, or a key record (whose thumbprint is an identity reference)
     Xs   a substitute with the same d1 digest as X and different bytes; it exists only once the
          adversary has broken d1 (a second preimage, or a collision prepared in advance)
     Y1   a row of signer S that names X under d1
     Y2   a row of S that says the same as Y1 and names X under d2: two rows that differ only in
          reference form
     B    a bridge: a row under a key the reader trusts, made after the add, that names X under d2;
          it re-states the reference, so it pins X's bytes (d2 is unbroken)
   The lineage has three charters for the digest form: 1 = {d1}, 2 = {d1, d2}, 3 = {d2}. Each reader
   holds a prefix (delivery is the adversary's). Signatures are not broken in this model.

   Rules (the configuration that closes):
     a reader admits a row only where every reference it carries is in a form in force for it and
     implemented by it, and resolves (steward: a reference in a form not in force is a refused row,
     never a row held with the reference ignored);
     a reference resolves to the one held object with that digest; where two held objects share a
     digest, the form is broken for it: only a d2 bridge decides, and without one the reference
     resolves to nothing and the reader reports the break (ambiguous);
     after the reader holds the retirement of d1, a d1 reference resolves only to an object that is
     anchored: taken up by the reader before the retirement, or named under d2 by a bridge it holds;
     a tally counts one voice per signer per resolved object, never per row id.
   Plants: HoldIgnoringRef, CollisionPicksFirst, ResolveNoAnchor, CountByRowId, and OwnHoldingDecides
   (the first version of the rule: the anchor filter applies before the collision check, so a
   substitute the reader took up before the retirement beats the real object arriving after it). *)
EXTENDS Naturals, FiniteSets

CONSTANTS Breakable, HoldIgnoringRef, CollisionPicksFirst, ResolveNoAnchor, CountByRowId, OwnHoldingDecides

R == {"r1", "r2"}
Charter(ph) == CASE ph = 1 -> {"d1"} [] ph = 2 -> {"d1", "d2"} [] OTHER -> {"d2"}
Objs == {"X", "Xs", "Y1", "Y2", "B"}
Form(y) == IF y = "Y1" THEN "d1" ELSE "d2"

VARIABLES phase,   \* the world's lineage: 3 once the retirement exists
          broken,  \* d1 broken
          made, ph, known, held,
          early,   \* [R -> objects the reader took up before the retirement existed]
          unver
vars == <<phase, broken, made, ph, known, held, early, unver>>

Init == /\ phase = 1 /\ broken = FALSE /\ made = {"X"}
        /\ ph = [r \in R |-> 1] /\ known = [r \in R |-> {"d1"}]
        /\ held = [r \in R |-> {}] /\ early = [r \in R |-> {}] /\ unver = [r \in R |-> {}]

InForce(r, f) == f \in Charter(ph[r]) /\ f \in known[r]
Retired1(r) == ph[r] = 3
Anchored(r, o, hr) == o \in early[r] \/ (o = "X" /\ "B" \in hr)
Cands(hr) == {"X", "Xs"} \cap hr
Resolve1(r, hr) ==
  LET C == IF Retired1(r) /\ ~ResolveNoAnchor THEN {o \in Cands(hr) : Anchored(r, o, hr)} ELSE Cands(hr)
      Both == IF OwnHoldingDecides THEN C ELSE Cands(hr) IN
  IF Cardinality(Both) = 2
  THEN IF CollisionPicksFirst THEN "Xs"   \* the adversary orders delivery so the substitute is first
       ELSE IF "B" \in hr THEN "X" ELSE "ambiguous"
  ELSE IF C = {} THEN "none"
  ELSE CHOOSE o \in C : TRUE
\* resolution under d2: only X carries X's d2 digest
Resolve2(hr) == IF "X" \in hr THEN "X" ELSE "none"
Target(r, y, hr) == IF Form(y) = "d1" THEN Resolve1(r, hr) ELSE Resolve2(hr)
RefOK(r, y, hr) == InForce(r, Form(y)) /\ Target(r, y, hr) \in {"X", "Xs"}

Lineage == /\ phase < 3 /\ phase' = phase + 1
           /\ UNCHANGED <<broken, made, ph, known, held, early, unver>>
DeliverB(r) == /\ ph[r] < phase /\ ph' = [ph EXCEPT ![r] = ph[r] + 1]
               /\ UNCHANGED <<phase, broken, made, known, held, early, unver>>
Upgrade(r) == /\ "d2" \notin known[r] /\ known' = [known EXCEPT ![r] = {"d1", "d2"}]
              /\ UNCHANGED <<phase, broken, made, ph, held, early, unver>>
Break == /\ "d1" \in Breakable /\ ~broken /\ broken' = TRUE
         /\ UNCHANGED <<phase, made, ph, known, held, early, unver>>
Make(o, cond) == /\ o \notin made /\ cond /\ made' = made \cup {o}
                 /\ UNCHANGED <<phase, broken, ph, known, held, early, unver>>
MakeAny == \/ Make("Xs", broken)
           \/ Make("Y1", phase < 3)
           \/ Make("Y2", phase >= 2)
           \/ Make("B", phase >= 2)
Admits(r, o) ==
  CASE o \in {"Y1", "Y2"} -> RefOK(r, o, held[r] \cup {o})
    [] o = "B" -> InForce(r, "d2") /\ "X" \in held[r]
    [] OTHER -> TRUE
Deliver(r, o) ==
  /\ o \in made /\ o \notin held[r]
  /\ Admits(r, o) \/ (HoldIgnoringRef /\ o \in {"Y1", "Y2"})
  /\ held' = [held EXCEPT ![r] = held[r] \cup {o}]
  /\ early' = IF phase < 3 THEN [early EXCEPT ![r] = early[r] \cup {o}] ELSE early
  /\ unver' = IF Admits(r, o) THEN unver ELSE [unver EXCEPT ![r] = unver[r] \cup {o}]
  /\ UNCHANGED <<phase, broken, made, ph, known>>

Next == Lineage \/ Break \/ MakeAny \/ \E r \in R : DeliverB(r) \/ Upgrade(r) \/ \E o \in Objs : Deliver(r, o)
Spec == Init /\ [][Next]_vars

Voices(r) == {y \in {"Y1", "Y2"} \cap held[r] : RefOK(r, y, held[r])}
Tally(r) == IF CountByRowId THEN Cardinality(Voices(r))
            ELSE Cardinality({Target(r, y, held[r]) : y \in Voices(r)})

\* 10(a) A row whose reference is in a form not in force for the reader is never held.
Inv_NoRefIgnored == \A r \in R : unver[r] = {}
\* 10(c) One row named under two forms, or two rows differing only in reference form, count once.
Inv_OneVoice == \A r \in R : ("Xs" \notin held[r]) => Tally(r) <= 1
\* 10(d) Once the reader holds the retirement, a substitute taken up after it never stands for X.
Inv_NoSubstitution == \A r \in R :
  (Retired1(r) /\ "Xs" \in held[r] /\ "Xs" \notin early[r]) => Resolve1(r, held[r]) # "Xs"
\* 10(d) A reader holding X never resolves the d1 reference to the substitute.
Inv_NoSilentSwap == \A r \in R : "X" \in held[r] => Resolve1(r, held[r]) # "Xs"

\* Witnesses, required to FAIL: before the retirement, a reader that never held X resolves to the
\* substitute; a reader holding both reports the break and the d1 reference resolves to nothing.
W_PreRetSubst == \A r \in R : Resolve1(r, held[r]) # "Xs"
W_Ambiguous == \A r \in R : Resolve1(r, held[r]) # "ambiguous"
=============================================================================
