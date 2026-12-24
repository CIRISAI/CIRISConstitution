# `formal/public_room` — a public room under attack: vouching, floods, and what a canonical holds

**The rules it models.** CC 3.2 (*The outside voice*, *Discovery*), CC 4.5.13 (the invitation window, one target a
counted removal, one invitation pending by the window a member), CC 5.2 (*What a node holds from a stranger*),
CC 5.3.3.10 (the three receiver rates) and CC 5.4.6 (what first contact does not promise).

**Three files, each printing its tables and asserting its findings with `--check`.**

| File | Question | Reads |
|---|---|---|
| `vouch_model.py` | One member of an honest room is captured. How fast can the attacker vouch its own keys in, and what does removing them cost? | the `community_invite` row of the governance policy, through its own `decide` |
| `flood_model.py` | Where does a flood land: the wire, the rate check, the signature check, the store? | parameters only |
| `canonical_flood.py` | Every family a canonical accepts from a key with no standing, and what one day of flood leaves held under each gate | `manifests/family_model.json` |

**Findings asserted.**

- A room above six members, counted over its full roster, admits no key on one captured member's vouch.
- A room of six or fewer is taken in one window with no limit on pending invitations, and by doubling with the limit of one.
- Attacker keys already seated are removed one counted row a key. Once they outnumber the honest members no removal can be counted.
- A flood by keys in no trust set is stored and shown for nobody, and its signature work is the node's own ceiling.
- A node that holds a stranger's row only while a trusted key names it holds an amount set by its trusted keys, whatever the flood's rate.

**What it does not bound.** An honest stranger's first contact under a flood (CC 5.4.6), and raw bandwidth at a
holder named on a public roster. Every rate in these files is a parameter. The text fixes none of them.

**Not TLC and not Lean.** These are enumerations and arithmetic over stated parameters, with planted comparisons
(a cap against none, a gate against none). They decide no rule by themselves.
