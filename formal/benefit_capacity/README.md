# `formal/benefit_capacity` — a helping agent's record, kept as decaying capacity and not as currency

**The goal (the steward's words).** "If someone runs a bot and it helps people, it gets recorded without exposing information." "Don't think of it as currency, it is tracking capacity and it degrades over time if not refreshed." Roles belong to persons: the giver is the steward acting through its agent; the receiver is whoever uses the agent. The act must be an ethical pursuit justified by M-1: the agent's recorded ethical evaluation passes.

This model is exploratory. It states no CC section and no text rests on it.

## What is modelled

`BenefitCapacity.tla`. Two stewards (S2 is also a receiver), two agents bound one to each, three other receivers (R3 has a stable id and no key), result ids, instants `0..Tmax`, horizon `H`. Rows:

| Row | What it is | Signed by |
|---|---|---|
| T | the agent's sealed trace of one helped request: result id, a per-giver blinded receiver reference, whether M-1 passed, a self mark; the receiver served is a ghost no reader sees | the agent key; resolves to the steward bound to the agent at the trace's instant |
| A | the receiver's acknowledgement naming a result id | the receiver's person key (keyed receivers only) |
| W | the acknowledger's withdrawal of its A | the acknowledger |
| F | a finding against a result id | a seated authority |

A reader `x` with trust set `Trust(x)` asks "capacity of steward `s` as of instant `t`" and gets two numbers: the acknowledged grade (`Ack`, a trace and a live acknowledgement) and the requested grade (`Req`, a trace with no live acknowledgement). An exchange weighs `H - age` and nothing from age `H`; a receiver's weight is its freshest exchange's; capacity is the sum over distinct receivers. Actions: help, a lying agent's trace (`GiverLies`), a replay or a re-signed trace of the same result, acknowledge, withdraw, find, hand an agent to the other steward, tick. Bounds that keep the run finite: one replay, one finding and one handover in a run; one acknowledgement and one withdrawal per person and result (so a withdrawn acknowledgement is not signed again). Speaking and halting are two rights whose enabledness is checked. `Plant` selects one planted break.

## The invariants, one sentence each

| # | Name | Sentence |
|---|---|---|
| 1 | `Inv_PersonGiver`, `Prop_RebindMovesNothing` | Every trace is credited to the person its agent was bound to at the trace's instant, an agent key holds no capacity, and handing an agent to another steward changes no answer. |
| 2 | `Inv_TwoSided` | With no acknowledgement, or with no trace, the acknowledged grade is zero, and a trace with a live acknowledgement is not also counted as requested. |
| 3 | `Inv_NoSelf` | The steward's own acknowledgement of its own agent adds nothing. |
| 3r | `Inv_NoSelfRequested` | At the requested grade, a trace in which the giver served itself adds nothing (checked against the ghost truth). |
| 4 | `Inv_Once` | Keeping only each result's earliest trace changes no answer: a replay, a duplicate, or the agent signing the same result again under a new steward adds nothing and refreshes nothing. |
| 5 | `Inv_DistinctNotVolume` | The acknowledged grade is at most `H` times the number of distinct acknowledgers, however many exchanges each had. |
| 5r | `Inv_DistinctRequested` | The requested grade is at most `H` times the number of distinct persons actually served (checked against the ghost truth). |
| 6 | `Inv_M1Gate` | Removing every trace that failed M-1 or has a finding by `t` changes no answer at either grade. |
| 7 | `Inv_Decay` | Capacity is zero from `H` after the last trace; with no new trace or acknowledgement the acknowledged grade never rises; no receiver contributes more than `H`. |
| 8 | `Prop_NoClock` | A step that adds no row changes no answer for any reader, steward or instant: `t` is an input and no clock is read. |
| 9 | `Inv_ReaderRelative` | Removing a trusted person from a reader's trust set removes exactly that person's contribution. |
| 10 | `Inv_NotCurrency` | Speaking and halting are enabled for every person in every reachable state; no action moves capacity (a planted transfer is caught by 1). |
| 11 | `Inv_Privacy`, `Inv_Unlinkable`, `Inv_GiverDistinguishes` | An observer outside the receivers' trust sees the same rows in a world where R1 and R2 swap places; the same receiver helped by two givers carries two unrelated references; one giver's distinct receivers carry distinct references. |
| 12 | `Inv_ReceiverOwnsAck` | Every acknowledgement and withdrawal is the act of the person it names, and a withdrawal removes the acknowledgement's contribution from its instant. |

The three witness configurations `BenefitCapacity_W_*.cfg` are each reached (1,069, 1,009 and 31,194 states explored). Witnesses (each the negation of a state the reading reaches; TLC must report it violated): `Wit_HiddenAck` (a person the reader trusts acknowledged and the reader cannot count it), `Wit_OneTotal` (two readers answer differently for one steward: there is no total), `Wit_NoRefresh` (one receiver acknowledges two exchanges with one steward).

## Configurations and state counts

`runs.tsv` is the record of the last run.

| Configuration | What it checks | Expected | Distinct states | Result |
|---|---|---|---|---|
| `BenefitCapacity.cfg` | the reading, honest givers, two results, traces at instants 0..1, readers asking at 0..3, H = 2: every invariant 1–12 and both action properties | closes | 718,368 (depth 11) | closes |
| `BenefitCapacity_lies.cfg` | a lying giver, one result, traces at instants 0..1: every acknowledged-grade invariant, privacy, both action properties | closes | 29,208 | closes |
| `BenefitCapacity_lies_distinct.cfg` | a lying giver | `Inv_DistinctRequested` violated | 1,393 | violated |
| `BenefitCapacity_lies_self.cfg` | a lying giver | `Inv_NoSelfRequested` violated | 1,338 | violated |

## The plants

Each planted break is one value of `Plant` in `BenefitCapacity_plant_<name>.cfg`; `plants.tsv` lists them. **18 planted, 18 caught**, each on the property named.

| Plant | Break | Caught by |
|---|---|---|
| `volume` | capacity sums every acknowledged exchange instead of one weight per distinct receiver | `Inv_DistinctNotVolume` |
| `refresh_adds` | a receiver's exchanges add their weights instead of the freshest one refreshing | `Inv_Decay` |
| `giver_mint` | the giver signs an acknowledgement in its receiver's name | `Inv_ReceiverOwnsAck` |
| `no_withdraw` | a withdrawn acknowledgement keeps counting | `Inv_ReceiverOwnsAck` |
| `keyless_ack` | a keyless receiver's exchange counts as acknowledged on the giver's word for its stable id | `Inv_TwoSided` |
| `self_ack` | the steward's own acknowledgement of its own agent counts | `Inv_NoSelf` |
| `once_per_row` | a result's latest trace leads it, so a replay refreshes the exchange | `Inv_Once` |
| `no_m1` | a trace whose M-1 evaluation did not pass counts | `Inv_M1Gate` |
| `no_finding` | a finding against a trace removes nothing | `Inv_M1Gate` |
| `no_horizon` | an exchange past the horizon keeps a residual weight | `Inv_Decay` |
| `clock` | age is measured from the reader's own clock when it is later than the instant asked | `Prop_NoClock` |
| `current_owner` | a trace is credited to whoever owns its agent now | `Prop_RebindMovesNothing` |
| `agent_holds` | a trace is credited to the agent key itself | `Inv_PersonGiver` |
| `transfer` | a trace is copied over to another steward | `Inv_PersonGiver` |
| `global_total` | every acknowledger counts for every reader, trusted and disclosed or not | `Inv_ReaderRelative` |
| `cap_gates_speak` | speaking is enabled only for a person with capacity | `Inv_NotCurrency` |
| `link_blind` | the blinded reference is per receiver, the same under every giver | `Inv_Unlinkable` |
| `ack_in_clear` | an acknowledgement shows its signer to every observer | `Inv_Privacy` |

No plant is written for the arrival-order half of 8: the model holds rows as a set, so the answer is a function of the set by construction. A model with nodes holding partial sets in different orders would be needed to plant a "first seen wins" break.

## Where the candidate invariants do not all hold together

**5 and 3 at the requested grade against 11.** With an honest giver the requested grade satisfies both (`BenefitCapacity.cfg`). With a giver whose agent can sign a false reference or self mark, both fail (`BenefitCapacity_lies_distinct.cfg`, `BenefitCapacity_lies_self.cfg`). Both counterexamples are one step: S2's agent serves S2 itself and signs a trace marked not-self, with a reference that names nobody. A reader who trusts S2 then counts S2 at the requested grade with weight H, though S2 served no one but itself. The same action also lets a giver sign two references for one receiver; TLC reported the shorter counterexample. The requested grade is the giver's word alone. To check that two blinded references are two persons, or that the person served was not the steward, a reader must learn who was served, which 11 forbids, or the receiver must sign, which makes it the acknowledged grade. A keyless receiver can never sign. Both invariants stay stated; the model reports the requested grade as unverifiable rather than weakening either.

**9 against 11 at the acknowledged grade: holds together, at a cost.** To count an acknowledgement a reader must learn who signed it, so the acknowledgement is shown in clear only to persons its signer trusts. A reader then counts a person only where trust runs both ways: the reader trusts the acknowledger and the acknowledger discloses to the reader. `Wit_HiddenAck` is reached: S1 trusts R2, R2 discloses only to R1, and S1 cannot count R2's acknowledgement of anyone's agent. 9 as worded ("only where") holds; what each reader sees is smaller than its trust set suggests. Avoiding the cost needs a proof that "the signer is in your trust set" without naming the signer, which this model does not have.

**What 11 does not hide, in this model.** The swap in `Inv_Privacy` is between two keyed receivers who are not stewards. Three things stay visible to an outside observer: whether the receiver had a key (an acknowledgement exists or cannot), whether the steward served itself (the self mark is public so a reader can exclude it), and the instants of every row. The per-giver reference also shows how many times one receiver came back to one giver, which 5 needs.

## What the model could not decide

Each is a reading the model chose; none is a ruling.

1. **A keyless receiver** (stable id, no key) is graded only "requested". Counting it as acknowledged on the giver's word for the id is the `keyless_ack` plant and breaks 2.
2. **Requested exchanges** are reported as a separate number and never added to the acknowledged grade. A reader counts them only when it trusts the giver, one weight per distinct blinded reference. Whether they should count for anything is open; the model shows they cannot be checked (above).
3. **The decay shape** is linear, `H - age`, zero at `H`. Age runs from the result's earliest trace, not from the acknowledgement. A receiver's weight is its freshest exchange's (max, not sum). Any non-increasing shape that reaches zero at `H` would keep the invariants.
4. **A withdrawal returns its exchange to the requested grade**, so a withdrawal can raise `Req`; 7 is stated with that edge (with no new trace or withdrawal the requested grade never rises).
5. **A trace with any live acknowledgement** from a keyed person other than the steward leaves the requested grade, even where the reader cannot see or does not trust the acknowledger.
6. **A result id belongs to its earliest trace.** A later trace of the same result, including one the agent signs after a handover, credits nobody. The steward of a trace is the owner bound to its agent at the trace's instant.
7. **Disclosure.** An acknowledgement is in clear only to persons its signer trusts; a reader counts a person only when it trusts them and they disclose to it.
8. **Who may acknowledge.** A keyed person acknowledges only a result it received (the model's precondition stands for an unguessable result id delivered to the receiver). Acknowledging a result one did not receive is not modelled.
9. **Instants are the signers' own.** A reader takes each row's stated instant at face value; back- or forward-dating by a signer is not modelled. `t` is the reader's input, never its clock.
10. **M-1 is the giver's word too.** The pass bit is the agent's own evaluation; a lying giver sets it. A finding is the only check from outside, and it removes the trace's contribution from the finding's instant.
11. **The self mark is public**, so a reader can exclude self-service; it tells an observer that a steward served itself.
12. **Arrival order** is not modelled (rows are a set); "no node clock" is checked by `Prop_NoClock`.
13. **Content** is not in any row; the trace carries a result id only.
14. **Re-acknowledging after a withdrawal** is outside the bound; the operators read it (an acknowledgement after a withdrawal is live again), the run does not reach it.
15. **The plant configurations** run at instants 0..2 with two results; each stops at its first violation.

## Run

    grace-sched run --owner CIRISConstitution -- bash formal/benefit_capacity/run_tlc.sh /path/to/tla2tools.jar

runs every configuration and writes `runs.tsv` (exit 1 on any verdict that differs from its expectation). `ONLY="name name"` runs some.
