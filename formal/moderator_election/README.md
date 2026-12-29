# `formal/moderator_election` — a locked room chooses by ranked choice of three

**The rule (CC 4.5.13).** A community with no live holder of `moderate` is read-only until a 24 h ranked-choice vote over its own roster seats one. Each person ranks up to three; one ballot per person, and a person whose ballots disagree has none; the count is instant-runoff and order-free; nobody is seated below the floor, the smaller of two voices and the electorate's size; the winner accepts by their own row or the duty passes to the next in runoff order. The voters' rows are the appointment's signatures, so no node signs anything.

**The tie.** The general ranked count breaks a tie for weakest against the option later in the choice's declared order. An election declares no order, so a tie there seats nobody and the count runs again (CC 4.5.13). The ballot's shown order is presentation only and decides nothing (CC 4.5.4).

**The model** (`Election.lean`, Lean 4 core, no Mathlib). `fold` keeps one ballot per person and drops a person whose ballots disagree; `count brk` is instant runoff with the tie rule as a parameter; `winner` is the general count with the roster as the declared order (`later`); `winnerFree` is the election's, with no order (`noOrder`); `seat` is the acceptance chain.

**Proved.**

| | Theorem |
|---|---|
| (i) with no declared order, listing the options in another order changes nothing | `free_perm` |
| (ii) where the election's count seats someone, the declared count seats the same one; a tie for weakest seats nobody | `free_agrees`, `free_tie_seats_nobody` |
| (iii) one ballot per person; a person whose ballots disagree has none | `fold_unique`, `fold_disagree_none` |
| (iv) nobody is seated below the floor, the smaller of two voices and the electorate's size; a room of one seats itself by its own ballot | `below_floor`, `no_ballots_no_winner`, `example_room_of_one`, `example_room_of_two_one_ballot` |
| a winner is a member, under either rule | `winner_in_roster`, `free_in_roster` |
| an option's votes are a function of the multiset of ballots | `votesFor_perm` |
| the acceptance chain seats the first in runoff order who accepts, never one who declined | `seated_accepted`, `seated_in_order`, `decliner_never_seated` |

Worked examples by `decide`: a three-way tie for weakest that the declared count settles and the election's leaves unseated; a clear count both agree on in two listings; a repeated ballot changes nothing; a person with two different ballots drops out; a declining winner passes the duty to the next.

**What it does not model.** The clocks of the ballot window and of each grace (`ElectionSeat.tla`, below), the count running again after a tie, and the roster's inputs; the model takes the roster as given.

**Run.** `lean -M 6000 -T 200000 Election.lean` (exit 0, no `sorry`).

## `ElectionSeat.tla` — the same rows seat the same member on every node

**The rule (CC 4.5.13, "One result on every node").** The 24 h ballot window and each candidate's grace close by two rows of `window:{state}`, a held row and a landing, signed by one member of the roster the election names. An acceptance is counted only where the node holds the landing that closes the ballot window. A candidate is passed over only by a held landing that closes its grace, and an acceptance concurrent with that landing is counted with it.

**The model.** Two nodes, three candidates in runoff order. Rows are signed anywhere and reach each node in any order: the ballot window's landing, each candidate's acceptance, the landings of the first two candidates' graces, the first candidate's decline, and an acceptance by the first candidate that has its grace's landing in its past (held only after that landing, and counted for nothing). A node's seat is a function of the rows it holds.

| | Property | Config | Result |
|---|---|---|---|
| ME.same | two nodes that hold the same rows seat the same member | `ElectionSeat.cfg` | holds |
| ME.close | nobody is seated before the node holds the ballot window's landing | `ElectionSeat.cfg` | holds |
| ME.accept | the seated member accepted by its own row and did not decline | `ElectionSeat.cfg` | holds |
| ME.pass | every candidate ahead of the seated one declined or a held landing closed its grace | `ElectionSeat.cfg` | holds |
| planted break | a pass-over read from the node's own clock: once a node holds the ballot's close and no acceptance of a candidate, its grace may lapse there, and a later acceptance is not counted | `ElectionSeat_plant_clock.cfg` | `Inv_SameRowsSameSeat` violated |
| witness | a landing closing the first candidate's grace seats the second | `ElectionSeat_witness_second.cfg` | `Wit_NeverSecond` violated |

