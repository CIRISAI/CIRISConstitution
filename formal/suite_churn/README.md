# Suite churn: rotating the mesh to new algorithms

Three TLA+ models of how the mesh moves from one algorithm suite to another while an adversary breaks the
old one. A suite is an algorithm identifier made of one or more schemes; a signature, wrap or digest under
a suite falls only when every scheme of it is broken. Suites are abstract: today's signature suite is
`old = {P, C}`, the one added is `new = {N, C}` (a composite that shares a scheme with today's), and an
abstract world `old = {A}`, `new = {B}` is checked beside it.

| Model | What it covers | CC |
|---|---|---|
| `SigChurn.tla` | signature suites: the charter member, the add, the holders' rotation, the retirement, the per-reader anchor, persons' rotation records, pre-signed rows, forged bundles and recoveries | 2.6.1.7, 2.6.1.8, 2.6.1.11, 2.4.1.1, 4.2.1, 4.2.6 |
| `KexChurn.tla` | key-exchange suites (a proposal): which suite a wrap and a link may use, fail-secure exclusion, replay of an old occurrence, what is read after a break | 3.3.2, 3.3.6.1, 5.1, 5.2 |
| `DigestChurn.tla` | digest forms: references, row and object ids, identity references; an unknown form, two forms for one row, a broken form | 2.6.1.3, 2.6.1.7, 2.6.1.11 |

The reader's admission rule throughout is the steward's: a row, wrap or reference under a suite not in
force for the reader, or one its software does not implement, is refused and not held. The suites in force
are those the charter of the reader's bundle in force names; an absent member reads as today's suites.

## The world

`SigChurn`: three holders H1..H3 counting at M of N (M = 2, a strict majority); two readers, r1 and r2,
where r2 has r1's key in its trust set; the honest lineage genesis, add, rotation (every holder re-seated
and re-committed at new-suite keys, counted under the old seats), retirement (counted under the new
seats). A person U with genesis key u0 (old) rotates to u1 (new). The adversary starts with P broken
(the weak scheme that prompts the rotation), may break C at any moment, forges any row, bundle statement or
recovery under a key whose suite it has broken, with any claimed past and instant, signs anything under the
keys of holders in `Coerced`, controls delivery and withholds at will. Rows and their proofs may arrive
together. The model checks three groups of slots separately so each closes: `lineage` (bundles, one
forged bundle or recovery, a pre-signed halt), `rows` (an honest row, a forged row, a trusted
re-attestation), `identity` (U's rotation, a forged rotation to the adversary's key, re-attestations, an
ordinary citation), and `upgrade` (readers whose software starts without the new suite).

`KexChurn`: charters {old} -> {old, new} -> {new} for key exchange; a recipient that publishes a new-suite
key only once it holds the add and implements the suite; a writer that may be fed a replayed old
occurrence and denied the new one; a link whose offer the adversary strips; breaks of either scheme at any
moment, read retroactively.

`DigestChurn`: forms d1 -> {d1, d2} -> d2; an object X, a substitute Xs with X's d1 digest (only after d1
is broken), a row naming X under d1 and the same statement naming X under d2, and a bridge row naming X
under d2.

Bounds: `SigChurn` at most 5 bundles (one forged) in `lineage`, 4 in the others; 3 holders; 2 readers;
`KexChurn` 2 contents; `DigestChurn` 2 readers. Every run is in `runs.tsv`, generated configurations
named there.

    bash formal/suite_churn/run_tlc.sh /path/to/tla2tools.jar     # every row of runs.tsv against its expectation

The full run gives `ok=53 bad=0` in about 75 minutes on a loaded machine; the slowest single run is under
ten minutes.

## Results

The configurations that close (all rule switches on, no plant), TLC 1.7.4:

| Configuration | Slots | Distinct states |
|---|---|---|
| `SigChurn_lineage` | holders, bundles, one forged bundle or recovery, a pre-signed halt; 2 readers | 191,596 |
| `SigChurn_rows` | an honest row, a forged row, a trusted re-attestation; 2 readers | 451,906 |
| `SigChurn_identity` | U's rotation, a forged rotation, x's re-attestation and citation; 1 reader | 285,837 |
| `SigChurn_reattest` | U's row, rotation, same-issuer re-attestation, a forged row; 1 reader | 153,763 |
| `SigChurn_upgrade` | readers whose software starts without the new suite | 110,050 |
| `SigChurn_behind` | a reader that never upgrades | 600,033 |
| `SigChurn_coerce1` | one coerced holder (M = 2 of 3) | 298,586 |
| `SigChurn_*_abstract` | the three groups with old = {A}, new = {B} | 191,596 / 451,906 / 285,837 |
| `KexChurn` | | 5,692,320 |
| `DigestChurn` | | 245,574 |

Properties, the configuration that fails each, and what the failure shows:

