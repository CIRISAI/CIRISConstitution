# `formal/benefit_capacity` — the people count: a record of benefit exchanged, kept as evidence only

**The rule (CC 3.1.8.1, CC 3.1.5).** An agent's capacity score is a record of benefit exchanged between two persons. The giver is the agent's owner, acting through the agent. The receiver is whoever uses the agent. The evidence is the agent's own traces; no act by the receiver is required. Each trace's terminal result carries `requester_kind` (`other | owner | none`), `requester_id` (a blinded reference keyed by a secret the agent holds) and `benefit_exchanged`, which the engine seals true only where a passing conscience pass released the act and `requester_kind` is `other`. The people count of a window is the number of distinct `requester_id` values among the agent's traces with `benefit_exchanged` true whose completion instant t satisfies `window_from` < t ≤ `window_to`. A trace counts for the owner bound to the agent at its completion instant. No gate, seat, count, weight or grant reads the record.

**The model** (`BenefitCapacity.tla`). Two owners O1 and O2, two other persons P1 and P2, two agents both bound to O1, of which G2 may be handed to O2. Traces are signed at instants 0..1; windows of length 1 are asked at 0..2. A trace is one row; a composer holds the rows delivered to it, and one trace may be delivered twice. The model behind each agent may change. The person actually served is a ghost field no reader sees, so the properties that read it say what the giver's account would have to match. The people count of agent g for owner s at instant t is the count over the window (t − 1, t], read from the rows held and from no clock. Speaking and halting are two acts whose enabledness is checked against the record.

## Properties

| Property | Sentence |
|---|---|
| `Inv_PersonGiver` | Every counted trace is credited to an owner, a person; an agent key holds no count. |
| `Inv_M1Gate` | A trace whose conscience pass did not pass adds nothing. |
| `Inv_DistinctNotVolume` | Many exchanges with one person in a window count once: the count is at most the number of distinct references among the counted traces. |
| `Inv_Once` | A trace counts once however often it is delivered. |
| `Inv_Decay` | Traces outside the window change nothing, and the count is zero once the last trace has left the window. |
| `Inv_EvidenceOnly` | Speaking and halting are enabled for every person in every state, whatever the record says. |
| `Inv_NoSelf` | A trace in which the agent served its own owner adds nothing (against the person actually served). |
| `Inv_DistinctPersons` | The count is at most the number of other persons actually served (against the person actually served). |
| `Inv_Privacy` | An observer sees the same rows and the same counts in a world where P1 and P2 swap places; a trace shows a reference, never a person, and a count carries no reference. |
| `Inv_Unlinkable` | One person served by two agents carries two unrelated references. |
| `Inv_GiverDistinguishes` | One agent's distinct persons carry distinct references. |
| `Prop_NoClock` | A step that only moves the instant changes no count. |
| `Prop_HandoverMovesNothing` | Handing an agent to another owner changes no count already recorded. |
| `Prop_SwapResetsNothing` | A change of the model behind an agent changes no count. |

Witnesses, each the negation of a state the rule reaches (TLC must report it violated): `Wit_OncePerAgent` (one person served by both agents of one owner counts once under each agent), `Wit_TwiceCountsOnce` (one person served twice by one agent in one window), `Wit_HandoverSplits` (after a handover, the earlier traces stay with the earlier owner and the later ones go to the new).

## The giver's account is the limit

`requester_kind` and `requester_id` are the giver's own account. In `BenefitCapacity_lies*.cfg` an agent may sign a false kind or a false reference. Every property that reads only the rows still holds, and all three action properties hold. The two that compare the count with the persons actually served fail at once: an agent that serves its own owner and signs `other` under a reference naming nobody gives that owner a count of one with no other person served. No reader can tell, because telling would mean learning who was served, which `Inv_Privacy` forbids. That is why the record is evidence only (`Inv_EvidenceOnly`): nothing is decided on a number the giver alone attests. The outside check is a finding about the agent's traces made by someone else, which is read beside the record and changes no count.

## Runs

`runs.tsv` is the record of the last run.

| Configuration | Expected | Result | Distinct states | Depth |
|---|---|---|---|---|
| `BenefitCapacity.cfg` (the rule, every property above) | closes | closes | 7,713,012 | 9 |
| `BenefitCapacity_lies.cfg` (an agent may sign a false kind or reference; every property that reads only the rows, and the three action properties) | closes | closes | 1,009,164 | 8 |
| `BenefitCapacity_lies_self.cfg` | `Inv_NoSelf` violated | violated | 388 | 7 |
| `BenefitCapacity_lies_persons.cfg` | `Inv_DistinctPersons` violated | violated | 428 | 7 |
| `BenefitCapacity_W_OncePerAgent.cfg` | `Wit_OncePerAgent` violated | reached | 5,174 | 6 |
| `BenefitCapacity_W_TwiceCountsOnce.cfg` | `Wit_TwiceCountsOnce` violated | reached | 4,611 | 6 |
| `BenefitCapacity_W_HandoverSplits.cfg` | `Wit_HandoverSplits` violated | reached | 315,824 | 8 |

## Planted breaks

Each is one value of `Plant` in `BenefitCapacity_plant_<name>.cfg`; `plants.tsv` lists them. Thirteen planted, thirteen caught, each on the property named (`runs.tsv`).

| Plant | Break | Caught by |
|---|---|---|
| `volume` | the count is of traces, not of distinct references | `Inv_DistinctNotVolume` |
| `once_per_row` | the count is of deliveries, so a trace delivered twice counts twice | `Inv_Once` |
| `no_horizon` | the window has no lower bound, so a trace never leaves it | `Inv_Decay` |
| `clock` | the window's start is read from the composer's own clock | `Prop_NoClock` |
| `current_owner` | a trace is credited to whoever owns its agent now | `Prop_HandoverMovesNothing` |
| `transfer` | a handover is dated into the past and takes earlier traces with it | `Prop_HandoverMovesNothing` |
| `agent_holds` | a trace is credited to the agent key itself | `Inv_PersonGiver` |
| `model_resets` | only traces made under the agent's current model count | `Prop_SwapResetsNothing` |
| `gate_reads_count` | speaking is enabled only for an owner whose agent has a count | `Inv_EvidenceOnly` |
| `no_m1` | `benefit_exchanged` is sealed without a passing conscience pass | `Inv_M1Gate` |
| `link_blind` | the reference is one per person, the same under every agent | `Inv_Unlinkable` |
| `blind_per_owner` | the reference is one per owner, the same under two agents of one owner | `Inv_Unlinkable` |
| `requester_in_clear` | a trace shows the person it served | `Inv_Privacy` |

## The model's rules

- A trace with `requester_kind` `none` carries no reference and adds nothing; a trace for the owner is `owner` and its `benefit_exchanged` is false.
- The reference is keyed per agent. One person served by two agents of one owner counts once under each agent.
- A trace's completion instant is the instant it states; the composer reads no clock, and the instant asked about is an input.
- A finding against a trace is another row, read beside the record; it changes no count.
- What the model leaves out: the scoring matrix, the floors and the score itself; the secret's rotation; the length of a real window. The count here is the people count alone.

## Run

    grace-sched run --owner CIRISConstitution -- bash formal/benefit_capacity/run_tlc.sh /path/to/tla2tools.jar

runs every configuration and writes `runs.tsv` (exit 1 on any verdict that differs from its expectation).
