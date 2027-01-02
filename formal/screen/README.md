# `formal/screen` — the screen, composed with the kernel

**The point.** CC 4.5.13 says the queue is the door run forwards: a person is offered exactly what the door would
admit, and an item that widens or has no way back is confirmed before it is signed. `formal/event_lifecycle`
proves that over one abstract family. This model runs it over the repository's own tables and the kernel's own
rows: a screen is a function of the rows a node holds, the viewer's key and now.

**The model** (`screen.py`). The node's rows go through the kernel (`formal/causal_kernel`): a row whose named
rows are not all held waits, every kept row is concluded against its own past, and the live seats are derived by
`seat.py`. An act on an object concludes only if the door admits it for its signer at that act's past. For one
viewer the screen draws:

| Part | What is drawn | Read from |
|---|---|---|
| objects | every object row in the viewer's audience, in its state | `route.audience` (the closed rule of CC 5.2); the state folds the concluded acts (CC 3.5.1) |
| items | on each object, and on each slot the viewer opened, exactly the transitions `may` admits, each with a ConfirmSheet or one step, and the policy row it runs under with that row's window | `manifests/transitions.json`, `manifests/governance_policy.json` |
| facts | `wire` and `by_rule` facts with their value, a `not_sent` fact as not sent | `manifests/choice_item.cddl` |
| waiting | every held row the viewer may see that is not kept, with the rows it waits on | `causal_kernel.kept`, `route.needs` |
| inert | every kept object or act that concludes nothing, as counting for nothing | the conclusion layer |
| entries | for a write, the scope it is entered at: the scope of the ItemRow its act is drawn on, where a ScopePill on that row draws its scope, the write sends nothing chosen or entered off it and no DestinationPicker places it; for a share or a forward, the scope where the thing it sends was chosen, which is such a row's scope or else the surface of the card it was chosen on, whatever was picked or opened afterwards; otherwise the scope of the surface of its card, which is the scope the card is opened in, or `self` for a surface opened in no one circle, as a list of items of several circles is. A scope is one of the seven values of `cohort_scope` and its group, so the three scopes of the Commons are three; a row addressed to one recipient is placed at that recipient too. A DestinationPicker chooses where a row is placed, and a pick never decides where a write is entered | `manifests/ui_primitives.json` law L6; CC 4.5.13, CC 2.1, CC 5.2 |
| flights | every start of a write in flight the viewer made, each in its own one outcome (`pending`, `failed`, `done`), with how it started and what it sends as the press fixed them, its progress as the node answered it or as this device's count drawn as sent, its Stop while pending, and the node's answer | `manifests/ui_primitives.json` `write_outcomes`, laws L3, L6, L12, L13 |
| pills | for a row, what its ScopePill draws: the scope the row is placed at by its own name, and its group | `manifests/ui_primitives.json` law L6; CC 2.1 |
| reads | for a read the screen asks again, its StateBlock: the held answer in its own state while the new ask is pending, a failure as `error` likewise, `loading` and `error` only with no answer held, and `freshness` from a re-read that got no answer until a re-read is answered or the answer is let go | `manifests/ui_primitives.json` laws L3 and L11 |
| refusals | for a refusal, the entry of `on_refused` it takes: the entry of its reason id where the write lists it, and `other` otherwise | `manifests/ui_primitives.json` law L3 |

Standing over an object is read from the rows: `author` and `subject` off the row, `member` and the four duty
scopes from the live seats over its room (CC 4.5.4), `self` on the viewer's own slots, `registered` for every
key. `now` is read only against a row's own stated end, which draws an admitted object as lapsed.
`manifests/ui_primitives.json` gives the state names the screen draws in.

**The properties** (`check_screen.py`), each with deliberate breaks that must be caught:

