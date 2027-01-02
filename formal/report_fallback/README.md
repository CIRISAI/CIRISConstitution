# `formal/report_fallback` — a report while the moderators are absent, and an answer that waits

**The rules it models.** CC 4.5.13 "How the fallback closes", with CC 2.7.3 and CC 2.6.1.7.

- A moderator's decision answers a report, and the fallback does not run.
- One ballot counts for each person. A person's disagreeing ballots, and a vote by a key off the roster, are no
  counted vote.
- `for` carries by a strict majority of those who voted, with two voices or more, and the item is kept. Where votes
  were counted and `for` does not carry, the item is gated behind consent, and one counted vote is enough for that.
- Where no vote was counted and no decision answers the report, it is undefended and the tombstone is written.
- An answer that waits for a row its reader does not hold is no counted vote and no decision. A report is not
  undefended while the reader holds such an answer, unwithdrawn, by a key its held rows make a key of a seated person,
  and for a decision of a holder of `moderate`. With no counted vote the report then has no outcome: no tombstone is
  written and no gate is set. A row by any other key makes no wait.

**How.** `report_fallback.py` reads one report at one node. Two members, one of them with two keys, a moderator, a
person with no seat and a key that no held row links to anybody each cast at most one ballot, which has concluded or
waits and may be withdrawn. The moderator and one member may each sign a decision. Twenty-three cases have their
expected answer written beside them, and those answers were written before the rule was. A sweep then reads every
world of those rows, 403,368 of them.

**What is checked**, over every world:

- Nothing is read before the window's landing is held.
- No report is undefended while a seated key's answer is held.
- A waiting answer changes only the undefended reading: every other outcome is the one the concluded rows give.
- No row of a key without the seat or the duty changes the reading.
- The report has no outcome only with no counted vote and a held answer.
- A moderator's decision answers the report.
- Nothing is kept on fewer than two voices.

**Nine planted breaks**, each caught by a written answer and by the sweep: the count going on as if nothing were
held, any key's row making a wait, a held answer setting the gate, every outcome waiting for it, a withdrawn answer
still holding, one counted vote read as none, a person's disagreeing ballots both counted, a vote off the roster
counted, and any member's decision answering a report.

**What it does not cover.** A deputy's decision, which the text reads as its holder's. Two landings that state
different outcomes. The recount of an answer concurrent with a landing, which is the kernel's. The `CommunityStandards`
window between the tombstone and the deletion of the bytes, and the members' lift within it, which
[`takedown`](../takedown/) reads. The stated cost is not prevented: a seated member can keep an undefended item from
removal by an answer that never concludes, until a moderator rules or one vote is counted.

**Not TLC and not Lean.** An enumeration over a stated bound. It decides no rule by itself.
