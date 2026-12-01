# Suite churn: rotating the mesh to new algorithms

Three TLA+ models of how the mesh moves from one algorithm suite to another while an adversary breaks the
old one. A suite is an algorithm identifier made of one or more schemes; a signature, wrap or digest under
a suite falls only when every scheme of it is broken. Suites are abstract: today's signature suite is
`old = {P, C}`, the one added is `new = {N, C}` (a composite that shares a scheme with today's), and an
abstract world `old = {A}`, `new = {B}` is checked beside it.

| Model | What it covers | CC |
|---|---|---|
| `LineChurn.tla` (round two) | the lineage: adversary seats that speak, rival retirements, the acknowledged line, sticky retirement, honest siblings and a join, M of N, unbroken schemes | 2.6.1.11, 4.2.6 |
| `RowChurn.tla` (round two) | rows: the log checkpoint the retirement cites, two persons, first-rotation proofs, removals that fail closed, the clock rule as a plant | 2.6.1.7, 2.4.1.1, 2.6.1.11 |
| `DigestChurn.tla` (round two) | digest forms: references, ids, identity references, the genesis anchor; pinning by the checkpoint under the kept form | 2.6.1.3, 2.6.1.7, 2.6.1.11 |
| `KexChurn.tla` | key-exchange suites (a proposal): which suite a wrap and a link may use, fail-secure exclusion, replay of an old occurrence, what is read after a break | 3.3.2, 3.3.6.1, 5.1, 5.2 |
| `SigChurn.tla` (round one) | signature suites as first modelled; its anchor rule is replaced by round two | 2.6.1.7, 2.6.1.8, 2.6.1.11 |
| `attack/` | the kernel session's attack on round one (`SigAtk.tla`, `SigAtk_capture.cfg`, its logs), kept unchanged as a plant | |

The reader's admission rule throughout is the steward's: a row, wrap or reference under a suite not in
force for the reader, or one its software does not implement, is refused and not held. The suites in force
are those the charter of the reader's bundle in force names; an absent member reads as today's suites.

## The rule as text

`RULE.md` is the rule: numbered normative sentences, each followed by the runs that check it at stated
bounds, then the costs and what is not modelled. `CC_TEXT_PROPOSED.md` is the proposed Constitution text
built from it. Anything the rule does not state fails closed.

The specs the rule cites:
- `KeyStand.tla`: key standing without a commitment.
- `LineChurn.tla`: the lineage.
- `RowChurn.tla`: rows and grants across a retirement.
- `DigestChurn.tla`: digest forms.
- `KexChurn.tla`: key exchange.
- `SigChurn.tla`: suites in force and the add, with round one's anchor rule superseded.
- `TwoKey.tla` and `ThreeKey.tla`: rosters. `ThreeKey` has only its two witnesses; its closes did not finish in 900 s and are withdrawn.
- The kernel's specs, copied unchanged into `attack/r3` to `attack/r6`: the committed tier, the chain,
  evictions, grants and removals.

`run_tlc.sh` reproduces every row of `runs.tsv`, including the `attack/` rows.

## Round three (with the kernel's maintainer; `exchange/`)

`KeyStand.tla` decides who a person's key is after the retirement, with every kind of standing-changer
(rotation, void, revocation, a thief's rotation), three logs at quorum two (one withholding, one
equivocating) and a dormant person. Under the quorum rule (a changer stands where it is first in at least
Q logs and no log has another changer of its key first), a person whose rotation was registered before
the break and is in one honest log is never taken (`KeyStand_quorum_safe`, `_safe2`); the dormant, the
late and the thief-preceded are not protected, and two bad logs lock a person out. Under the successor
commitment (a rotation of a retired-suite key stands only where it reveals the successor its key record
committed to, and nothing signed under a retired-suite key ends it) every standing property closes
(`KeyStand_commit`), and the logs decide nothing about standing.

`LineChurn.tla` now forges joins, holds an honest eviction concurrent with the rotation (the retirement
joins every tip: `LineChurn3_evict`, 9,038,787 states) and selects the retirement by a quorum of
lineage-head logs, so a forged-first reader or a newcomer acknowledges nothing until the honest retirement
arrives (`LineChurn3_firstarrival` is the plant). `RowChurn.tla` takes several logs.

The replies, with every run and state count, are `exchange/ROUNDn_REPLY.md`.

## Round two

Round one's rule does not hold at larger bounds. The kernel's attack (`attack/SigAtk_capture.cfg`, and
`LineChurn_f1_kernel` here with adversary seats that speak, two forged bundles, six bundles): after the
holders rotate and a reader counts the honest retirement A, the second old scheme breaks; the adversary
forges F on the add bundle (a sibling of the rotation, under the old seats) seating its own new-suite keys,
then F' on F retiring old under those keys. Round one's anchor (any counted retirement anchors its past)
lets F' anchor F, and the reader counts the adversary's lineage with no coerced holder.

What round two changes:

- **The acknowledged line.** A reader acknowledges the first retirement of a suite it counts. After that,
  statements under the retired suite count only in that retirement's lineage past. A rival retirement
  (neither in the other's past) anchors nothing. Retirement is sticky: it holds whatever other heads the
  reader holds. The cost: a reader that acknowledged a forged retirement first stays on it until its
  operator re-anchors it on the honest one (`W_LagCaptured`; after `Reanchor`, `Inv_NoCapture` holds).
  "Rivals void each other" freezes every reader that receives a rival (`LineChurn_rivalsvoid`).
  Round one's rule that a retirement counts only on kept-suite statements is redundant under the
  acknowledged line (`LineChurn_nokept` closes).
- **The causal anchor.** The retiring bundle cites the checkpoint of a log under a kept suite and a kept
  digest. A row registered in the log before the retirement (by its owner, or by a reader acknowledging
  it) is in the retirement's past by an inclusion proof. Round one's clock rule fails at any skew: a slow
  clock anchors a forgery (`RowChurn_clock_slow`), a fast one drops an honest acknowledgement
  (`RowChurn_clock_fast`); it holds only at zero skew (`RowChurn_clock_true`).
- **First-rotation proofs.** An inclusion proof alone lets a forged rotation registered after the true one
  take the identity for a reader that holds only the forgery (`RowChurn_nofirstproof`). After the
  retirement a rotation of a retired-suite key is anchored only with a proof that it is the first rotation
  of that key in the checkpoint: the log is indexed by the rotated key.
- **Removals fail closed.** A retired-suite removal keeps its removal effect without an anchor; otherwise
  a withdrawal that missed the log can never take effect and what it removed revives
  (`RowChurn_nofailclosed`). The cost: a forged removal ends what it names (`W_ForgedRemovalKills`), and
  a re-issue under the new key restores it (`W_Recovered`). A retired-suite revocation never voids an
  anchored rotation into a kept suite (`RowChurn_noimmunity`) nor a removal.
- **Digest pinning.** After the retirement a d1 name resolves only among objects pinned under d2: in the
  checkpoint, named by a bridge, or the genesis anchor shipped under d2. A substitute that arrives later
  never nulls a pinned object (`DigestChurn_killswitch` is round one's kill switch). A checkpoint that
  names rows by d1 pins the substitute too (`DigestChurn_cpd1`, F5). A reader's own early holding anchors
  a lagging reader's substitute (`DigestChurn_earlyhold`).

Round-two results (`SKIP_ROUND_ONE=1 run_tlc.sh` gives `ok=51 bad=0`, KexChurn and the attack row
included; `LineChurn_f1_wide` and `LineChurn_join_wide` add two readers and more forged bundles):

| Configuration | Result | Distinct states |
|---|---|---|
| `LineChurn_f1` (6 bundles, 2 forged) | closes | 1,559 |
| `LineChurn_f1_wide` (7 bundles, 3 forged, 2 readers) | closes | 377,525 |
| `LineChurn_join`, `LineChurn_join_a` (siblings and a join, 7 bundles) | close | 883 each |
| `LineChurn_join_wide` (8 bundles, 2 forged, 2 readers) | closes | 367,221 |
| `LineChurn_coerce1` (one coerced holder) | closes | 4,965 |
| `LineChurn_f1_afterack` (the kernel's order, the round-two rule) | closes | 27 |
| `LineChurn_f9_disjoint` (new = {N, Q}) | closes | 1,559 |
| `RowChurn_identity`, `RowChurn_removal` | close | 281,249; 555,330 |
| `DigestChurn`, `DigestChurn_genesis` | close | 165,164; 36,728 |
| `LineChurn_f1_kernel`, `LineChurn_f1_anyret`, `attack/SigAtk_capture` | `Inv_NoCapture` violated (round one's rule) | 51; 1,373; 221 |
| `LineChurn_rivalsvoid` | `Inv_NoFreeze` violated | 1,519 |
| `LineChurn_nosticky` | `Inv_NoCapture` violated | 317 |
| `LineChurn_coerce2` (M coerced) | `Inv_NoCapture` violated | 4,234 |
| `LineChurn_f9_shared` (new = {N, C}, C broken) | `Inv_TwoUnbrokenAfterRet` violated | 487 |
| `RowChurn_clock_slow` / `_fast` | `Inv_NoForgedStanding` / `Inv_AckedKept` violated | 6,313 / 4,353 |
| `RowChurn_oracle_lost` / `_takeover` (round one's cite set) | `Inv_U2Kept` / `Inv_NoTakeover` violated | 638 / 17,689 |
| `RowChurn_nofirstproof`, `RowChurn_noimmunity`, `RowChurn_nofailclosed` | violated as named | 9,001; 19,669; 5,053 |
| `DigestChurn_swap` | `Inv_NoSilentSwap` (round one's statement) violated: break before the retirement, the substitute registered and X not | 21,689 |
| `DigestChurn_killswitch`, `_cpd1`, `_earlyhold`, `_pickfirst`, `_rowid`, `_ignoreref` | violated as named | |
| witnesses `W_LagCaptured`, `W_JoinCounts`, `W_ForgedRemovalKills`, `W_Recovered`, `W_PreRetTakeover`, `W_PreRetSubst`, `W_Ambiguous`, `W_UnregisteredLost` | reached | |

What round two leaves open: a reader that acknowledged a forged retirement first is captured until its
operator acts; a forgery made between the break and the retirement and registered before the true row
stands (`W_PreRetTakeover`, `DigestChurn_swap`); a row nobody registered is lost after the retirement
unless a same-issuer or trusted re-attestation names it; the log's operator is trusted for order and
completeness; forged joins (they need M coerced holders on each predecessor) are argued, not modelled;
the key-end lapse rule must not be wired as the retirement (it is a citation anchor).

Round one, below, is kept as it was: its configurations still behave as listed, at their bounds.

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