**Run.** `java -cp tla2tools.jar tlc2.TLC -deadlock -config ElectionSeat.cfg ElectionSeat.tla`, and the two configs that must fail.

## `election_rows.py` — which rows a count reads

**The rule (CC 4.5.13).** The election's id is the digest of the community id and the latest seating rows that count. The acceptance names the roster, and the electorate is the persons it seats less those whose resignation is in the acceptance's set. A person who left is no voice and no candidate. A decliner, and a candidate passed over, is struck as a candidate and their ballot still counts. The set holds every ballot, withdrawal, decline and resignation of the election in the acceptance's past. A ballot naming another election is not counted.

**The model.** Every room of one to three persons: who left, each person's ranking or none, one ballot naming another election, one decline placed before, beside or after the acceptance, and one row the acceptance's set leaves out. The answers were written before the search.

| | Expected answer | Planted error that it catches |
|---|---|---|
| E1 | a room of one locks and seats its one person by that person's own ballot | the floor fixed at two |
| E2 | wherever a seated person has not declined, some ballots of the seated persons seat one of them | the floor read over the named roster with leavers in it; a decliner's ballot dropped |
| E3 | with the leaving in the counted set, a leaver's ballots change nothing | a leaver's ballot counted |
| E4 | the seated person is seated in the room and has no decline in the acceptance's past or beside it | a decline not read; a decline beside the acceptance seating |
| E5 | nobody is seated below the floor | — |
| E6 | a ballot, a decline, a leaving or an acceptance that lost does not move the id; a new seating does; arrival order does not | the id taken over every row held; a lost acceptance read as a seating |
| E7 | a decline that has the acceptance in its past unseats nobody | a late decline unseating |
| E8 | an acceptance whose set leaves out a row of the election in its past seats nobody | such an acceptance counted |
| E9 | a ballot naming another election is not counted | any id counted |
| E10 | candidates whom no counting ballot places first are eliminated together before the weakest is sought, so five persons of whom nobody ranks two still elect | a tie among the unranked stopping the count |
| E11 | the set an acceptance binds is exactly the rows it names under `ack`: a row of the election in its past left out, or a row under `ack` that is no row of the election, and it concludes nothing; a withdrawal of a decline, and of such a withdrawal, are rows of the election | a set that may omit a row; a set that may hold any row |
| E12 | an acceptance rests on a landing only where it names that landing itself | a landing anywhere in its past counted |
| E13 | an acceptance concludes only where the room is locked in its past: the end of the last duty seat is there, named beside the set and never counted into it; a room never seated needs none | the lock not read |
| E14 | an id is read in the past of the row that states it, and a conferral is a seating row there only with its acceptance | a conferral alone read as a seating row |

A person with no key that stands, by rows the acceptance names, is read as a person whose resignation is in the set: out of the electorate and no candidate. The count reads no age row: a member barred at their own node signs no acceptance and is passed over by their decline or their grace, as any candidate is. The early close, the landing an acceptance names and the reading of a later row in its own causal past are decided in the kernel's model of the election, not here.

980,937 rooms; every expected answer holds; 17 of 17 planted errors caught. E11 to E14 are read over a few hand-written pasts and not over the rooms: they say what an acceptance names, and the count above is unchanged by them.

**What it does not model.** Two acceptances over different sets (the larger stands, `ElectionSeat.tla` and the register's row), the clocks, and a room of more than three. The causal past is modelled by three places of a decline and by one left-out row, not as a graph.

**Run.** `python3 -I formal/moderator_election/election_rows.py --check`.
