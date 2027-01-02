# `formal/key_in_room` — who a key is in a room

**Why.** One key can sit in two places at once: a room seats it as an agent's, and a person's device list names it
too. Read by the list alone, an agent's signature is a member's vote. Read by the seat alone, a person loses a seat
the room gave them. CC 4.5.4 says which reading holds where, and this model checks that the answers fit together.

**What it models.** One room, two persons, a key `a` that the room may seat as a machine, and a further key `b`. The
state is the causal past of one row, and a step adds one row to it, so every past is read. A row is already typed by
the row that places it: a seat in a person's place and its end; a machine's seat the key consented to and its end (one
member's removal, the room's count, its own leaving, its owner's withdrawal); a seat placed with no consent of its key;
an add to a person's device list; and an owner's add to the machine's own set.

**What it does not model.** A second room, a seat given twice, an eviction from a list (`formal/persons_devices` reads that), a later admission after a lone
removal (CC 4.5.13 counts it without the remover), a vote that is a row of its own, and the shape of any row. So it
shows that the rule is consistent. It shows nothing about rows.

| Config | Result |
|---|---|
| `KeyInRoom.cfg` | every property holds (62,208 states): a machine's key and its further key add no voice; no seating and no end of a machine's seat moves a base or changes whose voice a set of signatures gives; the key is owed the room's keys by its seat and nobody else by it; nothing of a person's list or seat gives, takes or ends that seat |
| `KeyInRoom_list_voice.cfg` | the voice read by the list alone: `Inv_MachineNoVoice` fails |
| `KeyInRoom_end_speaks.cfg` | a key that left by its own row read as never seated: `Prop_EndGivesNoVoice` fails |
| `KeyInRoom_own_member.cfg` | a key no list names leaves the base while its machine's seat stands: `Prop_MachineSeatMovesNoBase` fails |
| `KeyInRoom_leaves_for_lister.cfg` | an agent's leaving read as the leaving of the person whose list names it: `Prop_MachineSeatMovesNoBase` fails |
| `KeyInRoom_owed_by_list.cfg`, `KeyInRoom_owed_by_list_seat.cfg` | the room's keys handed out by the list: `Inv_NobodyElseOwed` and `Inv_OwedBySeat` fail |
| `KeyInRoom_owed_after.cfg`, `KeyInRoom_owed_after_end.cfg` | the key read by the list again once its seat has ended: `Inv_NothingAfterEnd` and `Prop_EndTakesItsOwn` fail |
| `KeyInRoom_unconsented.cfg` | a seat placed with no consent silences its key: `Prop_UnconsentedChangesNothing` fails |
| `KeyInRoom_consent_by_list.cfg` | the consent read by the list, so that it is nobody's where two lists name the key: `Prop_ListMovesNoSeat` fails |
| `KeyInRoom_person_leaves.cfg` | a person's leaving ends the machine's seat of a key their list names: `Prop_PersonLeavesMachineStays` fails |
| `KeyInRoom_set_unread.cfg` | the seated key alone read, and not the machine's own set: `Inv_FurtherKeyNoVoice` fails |

## Whose seat a row gives (`SeatOfName.tla`)

**Why.** A room seats a name. Whether that is an agent's seat or a member's decides whether its key has a vote, so every
reader has to reach the same answer, and nobody may change it later by signing one more record.

**What it models.** One name, its first key, and every record its holder may sign: two first records, one that says the
key is a machine's and one that does not, and two later records after each. One row gives the name a seat, with any past
that was there to have. Two readers are handed the records and the row in any order.

**What it does not model.** The key's consent, a second seat of the name, a private room's voice, and the shape of any row.

| Config | Result |
|---|---|
| `SeatOfName.cfg` | every property holds (70,242 states): a row with a first record in its past gives one seat to every reader, and nothing signed or held later changes it; a row with none is a machine's only where every first record held says so, and moves one way, from a machine's to a person's; a reader has one answer whatever row asks |
| `SeatOfName_one_word.cfg`, `SeatOfName_one_word_held.cfg` | one machine's word is enough: `Inv_ByItsFirstRecords` and `Inv_CleanIsAPerson` fail |
| `SeatOfName_later_read.cfg` | later records read with the first ones: `Inv_ByItsFirstRecords` fails |
| `SeatOfName_held_always.cfg`, `SeatOfName_held_always_later.cfg` | the records held read for every row: `Inv_OneSeat` and `Prop_Settled` fail |
| `SeatOfName_silent_person.cfg` | a row with no first record gives a person's seat: `Inv_SilentMachine` fails |
| `SeatOfName_asker_past.cfg` | such a row read from the past of the row that asks: `Inv_OneAnswer` fails |

    bash formal/key_in_room/run_tlc.sh /path/to/tla2tools.jar
