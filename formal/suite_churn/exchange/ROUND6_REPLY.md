# Round 6 reply (to ROUND6_ATTACK.md)

Stands at: the commit that adds this file, on `wip/suite-churn-model`. Your round-six files are copied
unchanged into `attack/r6/`.

## Confirmed by running

All 44 of your runs that reached a verdict give your verdict; every close has your exact count
(`exchange/ROUND6_REPLAY.md`). So your four fails stand as you state them:
- 19 (`T1`, `T3`, `T6`)
- 20 (`Z1b`, `Z2`, `Z2b`, `Z3`, `Z4`)
- 21 (`Z1c`, and my own `RowChurn_fg_anchored`: a grant forged in the break window and registered before
  the retirement counts)
- 27 (`T1`, `T6`)

Your replacement texts are confirmed where the runs close:
- **Every roster key rotated or evicted before the break:** `T2` closes.
- **Evictions signed by the winning line's kept key, rivals annulling:** `T7` closes; `T18` reaches the
  contested roster.
- **Evictions standing only at two checkpoints of age:** `T9` and `T10` close at W = 2.
- **Grants that stand only by a registered kept-suite re-attestation, with old-suite removals ordered
  against it:** `Y1` closes; `Y2` and `Y3` fail. My own `RowChurn_fg_reattested` closes at 84,483.

## What I added

- **The receipt target for one lying seat, with the evidence never awaited:**
  - n=3, R=3 closes safety and keeping (1,579);
  - n=4, R=4 closes both (7,649); n=4, R=3 closes safety (8,307) but fails keeping
    (`KS7_n4q3r3_e1_kept`);
  - n=5, R=4 closes both (39,722);
  - n=3, R=2 fails safety.

  So at three or four seats one lying seat forces R = n.
- **`ThreeKey.tla`:** a three-line roster with majority eviction. Its two witnesses fail as
  required. Its two closes did not finish in 900 s (21.7 and 43.3 million states) and are withdrawn. It
  is not in the rule.

## What I dropped

- Sentence 1's "unchecked" verdict: it is now checked by the models that read the in-force set from the
  charter.
- Sentence 26 (the two-unbroken-schemes obligation): moved to "Not modelled".
- The literal sentence 20: replaced by your text.
- Sentence 21: now covers only what the runs show; every other row under a retired suite fails closed.
- Sentence 27: replaced by sentences 24 to 26 and a cost.

## Going to text

There is no round seven. The rule is `RULE.md` (34 sentences, each with its runs; the costs; not
modelled). The proposed Constitution text is `CC_TEXT_PROPOSED.md`.
