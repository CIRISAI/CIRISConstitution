# `formal/family_recovery` — a household whose member lost every key

**The rules it models.** CC 3.3.4 "A member whose keys are lost", CC 3.1.3.2 "The rule" and CC 4.5.13 "The floor of
two voices".

- A removal of a person from a family concludes on no fewer than two voices, the person removed not among them. The
  one exception is `founder_only`, where a founder removes alone.
- A member admits a person alone after the family's window, with the person's own acceptance, unless one other member
  objects before the landing. Under `founder_only` only a founder opens it. A proposal whose proposer's seat ends
  before the landing falls. The lone admission ends no seat.

**How.** `family_recovery.py` reads the row `family_lone_admit` from `manifests/governance_policy.json`, so the
thresholds are the policy table's. Nineteen cases have their expected answer written beside them. A sweep runs every
world of up to four members under three protocols: every proposer, every set of objectors, with and without the
person's acceptance, the window's end and the proposer's seat; and every removal by every set of signers.

**What is checked.**

- A lone admission lands only with the acceptance, the window's end, a seated proposer and no objection.
- One objection always stops it, at every size.
- No removal of a person concludes on one voice, save a founder's under `founder_only`.
- In a family of two neither member removes the other.
- After a lone admission in a family of two, the two living members remove the lost seat.

**Seven planted breaks**, each of which changes an expected answer: a majority needed to stop the admission, no
window, no acceptance, any member opening it under `founder_only`, a landing after the proposer left, the admission
ending the old seat, and no floor on a removal.

**What it does not cover.** Two lone admissions open at once, a removal or an ordinary admission landing beside one,
and what a reader concludes at concurrent tips: those are the kernel's seat lane, and no case here states them. A
family under `founder_only` whose only founder's keys are lost is not recovered by this rule. The stated cost is not
prevented: a member out of reach for the whole window is afterwards one of three, and the family's count can remove
them.

**Not TLC and not Lean.** An enumeration over a stated bound. It decides no rule by itself.
