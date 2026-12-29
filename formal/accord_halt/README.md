# `formal/accord_halt` — the halt's fire path, two ways

**Why.** Could a halt be seen in flight and interrupted? An earlier form of the text gave the
halt three thresholds (CC 4.2.1.1: two of three signatures; CC 4.2.6: a floor
of one over a live set; the safety page: "2-of-3 live-quorum") and one mechanism — a server-issued
proposal, a participation window, a decision — that is visible before any signature exists.

**What it models.** Three holders, one subscribed node and one not, an adversary that can coerce
one holder, jam the channels, kill the server, and steal a pre-signed row; resumption by two of
three. `Mode = "proposal"` is that earlier path; `Mode = "row"` is CC 4.2.1.1's: a halt is one
self-contained signed row by any holder, pre-signable offline, fired on receipt and latched.

| Config | Result |
|---|---|
| `AccordHalt_proposal_window.cfg` | `Inv_NoWindow` violated in 3 steps: intend, open proposal — the adversary sees a halt attempt that has not landed |
| `AccordHalt_proposal_stuck.cfg` | `NotStuck` violated in 4 steps: intend, open proposal, jam — an honest holder wants to halt and nothing lands |
| `AccordHalt_proposal.cfg` | the remaining properties hold (2,352 states): a halt binds subscribers only; a coerced holder alone cannot resume |
| `AccordHalt_row.cfg` | every property holds (19,408 states): no window; firing is enabled by intent and a channel alone, never by the server or another holder; a stolen sealed row is a false halt and nothing more; resumption needs an honest signature |

**The fuse (`AccordHaltFuse.tla`, CC 4.2.1.1).** The one-row halt plus: a lone
halt lapses after `Fuse` ticks unless a strict majority of the standing roster confirms it; a
confirmed halt ends only by a majority resumption. `AccordHaltFuse.cfg` closes at 319,090 states: `Inv_LoneBounded` (a lone pause never outlives the fuse), `Inv_FireEnabled` (the stop
needs only the firer and a channel), `Inv_ConfirmNeedsHonest` / `Inv_ResumeNeedsHonest` (a
coerced holder alone does neither), `Inv_MajorityCanConfirm` (two honest reachable holders can
always confirm before the fuse runs), `Prop_ConfirmedPersists` (a confirmed pause ends only by
resumption), `Inv_MajorityCanResume` (a majority can end an unconfirmed pause before the fuse: a
stolen sealed row need not run its course). The fuse counts from receipt, as the model's `Stop`
does, never from the signer-chosen `asserted_at`. An unbounded lapse counter is not modelled: it made the chain infinite and carried
no information.

**Whom a halt reaches, and when that is judged (`AccordHaltReach.tla`, CC 4.2.1).** A halt row
may be sealed long before it is published, and nodes take and cut their edge to the root at any
time. A halt is active at a node from the instant the node's store admits the row; the node
latches iff it holds a live edge at that instant, and the store records the instant with the
latch. Two nodes, one sealed row, one publication.

| Config | Result |
|---|---|
| `AccordHaltReach_active.cfg` | every property holds (308 states): a node latches only if it held an edge when the halt became active there (`Inv_LatchedHeldEdge`); a node holding an edge when the row reaches it is bound, whenever the row was signed (`Inv_EdgeAtReceiptIsBound`); a node that cut before the row reached it is free (`Inv_CutBeforeIsFree`); cutting after the latch releases nothing (`Prop_CutReleasesNothing`); the recorded instant does not move (`Prop_InstantFixed`) |
| `AccordHaltReach_signed_missed.cfg` | the contrast, reach judged at the signing instant: `Inv_EdgeAtReceiptIsBound` violated. A node that took its edge after the row was sealed is missed |
| `AccordHaltReach_signed_bound.cfg` | the same contrast: `Inv_LatchedHeldEdge` violated. A node that cut its edge before the row was published is bound all the same |

The instant is each node's own, as the fuse's is: no clock is shared. A node that is offline
when the row is published is bound when the row reaches it, if it holds an edge then.

