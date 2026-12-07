# The Reader's Policies

**What this is.** How a consumer decides whom to trust: the anti-patterns of 4.1, with the depth cap and the walk that visits a cycle once, which a consumer MUST apply, and the weight cap it SHOULD; and the composition and delegation policies of 4.4, Policies A to M and the aggregation rules.

**Whom it binds.** Every CEG-Conforming Consumer that composes rows into a verdict, and every reader who wants to know what a score about them will be turned into. A consumer may add policies of its own; it may not skip the ones marked normative.

**What it promises.** That a verdict is a function of signed rows and declared policy, reproducible by anyone holding the same rows, read at the same head and the same instant; that one human voice counts once (1.13.2, with the effective count of 6.1.2.3); that delegation is scoped, attenuated and revocable per link, that a hierarchy delegation ends within 365 days (4.4.3.12) and an act-on-behalf delegation ends at its stated `delegation_valid_until`; that a grant confers no re-grant and a licence no issuance, and that only the asset's owner or steward, or a holder of a `grant`-scoped delegation from them, issues a grant, within the depth cap and the 365-day term.

**What it leaves out.** The rows themselves, which are *The Wire* and *The Dictionary*; the authorities whose rows a reader chooses to trust, which is *The Constitution*; and the mathematics of coherence under which the aggregation is analysed, which is *The Mathematics*.

**Where the rest lives.** Policies B, C and D are named sketches, RECOMMENDED, with no reference function; the others are stated as rules over the rows they read.
