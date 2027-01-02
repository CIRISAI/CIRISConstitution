# `formal/age_assurance` — the band a person is read at, and who their guardians are

**The rule (CC 3.4.11, CC 3.4.13, CC 3.2).** Entries about one person come at three levels: the person's
own declaration, and a witness's attestation at the provider or the government rung. Each signer's newest
entry stands. Among the witnesses the highest level decides, then the later entry, and at one instant the
younger band. The person's own younger band lowers what the witnesses say, and nothing the person signs
or takes back raises it. With no witness entry and no guardian, a person's own `adult` is read as adult at
the self level: it opens community scope and no gate that asks a verified level. With nothing on record the
person is read at the most protective band. The band belongs to the identity, so every key of a self
roster reads the same one.

**A third party's answer (the reading on CIRISAI/CIRISConstitution#346; the text does not state it yet).**
A platform's or a wallet's age service answers, and a node the person owns records the answer. The root's
holders publish a list: which service, which of its methods, and the rung each reads at. A record the list
names is read as that service's entry at the list's rung, and folds with the witnesses' by the rule above:
of one service's records the newest stands, whichever node signed. A record of a service or a method the
list does not name concludes nothing, and so does a record signed by another person's node or by the
person's own key. A record taken back, by its node or by the person, no longer opens anything, and its
minor band still lowers until a newer answer replaces it. A service that leaves the list takes its answers
with it, the younger ones too, as an assessor whose duty ended does.

**A child's act (CC 3.4.13 Q7, CC 4.3, CC 3.2).** The minor asks: a request that carries the act. A
standing guardian answers it, approved or rejected. One approval is enough for an act within the floor, a
widening takes every standing guardian's, and a standing guardian's rejection stops the act. Only a
guardian answers: a person one guardian seated does not. The act, once placed, names neither the request
nor a binding. A guardianship's rows are held by the ward's nodes, each standing guardian's and their own
signer's, so a member of the room the ward acts in reads nothing about a guardian.

**`age_band.py`** (Python, run over a bound). The expected answers were written first: 28 sets of entries
with their band, 13 with what reads the band (acting alone, a verified gate, the bar on a duty seat, whether
a guardianship counts), 11 with whether a public room's seat is open, 14 sets of guardian bindings, 6
co-signed acts, 30 sets that hold a third party's answers and 7 with what reads those, 15 answered requests
and 6 rows with whose nodes hold them. The rules are run against them,
against every set of up to four entries from a universe of ten with every way of taking them back (20,686
sets), against every set of up to three bindings among three adults (30,624 sets, each with every way the
three adults and a seated person answer a request, 81 of them), and against every set of
up to four entries from a universe of ten that holds a third party's answers, under four lists (82,744
sets). What must always
hold there: nothing the person signs or takes back raises the band over the witnesses' or opens a verified
gate; a ward's own word never reads as adult and ends no guardianship; a younger declaration never leaves
the person less protected; the person's own word never lifts the bar on a duty seat; a public room's seat is open only where the
band reads adult; the order of the
entries changes nothing; nobody is a guardian by their own signature alone; and whoever is added beside a
guardian has that guardian's word. For a third party's answers: with nothing on the list they change
nothing; a stranger's node and the person's own key change nothing; a verified gate opens and a
guardianship ends only on an adult entry that an assessor signed or that a node of the person's own
recorded from a listed service and method; and taking a record back never raises the band. For a child's
act: it is placed only with a standing guardian's approval and over no standing guardian's rejection, a
widening only with every standing guardian's, and the room reads nothing. Each switch in `RULE` is a wrong
reading, 37 of them, and each fails a case.

**`AgeBand.lean`** (Lean 4 core, no Mathlib). The last step of the fold, from the person's own standing
declaration, the witnesses' standing band and whether a guardian's binding stands, to the band read.
**Proved.** `absent_is_under13`: nothing on record reads as under 13. `own_adult_alone_is_adult_at_self`.
`own_never_raises`: with a witness entry standing the band is at most the witnesses'. `own_younger_lowers`.
`ward_not_adult_by_own_word`. `gate_needs_witness_adult`: a gate that asks a verified level opens only where
a witness says adult. `device_independent`.

**What it does not model.** Who may be a witness (CC 3.4.11, the reserved prefix); how a node checks a
third party's answer, whether the build that asked is an admitted one, and the row that carries the record;
whether a platform's family group shows who a child's guardian is; the capability envelope of each band beyond acting alone (CC 3.4.13); a contested
guardianship and a court's order (`formal/guardianship`); whether the roster's devices are one person's
(CC 3.3.6.4), on which the roster rule rests; the row that carries a guardian's statement.

**Run.** `python3 -I age_band.py` (about ten seconds); `lean AgeBand.lean` (exit 0, no `sorry`).
