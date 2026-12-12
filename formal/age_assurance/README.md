# `formal/age_assurance` — the band a person is read at

**The rule (CC 3.4.11, CC 3.4.13).** Rows about one identity come at three levels: the person's
own declaration, and a witness's attestation at the provider or the government rung. A reader
unions them and takes the highest level on record. With no row on record the person is read at
the most protective band, under 13 with a guardian's co-sign. A person's own declaration of
adulthood reads as adult at the self level: it opens community scope and no gate that asks a
verified level. A witness row governs over a declaration, a declaration can lower a witness's
band and never raise it, and among a person's own declarations the lowest wins. The band belongs
to the identity, so a signal obtained on one device of a self roster is read by every key of
that roster.

**The model** (`AgeBand.lean`, Lean 4 core, no Mathlib). `resolve` is the fold from the rows on
record to a band.

**Proved.** `absent_is_under13`: no row reads as under 13. `self_adult_alone_is_adult`: a
person's own declarations of adulthood and no other row read as adult, and the verified-level
gate stays shut. `self_alone_not_verified`: with no witness row the level is not verified.
`self_never_raises`: with a declaration on record the band is at most the band the witness rows
give. `self_declaration_bounds`: every declaration on record bounds the band read, so a declared
minor band is never undone by a declaration of adulthood. `verified_adult_needs_witness`: the
verified-level gate opens for an adult only where a witness row states adult.
`device_independent`: the band is a function of the rows about the identity and of no device.
Eight worked cases, among them nothing on record, a person's own adult declaration, and the
same person after a phone joins the roster and its platform signal is attested at the provider
rung.

**What it does not model.** Who may be a witness and how a platform signal is attested (CC 3.4.11,
the reserved prefix); the capability envelope of each band (CC 3.4.13); guardianship; whether
the roster's devices are one person's (CC 3.3.6.4), on which the roster rule rests.

**Run.** `lean AgeBand.lean` (exit 0, no `sorry`).
