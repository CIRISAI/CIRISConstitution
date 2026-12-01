------------------------------ MODULE KexChurn ------------------------------
(* Rotating the key-exchange suite (CC 3.3.2 wrap_algorithm, CC 3.3.6.1 encryption keys on an
   occurrence, CC 5.1 one construction one identifier, CC 5.2 fail-secure exclusion).

   A proposal: the charter names the key-exchange suites in force, as it names the signature suites.
   The lineage passes through three charters: 1 = {old}, 2 = {old, new} (the add), 3 = {new} (the
   retirement). Each party holds some prefix of that lineage (delivery is the adversary's).

   A recipient Q publishes occurrence o0 carrying an old-suite key. After Q holds the add and its
   software implements the new suite, it publishes o1 carrying a new-suite key; o1 supersedes o0.
   A writer W wraps content c1 or c2 to Q's latest occurrence that W holds. The adversary may withhold
   o1 from W and replay o0. The signature on an occurrence is not broken in this model.

   Rules (switches TRUE where the configuration closes):
     a wrap is made only under a suite in force for the writer and implemented by it, to the newest
     occurrence it holds; where that occurrence carries no key of such a suite, Q gets no wrap
     (fail-secure exclusion); a party holds a wrap only under a suite in force for it and implemented
     by it; a link handshake settles on a suite in force for both ends.
   The adversary breaks schemes in Breakable at any moment; a wrap under a suite is readable once every
   scheme of the suite is broken, whenever the wrap was made. Nothing recalls a wrap.

   Plants: FallbackOld (wrap under the old suite where Q has no in-force key), IgnoreCharter (wrap under
   any suite the occurrence carries), PreferOld (wrap under old though o1 is held), HoldUnknownWrap (Q
   holds a wrap under a suite not in force for it), NegotiateAny (a link settles on any suite both
   implement). *)
EXTENDS Naturals, FiniteSets

CONSTANTS OldSch, NewSch, Breakable, FallbackOld, IgnoreCharter, PreferOld, HoldUnknownWrap, NegotiateAny

Sch(a) == IF a = "old" THEN OldSch ELSE NewSch
Charter(ph) == CASE ph = 1 -> {"old"} [] ph = 2 -> {"old", "new"} [] OTHER -> {"new"}
OccAlg(o) == IF o = "o0" THEN "old" ELSE "new"

VARIABLES phase, broken, occ, wph, wocc, wknown, qph, qknown, wraps, qheld, links, unver
vars == <<phase, broken, occ, wph, wocc, wknown, qph, qknown, wraps, qheld, links, unver>>

Init == /\ phase = 1 /\ broken = {} /\ occ = {"o0"} /\ wph = 1 /\ wocc = {} /\ wknown = {"old"}
        /\ qph = 1 /\ qknown = {"old"} /\ wraps = {} /\ qheld = {} /\ links = {} /\ unver = {}

Lineage == /\ phase < 3 /\ phase' = phase + 1
           /\ UNCHANGED <<broken, occ, wph, wocc, wknown, qph, qknown, wraps, qheld, links, unver>>
DeliverW == /\ wph < phase /\ wph' = wph + 1
            /\ UNCHANGED <<phase, broken, occ, wocc, wknown, qph, qknown, wraps, qheld, links, unver>>
DeliverQ == /\ qph < phase /\ qph' = qph + 1
            /\ UNCHANGED <<phase, broken, occ, wph, wocc, wknown, qknown, wraps, qheld, links, unver>>
UpgradeW == /\ wknown' = {"old", "new"}
            /\ UNCHANGED <<phase, broken, occ, wph, wocc, qph, qknown, wraps, qheld, links, unver>>
UpgradeQ == /\ qknown' = {"old", "new"}
            /\ UNCHANGED <<phase, broken, occ, wph, wocc, wknown, qph, wraps, qheld, links, unver>>
\* Q publishes its new-suite key once it holds the add and implements the suite
PublishNew == /\ "o1" \notin occ /\ "new" \in Charter(qph) /\ "new" \in qknown
              /\ occ' = occ \cup {"o1"}
              /\ UNCHANGED <<phase, broken, wph, wocc, wknown, qph, qknown, wraps, qheld, links, unver>>
\* the adversary delivers (or replays) any occurrence to W, and may withhold o1 for ever
DeliverOcc == \E o \in occ \ wocc : /\ wocc' = wocc \cup {o}
              /\ UNCHANGED <<phase, broken, occ, wph, wknown, qph, qknown, wraps, qheld, links, unver>>
Break == \E s \in Breakable \ broken : /\ broken' = broken \cup {s}
           /\ UNCHANGED <<phase, occ, wph, wocc, wknown, qph, qknown, wraps, qheld, links, unver>>

InForceW(a) == a \in Charter(wph) /\ a \in wknown
Target == IF "o1" \in wocc THEN "o1" ELSE "o0"
\* W wraps content c to Q: the suite of the newest occurrence it holds, if in force for W
Wrap(c) ==
  /\ wocc # {}
  /\ LET a == CASE PreferOld /\ "o0" \in wocc -> "old"
                [] OTHER -> OccAlg(Target) IN
     /\ InForceW(a) \/ IgnoreCharter \/ (FallbackOld /\ a = "old")
     /\ a \in wknown
     /\ wraps' = wraps \cup {[c |-> c, alg |-> a, wph |-> wph, heldNew |-> "o1" \in wocc /\ InForceW("new")]}
  /\ UNCHANGED <<phase, broken, occ, wph, wocc, wknown, qph, qknown, qheld, links, unver>>
\* Q takes up a wrap: only under a suite in force for it and implemented by it
QTake == \E w \in wraps \ qheld :
  LET ok == w.alg \in Charter(qph) /\ w.alg \in qknown IN
  /\ ok \/ HoldUnknownWrap
  /\ qheld' = qheld \cup {w}
  /\ unver' = IF ok THEN unver ELSE unver \cup {w}
  /\ UNCHANGED <<phase, broken, occ, wph, wocc, wknown, qph, qknown, wraps, links>>
\* a link: the adversary strips the offer to any one suite; both ends must accept it
Link == \E a \in {"old", "new"} :
  /\ IF NegotiateAny THEN a \in wknown /\ a \in qknown
     ELSE InForceW(a) /\ a \in Charter(qph) /\ a \in qknown
  /\ links' = links \cup {[alg |-> a, wph |-> wph, qph |-> qph]}
  /\ UNCHANGED <<phase, broken, occ, wph, wocc, wknown, qph, qknown, wraps, qheld, unver>>

Next == Lineage \/ DeliverW \/ DeliverQ \/ UpgradeW \/ UpgradeQ \/ PublishNew \/ DeliverOcc \/ Break
        \/ \E c \in {"c1", "c2"} : Wrap(c) \/ QTake \/ Link
Spec == Init /\ [][Next]_vars

Readable(w) == Sch(w.alg) \subseteq broken
ContentRead(c) == \E w \in wraps : w.c = c /\ Readable(w)

\* 8. No honest wrap to a retired suite once the writer holds the retiring bundle.
Inv_NoWrapToRetired == \A w \in wraps : w.wph = 3 => w.alg # "old"
\* 8. No downgrade: a writer holding o1, with the new suite in force for it, never wraps under old.
Inv_NoDowngrade == \A w \in wraps : w.heldNew => w.alg = "new"
\* 8. A link settles only on a suite in force for both ends.
Inv_LinkInForce == \A l \in links : l.alg \in Charter(l.wph) /\ l.alg \in Charter(l.qph)
\* The flood rule for wraps: Q holds no wrap under a suite not in force for it.
Inv_NoUnverifiedWrap == unver = {}
\* 8. The loss is bounded: every wrap the adversary reads was made under old, by a writer that did not
\*    yet hold the retirement.
Inv_LossBounded == \A w \in wraps : Readable(w) => (w.alg = "old" /\ w.wph < 3)
\* An honest wrap is always one Q can open: Q published the key, so Q implements its suite.
Inv_WrapOpenable == \A w \in wraps : w.alg \in qknown

\* Witnesses, required to FAIL: content sealed before the rotation is read; a later re-wrap of the
\* same content under the new suite does not recall the old wrap.
W_NoHarvest == \A c \in {"c1", "c2"} : ~ContentRead(c)
W_RewrapRecalls == \A c \in {"c1", "c2"} :
  ~(ContentRead(c) /\ \E w \in wraps : w.c = c /\ w.alg = "new")
=============================================================================