**The halt as a row (`AccordHaltRow.tla`, CC 4.2.1.1, CC 4.2.1.3).** A halt is an ordinary row with one
statement, its holder's signature over the row's payload, verified against the holders of the bundle in force at the
node. Each halt latches by itself, at its own admission, and runs its own fuse; the node is paused while any halt
stands. A halt is known by its row id, whatever `invocation_id` or nonce it shares with another row. The lifecycle rows are counted rows, each statement naming the halt it confirms or ends by row id in
`refs.target`. A count may land before its halt arrives: a resumption then keeps the halt from latching, and a
confirmation confirms it when it latches. The fuse is the charter's `halt_fuse_secs`. One node, three holders, a
later bundle that removes one and a later bundle that seats a new holder h4 (whose halt can arrive first), a
stranger key, two halt rows by any key, and lifecycle statements by every holder past, present and to come naming
any halt row that exists, so a stockpiled statement naming an earlier halt is in the world.

| Config | Result |
|---|---|
| `AccordHaltRow.cfg` | closes at 4,750,782 distinct states. A halt is admitted only on a holder's statement (`Prop_HaltFromHolder`). A confirmation or resumption is counted only on a majority of holders whose statements name that halt (`Prop_LifecycleNamesHalt`). A lone halt lapses at the fuse (`Inv_LoneBounded`). A held halt by a holder of the bundle in force can always latch, whatever else stands, so a halt that arrived before the bundle seating its signer waits and then latches (`Inv_HolderHaltLatchable`). No halt waits behind another and none is dropped because another stands (`Inv_NoHaltLost`). With no confirmation the node is paused no longer than one fuse after the last halt it admitted, so rows that arrive together buy one fuse (`Inv_PauseBounded`). A halt that lapsed or was resumed never latches again (`Prop_LatchOnce`). A halt that a majority confirmed never lapses, and no latch is cleared (`Prop_ConfirmedStands`). A halt is resumed only by a counted resumption that names it (`Prop_ResumedByName`) |
| `AccordHaltRow_join.cfg` | `Inv_NoHaltLost` violated: a reading that joins two rows with one id or nonce into one halt keeps the later row as the other's halt, so a halt that a holder fired never latches |
| `AccordHaltRow_join_resume.cfg` | `Prop_ResumedByName` violated: under that reading a resumption that names one row ends the other, which no majority resumed |
| `AccordHaltRow_cut.cfg` | `Prop_ConfirmedStands` violated: a store that ranks two rows with one id or nonce clears the latch of the row it ranks later, a confirmed one included |
| `AccordHaltRow_chained.cfg` | `Inv_PauseBounded` violated: the earlier reading, in which a halt admitted while another stands latches when that one ends, lets two rows buy two fuses |
| `AccordHaltRow_dropsecond.cfg` | `Inv_NoHaltLost` violated: a latch that keeps one halt drops a halt admitted while another stands |
| `AccordHaltRow_norecord.cfg` | `Prop_LatchOnce` violated: a latch that keeps no record of a lapse latches the same held row again |
| `AccordHaltRow_discard.cfg` | `Inv_HolderHaltLatchable` violated: the refusal reading discards h4's halt, which arrived before the bundle seating h4, and never latches it |
| `AccordHaltRow_stranger.cfg` | `Prop_HaltFromHolder` violated: a halt counted from a key not among the bundle's holders |
| `AccordHaltRow_anytarget.cfg` | `Prop_LifecycleNamesHalt` violated: a statement naming another halt counted for this one |
| `AccordHaltRow_reach_two.cfg`, `AccordHaltRow_reach_h4.cfg`, `AccordHaltRow_reach_confirm.cfg` | witnesses, each violated as required: two halts stand side by side, the new holder's halt latches, and a confirmation lands |
| `AccordHaltRow_reach_early_resume.cfg`, `AccordHaltRow_reach_early_confirm.cfg`, `AccordHaltRow_reach_removed.cfg` | witnesses, each violated as required: a resumption is counted before its halt arrives, a halt confirmed before it arrived latches, and a halt is resumed after the roster change |

The model keeps a halt latched on a holder's row when a later bundle removes that holder, until its fuse or its
resumption, as the text has it: exit is prospective. A count is made over the holders in force at that step and
stays made. The model has one line of bundles, one fuse, and lifecycle statements that name no bundle. So it does
not check who fires where a reader holds sibling bundles, what a lifecycle row counts there, which fuse runs there,
or the bundle such a row names.

**What it does not cover.** An adversary that jams every channel to every node *before* any holder
intends to halt (the row path is not immune to that; nothing is), and an AI that acts faster
than a row propagates (answered only by agents checking the latch before every effectful act).

Run: `java -cp tla2tools.jar tlc2.TLC -workers auto -metadir /tmp/tlc -deadlock -config AccordHalt_<cfg>.cfg AccordHalt.tla` (TLA+ tools 1.7.4; each finishes in seconds; `AccordHaltRow.cfg` in about one minute).
