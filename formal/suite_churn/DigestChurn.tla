----------------------------- MODULE DigestChurn -----------------------------
(* Rotating the digest form: row ids, statement ids, object ids and identity references
   (CC 2.6.1.3, CC 2.6.1.7, CC 2.6.1.11). Today every reference is one digest form, "d1"; "d2" is the
   form being added. Round two: the anchor is the checkpoint the retiring bundle cites, not the reader's
   own holding; a late substitute never nulls an anchored object; the genesis anchor.

   The objects:
     X    the referenced object: a row, a key record (whose thumbprint is an identity reference), or the
          genesis bundle (whose object id is a reader's anchor)
     Xs   a substitute with X's d1 digest and other bytes; it exists only once d1 is broken. Where the
          object is signed, Xs is a full substitute only where its signer's suite is broken too (F5);
          the model gives the adversary both.
     Y1   a row of signer S that names X under d1
     Y2   the same statement naming X under d2: two rows that differ only in reference form
     B    a bridge: a row under a kept suite that names X under d2
   The lineage: phase 1 = {d1}, 2 = {d1, d2} (the add), 3 = {d2} (the retirement). A reader holds a
   prefix; it counts the retirement only once its software implements d2 (the retirement is made under
   the kept form). Signatures under the kept suite are not broken.

   The log. Any object registered while the log is open is in the checkpoint the retiring bundle cites.
   The checkpoint names objects under d2 (CheckpointByD1 plants d1 names: F5). X's owner registers X as
   it makes it, or omits to; the adversary may register Xs once it exists (a break before the
   retirement).

   Rules (the configuration that closes):
     a row whose reference is in a form not in force for the reader, or not implemented, is refused and
     not held (steward);
     after the reader holds the retirement, a d1 reference resolves only among candidates pinned under
     d2: in the checkpoint, named by a bridge it holds, or (for the genesis) the anchor its software ships
     under d2; with no pinned candidate it names nothing; with two, it is ambiguous and the reader
     reports the break;
     before the retirement, a d1 reference resolves to the one held candidate; two held candidates are
     ambiguous;
     a tally counts one voice per signer per resolved object.
   Plants: HoldIgnoringRef, CollisionPicksFirst, ResolveNoAnchor (round one's kill switch: every held
   candidate counts after the retirement), CountByRowId, EarlyHoldAnchors (round one: the reader's own
   holding before it received the retirement anchors), CheckpointByD1 (F5). *)
EXTENDS Naturals, FiniteSets

CONSTANTS Breakable, GenesisPinned, Upgradable,
          HoldIgnoringRef, CollisionPicksFirst, ResolveNoAnchor, CountByRowId, EarlyHoldAnchors, CheckpointByD1

R == {"r1", "r2"}
Charter(p) == CASE p = 1 -> {"d1"} [] p = 2 -> {"d1", "d2"} [] OTHER -> {"d2"}
Objs == {"X", "Xs", "Y1", "Y2", "B"}
Form(y) == IF y = "Y1" THEN "d1" ELSE "d2"

VARIABLES phase, broken, made, reg, cp, ph, known, held, early, unver
vars == <<phase, broken, made, reg, cp, ph, known, held, early, unver>>

Init == /\ phase = 1 /\ broken = FALSE /\ made = {"X"} /\ reg = {} /\ cp = {}
        /\ ph = [r \in R |-> 1] /\ known = [r \in R |-> {"d1"}]
        /\ held = [r \in R |-> {}] /\ early = [r \in R |-> {}] /\ unver = [r \in R |-> {}]

InForce(r, f) == f \in Charter(ph[r]) /\ f \in known[r]
Retired1(r) == ph[r] = 3
\* the checkpoint names objects by d2, so it pins X and never Xs; by d1 it would pin both
InCp(o) == IF CheckpointByD1 THEN (o \in {"X", "Xs"} /\ ({"X", "Xs"} \cap cp) # {}) ELSE o \in cp
Pinned(r, o, hr) == \/ InCp(o)
                    \/ (o = "X" /\ "B" \in hr)
                    \/ (o = "X" /\ GenesisPinned /\ "d2" \in known[r])
                    \/ (EarlyHoldAnchors /\ o \in early[r])
Cands(hr) == {"X", "Xs"} \cap hr
Resolve1(r, hr) ==
  LET C == IF Retired1(r) /\ ~ResolveNoAnchor THEN {o \in Cands(hr) : Pinned(r, o, hr)} ELSE Cands(hr) IN
  IF C = {} THEN "none"
  ELSE IF Cardinality(C) = 1 THEN CHOOSE o \in C : TRUE
  ELSE IF CollisionPicksFirst THEN "Xs"   \* the adversary orders delivery so the substitute is first
  ELSE "ambiguous"
Resolve2(hr) == IF "X" \in hr THEN "X" ELSE "none"
Target(r, y, hr) == IF Form(y) = "d1" THEN Resolve1(r, hr) ELSE Resolve2(hr)
RefOK(r, y, hr) == InForce(r, Form(y)) /\ Target(r, y, hr) \in {"X", "Xs"}

Lineage == /\ phase < 3 /\ phase' = phase + 1
           /\ cp' = IF phase = 2 THEN reg ELSE cp
           /\ UNCHANGED <<broken, made, reg, ph, known, held, early, unver>>
DeliverB(r) == /\ ph[r] < phase /\ (ph[r] = 2 => "d2" \in known[r])
               /\ ph' = [ph EXCEPT ![r] = ph[r] + 1]
               /\ UNCHANGED <<phase, broken, made, reg, cp, known, held, early, unver>>
Upgrade(r) == /\ r \in Upgradable /\ "d2" \notin known[r] /\ known' = [known EXCEPT ![r] = {"d1", "d2"}]
              /\ UNCHANGED <<phase, broken, made, reg, cp, ph, held, early, unver>>
Break == /\ "d1" \in Breakable /\ ~broken /\ broken' = TRUE
         /\ UNCHANGED <<phase, made, reg, cp, ph, known, held, early, unver>>
Make(o, cond) == /\ o \notin made /\ cond /\ made' = made \cup {o}
                 /\ UNCHANGED <<phase, broken, reg, cp, ph, known, held, early, unver>>
MakeAny == \/ Make("Xs", broken)
           \/ Make("Y1", phase < 3)
           \/ Make("Y2", phase >= 2)
           \/ Make("B", phase >= 2)
\* registration while the log is open: X by its owner, Xs by the adversary
Register(o) == /\ o \in made \cap {"X", "Xs"} /\ o \notin reg /\ phase <= 2 /\ reg' = reg \cup {o}
               /\ UNCHANGED <<phase, broken, made, cp, ph, known, held, early, unver>>
Admits(r, o) ==
  CASE o \in {"Y1", "Y2"} -> RefOK(r, o, held[r] \cup {o})
    [] o = "B" -> InForce(r, "d2") /\ "X" \in held[r]
    [] OTHER -> TRUE
Deliver(r, o) ==
  /\ o \in made /\ o \notin held[r]
  /\ Admits(r, o) \/ (HoldIgnoringRef /\ o \in {"Y1", "Y2"})
  /\ held' = [held EXCEPT ![r] = held[r] \cup {o}]
  /\ early' = IF ph[r] < 3 THEN [early EXCEPT ![r] = early[r] \cup {o}] ELSE early
  /\ unver' = IF Admits(r, o) THEN unver ELSE [unver EXCEPT ![r] = unver[r] \cup {o}]
  /\ UNCHANGED <<phase, broken, made, reg, cp, ph, known>>

Next == Lineage \/ Break \/ MakeAny \/ (\E o \in Objs : Register(o))
        \/ \E r \in R : DeliverB(r) \/ Upgrade(r) \/ \E o \in Objs : Deliver(r, o)
Spec == Init /\ [][Next]_vars

Voices(r) == {y \in {"Y1", "Y2"} \cap held[r] : RefOK(r, y, held[r])}
Tally(r) == IF CountByRowId THEN Cardinality(Voices(r))
            ELSE Cardinality({Target(r, y, held[r]) : y \in Voices(r)})
XsMadeAfterRet == "Xs" \in made /\ "Xs" \notin reg   \* Xs never entered the checkpoint

\* 10(a) A row whose reference is in a form not in force for the reader is never held.
Inv_NoRefIgnored == \A r \in R : unver[r] = {}
\* 10(c) Two rows that differ only in reference form count once.
Inv_OneVoice == \A r \in R : ("Xs" \notin held[r]) => Tally(r) <= 1
\* 10(d), F5. Once the reader holds the retirement, a substitute that never entered the checkpoint
\* never stands for X.
Inv_NoSubstitution == \A r \in R : (Retired1(r) /\ "Xs" \in held[r] /\ XsMadeAfterRet) => Resolve1(r, held[r]) # "Xs"
\* 10(d) (as stated in round one) A reader holding X never resolves the d1 reference to the substitute.
Inv_NoSilentSwap == \A r \in R : "X" \in held[r] => Resolve1(r, held[r]) # "Xs"
\* F6. An object pinned in the checkpoint stays resolvable whatever substitute arrives after the
\* retirement.
Inv_AnchoredLive == \A r \in R : (Retired1(r) /\ "X" \in held[r] /\ "X" \in cp /\ XsMadeAfterRet)
                                   => Resolve1(r, held[r]) = "X"

\* 10(d) What closes in place of round one's statement: where X entered the checkpoint, a reader holding
\* X never resolves to the substitute.
Inv_NoSwapIfRegistered == \A r \in R : ("X" \in held[r] /\ "X" \in reg) => Resolve1(r, held[r]) # "Xs"
\* The genesis anchor: software that ships the genesis's d2 id resolves the genesis after the
\* retirement whatever substitute arrives and whether or not the genesis was registered.
Inv_GenesisLive == \A r \in R : (GenesisPinned /\ Retired1(r) /\ "X" \in held[r] /\ XsMadeAfterRet)
                                  => Resolve1(r, held[r]) = "X"

\* Witnesses, each required to fail: before the retirement a reader that never held X resolves to the
\* substitute; a reader holding both reports the break; an unregistered X loses its d1 name after the
\* retirement.
W_PreRetSubst == \A r \in R : Resolve1(r, held[r]) # "Xs"
W_Ambiguous == \A r \in R : Resolve1(r, held[r]) # "ambiguous"
W_UnregisteredLost == \A r \in R : ~(Retired1(r) /\ "X" \in held[r] /\ "X" \notin cp /\ Resolve1(r, held[r]) = "none")
=============================================================================
