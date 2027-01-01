# `formal/age_assurance` — the band a person is read at, and who their guardians are

**The rule (CC 3.4.11, CC 3.4.13, CC 3.2).** Entries about one person come at three levels: the person's
own declaration, and a witness's attestation at the provider or the government rung. Each signer's newest
entry stands. Among the witnesses the highest level decides, then the later entry, and at one instant the
younger band. The person's own younger band lowers what the witnesses say, and nothing the person signs
or takes back raises it. With no witness entry and no guardian, a person's own `adult` is read as adult at
the self level: it opens community scope and no gate that asks a verified level. With nothing on record the
person is read at the most protective band. The band belongs to the identity, so every key of a self
roster reads the same one.

**`age_band.py`** (Python, run over a bound). The expected answers were written first: 28 sets of entries
with their band, 13 with what reads the band (acting alone, a verified gate, the bar on a duty seat, whether
a guardianship counts), 11 with whether a public room's seat is open, 14 sets of guardian bindings and 6
co-signed acts. The rules are run against them,
against every set of up to four entries from a universe of ten with every way of taking them back (20,686
sets), and against every set of up to three bindings among three adults (30,624 sets). What must always
hold there: nothing the person signs or takes back raises the band over the witnesses' or opens a verified
gate; a ward's own word never reads as adult and ends no guardianship; a younger declaration never leaves
the person less protected; the person's own word never lifts the bar on a duty seat; a public room's seat is open only where the
band reads adult; the order of the
entries changes nothing; nobody is a guardian by their own signature alone; and whoever is added beside a
guardian has that guardian's word. Each switch in `RULE` is a wrong reading, 24 of them, and each fails a
case.

**`AgeBand.lean`** (Lean 4 core, no Mathlib). The last step of the fold, from the person's own standing
declaration, the witnesses' standing band and whether a guardian's binding stands, to the band read.
**Proved.** `absent_is_under13`: nothing on record reads as under 13. `own_adult_alone_is_adult_at_self`.
`own_never_raises`: with a witness entry standing the band is at most the witnesses'. `own_younger_lowers`.
`ward_not_adult_by_own_word`. `gate_needs_witness_adult`: a gate that asks a verified level opens only where
a witness says adult. `device_independent`.

**What it does not model.** Who may be a witness and how a platform signal is attested (CC 3.4.11, the
reserved prefix); the capability envelope of each band beyond acting alone (CC 3.4.13); a contested
guardianship and a court's order (`formal/guardianship`); whether the roster's devices are one person's
(CC 3.3.6.4), on which the roster rule rests; the row that carries a guardian's statement.

**Run.** `python3 -I age_band.py` (under a second); `lean AgeBand.lean` (exit 0, no `sorry`).
