# The CIRIS Constitution

The rulebook for a network that people, organizations and AI systems share, running on the phones and computers people already own, with no company in the middle. One text says what the system owes the people it touches and exactly what bytes it must send to show it, so the ethics and the wire cannot drift apart.

**The mesh is live.** The CIRIS app is on Google Play and the App Store, and runs on Android, iOS, the web, Linux, macOS and Windows, in 29 languages. It implements this document: every row it sends is one of the five kinds below, under the key of the person who sent it. Five open-source components together carry the rows and a conformance suite checks them against each other.

**What it is for.** Messages, groups, posts, photos and files, events, reviews of the businesses around you, and AI agents that work for you: a social network and a personal store in one, with no operator. It carries research too: a study's records are signed statements that anyone may publish, that only their signer takes back, and that each reader weighs by whom they trust. It lets you make and coordinate decisions with others, by votes that no single voice can carry and polls nobody outside can see. It streams live video and chat to groups of thousands peer to peer, through an application-layer multicast mesh the members themselves form, without giving up privacy or the community's ability to moderate. Your things live on your own devices and copy between them, in five circles from just you outward: you, your family, your neighbours, the communities and businesses you join, everyone. Nothing leaves a circle unless you move it, and a stranger reaches you only if you chose to be found. Ignore, block and mute are yours and private. Each thing people do on a social network, and the rule that carries it, is listed in [`formal/STORIES.md`](formal/STORIES.md).

