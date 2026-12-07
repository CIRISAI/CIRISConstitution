# `formal/affiliation` — the affiliation tier split in two, and the promises it maps to

Two things have to hold at once: a sole practitioner who wants the data protections is an affiliation, and an affiliation never becomes a place where one voice rules its members.

**The split.** An affiliation bundles two things the text can hold apart. The **data regime** (CC 4.4.3.12: classification, retention, legal hold, erasure policy, designated officials, disclosure, custody) attaches to the record and its subjects at any size, so a one-member affiliation exists and holds data under the limbs from its creation, and licenses once it can confer a `license` seat. The **floors** (CC 4.5.13: no single vote admits, no single vote removes, a named moderator) bind power over *members*, and where the body has one deciding voice the second voice comes from outside the deciding seat: the designated official where that is a distinct key, or a review-holder of the body that conferred or oversees the affiliation. Appointment is the body's signature plus the appointee's own acceptance, two consents.

**The model** (`Affiliation.lean`, core Lean). A body has deciding seats, members, a designated official and overseers; an act names its kind (appoint, remove, quarantine, slash, takedown), its signers, an optional countersign and, for an appointment, the appointee's acceptance. `admitted` is the floor as the text states it.

| Theorem | What it says | Promise |
|---|---|---|
| `a1_data_regime_at_any_size` | the limbs bind the record whatever its size | 1, 8 |
| `a2_one_voice_appoints_with_acceptance`, `a2_no_appointment_without_acceptance` | a one-voice body appoints with the appointee's acceptance and never without it | 1, 2 |
| `a3_one_voice_removes_nobody_alone`, `a3_seat_cannot_countersign_itself`, `a3_outside_countersign_admits` | a one-voice body removes nobody alone, cannot be its own second voice, and acts with an outside countersign on the record | 6, 2 |
| `a4_no_power_act_on_one_voice` | the same for quarantine, slash and takedown | 4, 2 |
| `a5_two_voices_decide_as_a_community`, `a5_one_seat_of_many_removes_nobody` | a body of two or more seats decides under its own protocol, as a community does, on two voices at least, the member concerned not counted (CC 4.5.13) | 6 |
| `commitments_mapped` | every rule descends from a named promise and the five promises the split touches (1, 2, 4, 6, 8) are each carried by a rule | — |
| the worked world | the solo practitioner: hires with acceptance; cannot fire alone; cannot countersign herself; fires with the professional body's review-holder; the limbs bind from day one; a two-seat partnership decides as a community, one partner alone removes nobody, and a partner removed is not a voice on its own removal | — |

**What it does not model.** The reconsideration path a refused act falls into (CC 4.5.5); the protocol arithmetic of a multi-seat body (`formal/membership`, `formal/two_path`); the data limbs' own rules (CC 4.4.3.12 prose; Annex I). The wire shape is the implementer's; the register's staged rows name the ticket.

**Running.** `lean Affiliation.lean`; the CI job `reciprocity` compiles it beside the cascade and the trust set.
