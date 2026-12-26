# Proposed rc24 text edits: every formal claim says what Lean proves

The Covenant's text is the research lead's. This file proposes edits to it, each as the old text, the new text and
the theorem that backs the new text. The claims ledger (`formal/CLAIMS.tsv`) carries an
`allow` entry for each row that waits on one of these edits, and the gate (`tools/claims_audit.py`) fails on a stale
entry, so the ledger and this file move together: when an edit lands, its row turns PROVED and its entry goes.

**Status.** E2 to E8 are applied to the text. Two items remain, each waiting on a ruling of the lead:

- E1 (content leaving a room, #267): neither option is applied, and CF12 keeps its allow entry.
- The Part 9 / Part 12 disagreement under E8 (`Settled.Rows2.say_order_split`): README.md:61 states both readings and
  rules between neither.

As applied: E4 makes CF02 a RUN row on `formal/mesh_life` (the sentence claims bounded runs, not decidability; CR02
stays ABSENT). E5 counts 1,861 theorems in `formal/` and 863 in `formal/causal_order` (the `theorem` declarations of
every .lean file, build directories excluded), and `tools/check_formal_counts.py` carries both figures, so CF25 is a
RUN row on that tool. E7 is written to the Parts' rules: no file path, sentences of at most 40 words, the new proofs
named by theorem (`pass_stops`, `pass_mono`, `fold_least_fixpoint`, `count_unmet_in_fold`); the count rule is
unchanged. E8 names the Parts it cites as `Settled.lean`'s, since the Covenant's own Parts stop at 8.

Edits inside `formal/` (KERNEL.md, the model READMEs, formal/README.md, vendor/README.md) are made on this branch
already, since those files describe the Lean; they are listed at the end.

## E1. Content leaves a room only by an author's act (CF12, finding F10)

**Ruling: a defect in the claim, not in the model.** `Carry.AudR` transcribes CC 5.2's rule as written: a row carries
its audience to the rows it names when it is concluded, sits in the same room, and its signer is in the named row's
audience; a row that names a row from another room carries it only when the same key signed both. Under that rule,
three rows carry one member's row out of its room by another member's acts (`Carry.reply_carries_other`): Y's row
`y` in room 1; X's reply `x` in room 1, naming `y`; X's row `d` in room 2, naming `x`. `d` carries X's own row `x`
out, as the rule allows, and `x` carries its audience to `y`, so a key of room 2 holds `y`, and Y signed nothing
outside room 1. KERNEL.md's limits table already records this ("History carried by a reply: any one member, by
replying"). What holds for every audience is `Carry.leaves_only_by_some_author`: a row reaches a key outside its room
only where some author carried a row of that room out by naming, from another room, a row of their own. Rooms are a
flat partition in the text and in the model, so the claim's "circles" are rooms.

Two ways to close it; the first keeps the rule, the second keeps the sentence.

**E1a (keep the rule, state what it gives).**

- VISION.md:57. Old: "Content lives in circles from the self outward and leaves one only by its signer's act. That is
  proved for every circle." New: "Content lives in rooms and leaves one only by an author's act: a row reaches a key
  outside its room only where a member carried a row of that room out by naming it from a row of their own, and a
  reply carried out takes the row it answers with it (`Carry.leaves_only_by_some_author`, `Carry.reply_carries_other`).
  That is proved for every audience."
- constitution/part_5_transport_substrate.md:143. Old: "No member carries another member's signed row out of a room
  ([CC 2.7.5](part_2_the_grammar.md#2.7.5))." New: "A member carries another member's signed row out of a room only by
  carrying out their own reply to it; the reply takes the row it answers with it
  ([CC 2.7.5](part_2_the_grammar.md#2.7.5))."

**E1b (keep the sentence, narrow the rule).** CC 5.2: a row carries to the rows it names only the audience it holds
inside its own room. Then a row out of its room was carried by its own signer, and the sentence "No member carries
another member's signed row out of a room" holds for every audience. The Lean for E1b is owed: `AudR` with the
in-room restriction, and `nothing_leaves` without its hypothesis `hauthor`. The kernel computes the current rule, so
E1b is a rule change for CIRISKernel too.

## E2. The halt's label (CF09, finding F8)

The fuse is now Lean for every roster and every fuse (`formal/accord_roster/AccordRoster.lean` section 6), so the
"(Lean)" beside promise 4 holds. The edit says which model proves what.

- constitution/EXECUTIVE_SUMMARY.md:62. Old: "`formal/accord_halt`, `formal/accord_roster` (Lean)". New:
  "`formal/accord_halt` (TLA+, the adversary at three holders), `formal/accord_roster` (Lean: the roster rule, and the
  fuse for every roster and every fuse, `fires_alone`, `lone_lapses`)".

Theorems: `fires_alone` (one holder's row latches on receipt), `lone_lapses` (a pause short of a majority's
confirmation is not latched once the fuse has run), `confirmed_persists`, `majority_lifts`,
`coerced_minority_cannot_confirm`, `coerced_minority_cannot_resume`.

## E3. Same rows, same answers: the reader's own key (CF03, finding F3)

Every reading of the held rows is the same in any arrival order (`Causal.held_perm`, `Causal.reading_perm`), and so
is every fold whose step commutes (`Causal.foldK_perm`). A reading that turns on the node's own key is not the same on
two nodes holding the same rows: the board's row means something to the board and nothing to a reader who has
accepted nothing (`Causal.own_key_reading_differs`). The sentences exclude only the clock.

- constitution/EXECUTIVE_SUMMARY.md:13. Old: "nodes holding the same rows agree in any arrival order on every reading
  that does not turn on a node's own clock (CC 2.7.9)". New: "nodes holding the same rows agree in any arrival order on
  every reading that does not turn on a node's own clock or its own key (CC 2.7.9)".
- VISION.md:51. Old: "Two devices holding the same rows reach the same answers whatever order the rows arrived in."
  New: "Two devices holding the same rows reach the same answers for the same reader whatever order the rows arrived
  in."

## E4. Decidable (CF02, finding F2; CR02)

No Lean states finiteness or decidability. Each object's life is a finite machine, but the log is unbounded, and a
finite control over an unbounded log is not a finite-state system; `formal/mesh_life` closes its bounded runs
(9,802,021 states).

- README.md:17. Old: "the whole life of a mesh is a finite machine over an unbounded signed log, so every question
  about it is decidable, and the properties its story model states are model-checked." New: "each object's life is a
  finite machine over an unbounded signed log, and the properties its story model states are model-checked over the
  bounded runs `formal/mesh_life` closes."

The Lean that would carry the original sentence is owed: a finite `St` per object with decidable reachability
(`reach_decidable`); the whole-mesh statement stays a stated scope.

## E5. The count of theorems (CF25)

No set in the repository gives 754, and the vendored kernel is `kernel-v0.4.0`, not `kernel-v0.3.0`. On this branch
`formal/` holds 1,860 Lean theorems: 863 in the causal kernel (`formal/causal_order`), 173 in the
vendored `kernel-v0.4.0` proofs (`formal/vendor/kernel`), and 824 in the other models.

- VISION.md:51. Old: "That is proved in Lean as part of 754 theorems (`kernel-v0.3.0`)." New: "That is proved in Lean
  (`formal/causal_order`, 863 theorems)."
- VISION.md:76. Old: "754 Lean theorems in the kernel;" New: "1,860 Lean theorems in `formal/`, every cited one
  printing its axioms (core only) and listed in the claims ledger (`formal/CLAIMS.tsv`);"

A count in prose goes stale; `tools/check_formal_counts.py` can carry this one if the lead keeps a number.

## E6. Two consents (CF30)

VISION.md:55 says "Every relation is two consents". KERNEL.md and the Lean say a permission that binds no one else
rests on one row (`Consent.one_voice_one_row`); a seat is two consents (`Consent.seat_is_two_consents`).

- VISION.md:55. Old: "Every relation is two consents ([CC 3](constitution/part_3_the_namespace.md); the kernel's
  `Consent.lean`, proved)." New: "A relation stands on the consent of every voice it binds: a seat is two consents,
  the offer and the acceptance, and a permission that binds no one else is one row
  ([CC 3](constitution/part_3_the_namespace.md); the kernel's `Consent.lean`, proved)."

## E7. The tips fold's bounds (CF49)

`formal/kernel_lib/TipsFoldBounds.lean` proves the fold stops within as many passes as there are candidates
(`pass_stops`), grows with each pass (`pass_mono`), and is the least set holding the common members and every addition
it admits where the count stays met as members are added (`pass_least`, `fold_least_fixpoint`). The text's count is a
strict majority over the members of its heads that the fold seats, which is not such a count: a member admitted at one
pass keeps its seat after a later pass seats a member of its heads who did not vouch for it
(`count_unmet_in_fold`). Without a monotone count there may be no least set (`no_least_closed_set`).

- constitution/part_2_the_grammar.md:2360. Old: "The fold's bounds are proved in seven theorems of the kernel's
  `TipsFold.lean`, and the proof does not reach the count." New: "The fold's bounds are proved in seven theorems of the
  kernel's `TipsFold.lean` and twelve of `formal/kernel_lib/TipsFoldBounds.lean`: the fold stops within as many passes
  as there are candidates, and where a count stays met as members are added it is the least set holding the common
  members and every addition it admits. The count over the members the fold seats is not such a count: a member
  admitted at one pass keeps its seat after a later pass seats a member of its heads who did not vouch for it
  (`count_unmet_in_fold`)."

The lead may prefer a rule change: count each candidate over the members of its heads seated before it.

## E8. The kernel's finality (README.md:61; CF04, CF05, CF06, CF07, CF08, findings F4 to F7)

Settled.lean Parts 13 to 18 prove README.md:61's results as follows.

- The threshold is exact at the act level, in both directions, for every n and t, without assuming the cut votes
  are held (`Settled.countsAt_final_iff`, `Settled.below_quorum_defeated`). No edit.
- Every answer is classified exactly one of final by form, final by acknowledgement, or provisional, the first two
  final and the third not (`Settled.every_answer_three_ways`, `Settled.final_iff_not_provisional`), for a
  conclusion rule that reads no concurrent row (hC0).
- Dropping the rows no served answer reads changes no served answer (`Settled.drop_unread_answers`), under hC0. The
  model drops rows; fields inside rows are not modelled.
- Symmetry forces no say for a voice that has both acknowledged and cut an act in rows neither of which names the
  other, and only there (`Settled.symmetric_say_forced`, `Settled.ordered_symmetry_keeps_earlier`); with closure and
  what one fact alone says the rule is unique (`Settled.say4_unique`), and Part 12's row rule is it
  (`Settled.yesAt_say4`).
- The finality theorems take more than the two listed assumptions: hC0 for conclusions (`concl_ext`,
  `checkpoint_conclusions`, `three_ways_final`), parents as one fixed well-founded relation, the members at a head
  (now read from the roster, `Settled.countsAt_final_roster`) and the cut count t as parameters, and the forked
  signature rule of Part 9 written into `voids`, not derived (`fork_stands_on_row_count`).

Edits to README.md:61:

- Old: "every answer is final by form, final by acknowledgement, or provisional". New: "every answer (a row kept, a
  row concluded, an act counting at a head) is final by form, final by acknowledgement, or provisional, for a
  conclusion rule that reads no concurrent row".
- Old: "a node may cache, checkpoint and drop the bytes no answer reads". New: "a node may cache, checkpoint and drop
  the rows no answer reads (for conclusions, under a rule that reads no concurrent row)".
- Old: "One rule is forced by symmetry and closure: a voice that has both acknowledged and cut an act, in rows
  neither of which names the other, has no say there." New: the same, followed by "Where its acknowledgement names
  its cut, symmetry keeps the cut; the count at a head (Part 12) gives no say there too, by a stated rule, and the
  row-by-row count (Part 9) keeps the cut."
- Old: "The proofs assume unforgeable signatures and parents named by digest." New: "The proofs assume unforgeable
  signatures and parents named by digest: signatures are taken as given and parents as one fixed, well-founded
  relation. The members at a head are read from the roster and the cut count is a parameter; that a concluded row
  stays concluded assumes a conclusion rule that reads no concurrent row; the rule that a forked signature is not
  counted (Part 9) is stated, not derived."

**For the lead: Part 9 and Part 12 disagree on the same rows** (`Settled.Rows2.say_order_split`). A key signs a cut,
then an acknowledgement that names the cut. Part 12's `yesAt` gives that key no say and the act counts at its head;
Part 9 counts the cut, and the act is void. The prose case (rows neither of which names the other) is not this case.
In this ordered case, symmetry with "rows in its past stand" keeps the cut (`ordered_symmetry_keeps_earlier`), which
is Part 9's reading; Part 12's no say there is a stated rule, not a forced one. The ruling owed: which reading the
kernel runs for ordered rows. If Part 9's, `yesAt` changes and `say4` applies to the apart case only; if Part 12's,
the text states the ordered case as a rule. KERNEL.md §6.6 and formal/causal_order/README.md (CF35) carry the split.

## Rows that needed no text edit

- CF11 (VISION.md:55, no one made member, moderator, guardian or steward on another's signature alone): **a defect in
  the model**, now fixed. CC 3.1.3.2 seats a listed member only on its own acceptance; the model's version standing
  asked only the version's holder. `RosterHead.stV` now asks every listed key's own acceptance or cosignature, and
  `member_by_own_act`, `member_traces_to_own_act` and `unsigned_founder_not_member` prove it. Guardian and steward:
  `formal/guardianship/GuardianSeat.lean` (`no_seat_by_others_alone`). One reading for the lead: CC 3.4.12's binding
  row is the petitioner's, and the steward's own act is its attestation of the order
  (`incap_binding_row_by_petitioner`, `incap_without_steward_attestation`); adding
  `require S == delegates_to.attesting_key_id` to the CC 3.4.12 predicate makes the binding row itself the steward's.
- CF16 and CF18 (digest 00_kept_promises.md:114) and CF17 (:118): the text stands; the Lean now says it.
  `Reciprocity.admitted` is the gate every act passes, and `deferral_every_being` proves an unsure act undeferred is
  refused for every being at every seat; `resolveR` states R2 (standing first, weight within), and
  `walkaway_from_ladder` holds at every weight; `verdicts_independent_of_consciousness` holds for every decision.
- CF01 and CF01b (README.md:17, EXECUTIVE_SUMMARY.md:13): the text stands. `EventLifecycle.door` checks the family's
  transitions, `door_is_queue'` is the iff with no hypothesis, `one_function` makes the door's act the queue's lookup
  and preview, and `step` previews a counted act as CC 4.5.13 says (`counted_preview_unchanged`).

## Edits made inside formal/ on this branch

- formal/README.md: line 28 cites the fold (`Causal.foldK_hold`, `Causal.held_perm`, `Causal.reading_perm`) and the one
  function (`door_is_queue'`, `one_function`, `counted_preview_unchanged`); line 50 says a counted act previews the
  state unchanged and an answered item that moves the state leaves the queue; line 72 says what a reader learns nothing
  of (`unserved_row_invisible`, `served_iff`).
- formal/KERNEL.md: the carriage paragraph (`leaves_only_by_some_author`, `reply_carries_other`); the consent list
  (`bound_voice_ends`, `bound_voice_ends_alone`); the recount (`quorum_closed_final'`, `quorum_closed_final_say`,
  `say_drops_forker`); the founders' rule over `Terms.entK` with the two-voice floor (`entK_twoVoices`,
  `LoneFounder.breaks_twoVoices`); content holders with carriage (`content_holders_with_carriage`).
- formal/KERNEL.md §4 (CF55): takedown, moderation and the halt act forward, cited to `halt_forward` and
  `takedown_moderation_halt_forward` for every kind of stopping row.
- formal/vendor/README.md: `KeyOfIssuer.lean` is dated to the rc21 text and points to
  `formal/kernel_lib/KeyOfIssuerEvict.lean` for this edition's eviction arm.
- formal/audience_view/README.md: the list view and `Seen` agree on every ordered mesh (`seen_iff_view`,
  `ordered_admit`) and disagree on an unordered causal one (`causal_unordered_disagrees`).
- formal/event_lifecycle/README.md, formal/causal_order/README.md, formal/reciprocity/README.md: the new theorems.