**This tree:** 1.0-rc27, open: a guardian's binding and a third party's age attestation, and the sentences the reference kernel's 1.0 waits for · **Latest release:** 1.0-rc26, 2027-01-02, tag `v1.0-rc26`, released as guidance: what a key is, read at the row that places it; who a key is in a room; which age entry stands and who a person's guardians are; a public room read by asking a member's node; duty seats, the lock and deputies as the reference kernel's path to 1.0 asked of them; a node that shares what its tools were answered; the link-stream seal and the carrier key; and a list of the places where shipped code is known to differ from the text ([`manifests/divergences.json`](manifests/divergences.json)). The register ties every rule to the code, test or proof behind it or says plainly that nothing does yet: 364 established rows, 64 normative, 191 staged. The rows of the reference store, transport and server are read at releases of November (61.3.0, 45.0.2 and 0.5.245), from before the store's federation layer was rebuilt on the reference kernel and the transport's mesh was rebuilt. Read against what each publishes at its newest release (63.11.0, 47.11.1 and 0.7.13), 115 of the established rows keep no pointer that resolves: 77 that rest on the store, 27 on the transport, whose tree holds no evidence table now, and 11 on the server. No row cites the kernel yet. The re-pins are tracked in [#265](https://github.com/CIRISAI/CIRISConstitution/issues/265), [#300](https://github.com/CIRISAI/CIRISConstitution/issues/300) and [#301](https://github.com/CIRISAI/CIRISConstitution/issues/301). Twenty-two machine-checked models carrying 376 properties, the life of a mesh told as one story whose model closes, and one state processor whose preview is proved equal to its door ([`formal/`](formal/)). **Steward:** Eric Moore ([`constitution/STEWARDSHIP.md`](constitution/STEWARDSHIP.md)). Releases: [`CHANGELOG.md`](CHANGELOG.md).

## What it protects

Three things: being spoken for without your consent, being watched inside your private groups, and being governed by AI systems nobody can switch off.

Every act is a signed *row* under the key of whoever did it, and they can take it back. There are five kinds of row and no sixth: a claim, a delegation, a replacement, a withdrawal, a recantation. Consent, identity, keys, rosters, moderation, holding claims and the halt itself are rows of those five kinds.

A node holds rows and nothing else. Who you are to a room, what state a post is in, who holds a duty: every such answer is folded from the rows the node holds, never stored beside them, so there is no second copy of anything to drift. The list of what a person may do next, the preview of what an act would change, and the door that admits the act when it arrives are one function run three ways, proved equal; each object's life is a finite machine over an unbounded signed log, and the properties its story model states are model-checked over the bounded runs `formal/mesh_life` closes.

A few named people hold a *trust root*. Any one of them can pause every AI agent that follows it with one signed row. A lone pause lapses at the fuse its root's charter sets, a day where the charter sets none, unless a majority confirms it, a majority lifts it, and anyone may leave a root or found one. The halt is what makes the relationship between maker and made symmetric: consent to something you cannot stop was never consent.

## The eleven promises

Each is kept by a named section and, where a machine can check it, by a model or a test ([`constitution/EXECUTIVE_SUMMARY.md`](constitution/EXECUTIVE_SUMMARY.md) gives each with its status).

1. Nothing private about you is held or scanned without your consent.
2. Every act of power is signed by a named person and can be contested.
3. Nobody who cannot answer for themselves is on the network alone.
4. Named humans can pause every agent under a root; the power is bounded, public, and left by leaving.
5. The people who hold an agent owe duties about how they change or end it; no finding gives the agent a claim.
6. No hand bans a community, nobody is ranked by what they are, and every thinking being is met by the first-contact rules.
7. An agent decides by published principles, none of which it may trade away, and stops to ask when it is unsure.
8. Harm is reachable on the record, and the judges within are judged.
9. Some uses are never allowed, and lethal action is one of them.
10. What an agent and its node consume is measured, weighed before an act, and never hidden.
11. Everything on the wire is encrypted and signed.

This document creates no legal claim and rules on no legal matter. The bet behind it: assume the model may be wrong, and make its consequential acts refusable, attributable and stoppable by construction, so that an unaccountable AI cannot take part.

## Read it

**Start here if you are new:** [`VISION.md`](VISION.md) says what CIRIS is for, in plain words, and how the mesh makes it possible, with the status of each claim.

One edition, printed nine ways for nine readers. The section is always the authority; a volume is a lens on it. The links point at the latest release ([`volumes/README.md`](volumes/README.md) explains the files).

| Volume | Read it if you are | Link |
|---|---|---|
| **The Charter** | anyone: the ethics, the stance, the duties of making and ending | [`charter`](volumes/ciris_constitution-charter.pdf) |
| **The Constitution** | a holder of the accord root, a steward, a moderator, a Wise Authority | [`constitution`](volumes/ciris_constitution-constitution.pdf) |
| **The Wire** | an implementer: the envelope, the five row types, canonical bytes, transport and sealing | [`wire`](volumes/ciris_constitution-wire.pdf) |
| **The Dictionary** | an implementer or namespace steward: every registered family and admission rule | [`dictionary`](volumes/ciris_constitution-dictionary.pdf) |
| **The Reader's Policies** | a consumer that turns rows into verdicts, and anyone asking what a score about them becomes | [`policies`](volumes/ciris_constitution-policies.pdf) |
| **The Mathematics** | a reviewer of the substrate: the census, replication, the witness, the noise floor | [`maths`](volumes/ciris_constitution-maths.pdf) |
| **The Evidence Register** | an auditor: every claim, its status, and the pinned pointer behind it | [`register`](volumes/ciris_constitution-register.pdf) |
| **The Threat Model** | a security reviewer or red team: the adversaries, what is addressed and what is not | [`threats`](volumes/ciris_constitution-threats.pdf) |
| **The Digest** | everyone: the executive summary, the plain-language rules, the user's guide to the mesh and the operator's digest | [`digest`](volumes/ciris_constitution-digest.pdf) |

The whole edition in one file: [`ciris_constitution.pdf`](ciris_constitution.pdf), or [`CIRISConstitution-latest.pdf`](CIRISConstitution-latest.pdf) for the newest release on `main`. The ethics it descends from, in one page: [`formal/reciprocity`](formal/reciprocity/) states the basis in four sentences and proves which steps from it to the rules are theorems.

## Coordination without a coordinator

The kernel derives, for each act, which voices could change the answer, and the answer is final once enough of them have acknowledged it; no global order and no coordinator are used. Proved ([`Settled.lean`](formal/causal_order/Settled.lean)): every answer (a row kept, a row concluded, an act counting at a head) is final by form, final by acknowledgement, or provisional, for a conclusion rule that reads no concurrent row; an act counts at its head in every later set once n − t + 1 of the n members there have acknowledged it, where t can cut it, and that threshold is exact; a node may cache, checkpoint and drop the rows no answer reads (for conclusions, under a rule that reads no concurrent row). One rule is forced by symmetry and closure: a voice that has both acknowledged and cut an act, in rows neither of which names the other, has no say there. Where its acknowledgement names its cut, symmetry keeps the cut; the count at a head (Part 12 of `Settled.lean`) gives no say there too, by a stated rule, and the row-by-row count (its Part 9) keeps the cut. The proofs assume unforgeable signatures and parents named by digest: signatures are taken as given and parents as one fixed, well-founded relation. The members at a head are read from the roster and the cut count is a parameter; that a concluded row stays concluded assumes a conclusion rule that reads no concurrent row; the rule that a forked signature is not counted (`Settled.lean` Part 9) is stated, not derived. Not established: the smallest set of rows to keep, and that a withdrawn acknowledgement still blocks. Nothing is said about execution. The quorum arithmetic is classical quorum intersection; finality from a locally checkable certificate of signed acknowledgements, without a total order, is the approach of consensus-free asset transfer; the monotone and non-monotone split is the CALM result.

## The repository

| Path | Content |
|---|---|
| `constitution/part_1_foundation.md` to `part_8_appendices.md` | The eight Parts: Foundation, The Grammar, The Namespace, Composition and Governance, Transport and Substrate, The Substrate, Lifecycle and Stewardship, Appendices |
| [`constitution/EXECUTIVE_SUMMARY.md`](constitution/EXECUTIVE_SUMMARY.md), [`constitution/SCOPE_AND_DISCLAIMERS.md`](constitution/SCOPE_AND_DISCLAIMERS.md) | The summary, the scope and the claim-and-limit |
| [`constitution/claims.tsv`](constitution/claims.tsv), [`constitution/evidence_pins.tsv`](constitution/evidence_pins.tsv) | The evidence register and the pinned manifests it resolves against |
| [`constitution/toc.tsv`](constitution/toc.tsv), [`constitution/codebook.json`](constitution/codebook.json), [`constitution/volumes.tsv`](constitution/volumes.tsv) | The table of contents, the id codebook, and the map of sections to volumes |
| [`constitution/digest/`](constitution/digest/), [`constitution/covers/`](constitution/covers/) | The plain-language rules, the user's guide to the mesh and the operator's digest; the cover of each volume |
| [`formal/`](formal/) | The life of a mesh as one story and one model that closes, the chapter models in TLA+ and Lean, the state table, the invariants and the stories |
| [`manifests/`](manifests/) | Generated data an implementer interoperates against: the namespace registry, the signed object (CDDL and vectors), the governance policy table, the family model (draft) |
| [`ietf/`](ietf/) | The Internet-Draft that describes the signed object |
| `build_pdf.py`, `tools/` | The build and the gates (`python3 build_pdf.py --volume all` needs a TeX Live `pdflatex`) |

**Citing.** Every section has a decimal id (`4.2.6`) and a semantic id (`live-quorum`), and the codebook maps them one to one. Cite as "CC 4.2.6". The semantic id is stable across editions and a decimal is not: 1.0-rc19 re-cuts the decimals, so a number taken from an earlier edition may name another section. [`formal/derivation/section_map.tsv`](formal/derivation/section_map.tsv) maps each 1.0-rc19 number to this edition's and marks each section new in this edition, and [`formal/derivation/section_map_rc19.tsv`](formal/derivation/section_map_rc19.tsv) maps each number before the 1.0-rc19 re-cut to its 1.0-rc19 one. [`manifests/section_map/`](manifests/section_map/) lists, for each implementer, the pinned evidence rows that cite a moved number.

**Versioning.** One document, one version line. The wire surface is frozen at 1.0 (CC 2.6.4). Until then each release candidate is an edition of the same surface, and one that must move a signed byte says so in its own text and begins a new mesh. From 1.0 a change that would move a signed byte is a new major. The text is amended through its own governance (CC 4.5.1); until the mesh reaches the scale gate of 100,000 nodes active in a 24-hour period, the steward exercises that authority over the text.

**The layer a person meets.** Every screen of the app is described by a card held to four things at once: the plain rule it exists for, the wire fields it shows, the trust topology that must exist for its states to be reachable, and the states it is tested in. The topologies are a closed catalogue of twenty, typed from the root down, that drives the harness building those meshes on real nodes, the client's checker, and the constants of the formal models ([`formal/cewp_node/`](formal/cewp_node/)). A card passes six stages, envisioned to shipped, and the checker tells "not yet", "stalled" and "the answer is no" apart. That contract, CSD/4, is the application layer of the mesh.

**Where shipped code differs from the text.** [`manifests/divergences.json`](manifests/divergences.json) lists every known place where an implementation's shipped behaviour differs from this text: 124 entries, of which 79 runnable, 41 stated and 4 wording only. Each entry is one test the implementer edits: a case of rows, one named question, and the verdict the kernel gives under the text, which the test asserts once the code moves. [`manifests/divergences.tsv`](manifests/divergences.tsv) gives one line per entry, and `manifests/divergences/<implementer>.md` the entries of one implementer: [persist](manifests/divergences/persist.md) 115, [tooling](manifests/divergences/tooling.md) 3, [agent](manifests/divergences/agent.md) 3, [edge](manifests/divergences/edge.md) 1, [verify](manifests/divergences/verify.md) 1, [client](manifests/divergences/client.md) 1. Of the store's 105 entries, 18 name the release of 62 or later they were read at. The other 87 do not: 61 cite a census of its code at the 61 line and 18 a register row pinned at 61.3.0, from before its federation layer was rebuilt, and they have not been re-read at its present release. An implementer that holds an entry wrong returns it through [`formal/derivation/divergence_returns.tsv`](formal/derivation/divergence_returns.tsv).

**Where it is consumed.** [CIRISServer](https://github.com/CIRISAI/CIRISServer), [CIRISPersist](https://github.com/CIRISAI/CIRISPersist), [CIRISEdge](https://github.com/CIRISAI/CIRISEdge), [CIRISVerify](https://github.com/CIRISAI/CIRISVerify) and [CIRISAgent](https://github.com/CIRISAI/CIRISAgent) implement it; [CIRISConformance](https://github.com/CIRISAI/CIRISConformance) checks them against it; [CEWP](https://github.com/CIRISAI/CEWP) is the platform it governs. Part of [CIRIS](https://ciris.ai).

## License and ethical use

CIRISConstitution is licensed under the **GNU AGPL-3.0** (see `LICENSE`). This project is intended
for **ethical use cases only**, as understood by the
[CIRIS Constitution](https://github.com/CIRISAI/CIRISConstitution). We state precisely how
that intention binds, because pretending a copyright license can carry it would be false:

- **The code license is pure AGPL-3.0, with no added restrictions.** The AGPL grants its
  freedoms without discrimination by field of use, and its terms (§7, §10) do not permit
  bolting an ethics clause onto it; a license modified to do so would no longer be the AGPL
  and would be incompatible with the ecosystem this project belongs to. The AGPL's network
  copyleft is itself the structural safeguard we rely on most: anyone operating a modified
  CIRISConstitution as a service must offer its source to that service's users.
- **The name is where the ethics gate is enforceable.** "CIRISConstitution" and the CIRIS marks
  (CIRIS is a trademark of CIRIS L3C) may be used only by deployments consistent with the
  CIRIS Constitution. Forks are welcome under the AGPL; calling an unethical deployment by
  this project's name is not.
- **The community is governed by the Constitution.** Contribution, maintainer support,
  partnership, and any commercial licensing beyond the AGPL are extended only to
  Constitution-aligned uses, at the maintainers' discretion.

If your use case needs a grant the AGPL does not give, the ethical-use review IS the
licensing conversation: contact the maintainers.

---

*Soli Deo Gloria.*
