# `formal/moderation_lift` — the members' check on a moderator's act

**The rule (CC 4.5.13).** One moderator's signature takes effect at once, and the members may
lift it: a strict majority of the members seated at the head the act names, the act's author apart, objecting
inside the 48-hour window, with a floor of two voices. A lifted item returns consent-gated and
never to plain view. An act on an immediate-removal basis and a ruling on a privately filed
report are not objectable. The moderator whose act was lifted does not take it again on the
same item. The shape is the accord's at room scope: one acts, a majority may undo
(`formal/accord_halt`). What the members' vote concludes takes effect while the room is locked, so a
moderator who acts and then lays the duty down does not put the act out of the members' reach.

**The model** (`ModerationLift.tla`). Three members seated at the start, two of them
moderators, two people who may join later, one item. A moderator may lay the duty down and
stay a member; with no moderator left the room is locked.

| Config | Result |
|---|---|
| `ModerationLift_at_act.cfg` | every property holds (58,116 states): a lift was carried by a strict majority of those seated when the moderator acted, the author apart (`Inv_SeatedMajority`), the author's own objection is no voice (`Inv_AuthorNoVoice`) and never by one voice (`Inv_TwoVoices`); only an ordinary act is lifted (`Inv_Untouchable`); once a moderator has acted, the item never returns to plain view (`Inv_NeverPlain`); the moderator whose act was lifted is never the actor again on the item (`Inv_NoSecondBite`); an act not lifted inside its window stands (`Inv_StandsAfterWindow`); while the window is open and the count is carried the lift can land, with a moderator left or with none (`Inv_NoEscape`); the act is in force from the step it is taken (`Inv_AtOnce`) |
| `ModerationLift_four.cfg` | the same properties in a room of four with one later joiner (27,148 states) |
| `ModerationLift_plant_lock_stops.cfg` | the reading not taken, the landing of the members' check concluding nothing in a locked room: `Inv_NoEscape` violated. The last moderator acts and lays the duty down, and the act cannot be lifted |
| `ModerationLift_witness_lift_while_locked.cfg` | a witness: a lift lands in a locked room (`Inv_NoLiftWhileLocked` violated, as it must be) |
| `ModerationLift_plant_author_votes.cfg` | the reading not taken, the author counted and heard: `Inv_AuthorNoVoice` violated |
| `ModerationLift_witness_two_of_three.cfg` | a witness: in a room of four, two of the three members who are not the author lift the act (`Inv_NoLiftByTwoOfFour` violated, as it must be) |
| `ModerationLift_live_brigade.cfg` | the contrast, the count taken over whoever is in the room when the objections are counted: `Inv_SeatedMajority` violated. Two people join after the act and carry the lift with one member |

**What it does not model.** The recall of an elected moderator (a cosigned row at more than two
thirds, then the election of `formal/moderator_election`); the founder's seat, which the text
leaves open; a second holder of the duty acting on the item after a lift, beyond its being
allowed; the clock of the window (each node's own, from first holding the act).

Run: `java -cp tla2tools.jar tlc2.TLC -workers auto -metadir /tmp/tlc -deadlock -config ModerationLift_<cfg>.cfg ModerationLift.tla` (TLA+ tools 1.7.4; seconds).