| # | Property | Breaks |
|---|---|---|
| 1 | nothing drawn that the door refuses | `draw_all` |
| 2 | nothing admitted undrawn, unless the manifest lists it as not surfaced with its reason; a view of a room with no duty holder draws nothing the lock stops (CC 4.5.13, `formal/derivation/lock_reach.tsv`), held against the story's own reading of that table | `drop_exits`, `ignore_lock` |
| 3 | a ConfirmSheet exactly when the rows widen, read from the surface they are entered on (`entered_at`; by the boolean where none is declared), or have no way back, computed from the widens and undo cells at the view's stage and not from the confirm cell; an exit is always one step | `confirm_exit`, `confirm_ignores_when`, `confirm_none`, `widens_from_self`, `confirm_ignores_stage`, `undeclared_as_own` |
| 4 | the view is the rows: every arrival order draws the same screen, a row outside the viewer's audience changes nothing drawn, and now moves only a lapsed state | `first_held`, `ignore_audience` |
| 5 | a fact not sent is never drawn as sent | `not_sent_as_value` |
| 6 | waiting is drawn as waiting, with what it waits on, never as refused and never as done | `waiting_as_refused`, `waiting_as_done`, `waiting_unnamed` |
| 7 | each start of a write in flight is drawn in its own one outcome; how it started and what it sends are the press's; progress only while pending, a number only as the node answered or as this device's count drawn as sent; a Stop only while pending, one step, naming the withdraw that follows or that the rows remain; failed is no answer and never a refusal; a refusal ends in done and is drawn | `progress_unanswered`, `sent_as_received`, `progress_after_end`, `failed_as_refused`, `stop_after_end`, `stop_unnamed`, `stop_confirmed`, `resend_at_answer` |
| 8 | a write that signs no row is confirmed exactly when it cannot be undone; a stop, signed or not, is confirmed or one step as CC 4.5.13 places it (confirmed when it can be undone and its control is drawn where the person lands, one step when it is reached by navigating, one step wherever it is drawn when its delay can harm a person), and its confirmation asks for nothing else | `rowless_irreversible_unconfirmed`, `rowless_undoable_confirmed`, `landing_stop_unconfirmed`, `navigated_stop_confirmed`, `harmful_delay_stop_confirmed`, `stop_confirm_asks_more` |
| 9 | a write is entered at the scope of the ItemRow its act is drawn on, where a ScopePill on that row draws its scope, the write sends nothing chosen or entered off it and no DestinationPicker places it; a share or a forward is entered where the thing it sends was chosen (at such a row's scope, else at the surface of the card it was chosen on), whatever was picked or opened afterwards; any other write is entered at the surface of its card, which is `self` for a surface opened in no one circle; a pick never decides where a write is entered; two scopes are the same only when their name and their group are, so a row placed in another room widens and the three scopes of the Commons are three; a row addressed to one recipient widens unless it is entered on a surface of that recipient alone. A break is caught only by a write drawn wrong | `row_entry_undrawn`, `carried_as_row_entry`, `pick_as_entry`, `opened_as_entry`, `list_as_undeclared`, `group_ignored`, `commons_one_scope`, `addressed_as_self` |
| 10 | a ScopePill draws the scope its row is placed at by its own name, one of the seven of CC 2.1, and its group, never a grouping | `pill_folds_commons` |
| 11 | an ask drops what the read holds and an ask again keeps it; a held answer is drawn in its own state while a re-read is pending, and a failure as `error`; `loading` and `error` are drawn only with no answer held, and `loading` only for an ask that holds nothing; `freshness` is drawn exactly from a re-read that got no answer until a re-read is answered or the answer is let go, and says when the answer was read; a changed input leaves nothing drawn | `reread_as_loading`, `stale_unmarked`, `freshness_kept` |
| 12 | a refusal that carries a reason id the write lists takes that id's entry of `on_refused`, and every other refusal takes `other` | `refusal_remedy_crossed` |

Properties 1 to 6 run over three sets of worlds. **story**: the (view, standing) pairs of `manifests/mesh_story_trace.json`,
where the items drawn must equal the queue the story served. **grid**: every family, lifecycle state, standing
(no role, each role token alone, every token), stage (none, and each stage a roles, widens or confirm cell names) and
place (a row at self entered on self, at community on community, at community on self, at community with no
`entered_at`), where `may` must also equal the door
as `tools/mesh_story.py` runs it. **worlds**: generated rows at a small bound, a room founded by two duty holders,
a third key admitted or not and removed or not, one object of one of six families at self or community scope, a
subset of acts on it, and a row that waits or not, seen by the two holders, the third key and a stranger.
Property 8 runs over writes that sign no row and over stops, each at both places a control can be drawn. Property 7 runs over **flights**: a write in flight entered on its own scope, on a narrower surface and with no
`entered_at`, in each outcome, with and without a progress answer, with and without this device's count of what it sent, with and without rows already admitted, with each thing a Stop may
leave, with and without a refusal, and with the person's input unchanged or changed since the press; and two starts of one write, each drawn in its own
outcome. Property 9 runs over **entries**: a card opened in the person's own space, in one of two rooms of a circle or
in a household, and a surface opened in no one circle; an act off every row, and on a row of each scope whose pill
draws its scope or does not; a write that sends something chosen or entered off the row or does not; a share or a
forward of a thing chosen on a card at each scope or on a surface opened in no one circle, off every row or on a row of
each scope that draws its scope or does not; a picker that chose each scope, or none; and five writes. Two of them, a
message and a consent, are read by where they are entered. The other three are controls: a membership offer is always
confirmed, and its decline and a withdrawal are always one step. The scope of a row's item is given to each world, and
so is the group of a card opened in one circle: that a pill draws the scope of the surface its row opens, and that a
card's group is the one its rows land in, are the card's claims (`csd/CSD.md`, Section 11). A second, smaller set of
entries has the scopes the first leaves out: the three scopes of the Commons and a row addressed to one of two
recipients, on a card opened in the person's own space, in the federation circle, on a surface of one recipient alone
or in no one circle, with no share and no forward. Property 10 runs over **pills**: a row at each of the seven scopes,
with a group or none. Property 11 runs over **reads**: every sequence of up to six events on one read (an ask, an ask
again, an answer of one of two kinds, no answer, a changed input, a let-go), each drawn and held to a reading written
apart from the model. Property 12 runs over **refusals**: a write that lists no reason id, one or two, refused with
each listed id, with an id it does not list and with none.
`manifests/ui_primitives.json` `model.breaks` lists the breaks a card author reads, and
`tools/check_ui_primitives.py` holds that list to the breaks planted here.
`screen_expected.tsv` records the verdict of every break and the counts.

**Measured.** 26 transitions have a way back that the text states (CC 2.4.1.1 rules 0 and 1) and that no
transition of the table offers, because the registry's verbs column lists no `withdraw` for their families. No
screen built from the table can draw those ways back. The check prints the count.

**Not modelled.** Signatures, layout and wording, and so the order a card declares between two instances (CSD L15);
a supersede that promotes its scope (the check reads it only at the scope it replaces; the model orders scopes as
CC 4.4.3.12 lists them, `community` and `affiliations` side by side); how often a screen asks again and how old a held answer may grow; more than one object per world; standings that come from seats other than membership
and the duties (`holder`, `owner`, `wa` and the others come in only through the story and the grid);
`manifests/reactions.json`, whose verdicts the screen would draw through `formal/derivation/verdict_state.tsv`;
how long a write in flight runs, and the rows a Stop leaves being withdrawn (the withdraw is an ordinary item).

  python3 formal/screen/check_screen.py            # exit 1 on a breach, a break not caught or a changed verdict
  python3 formal/screen/check_screen.py --write    # rewrite screen_expected.tsv