| # | Property (invariant) | Holds | Fails as it must |
|---|---|---|---|
| 1 | `Inv_NoForgedCounts`: a row forged after the retirement never counts for a reader holding it | yes | `designed_rows` (A-23 as designed), `noackclock` (a lagging reader's acknowledgement), `composite_forged` (the composite sentence), `reattlagging` |
| 2 | `Inv_HonestKept`: an honest old row in an anchored past keeps counting | yes | `noanchors`; witness `w_loss`: an honest row never taken up before the retirement is lost |
| 3 | `Prop_AddNoVerdict`: an add, its delivery and an upgrade change no held row's verdict; `Inv_NoUnverifiedHeld`: no row held unverified | yes | `addretires`, `holdunverified` |
| 4 | `Inv_NoCapture`, `Inv_NoFreeze`, `Inv_LineageLive`, `Inv_RecoveryLive`, `Inv_RecoveryKeepsSuites`, `Inv_HaltKept`, `Inv_NoTakeover` | yes | `designed_lineage`, `nokept`, `retiredinbundles`, `coerce2`, `unrotated`, `oldrec`, `recoverymoves`, `nocites_halt`, `citation`, `fixpoint` |
| 5 | `Inv_IdentityKept`, `Inv_NoTakeover`, `Inv_RefusalTemporary` | yes | `nocites_identity`, `citation`, `fixpoint` |
| 6 | `Inv_NeverEmpty`, `Inv_TwoAssumptions` | yes | `retireempty`, `composite` (the composite sentence leaves one scheme), `single` (a single-scheme suite added) |
| 7 | the lagging and behind reader | characterised | witnesses `w_lag`, `w_behind` |
| 8 | `Inv_NoWrapToRetired`, `Inv_NoDowngrade`, `Inv_LinkInForce`, `Inv_NoUnverifiedWrap`, `Inv_LossBounded`, `Inv_WrapOpenable` | yes | `fallback`, `ignorecharter`, `preferold`, `holdunknown`, `negotiateany`; witnesses `w_harvest`, `w_rewrap` |
| 9 | a break before the retirement | characterised | witnesses `w_preret`, `w_capture` |
| 10 | `Inv_NoRefIgnored`, `Inv_OneVoice`, `Inv_NoSubstitution`, `Inv_NoSilentSwap` | yes | `ignoreref`, `rowid`, `noanchor`, `pickfirst`, `ownholding`; witnesses `w_subst`, `w_ambiguous` |

`addretires` runs with `RetireNeedsKept` off: with it on, a bundle that adds a suite and drops the old one
in a single step, counted under the old seats, already counts on nothing.

## What the model changed in the rule

Each change is a switch in `SigChurn.tla` or `DigestChurn.tla`; the configuration that reverts it alone
fails, and the configuration with all of them closes.

- **The acknowledgement anchors by the reader's own clock** (`AckClock`). As designed, a reader's own
  earlier acknowledgement anchors a retired-suite row. A reader that has not yet received the retiring
  bundle accepts a row forged after the retirement (the old suite is still in force for it), acknowledges
  it, then receives the retiring bundle: the row is anchored for good, and through a trusted
  re-attestation for every reader that trusts it. The fix: an acknowledgement anchors only where the
  reader made it, by its own clock, before the retiring bundle's `asserted_at`.
- **A retirement counts only on statements under suites it keeps** (`RetireNeedsKept`). As designed, once
  the old suite is broken the adversary forges a bundle on an old-seated predecessor that retires the old
  suite and seats its own key. That bundle anchors itself (it is in its own past), and every reader that
  receives it counts a captured lineage beside the honest one. Requiring statements under kept suites
  makes such a bundle count on nothing.
- **The retiring bundle cites what must outlive it** (`RetCites`). As designed, a person's rotation
  record and a pre-signed halt are anchored only by a reader's acknowledgement or a re-attestation. A
  reader that held the rotation record but had not acknowledged it loses the person's new key at the
  retirement; a halt pre-signed under the old keys is void. The retiring bundle names those rows by row
  id.
- **A composite counts only while its own identifier is in force** (`CompositeRule` off). A-23's sentence
  "a composite of A and B counts after A retires while B is in force" lets an old composite count
  unanchored on the one scheme it shares with the new suite: a single assumption. Once that scheme falls,
  forged old-composite rows count.
- **A same-issuer re-attestation never supports its own key** (`GreatestFixpoint` off). A re-attestation
  by "the same issuer under a suite in force" is circular where the re-attesting key is the issuer's only
  through the rotation it re-attests. A forged rotation to the adversary's key, re-attested by that key,
  would otherwise take the identity.
- **A trusted re-attester re-attests only after it holds the retiring bundle** (`ReattLagging` off).
- **A collision resolves to nothing** (`DigestChurn`, `OwnHoldingDecides` off). The first version let a
  reader's own earlier holding decide a digest after the form's retirement. A reader that took up a
  substitute before the retirement then resolved the reference to it, even after receiving the real
  object. Two held objects with one digest prove the form broken there: only a reference under a form in
  force decides, and otherwise the reference names nothing and the reader reports the break.

## Not covered

- Joins of tips (`further_prev`), and two tips that differ in the suites they name. The model has forks
  but no join.
- Transparency receipts, the revocation snapshot, `revoked_after`, and the substrate objects of Part 6
  (bare composite signatures).
- More than one person, more than one rotation per key, rotation records that chain.
- The genesis anchor (the first bundle's object id is a d1 digest): a reader anchored by object id after
  d1 is broken is not modelled.
- Fixed sizes in the schema, closed-set decodes of key members, the transit `suite` string, the
  rendezvous `format`: the models assume a reader can tell which suite a key or wrap is under.
- Liveness. That a refused honest row arrives later is checked as "it is admitted once the reader holds
  the add and the software" (`Inv_RefusalTemporary`), not as a fairness property.
- Readers' clocks are taken as correct; a reader whose clock is wrong is not modelled.
- Group ids, stream ids, `binding_key`, MLS group ids and commitments (names derived once from a digest)
  are covered only as "an object named by d1", not one by one.
