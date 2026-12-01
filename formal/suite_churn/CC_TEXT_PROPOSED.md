# Proposed text: suites in force, and rotating across a retirement

This is a proposal; the Parts are not edited here. Every sentence below is one of the numbered sentences
of `RULE.md`, where each is tied to the run that checks it. The costs are the ones `RULE.md` states.

## New subsection, Part 2, after CC 2.6.1.7

#### 2.6.1.7a `suites` — Suites in force, and rotating across a retirement (normative)

**Suites in force.** The signature, key-exchange and digest suites in force are those the `suites`
member of the charter of the reader's bundle in force names. Where the member is absent, they are the
composite signature of [CC 2.6.1.7](#2.6.1.7), `wrap_algorithm` v2 of
[CC 3.3.2](part_3_the_namespace.md#3.3.2), and the digest of [CC 2.6.1.3](#2.6.1.3). A member that is
present and empty is malformed. A reader MUST NOT hold a row, wrap or reference under a suite or digest
form that is not in force for it, or that its software does not implement; it refuses it. A reader whose
bundle in force names a suite its software lacks MUST report that it is behind, and MAY pull refused rows
again after upgrading.

**Adding and retiring.** A suite is added or retired only by a later bundle, counted by the accord's M of
N of the predecessor's live holders ([CC 2.6.1.11](#2.6.1.11)). Software that verifies a suite ships before
the bundle that adds it. Adding a suite MUST NOT change the verdict on any row a reader holds. No bundle
leaves a suite set empty. Each suite added MUST rest on at least two schemes not known broken. A recovery
bundle MUST NOT change the suites in force.

**Retiring.** Before a suite retires, every holder MUST be re-seated, and every recovery commitment
re-made, under a suite that stays in force. The retiring bundle MUST join every honest tip its signers
hold, and its statements MAY be under the suite it retires. A reader MUST acknowledge only the retirement
first registered at a strict majority of the serve seats of its bundle in force, and acknowledges nothing
until one qualifies. After acknowledging, a reader MUST count statements under the retired suite only in
the lineage past of the acknowledged retirement; a rival retirement anchors nothing, and the retirement
stays in effect whatever other heads the reader holds. A reader that acknowledged another retirement
returns to the honest line only by its owner's re-anchoring.

**A key across a retirement.** A key MUST stand after a retirement only through its key record, whose
object id a row named before the break under a digest form then kept. A key record MAY carry a commitment to its
successor record. A rotation that reveals the committed record stands whatever the logs show, and nothing
signed under a retired suite ends it. The commitment MUST pin the successor record with that record's own
next commitment. It MUST blind the options not chosen, and it MUST be computed under two independent
digests. A committed person MUST rotate before every suite its commitment names is broken.

**Without a commitment.** Here the serve seats of the bundle in force are the logs, and a receipt is a
seat's signed receipt. Q is a strict majority of the n seats. A first rotation of a key stands where it is
first in at least Q live seat checkpoints and no rival is first in Q. A person MUST NOT count a rotation as
protected until it holds R receipts from before the break, where (n − R) + e < Q and e ≤ R − Q for e lying
seats. For one lying seat, R is 3 at three seats, 4 at four seats and 4 at five, so at three or four seats no
withholding seat is tolerated. Such a rotation keeps standing while lying seats number at most R − Q and
withholding seats at most n − R. A later rotation stands only on a standing
earlier one, each decided at its own retirement's checkpoint.

**Voids, revocations and evictions.** A void of a rotation MUST be signed by the key that rotation rotated
into. It ends that rotation, and nothing takes its place. A revocation of a key ends a rotation of that key
only where it precedes the rotation in at least Q live checkpoints. Each roster key MUST be rotated by a
protected rotation, or evicted by a standing eviction, with that rotation or eviction registered before
the break. A roster eviction MUST
be signed by the kept-suite key of the rotation that wins its line. Two valid evictions of different lines
annul each other, and the roster is contested. An eviction no rival answers stands only if it is at least
two checkpoints old at the retirement. A rival eviction annuls whatever its age.

**Grants and removals.** After a retirement a grant stands only if it was re-attested under a kept suite,
with the re-attestation registered before the break with R receipts. An old-suite removal ends a grant only
where it precedes the re-attestation in at least Q live checkpoints. A kept-suite removal by the grantor ends any re-attested
grant. Any other row under the retired suite does not count after the retirement.

**Digest forms.** After a digest form retires, a name in it resolves only among objects pinned under a kept
form, and two pinned candidates are reported as a break. Software shipped from an add carries the genesis
anchor under the kept digest; a reader anchored only under the retired form is refused. A tally counts one
voice per signer per resolved object.

**Key exchange.** A writer wraps only under a key-exchange suite in force for it, to the newest occurrence
it holds; a recipient without a key of such a suite gets no wrap. A link settles only on a key-exchange
suite in force for both ends.

**What a retirement costs.** A person that neither committed nor registered its rotation with R receipts
before the break loses the key's standing. So does a person whose key a thief rotated first. Its only remedy
is re-seating by its roster or by the accord. Every cost is listed in `RULE.md`.

## Sentences that change elsewhere

| Section | Old sentence | New sentence |
|---|---|---|
| 2.6.1.7 | "A lineage therefore keeps `-70100` for its keys." | "A lineage keeps a key's identifier for that key's life; a key under a new suite is a new key, reached by rotation ([CC 2.6.1.7a](#2.6.1.7a))." |
| 2.6.1.7 | "A move to an assigned identifier is a planned migration, by a later bundle that seats the renamed keys, and never a silent change." | "A move to an assigned identifier, or to a new suite, is a planned migration by a later bundle ([CC 2.6.1.7a](#2.6.1.7a)), never a silent change." |
| 2.6.1.8, step 2 | "Check the header: typ on the closed list; alg -70100;" | "Check the header: typ on the closed list; alg a signature suite in force for the reader and implemented by it, else refused and not held ([CC 2.6.1.7a](#2.6.1.7a));" |
| 2.6.1.11, charter table | (no row) | Add `suites`: the genesis bundle's `charter` member, optional; the suites in force by kind; absent means the suites of [CC 2.6.1.7a](#2.6.1.7a); present and empty is malformed. |
| 3.3.2, Crypto-agility headroom | "A future `v3` (anticipated: **ML-KEM-1024**) is a pure **additive** row: new variant, new wire string, no change to existing grants or to the closed-set decode discipline." | "A further `wrap_algorithm` is added only as a key-exchange suite in force ([CC 2.6.1.7a](part_2_the_grammar.md#2.6.1.7a)): a new variant and wire string, no change to existing grants." |
| 3.3.2, Fail-secure decode | "Consumers MUST reject an unknown `wrap_algorithm` string (fail-secure)." | "A consumer MUST refuse, and not hold, a wrap whose `wrap_algorithm` is not a key-exchange suite in force for it or not implemented by it ([CC 2.6.1.7a](part_2_the_grammar.md#2.6.1.7a))." |
| 3.3.6.1, Forward-secrecy scope | (append) | "A retirement does not recall a wrap: a wrap made under a suite before its retirement stays readable to whoever breaks every scheme of that suite." |
| 2.6.1.3 | (append) | "A row id and an object id keep the digest form they were made in; after that form retires they resolve as [CC 2.6.1.7a](#2.6.1.7a) states." |
