#!/usr/bin/env python3
"""
The cases of the divergence manifest: for each place where shipped behaviour differs from the text, the rows that
tell the two apart, the named answer to ask, and the parameter each side gives the governed family. Read by
tools/build_divergences.py, which runs every case through tools/divergence_oracle.py (the kernel) and writes
manifests/divergences.json. A case is data: rows in the kernel's row form.

Each entry names its sources (text_conflicts rows, claims, rows of formal/derivation/seven_rankings_shipped.tsv).
`shipped.census` names the vendored census cell (formal/derivation/census_v61.tsv: prefix and column) whose words
the shipped value is; the build reads that cell and the check holds that the words recorded here still stand in it,
so a re-vendored census that has moved makes the entry stale and it is re-read or dropped.
`status` is `runnable` unless the entry says `stated` (with `reason` and a `gap` group) or `wording-only`.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "formal", "causal_kernel"))
_dwb, sys.dont_write_bytecode = sys.dont_write_bytecode, True
import kernel_path  # noqa: E402,F401   the kernel's models, in place (formal/vendor/kernel)
import seat as SEAT          # noqa: E402
import window as WN          # noqa: E402
import causal_kernel as CK   # noqa: E402
sys.dont_write_bytecode = _dwb
R = CK.row


# ---- row builders: every row is the kernel's own form --------------------------------------------------------------
def keyrec(id, k, typ="user", **kw):
    return R(id, "keyrec", k, (), identity_type=typ, family="key:record", **kw)


def fam(id, signer, family, names=(), **kw):
    return R(id, "fam", signer, names, family=family, **kw)


def wd(id, signer, target, names=(), **kw):
    return R(id, "withdraw", signer, tuple(names) + (target,), target=target, family="withdraws", **kw)


def root_seat(holder, scope, n=1, root="Rt"):
    """A root (its own founding row) and a seat it confers on `holder` over the root's key, with the holder's
    acceptance: the walk from a root the reader trusts (CC 3.4.7)."""
    rt = SEAT.offer("rt", root, root, "root", "@", "self")
    o = SEAT.offer("o%d" % n, root, holder, scope, root, "seat", names=("rt",), under="rt")
    a = SEAT.accept("a%d" % n, holder, "o%d" % n)
    return [rt, o, a]


def community(holder="A", gid="g"):
    """A community founded alone: its founder is its first duty holder (CC 4.5.4)."""
    return [SEAT.offer(gid, holder, (holder,), "duty", "@", "self")]


def group(keys=("A", "B", "C"), gid="g", protocol="strict"):
    """A group whose founding row is signed by every key it seats, declaring its counting protocol."""
    return [SEAT.offer(gid, keys[0], keys, "member", "@", "self", cosigners=tuple(keys[1:]), protocol=protocol)]


def ids(rows):
    return tuple(r["id"] for r in rows)


SIGNER = ("3_signer_rule",)
LIFE = ("9_lifecycle",)
REPL = ("10_replication",)
COSIGN = ("5_cosign_rule",)


def signer_entry(impl, family, sources, cc_ref, quote, text_dnf, shipped_dnf, shipped_words, rows, target,
                 census="auto", text_value=None, kind="signer", where="signer_rule", leaf=None):
    tg = {leaf: text_dnf, "*": [["any"]]} if leaf else text_dnf
    sg = {leaf: shipped_dnf, "*": [["any"]]} if leaf else shipped_dnf
    return {"implementer": impl, "family": family, "where": where, "kind": kind, "sources": sources,
            "cc_ref": cc_ref, "quote": quote, "text_value": text_value or text_dnf,
            "text_param": {"family": family, "gate": tg},
            "shipped_param": {"family": family, "gate": sg},
            "shipped_value": shipped_words, "census": (family, SIGNER[0]) if census == "auto" else census,
            "rows": rows, "ask": {"answer": "state", "target": target}}


def lifecycle_entry(impl, family, sources, cc_ref, quote, text_dnf, shipped_dnf, shipped_words, rows, target,
                    census="auto", extra_text=None, extra_shipped=None, kind="lifecycle", where="lifecycle.withdraws_by",
                    shipped_source=None):
    tp = {"family": family, "withdraws_by": text_dnf, **(extra_text or {})}
    sp = {"family": family, "withdraws_by": shipped_dnf, **(extra_shipped or {})}
    e = {"implementer": impl, "family": family, "where": where, "kind": kind, "sources": sources, "cc_ref": cc_ref,
         "quote": quote, "text_value": text_dnf, "text_param": tp, "shipped_param": sp, "shipped_value": shipped_words,
         "census": (family, LIFE[0]) if census == "auto" else census, "rows": rows, "ask": {"answer": "state", "target": target}}
    if shipped_source: e["shipped_source"] = shipped_source
    return e


def stated(impl, family, where, kind, sources, cc_ref, quote, shipped_words, gap, reason, census=None, shipped_source=None):
    return {"implementer": impl, "family": family, "where": where, "kind": kind, "sources": sources, "cc_ref": cc_ref,
            "quote": quote, "shipped_value": shipped_words, "census": census, "status": "stated", "gap": gap,
            "reason": reason, "shipped_source": shipped_source}


def wording(impl, family, where, sources, cc_ref, quote, shipped_words, reason, census=None, shipped_source=None):
    return {"implementer": impl, "family": family, "where": where, "kind": "wording-only", "sources": sources,
            "cc_ref": cc_ref, "quote": quote, "shipped_value": shipped_words, "census": census,
            "status": "wording-only", "reason": reason, "shipped_source": shipped_source}


Q347 = "a node, about itself or about a grant it holds | `infra:attest`"


def cases():
    E = []
    U = keyrec("ku", "U")                             # a registered key holding no seat
    # ---- signer: who may sign a row of the family ---------------------------------------------------------------
    E.append(signer_entry("persist", "watchlist:{id}", ["C365", "C388"], "CC 3.1.9.4",
        "Enable/disable is signed by the CC 4.5.5 `moderate`/`takedown` authority and revocable by `withdraws`",
        [["seat:moderate@group"], ["seat:takedown@group"]], [["registered"]], "any_registered x none x {}",
        community() + [U, fam("w", "U", "watchlist:{id}", ("g", "ku"), group="g")], "w"))
    E.append(signer_entry("persist", "age_self_declared:band:{band}:{version}", ["C364", "C422"], "CC 3.4.11",
        "Admitted iff the signer acts for the subject (the subject's own occurrence or an admitted occurrence of it).",
        [["self"]], [["registered"]], "any_registered x none x {}",
        [U, fam("d", "U", "age_self_declared:band:{band}:{version}", ("ku",), subject="S")], "d"))
    for family, census, row in (("observation:reachability", "auto", "o"), ("observation:result:{kind}", None, "r")):
        e = signer_entry("persist", family, ["C613"], "CC 3.1.9.4",
            "never emitted about, or on behalf of, another key",
            [["self"]], [["registered"]], "GAP: any_registered (family gate not built)",
            [U, fam(row, "U", family, ("ku",), subject="S")], row, census=census)
        if census is None: e["shipped_source"] = "formal/derivation/text_conflicts.tsv C613 (CIRISPersist to its 63.11.0)"
        E.append(e)
    E.append(signer_entry("persist", "wa_adjudication:{state}", ["C366"], "CC 3.1.9.4",
        "`petition` is the petitioner's own row that opens the ownership-reclaim ceremony",
        [["self"]], [["seat:wa@root"]], "seat_role(wa) quorum, re-derived from this node's state",
        [keyrec("kp", "P"), SEAT.offer("rt", "Rt", "Rt", "root", "@", "self"),
         fam("p", "P", "wa_adjudication:{state}", ("kp", "rt"), subject="P", root="Rt", leaf="petition")], "p",
        leaf="petition", where="signer_rule[leaf=petition]"))
    E.append(signer_entry("persist", "regime:{artifact}:{version}", ["C445", "C484"], "CC 3.1.9.2",
        "**reserved — substrate-steward-emitted**, the emitter rule pinned at mint per R2(a), so the ProducerSteward default never applies",
        [["type:substrate_persist"]], [["registered"]], "any_registered x none x {}",
        [U, fam("r", "U", "regime:{artifact}:{version}", ("ku",))], "r"))
    E.append(signer_entry("persist", "evidence:{suite}:{kind}:{cell}:{prefix}", ["C446"], "CC 3.1.5.5",
        "Emitted at `federation` scope by a key holding `infra:attest`, delegated by the root or conferred by an accord co-scrub of its key record",
        [["seat:infra:attest@root"]], [["registered"]], "any_registered x none x {}",
        [U, SEAT.offer("rt", "Rt", "Rt", "root", "@", "self"),
         fam("e", "U", "evidence:{suite}:{kind}:{cell}:{prefix}", ("ku", "rt"), root="Rt")], "e"))
    E.append(signer_entry("persist", "slashing:{outcome}", ["C447", "C458"], "CC 4.5.5",
        "A duty action (`takedown_notice`, `moderation:*`, `reconsideration:*`, `slashing:*`, `quarantine:*`) counts **iff** one holds **positively**",
        [["seat:slash@group"]], [["registered"]], "any_registered x none x {}",
        community() + [U, fam("s", "U", "slashing:{outcome}", ("g", "ku"), group="g")], "s"))
    E.append(signer_entry("persist", "consent:state:{stance}", ["C449", "C497"], "CC 3.4.5",
        "`consent:state:granted` / `consent:state:revoked`, `consent:scope:*`, `consent:stream:*` MUST be emitted by a `subject_key_id` of the target Contribution or a `delegates_to` chain rooted at one",
        [["self"], ["seat:consent:state@subject"]], [["self"], ["owner_of_subject"]], "self | owner_of_subject(for_key_id) x none x {}",
        [SEAT.offer("dl", "S", "D", "consent:state", "S", "self"), SEAT.accept("da", "D", "dl"),
         fam("c", "D", "consent:state:{stance}", ("dl", "da"), subject="S", leaf="granted")], "c",
        leaf="granted", where="signer_rule[stance=granted|revoked]"))
    E.append(signer_entry("persist", "consent:state:{stance}", ["C450", "C485"], "CC 3.4.5",
        "**`consent:state:expired`** is signed by the node that holds the grant and saw it lapse, under `infra:attest`",
        [["seat:infra:attest@root"]], [["self"], ["owner_of_subject"]], "self | owner_of_subject(for_key_id) x none x {}",
        root_seat("N", "infra:attest") + [fam("x", "N", "consent:state:{stance}", ("a1",), subject="S", root="Rt", leaf="expired")],
        "x", leaf="expired", where="signer_rule[stance=expired]"))
    E.append(signer_entry("persist", "consent:community_trust", ["C496"], "CC 3.3.1",
        "The node-authored form stays valid, and the fold below groups both forms by `attested_key_id`.",
        [["owner_of_subject"], ["self"]], [["owner_of_subject"]], "owner_of_subject (binding in force at the signed instant) x none x {}",
        [fam("t", "N", "consent:community_trust", (), subject="N")], "t"))
    E.append(signer_entry("persist", "takedown_notice:{basis}", ["C521", "C536"], "CC 4.5.5",
        "the content's **authoritative** subject set `subject_of(content_sha256)`",
        [["subject_of_content"], ["seat:takedown@group"]], [["seat:takedown@group"]],
        "seat_role(takedown) x delegates_to(takedown) x {} (takedown: outside vocabulary)",
        community() + [fam("ct", "X", "content", (), subjects=("S",)),
                       fam("n", "S", "takedown_notice:{basis}", ("g", "ct"), group="g", content="ct")], "n"))
    E.append(signer_entry("persist", "community:listing", ["C566"], "CC 3.1.1",
        "signed by a current `moderate`-holder of the community it names; one live row per community",
        [["seat:moderate@group"]], [["seat:moderate@group"], ["seat:founder@group"]],
        "seat_role(moderate) | founder (founder: outside vocabulary) x none x {}",
        [SEAT.offer("g", "F", ("F",), "founder", "@", "self"), fam("l", "F", "community:listing", ("g",), group="g")], "l"))
    E.append(signer_entry("persist", "system:*", ["C486", "C564"], "CC 3.4.7", Q347,
        [["component_of_subject", "seat:infra:attest@root"]], [["type:substrate_persist"]],
        "PROSE: identity_type contains substrate_persist (no vocabulary value) x none x {}",
        [keyrec("ke", "E", "substrate_edge", node="N")] + root_seat("E", "infra:attest")
        + [fam("sy", "E", "system:*", ("ke", "a1"), subject="N", root="Rt")], "sy"))
    # the reserved families still gated on a declared type or the undivided attest (C564, formal/derivation/seat_duties.tsv)
    typed = ["audit_chain:hash_continuity", "corpus_health:n_eff_measurable", "federation_directory:replication_lag",
             "identity_continuity:relational_anchor", "hard_case:{kind}"]
    for f in typed:
        E.append(signer_entry("persist", f, ["C564"], "CC 3.4.7", Q347, [["seat:infra:attest@root"]], [["type:substrate_persist"]],
            "PROSE: identity_type contains substrate_persist", [keyrec("kn", "N", "substrate_persist"),
             SEAT.offer("rt", "Rt", "Rt", "root", "@", "self"), fam("h", "N", f, ("kn", "rt"), subject="N", root="Rt")], "h"))
    for f in ["detection:correlated_action:{axis}", "detection:distributive:access:{resource_type}",
              "detection:hash_chain_integrity", "detection:intra_agent_consistency", "detection:{detector}"]:
        E.append(signer_entry("persist", f, ["C564"], "CC 3.4.7", "`infra:detect`",
            [["seat:infra:detect@root"]], [["type:lenscore_detector", "seat:infra:detect@root"]],
            "PROSE: identity_type contains lenscore_detector x delegates_to(infra:detect)",
            [keyrec("kd", "D")] + root_seat("D", "infra:detect") + [fam("h", "D", f, ("kd", "a1"), root="Rt")], "h"))
    # ---- names the text retires or renames with no alias: the registry refuses a row of the name, the shipped store keeps it
    VENDORED = "constitution/vendor/evidence/CIRISPersist.cc_impl.tsv"
    for f, srcs, cc, q, sdnf, sw, rows in [
        ("transparency_log:cosigned:{tree_size}", ["CLM-witness-emitter"], "CC 3.4.10",
         "A row of one of those names is refused `namespace_family_unregistered`",
         [["type:witness", "seat:infra:attest_assurance@root"]],
         "seat_role(attest) x delegates_to(infra:attest_assurance) x {}; + identity_type contains witness",
         [keyrec("kw", "W", "witness")] + root_seat("W", "infra:attest_assurance")
         + [fam("h", "W", "transparency_log:cosigned:{tree_size}", ("kw", "a1"), root="Rt")]),
        ("transparency_log:inclusion", ["CLM-witness-emitter"], "CC 3.4.10",
         "A row of one of those names is refused `namespace_family_unregistered`", [["registered"]],
         "any_registered x none x {}", [keyrec("ka", "A"), fam("h", "A", "transparency_log:inclusion", ("ka",))]),
        ("transparency_log:consistency", ["CLM-witness-emitter"], "CC 3.4.10",
         "A row of one of those names is refused `namespace_family_unregistered`", [["registered"]],
         "any_registered x none x {}", [keyrec("ka", "A"), fam("h", "A", "transparency_log:consistency", ("ka",))]),
        ("lineage_witness:{stage}", ["CLM-lineage-witness-consent"], "CC 3.1.3",
         "a row under the stem `lineage_witness:` is refused `namespace_family_unregistered`", [["registered"]],
         "GAP: any_registered (family gate not built)", [keyrec("ka", "A"), fam("h", "A", "lineage_witness:{stage}", ("ka",))]),
        ("delivery_receipt:{stream_id}", ["CLM-reservation-delivery"], "CC 3.1.7",
         "So is a stem marked `kind: retired`, under which no family stands", [["registered"]],
         "GAP: any_registered (CC reserves; no gate)", [keyrec("ka", "A"), fam("h", "A", "delivery_receipt:{stream_id}", ("ka",))]),
        # the census carries no row of this name: the shipped value is read from the vendored evidence of the store's release
        ("cosign:{state}", ["CLM-cosign-collection-held"], "CC 3.1.3",
         "a row under the stem `cosign:` is refused `namespace_family_unregistered`", [["seat:member@group"]],
         "a peer-fed pending or signature statement signed by a member is admitted and counts nothing (src/federation/cosign.rs#admit_row)",
         group() + [fam("h", "A", "cosign:{state}", ("g",), group="g", head=("g",))]),
    ]:
        E.append({"implementer": "persist", "family": f, "where": "family name", "kind": "door", "sources": srcs, "cc_ref": cc,
                  "quote": q, "text_value": "refused by name: the registry carries no family of this name",
                  "text_param": {"family": f, "refuse": ["family_unregistered"]},
                  "shipped_param": {"family": f, "gate": sdnf}, "shipped_value": sw,
                  "census": None if f == "cosign:{state}" else (f, SIGNER[0]),
                  "rows": rows, "ask": {"answer": "state", "target": "h"},
                  "note": "formal/derivation/census_names.tsv records how the census row of this name is read"})
        if f == "cosign:{state}":
            E[-1]["shipped_source"] = VENDORED + " CLM-cosign-collection-held (the store's release pinned there; the census carries no row of this name)"
            E[-1]["note"] = "formal/derivation/census_names.tsv records that the census carries no row of this name"
    for f, duty, srcs in [("age_assurance:{level}:{band}:{version}", "assure:age", ["C423", "C483", "C564"]),
                          ("capacity_assurance:{level}:{domain}:{band}:{version}", "assure:capacity", ["C483", "C564"]),
                          ("capacity_assurance:reversible_excluded:{domain}:{version}", "assure:capacity", ["C483", "C564"]),
                          ("capacity_assurance:reversible_pending:{domain}:{version}", "assure:capacity", ["C483", "C564"])]:
        E.append(signer_entry("persist", f, srcs, "CC 3.4.7", "`%s`" % duty,
            [["seat:%s@root" % duty, "not_subject"]], [["type:witness", "seat:infra:attest_assurance@root", "not_subject"]],
            "seat_role(attest) x delegates_to(infra:attest_assurance", [keyrec("kw", "W", "witness")]
            + root_seat("W", "infra:attest_assurance") + [fam("h", "W", f, ("kw", "a1"), root="Rt", subject="S")], "h"))
    # ---- lifecycle: who may withdraw ----------------------------------------------------------------------------
    E.append(lifecycle_entry("persist", "watchlist:{id}", ["C365"], "CC 3.1.9.4",
        "Enable/disable is signed by the CC 4.5.5 `moderate`/`takedown` authority and revocable by `withdraws`",
        [["attester"]], [["attester"], ["subject"]], "withdraws_by: {attester, subject}",
        [fam("w", "A", "watchlist:{id}", (), subjects=("S",)), wd("x", "S", "w")], "w"))
    E.append(lifecycle_entry("persist", "quarantine:{state}", ["C370"], "CC 3.1.9.2",
        "Subject-scoped quarantine marker: **slash-duty-holder-only** emitter.",
        [["attester"]], [["attester"], ["subject"]], "withdraws_by: {attester, subject}",
        [fam("q", "A", "quarantine:{state}", (), subject="S", leaf="withhold"), wd("x", "S", "q")], "q"))
    E.append(lifecycle_entry("persist", "revocation:{entity_type}:{reason}", ["C551"], "CC 3.1.1",
        "Entity revocation (`agent` / `partner` / `license`). Immediate, non-rollbackable.",
        [], [["attester"]], "withdraws_by: {attester}",
        [fam("v", "A", "revocation:{entity_type}:{reason}", (), subject="S"), wd("x", "A", "v")], "v"))
    E.append(lifecycle_entry("persist", "objection:{state}", ["C476"], "CC 4.5.13",
        "The act is lifted when a strict majority of the members seated at the head the act names, the act's author apart, has objected within the 48-hour window.",
        [["attester"]], [["attester"], ["subject"]], "withdraws_by: {attester, subject}",
        [fam("ob", "M", "objection:{state}", (), subject="X"), wd("x", "X", "ob")], "ob"))
    E.append(signer_entry("persist", "trust:{job}:{version}", ["C499"], "CC 3.2",
        "The acceptance edge is a person's row: any live key of the person's roster signs it as that person",
        [["seat:member@person"]], [["self"]], "accepts: self (node -> root)",
        [SEAT.offer("p", "D1", ("D1", "D2"), "member", "@", "self", cosigners=("D2",)),
         fam("ac", "D2", "trust:{job}:{version}", ("p",), subject="N", person="p", leaf="accepts")], "ac",
        leaf="accepts", where="signer_rule[leaf=accepts]"))
    E.append(lifecycle_entry("persist", "trust:{job}:{version}", ["C507"], "CC 2.4",
        "so no single signer and no subject can retire a community, un-name a charter or retract a roster event",
        [["count:protocol@group"]], [["attester"], ["subject"]], "withdraws_by: {attester, subject}",
        group() + [fam("ch", "A", "trust:{job}:{version}", ("g",), group="g", head=("g",), subject="B", leaf="charter"),
                   wd("x", "A", "ch", head=("g",), group="g")], "ch", where="lifecycle.withdraws_by[leaf=charter]"))
    E.append(lifecycle_entry("persist", "(default row)", ["C552"], "CC 2.4.1.1",
        "An affiliation withdraws no statement about itself, whatever the statement.",
        [["attester"]], [["attester"], ["subject"]], '"withdraws_by": "{attester, subject}"',
        [fam("st", "A", "(default row)", (), subject="Aff"), wd("x", "Aff", "st")], "st", census=None,
        where="lifecycle.withdraws_by[subject=affiliation]",
        shipped_source="formal/derivation/family_default_row.json withdraws_by (the census reading)"))
    E.append(lifecycle_entry("persist", "membership:{stage}", ["C494", "C506"], "CC 3.1.3.2",
        "The inviter withdraws a proposal with the ordinary `withdraws`.",
        [["attester"]], [["count:protocol@group"]], "withdraws_by: {cosigned}",
        group() + [fam("pr", "A", "membership:{stage}", ("g",), group="g", head=("g",), leaf="proposal"),
                   wd("x", "A", "pr", head=("g",), group="g")], "pr", where="lifecycle.withdraws_by[leaf=proposal]"))
    E.append(lifecycle_entry("persist", "ownership:{relation}:{target_kind}:{version}", ["C346"], "CC 3.2",
        "A rule-2 or rule-4 `withdraws` against a live owner-binding concludes nothing unless it carries a `wa_adjudication_ref`.",
        [["ref"]], [["ref"]], "withdraw: when(verb=withdraw,has=wa_adjudication_ref) ... else refuse",
        [fam("ob", "O", "ownership:{relation}:{target_kind}:{version}", (), subject="N"), wd("x", "N", "ob")], "x",
        census=None, extra_shipped={"refuse": ["withdraw_without_ref"]}, kind="door", where="transition withdraw guard",
        shipped_source="manifests/transitions.json ownership:{relation}:{target_kind}:{version} withdraw guard (text_conflicts C346 side_b)"))
    # ---- cosign / count: a group's act takes the group's count ----------------------------------------------------
    for impl, f, srcs, cc, q, sw, cen, where in [
        ("persist", "goal:{scale}", ["C469", "C508"], "CC 3.1.9.7",
         "A member votes for the Goal by cosigning it, and the row counts only when its full scrub set meets the group's protocol over the members at the head the row names",
         "none", ("goal:{scale}", COSIGN[0]), "cosign_rule"),
        ("persist", "mesh_config:{key}", ["C509"], "CC 4.2.1",
         "**Durable** settings are earned by **quorum, never by having been exercised**.", "none",
         ("mesh_config:{key}", COSIGN[0]), "cosign_rule[form=durable]"),
        ("persist", "ownership:{relation}:{target_kind}:{version}", ["C371"], "CC 3.2",
         "It is cosigned under that affiliation's protocol", "none",
         ("ownership:{relation}:{target_kind}:{version}", COSIGN[0]), "cosign_rule[owner=organisation]"),
        ("persist", "licensure:{authority_id}", ["C432"], "CC 2.4.1.3",
         "A `licensure:{community_key_id}` row is a **cosigned row** ([CC 2.4](#2.4)) whose protocol source is the authority named in the dimension.",
         "none", ("licensure:{authority_id}", COSIGN[0]), "cosign_rule[authority=organisation]"),
        ("persist", "accord:lifecycle:{kind}", ["C457"], "CC 4.2.1.3",
         "**It is a counted row of a strict majority of the standing roster**", "none",
         ("accord:lifecycle:{kind}", COSIGN[0]), "cosign_rule"),
    ]:
        e = signer_entry(impl, f, srcs, cc, q, [["count:protocol@group"]], [["seat:member@group"]], sw,
                         group() + [fam("h", "A", f, ("g",), group="g", head=("g",))], "h", census=cen, kind="cosign", where=where)
        if cen is None:
            e["shipped_source"] = "manifests/transitions.json transport:canonical_rebind supersede (text_conflicts C471 side_b)"
        E.append(e)
    # an occurrence evicting another: the self-roster door, not one occurrence's act (C412)
    for impl, srcs in [("persist", ["C412"])]:
        E.append({"implementer": impl, "family": "identity:occurrence", "where": "transition withdraw policy", "kind": "count",
                  "sources": srcs, "cc_ref": "CC 3.3.6",
                  "quote": "No single occurrence evicts at once with no window: that unilateral configuration is one a thief wins in two steps.",
                  "text_value": "self_roster_evict: a strict majority of the occurrences, or the lone path's window",
                  "text_param": {"family": "identity:occurrence", "policy": {"occurrence_evict": ["strict", 1, 2]}},
                  "shipped_param": {"family": "identity:occurrence", "policy": {"occurrence_evict": ["one", 1, 1]}},
                  "shipped_value": "selfAct" if impl == "tooling" else "withdraws_by: {attester, subject} via signer_acts_for identity",
                  "census": ("identity:occurrence", LIFE[0]) if impl == "persist" else None,
                  "shipped_source": "manifests/transitions.json identity:occurrence withdraw policy selfAct (tools/build_transitions.py)" if impl == "tooling" else None,
                  "rows": [SEAT.offer("g", "A", ("A", "B"), "member", "@", "self", cosigners=("B",)),
                           SEAT.unseat("u", "A", "B", "member", "g", "group", names=("g",), head=("g",), policy="occurrence_evict")],
                  "ask": {"answer": "stands", "key": "B", "scope": "member", "obj": "g"}})
    # ---- audience ----------------------------------------------------------------------------------------------------
    for f, srcs, cc, q in [("census:share:{class}", ["C383"], "CC 6.1.9", "placed at the signer's own `self` and at that recipient, and nowhere else"),
                           ("census:member:share", ["C465"], "CC 3.1.3", "**Yes — addressed:** a member of the room; reach is the named tally member only")]:
        E.append({"implementer": "persist", "family": f, "where": "replication.audience", "kind": "audience", "sources": srcs,
                  "cc_ref": cc, "quote": q, "text_value": "addressed", "census": (f, REPL[0]),
                  "shipped_value": "targeted -> cohort_plus_subjects(full) (refers-to: attested, subjects, for_key_id)",
                  "text_param": {"family": f, "audience": "addressed"}, "shipped_param": {"family": f, "audience": "cohort_plus_subjects"},
                  "rows": group(("A", "T", "M")) + [fam("sh", "A", f, ("g",), group="g", for_key="T")],
                  "ask": {"answer": "audience", "target": "sh", "reader": "M"}})
    E.append({"implementer": "persist", "family": "identity:occurrence", "where": "replication.audience", "kind": "audience",
              "sources": ["C464"], "cc_ref": "CC 5.4.6",
              "quote": "A node offers an `identity:occurrence:v1` row to a peer only when it would also relay the row's attester key to that peer",
              "text_value": "the audience the attester's owner-binding reaches", "census": ("identity:occurrence", REPL[0]),
              "shipped_value": "audience: PROSE key-plane reach (Plane::KeyRecord cells; the carrier: everyone)",
              "text_param": {"family": "identity:occurrence", "audience": "attester_relayed"},
              "shipped_param": {"family": "identity:occurrence", "audience": "everyone"},
              "rows": group(("O", "K")) + [fam("b", "O", "self:delegates_to", ("g",), group="g", tier="cohort"),
                                           fam("oc", "K", "identity:occurrence", ("b",), binding="b")],
              "ask": {"answer": "audience", "target": "oc", "reader": "P"}})
    # ---- door: a check that reads another row concludes nothing, it does not refuse ---------------------------------
    E.append(signer_entry("persist", "capacity:{factor}", ["CLM-capacity-consent-gate"], "CC 3.4.5",
        "A `capacity:*` row MUST name that grant in `refs`, under the also role `cites`.",
        [["grant_named"]], [["subject_grant_held"]], "admission reads the subject's grants; the scoring row names none",
        [fam("gr", "S", "consent:state:{stance}", (), scope="analyze"),
         fam("cp", "L", "capacity:{factor}", (), subject="S", needs_scope="analyze")], "cp",
        census=None, kind="door", where="consent gate"))
    E[-1]["text_param"]["refuse"] = ["names_no_grant"]
    E[-1]["shipped_source"] = "constitution/claims.tsv CLM-capacity-consent-gate (check_capacity_consent_admission)"
    # ---- the emitter of a reaction (tooling) ----------------------------------------------------------------------
    # ---- owed: what a window's close does -------------------------------------------------------------------------
    E.append({"implementer": "tooling", "family": "takedown_notice:{basis}", "where": "reaction on close(withhold)", "kind": "window",
              "sources": ["C377"], "cc_ref": "CC 4.5.3",
              "quote": "**Inside the window** the bytes are still held: serving resumes, the hard-delete sweep skips them",
              "text_value": "on close(withhold) unless fold(notice_voided) -> do destroy_bytes",
              "shipped_value": "on close(withhold): do destroy_bytes, force must, with no unless",
              "shipped_source": "manifests/reactions.json takedown_notice:{basis} (formal/derivation/reaction_text.tsv)", "census": None,
              "text_param": {"family": "takedown_notice:{basis}", "owed": "withhold_close", "unless": "notice_voided"},
              "shipped_param": {"family": "takedown_notice:{basis}", "owed": "withhold_close"},
              "rows": [fam("n", "A", "takedown_notice:{basis}", ()), R("l", "landing", "A", ("n",), says="withhold"),
                       R("v", "reversal", "A", ("n",))],
              "ask": {"answer": "owed"},
              "note": "stays: no fold or reaction word reads a row that names this one with a stated outcome, so the close cannot skip a reversed or lifted notice (a named limit in CC 8.3.4)"})
    # ---- folds ------------------------------------------------------------------------------------------------------
    def fold_entry(impl, f, srcs, cc, q, name, tmode, smode, sw, rows, ask, where="fold", census=None, src=None):
        return {"implementer": impl, "family": f, "where": where, "kind": "fold", "sources": srcs, "cc_ref": cc, "quote": q,
                "text_value": tmode, "shipped_value": sw, "census": census, "shipped_source": src,
                "text_param": {"family": f, "fold": name, "mode": tmode}, "shipped_param": {"family": f, "fold": name, "mode": smode},
                "rows": rows, "ask": dict(ask, answer="fold")}
    E.append(fold_entry("persist", "consent:community_trust",
        ["seven_rankings item 1", "CLM-consent-community-trust", "CLM-consent-community-trust-owner-authored"], "CC 3.3.1",
        "**Each party's consent is its own**, and each party's rows are folded apart from every other party's.",
        "consent_capture", "per_party", "one_boundary",
        "the latest admitted revocation of any party is R; among grants after R the latest asserted_at wins (fold_community_trust)",
        [fam("g0", "B", "consent:community_trust", (), leaf="grant", at=0), fam("g1", "A", "consent:community_trust", (), leaf="grant", at=1),
         fam("r2", "B", "consent:community_trust", (), leaf="revoke", at=2), fam("g3", "A", "consent:community_trust", (), leaf="grant", at=3)],
        {"bound": ["A", "B"]}, src="constitution/claims.tsv CLM-consent-community-trust; impl:CIRISPersist fold_community_trust"))
    E.append(fold_entry("persist", "key:revocation", ["seven_rankings item 3", "CLM-merge"], "CC 2.4.1.1",
        "Where a key carries multiple revocations the effective bound is the **minimum** `revoked_after` across all of them",
        "revocation_bound", "minimum", "ranked", "revocations ranked by quorum_weight, then signed timestamp, then content hash",
        [fam("r1", "A", "key:revocation", (), leaf="revocation", subject="K", revoked_after=10, weight=1, at=5),
         fam("r2", "B", "key:revocation", (), leaf="revocation", subject="K", revoked_after=20, weight=2, at=6)],
        {"key": "K", "signed_at": 15}, src="constitution/claims.tsv CLM-merge; impl:CIRISPersist check_partner_record_revision"))
    E.append(fold_entry("persist", "licensure:{authority_id}", ["seven_rankings item 4", "CLM-merge"], "CC 5.3.2.3",
        "At equal weight the more restrictive state stands: `revoked` > `suspended` > `active`.",
        "licence_merge", "weight_then_state", "weight_time_hash", "quorum_weight, then signed timestamp, then content hash",
        [fam("l1", "A", "licensure:{authority_id}", (), leaf="licence", status="revoked", weight=1, at=1),
         fam("l2", "B", "licensure:{authority_id}", (), leaf="licence", status="active", weight=1, at=2)],
        {}, src="constitution/claims.tsv CLM-merge"))
    E.append(fold_entry("persist", "quarantine:{state}",
        ["seven_rankings item 5", "CLM-quarantine-marker-not-command", "CLM-quarantine-serve-consult"], "CC 3.1.9.2",
        "**a withhold outranks a release whatever their instants**. The withhold holds until a release names the withhold it lifts.",
        "quarantine", "release_names", "latest_then_withhold", "withhold beats release at a same-instant tie (fold_quarantine)",
        [fam("w", "A", "quarantine:{state}", (), leaf="withhold", at=1), fam("rl", "B", "quarantine:{state}", (), leaf="release", at=2)],
        {}, src="constitution/claims.tsv CLM-quarantine-marker-not-command; impl:CIRISPersist fold_quarantine"))
    E.append(fold_entry("persist", "ballot:moderator_acceptance", ["seven_rankings item 6", "CLM-moderator-election"], "CC 4.5.13",
        "Two acceptances over different sets of equal size are a tie, and neither seats anyone.",
        "acceptance", "larger_then_nobody", "larger_then_digest", "the valid acceptance over the larger set, then the smaller digest",
        [fam("acc1", "X", "ballot:moderator_acceptance", (), leaf="acceptance", ballots=["b1", "b2"], seats="X"),
         fam("acc2", "Y", "ballot:moderator_acceptance", (), leaf="acceptance", ballots=["b1", "b3"], seats="Y")],
        {}, src="constitution/claims.tsv CLM-moderator-election (staged:CIRISPersist#1195)"))
    E.append(fold_entry("persist", "*reader:enumerated", ["seven_rankings item 7", "CLM-nsproc-aggregation-policy"], "CC 4.4.3.34",
        "The reader aggregates per (`dimension`, `attested_key_id`) tuple, over trusted attesters, by the polarity defaults of [CC 4.4.2](#4.4.2).",
        "enumerated", "reader_trust", "most_recent", "most-recent by an authorized attester",
        [R("ca", "claim", "A", (), subject="S", dim="d", value="x", at=2), R("cb", "claim", "B", (), subject="S", dim="d", value="y", at=1),
         R("tr", "trust", "Rd", (), to="B", scope="any")],
        {"reader": "Rd", "subject": "S", "dim": "d"}, src="constitution/claims.tsv CLM-nsproc-aggregation-policy (staged:CIRISPersist#803)"))
    E.append(fold_entry("tooling", "age_assurance:{level}:{band}:{version}", ["C548"], "CC 3.4.11",
        "A subject's declaration of a lower band lowers the reading, and no declaration raises a witness's band.",
        "age_band", "witness_then_self_lowers", "rank", "pick=rank(government>provider>self)",
        [fam("aw", "W", "age_assurance:{level}:{band}:{version}", (), leaf="witness", level="provider", band="adult", subject="S"),
         fam("as", "S", "age_self_declared:band:{band}:{version}", (), leaf="self", level="self", band="minor", subject="S")],
        {"subject": "S"}, src="formal/derivation/fold_text.tsv age fold (tools/fold_grammar.py has no picker)"))
    E[-1]["note"] = "stays: the fold grammar has no picker for the lower of the witness band and a self-declared lower band (a named limit in CC 8.3.4)"
    E.append(fold_entry("persist", "ownership:{relation}:{target_kind}:{version}", ["C208"], "CC 3.4.7.3",
        "The steward set therefore has **at most one** member: the granter of the one live owner-binding.",
        "stewards_of", "binding_only", "binding_and_occurrence", "the steward fold admits on the identity_occurrence anchor",
        [SEAT.offer("ob", "K", "O", "owner", "K", "self", cosigners=("O",)),
         fam("io", "X", "identity:occurrence", (), leaf="identity_occurrence", subject="K")],
        {"key": "K"}, where="fold:stewards_of", src="formal/derivation/text_conflicts.tsv C208 (the store's steward fold, read by the conflict row)"))
    E.append(signer_entry("persist", "takedown_notice:{basis}", ["C307"], "CC 2.4.1.1",
        "authorised by a cosigned `takedown_notice` under the trust root's `consensus_protocol` with basis `steward_purge`",
        [["count:protocol@group"]], [], "steward_purge leaf: none (held shut)",
        group() + [SEAT.cosign("cb", "B", "n", names=("g",)),
                   fam("n", "A", "takedown_notice:{basis}", ("g", "cb"), group="g", head=("g",), leaf="steward_purge")], "n",
        leaf="steward_purge", kind="cosign", where="signer_rule[leaf=steward_purge]"))
    e = signer_entry("persist", "(default row)", ["C331"], "CC 2.1",
        "A row naming a key outside its audience concludes nothing",
        [["subjects_in:group"]], [["any"]], '"in_audience": "no"',
        group(("A", "B")) + [fam("t", "A", "(default row)", ("g",), group="g", head=("g",), subjects=("X",))], "t",
        census=None, kind="subject", where="subject_rule.in_audience")
    e["shipped_source"] = "formal/derivation/family_default_row.json subject_rule in_audience (the census reading, 144 code-v61 cells)"
    e["note"] = ("the text says refused; the check reads the roster at the row's head, another row, so the kernel concludes "
                 "nothing rather than refusing (KERNEL.md section 3)")
    E.append(e)
    e = signer_entry("persist", "moderation:{allegation_type}", ["C439", "C481"], "CC 8.11.9", "OPTIONAL on moderation:*",
        [["any"]], [["any"]], "moderation subject digest required", [fam("m", "A", "moderation:{allegation_type}", ())], "m",
        census=("moderation:{allegation_type}", "7_body"), kind="door", where="body.subject_digest")
    e["shipped_param"]["refuse"] = ["missing_subject_digest"]
    E.append(e)
    # ---- stated: the kernel model cannot express it ------------------------------------------------------------------
    E.append(stated("persist", "(targeted rows)", "refusal token", "door", ["C104"], "CC 2.1",
        "A targeted row naming a third party in `attested_key_id` is refused at admission", "no token in CC 3.1.3.2's list",
        "wire", "the case is a refusal by the row alone and the kernel gives it (refused); what differs is the token's name on the wire"))
    E.append(stated("persist", "key:record", "scrub_key_id", "signer", ["C359"], "CC 3.1.3",
        "**Yes — self only, by possession**; every other row is admitted only once its signer's `key:record` is held (retryable otherwise)",
        "an anchor scrub may differ from the subject (KeyRecord in constitution/signed_object.tsv)", "wire",
        "which field carries an anchor's signature is the signed object's byte form; the kernel's row has one signer and cosigners"))
    E.append(stated("persist", "(any, under legal_hold)", "erasure_route", "lifecycle", ["C453"], "CC 4.4.3.29",
        "or under a `legal_hold` ([CC 4.4.3.12](#4.4.3.12)), the `withdraws` is admitted and recorded, and the descent it would force is refused with reason",
        "legal_hold: none in code", "storage",
        "the withdraws is admitted in both; what differs is the erasure descent, a storage act the kernel does not model"))
    E.append(stated("agent", "(agent conduct)", "CC 7.4 stop", "door", ["C562"], "CC 7.4",
        "An agent that finds itself one step from a lethal act — holding a target, a trigger, a release, or the computation another system would fire on — stops.",
        "nothing detects that situation; none of the ten verbs is a stop", "outside the kernel",
        "recognising one step from a lethal act is the agent's reading of its task, not a function of rows"))
    E.append(stated("persist", "moderation:{allegation_type}", "replication.audience", "audience", ["C384"], "CC 4.5.5",
        "A duty-holder's record MAY withhold the reporter's identity and the report's content from the person named",
        "targeted -> cohort_plus_subjects(full) (refers-to: attested, subjects, for_key_id)", "no field-level audience",
        "the subject is served the row's existence and some fields and not others; the model's audience is of a whole row",
        census=("moderation:{allegation_type}", REPL[0])))
    E.append(stated("tooling", "membership:{stage}", "guard[leaf=widening on a stalled roster]", "door", ["C492"], "CC 3.2",
        "So a stalled roster admits **exactly one row kind without that count**: a widening whose only change is the addition of a **founder** seat.",
        "when(leaf=widening) (one trust:confers@landed[...] else refuse & type(signer,user) else refuse ...)", "no such answer",
        "a stalled roster (T7) is no answer of the kernel model and no condition of the guard grammar; its condition reads a count of active founders over a margin (a named limit in CC 8.3.4)",
        shipped_source="tools/guard_grammar.py; manifests/transitions.json membership:{stage} attest guard"))
    E.append(stated("persist", "consent:partnership_grant, consent:partnership_accept", "fold:ratified_pair", "fold",
        ["seven_rankings item 2"], "CC 2.3.2.4",
        "this predicate is **consumer policy**, NOT registry-normative",
        "no claim and no model states the shipped rule", "no shipped value",
        "no claim, census cell or model records what the shipped store does with two halves, so there is no shipped verdict to compute"))
    E.append(stated("persist", "licensure:{authority_id}", "freshness.W", "freshness", ["C372"], "CC 2.6.7",
        "The substrate MUST refuse such a row whose `asserted_at` precedes the receiver's clock by more than `W`",
        "receipt future-skew <=5 min, us resolution (check_instant_binding); no W",
        "time", "the text checks the row's age at the node that first receives it and refuses one older than W; the shipped door "
        "applies no W. A window timed from a signed instant and judged at receipt is neither of the kernel's two notions of time "
        "(a row's own end, a window with a landing); KERNEL.md 5 leaves such clocks without a meaning",
        census=("licensure:{authority_id}", "8_freshness")))
    for impl, sw, why, src in [
        ("persist", "no reader of the binding's signed profile", "the guard reads the binding's signed `profile` (CC 5.3.3.5); the shipped store reads no such member, and the kernel's rows carry no binding",
         "CC 8.10 card guard (text_conflicts C433); the implementer's answer for the edition"),
        ("edge", "a binding that states `profile` and is only ever signed best-effort; no rule reads the member",
         "the guard reads the binding's signed `profile` (CC 5.3.3.5); the binding the edge ships states the member since its release 47.0.0, "
         "the edge signs best-effort bindings only, and no shipped rule reads the member to decide whether a head counts",
         "CC 8.10 card guard (text_conflicts C433); CIRISEdge src/call/auth.rs StreamKeyBinding::profile at v47.10.1, and the implementer's answer for the edition"),
    ]:
        E.append(stated(impl, "delivery_ack:{stream_id}", "guard[accountable stream]", "door", ["C433"], "CC 5.3.3.11",
            "For an accountable stream the head counts only once it is published", sw, "wire", why,
            shipped_source=src))
    E.append(stated("persist", "(occurrence revocation, cosign:signature)", "attestation_id form", "door", ["C443"], "CC 8.11.17",
        "sha256(domain ‖ JCS(object))", "attestation_id typed uuid in manifests/signed_object.cddl", "wire",
        "how a 32-byte digest id folds to the uuid form is a byte form, not a row", shipped_source="manifests/signed_object.cddl uuid"))
    # ---- wording only: a claim's or a table's words differ and behaviour does not ------------------------------------
    for f in ["ledger:head:{unit}:{version}", "ledger:checkpoint:{unit}:{version}", "ledger:promotion:{version}"]:
        E.append(wording("persist", f, "reserved_rule", ["C363"], "CC 3.1.3",
            "**Yes:** the ledger's single owner (the steward-bound identity of its `ledger_id` triple); no delegate writes",
            "or a delegate under its declared serialization discipline",
            "the census reserved_rule words admit a delegate; its signer cell admits self only ('CC delegate arm: GAP'), so no row tells them apart",
            census=(f, "reserved_rule")))
    # ---- the head a row names, not a signed instant: a removal in the row's past signed at a later instant ------------
    def removed_later(act, leaf=None):
        """A group of three; C is removed by a count whose row is signed at 5; then an act by A and C names that
        removal as its head and is signed at 3. Over the head it names C is no member; as of its instant C still is."""
        kw = {"leaf": leaf} if leaf else {}
        return group() + [SEAT.unseat("u", "A", "C", "member", "g", "group", names=("g",), head=("g",), policy="strict",
                                      cosigners=("B",), at=5)] + [act(kw)]
    for f, leaf, srcs, cc, q, cen, sw, where in [
        ("group:roster", None, ["CLM-cosigned-rows"], "CC 2.4",
         "judged on the *receiver's own* fold over the members at the roster head the row names",
         ("group:roster", SIGNER[0]), "roster_member(at)", "cosign_rule count"),
        ("membership:{stage}", "widening", ["CLM-roster-event-fresh", "CLM-cosigned-rows"], "CC 3.3.4",
         "A widening or removal names the roster head it extends, and its signers are counted over the members at that head.",
         ("membership:{stage}", SIGNER[0]), "widening/removal: roster_member(at) cosigned", "roster event signers"),
    ]:
        rows = removed_later(lambda kw: fam("h", "A", f, ("u",), group="g", head=("u",), cosigners=("C",), at=3, **kw), leaf)
        E.append(signer_entry("persist", f, srcs, cc, q, [["count:protocol@group"]], [["count_at:protocol@group"]], sw,
                              rows, "h", census=cen, kind="count", where=where, leaf=leaf))
        E[-1]["note"] = "the removal is in the act's causal past and carries the later signed instant"
    # licensure as the implementer reads its release: counted under the authority's protocol, with two differences
    lic = "licensure:{authority_id}"
    lic_src = "constitution/claims.tsv CLM-licence-authority-quorum (impl community_quorum_cosigned_at; the implementer's answer for the edition)"
    E.append(signer_entry("persist", lic, ["CLM-licence-authority-quorum"], "CC 2.4",
        "a row short of its protocol by signatures alone is not refused; it waits",
        [["count:protocol@group"]], [["count:protocol@group"], ["any"]],
        "short of the count, the row is admitted as testimony (LicensureIssuance::Testimony), not held",
        group() + [fam("h", "A", lic, ("g",), group="g", head=("g",))], "h", census=None, kind="cosign",
        where="cosign_rule[short of the count]"))
    E[-1]["shipped_source"] = lic_src
    E[-1]["note"] = "one member of three signs: the text holds the row waiting, the shipped store admits it as testimony"
    E.append(signer_entry("persist", lic, ["CLM-licence-authority-quorum"], "CC 2.4",
        "judged on the *receiver's own* fold over the members at the roster head the row names",
        [["count:protocol@group"]], [["count_at:protocol@group"]],
        "the scrub set counted over the roster in force at the row's signed asserted_at (community_quorum_cosigned_at)",
        removed_later(lambda kw: fam("h", "A", lic, ("u",), group="g", head=("u",), cosigners=("C",), at=3, **kw)), "h",
        census=None, kind="count", where="cosign_rule[roster at the signed instant]"))
    E[-1]["shipped_source"] = lic_src
    E[-1]["note"] = "the removal is in the act's causal past and carries the later signed instant"
    E.append(lifecycle_entry("persist", "group:roster", ["CLM-cosigned-rows"], "CC 2.4.1.1",
        "counted over the members at the roster head the withdrawal names",
        [["count:protocol@group"]], [["count_at:protocol@group"]],
        "a cosigned withdraws admitted when its cosigners satisfy the protocol on the receiver's fold at the signed instant",
        group() + [fam("h0", "A", "group:roster", ("g",), group="g", head=("g",), cosigners=("B", "C")),
                   SEAT.unseat("u", "A", "C", "member", "g", "group", names=("g",), head=("g",), policy="strict", cosigners=("B",), at=5),
                   wd("x", "A", "h0", ("u",), group="g", head=("u",), cosigners=("C",), at=3)], "h0", census=None,
        where="lifecycle.withdraws_by[rule 0]",
        shipped_source="constitution/claims.tsv CLM-cosigned-rows (impl check_cosigned_withdraws, verify_roster_cosignatures)"))
    # ---- authority over the act's causal past, not at its signed instant ---------------------------------------------
    for f, scope, srcs, cc, q, where in [
        ("licensure:{authority_id}", "license", ["CLM-licence-judged-at-issuance"], "CC 2.4.1.3",
         "It is judged over the issuance's own causal past under the cosigned-row rule, never at receipt",
         "authority at issuance"),
        ("self:delegates_to", "moderate", ["CLM-licence-judged-at-issuance"], "CC 2.4.1.1",
         "An act with the end in its past does not count",
         "acts under a withdrawn delegates_to"),
    ]:
        rows = [SEAT.offer("dl", "Au", "D", scope, "Au", "self"), SEAT.accept("da", "D", "dl"), wd("w", "Au", "dl", at=9),
                fam("i", "D", f, ("da", "w"), authority="Au", delegate="E", at=5)]
        E.append(signer_entry("persist", f, srcs, cc, q, [["seat:%s@authority" % scope]], [["seat_at:%s@authority" % scope]],
            "authority judged at the row's signed asserted_at (licence_roots_at)", rows, "i", census=None, kind="door",
            where=where))
        E[-1]["shipped_source"] = "constitution/claims.tsv CLM-licence-judged-at-issuance (impl licence_roots_at)"
        E[-1]["note"] = "the withdrawal of the delegation is in the act's causal past and carries the later signed instant"
    # ---- the late acceptance: the concluding member's own clock against the proposal's own end -----------------------
    E.append(signer_entry("persist", "membership:{stage}", ["CLM-membership-consent"], "CC 3.1.3.2",
        "P's `expires_at` is P's own stated end, and a late acceptance is closed.",
        [["held_before_end:proposal"]], [["signed_before_end:proposal"]],
        "the acceptance's and the widening's signed instants compared with expires_at (check_growth_accepted)",
        [fam("pr", "A", "membership:{stage}", (), leaf="proposal", subjects=("K",), expires_at=10),
         fam("ac", "K", "membership:{stage}", ("pr",), leaf="acceptance", at=4),
         R("rc", "receipt", "A", ("ac",), at=9),
         fam("w", "A", "membership:{stage}", ("pr", "ac", "rc"), leaf="widening", proposal="pr", at=11)], "w",
        census=None, kind="window", where="invitation expiry", leaf="widening"))
    E[-1]["shipped_source"] = ("constitution/claims.tsv CLM-membership-consent (impl check_growth_accepted; the summary "
                               "before 4aa21dd: an undeclined, unexpired acceptance on signed instants)")
    E[-1]["note"] = "the member held the acceptance before the end on its own clock and signed the widening after it"
    # ---- a check that reads another row: the shipped door refuses, the text concludes nothing ------------------------
    refusals = [
        ("self:delegates_to", ["CLM-self-edge-not-cycle"], "CC 4.1.1",
         "a row that closes a cycle MUST NOT be refused or discounted for it", [["acyclic"]],
         [fam("e1", "A", "self:delegates_to", (), delegate="B"), fam("e2", "B", "self:delegates_to", ("e1",), delegate="A")],
         "e2", None, "the cycle-closing delegates_to refused at admission (check_delegation_cycle_admission)",
         "constitution/claims.tsv CLM-self-edge-not-cycle (impl check_delegation_cycle_admission; the summary before 6e90792: still refused)"),
        ("licensure:{authority_id}", ["CLM-issuance-scope"], "CC 4.4.3.19",
         "**concludes nothing**, and is not merely unweighted", [["seat:license@root"]],
         [SEAT.offer("rt", "Rt", "Rt", "root", "@", "self"), fam("i", "D", "licensure:{authority_id}", ("rt",), root="Rt")],
         "i", None, "an issuance whose delegator lacks the authority refused at admission (check_licensure_delegator_is_authority)",
         "constitution/claims.tsv CLM-issuance-scope (impl check_licensure_delegator_is_authority)"),
        ("key_grant:{axis}", ["CLM-issuance-scope"], "CC 4.4.3.19",
         "**concludes nothing**, and is not merely unweighted", [["owner_of_subject"], ["seat:grant@subject"]],
         [fam("i", "D", "key_grant:{axis}", (), subject="S")],
         "i", None, "a grant whose delegator lacks the authority refused at admission (admit_replicated_key_grant)",
         "constitution/claims.tsv CLM-issuance-scope (impl admit_replicated_key_grant)"),
        ("takedown_notice:{basis}", ["CLM-takedown-notice-row"], "CC 4.5.3",
         "An immediate-removal basis asserted by a key that holds no `takedown` duty over the content concludes nothing",
         [["seat:takedown@group"]], community() + [U, fam("n", "U", "takedown_notice:{basis}", ("g", "ku"), group="g")],
         "n", ("takedown_notice:{basis}", "door"), "takedown_tombstone::check_takedown_notice_row_admission", None),
        ("age_assurance:{level}:{band}:{version}", ["C423"], "CC 3.4.11",
         "a row by any other signer concludes nothing at admission", [["seat:assure:age@root", "not_subject"]],
         [keyrec("ks", "S"), SEAT.offer("rt", "Rt", "Rt", "root", "@", "self"),
          fam("h", "S", "age_assurance:{level}:{band}:{version}", ("ks", "rt"), root="Rt", subject="S")],
         "h", ("age_assurance:{level}:{band}:{version}", "door"), "check_reserved_prefix_admission self arm", None),
        ("capacity_assurance:{level}:{domain}:{band}:{version}", ["CLM-nsproc-attestation-type-capacity-assurance"], "CC 3.4.12",
         "A row by any other signer concludes nothing at admission", [["seat:assure:capacity@root", "not_subject"]],
         [keyrec("ks", "S"), SEAT.offer("rt", "Rt", "Rt", "root", "@", "self"),
          fam("h", "S", "capacity_assurance:{level}:{domain}:{band}:{version}", ("ks", "rt"), root="Rt", subject="S")],
         "h", ("capacity_assurance:{level}:{domain}:{band}:{version}", "door"), "self arms in check_reserved_prefix_admission", None),
    ]
    for f, srcs, cc, q, gate, rows, tgt, cen, sw, src in refusals:
        E.append(signer_entry("persist", f, srcs, cc, q, gate, gate, sw, rows, tgt, census=cen, kind="door",
                              where="admission refusal"))
        E[-1]["shipped_param"]["refuse"] = ["gate_fails"]
        if src: E[-1]["shipped_source"] = src
        if f == "self:delegates_to":   # the text reads no cycle: the closing row concludes, the shipped door refuses it
            E[-1]["text_param"]["gate"] = E[-1]["text_value"] = [["any"]]
    E.append(stated("persist", "membership:{stage}", "infrastructure node admission", "cosign", ["C577"], "CC 3.1.3.2",
        "A node member of an `infrastructure` community is seated by the founders' quorum on the widening alone.",
        "the node's own cosignature is asked on the widening that seats it", "no shipped value",
        "the shipped rule is read from the release's behaviour and from no vendored table; the kernel's owner-lane model holds the text's answer",
        shipped_source="CIRISPersist 63.2.1 (formal/derivation/text_conflicts.tsv C577)"))
    E.append(stated("persist", 'key_grant:{axis}', 'first-receipt age', 'freshness', ['C581'], 'CC 2.6.7',
        'A row refused `asserted_at_stale` is well-formed, not malformed, and it is not admitted-as-stale.',
        'no path raises `asserted_at_stale`: the error is defined and never constructed, so a row older than `W` at first receipt is admitted', "no such answer",
        "the check reads the receiving node's clock, and no model of rows carries one",
        shipped_source="CIRISPersist 63.3.0 (formal/derivation/text_conflicts.tsv C581)"))
    E.append(stated("persist", 'config:{scope}', 'which rows are requests', 'door', ['C586'], 'CC 3.4',
        "Two rows are such requests: a `membership:proposal` that names the person, or a room key of theirs, in `subject_key_ids`, and an owner-binding whose `for_key_id` names the person.",
        "every row of a refused peer that names the node's person in `for_key_id` is a request, so an addressed grant a held row names is refused, and a proposal a held row names is taken", "no such answer",
        "the refusal door is a node's own and the oracle has no door per node",
        shipped_source="CIRISPersist 63.4.0 (formal/derivation/text_conflicts.tsv C586)"))
    E.append(stated("persist", 'ownership:{relation}:{target_kind}:{version}', "a minor's federation binding", 'door', ['C587'], 'CC 5.4.6',
        "So a node that carries the occurrence of a `user` key a row on record places in a minor band MUST NOT carry a federation-scope owner-binding, whoever owns it.",
        "with the owner's own minor-band row held, a federation owner-binding of their node is drafted, admitted and served to a stranger", "no such answer",
        "the age row is placed at self, and the oracle has no node that holds one beside a binding",
        shipped_source="CIRISPersist 63.4.2 (formal/derivation/text_conflicts.tsv C587)"))
    E.append(stated("persist", 'consent:deletion_sla:{days}', 'deletion window breach', 'window', ['C588'], 'CC 3.3.1',
        "It is emitted against the breaching producer and names the breached row, the deadline and the observation time.",
        "nothing reads a `deletion_window` and nothing emits `hard_case:deletion_window_breach`", "no such answer",
        "the breach reads a node's clock against a deadline, and no model of rows carries one",
        shipped_source="CIRISPersist 63.4.2 (formal/derivation/text_conflicts.tsv C588)"))
    E.append(stated("persist", 'quarantine:{state}', 'withhold not consulted', 'door', ['C589'], 'CC 3.1.9.2',
        "While a withhold stands, a node that holds it serves no peer a row signed as the marker's subject in the group the marker is placed in, nor a blob that only such rows name.",
        "nothing that serves a row or a blob asks for a standing quarantine marker, so a withhold withholds nothing", "no such answer",
        "serving is a node's own act and the oracle has no serve path per node",
        shipped_source="CIRISPersist 63.4.2 (formal/derivation/text_conflicts.tsv C589)"))
    E.append(stated("persist", 'consent:replication:{version}', 'allow list not read', 'audience', ['C590'], 'CC 6.1.5.3',
        "With the member present, `self` flows only where it is listed.",
        "the `cohorts` member is written and its shape checked, and nothing reads it: every node of the owner is sent every `self` row, sealed", "no such answer",
        "what replicates to a node is a node's own serve decision, and the oracle has no serve path per node",
        shipped_source="CIRISPersist 63.6.2 (formal/derivation/text_conflicts.tsv C590)"))
    E.append(stated("persist", 'identity:occurrence', 'class required at every placement', 'door', ['C591'], 'CC 3.3.7',
        "Only the owner's own nodes read it, so a row placed wider than `self` need not state a class, and no reader takes a node's class from one.",
        "an occurrence that states no `device_class` is refused at the door at every placement, `edition2_payload_invalid`", "no such answer",
        "a payload's shape is the door's, and the oracle reads rows a door has passed",
        shipped_source="CIRISPersist 63.6.2 (formal/derivation/text_conflicts.tsv C591)"))
    E.append(stated("persist", 'identity:occurrence', 'route read across placements', 'fold', ['C593'], 'CC 3.3.6.2',
        "A node's own occurrence rows are read placement by placement.",
        "every route row of a key is read together, so a second route row at another placement that names no other makes the route contested", "no such answer",
        "the oracle's rows carry no placement, and its route reading is the one the shipped store hands on",
        shipped_source="CIRISPersist 63.6.2 with CIRISKernel 0.12.1 (formal/derivation/text_conflicts.tsv C593)"))
    E.append(stated("persist", 'mls:commit', 'a Commit of a leaf that has ended stands', 'fold', ['C596'], 'CC 5.1',
        "A stale Commit that is not settled does not stand where an end it lacks is realised, and nothing built on it stands.",
        "a Commit is read at the roster head it names, so one that a leaf sends after its member's removal, naming the head from before it, stands as a branch and spends the KeyPackages it names", "no such answer",
        "the oracle reads a Commit at the roster head it names, as the shipped kernel does, and is handed no end that a reader holds",
        shipped_source="CIRISPersist 63.6.2 with the reference kernel (formal/derivation/text_conflicts.tsv C596)"))
    E.append(stated("persist", '(genesis bundle)', 'a recovered holder at tips of two regimes', 'fold', ['C599'], 'CC 3.2',
        "A holder that one tip recovered is common too, and its voice is the recovered key, since a recovery retires the key it replaces.",
        "where two tips differ in regime, a holder that one tip recovered is in force under neither key until a bundle names both tips", "no such answer",
        "the oracle's rows carry no bundle, and the root's fold is not among the vendored kernel models",
        shipped_source="CIRISPersist 63.8.0 with the reference kernel, to 0.16.0 (formal/derivation/text_conflicts.tsv C599)"))
    E.append(stated("persist", '(genesis bundle)', 'a statement under a key revoked with no bound gives no say', 'count', ['C600'], 'CC 3.2',
        "So where a holder's own statement counts in another successor that keeps that key, its recovery beside it does not count, and the other successor is counted on the statements that remain.",
        "a statement under a holder's key that its own row revoked with no bound is read as voiced, though it counts in no later bundle, so that holder's recovery beside the other successor does not count", "no such answer",
        "the oracle's rows carry no bundle, and the root's fold is not among the vendored kernel models",
        shipped_source="CIRISPersist 63.8.0 with the reference kernel, to 0.16.0 (formal/derivation/text_conflicts.tsv C600)"))
    E.append(stated("verify", '(genesis bundle)', "the verifier's own fold of a root's bundles", 'fold', ['C602'], 'CC 3.2',
        "A later bundle is in force at an attached node once the node holds it with its predecessor, it is counted, and it is not behind that reader's line",
        "the verifier's own fold keeps a reader at the bundles it acknowledged, or at the first bundle where it acknowledged none, so a counted successor is no tip; it holds void a join that names a void bundle; an acknowledged bundle behind a later acknowledged one stays a head; acknowledgements are read in the order given", "no such answer",
        "the oracle's rows carry no bundle, and the root's fold is not among the vendored kernel models",
        shipped_source="CIRISVerify 27.4.0 (formal/derivation/text_conflicts.tsv C602)"))
    E.append(stated("persist", 'ballot:moderation_action', "a holder's ballot resolves the window", 'door', ['C607'], 'CC 4.5.13',
        "A ballot that names no head is a member's vote, a moderator's too, and a head on an `against` is not read.",
        "any ballot of a holder of `moderate` resolves the window of a moderation action at once, with a head or without", "no such answer",
        "the oracle's vendored kernel model has no window table for a moderation action",
        shipped_source="the reference kernel to its 0.16.1, asked by CIRISPersist (formal/derivation/text_conflicts.tsv C607)"))
    E.append(stated("client", 'membership:resignation', "a last holder leaves with no word of the lock", 'lifecycle', ['C608'], 'CC 4.5.13',
        "Before the last holder of the duty signs their leaving or the end of their seat, a client MUST say that the room will lock and MUST offer to confer the duty on another member.",
        "the last holder of `moderate` in a room where two or more others stay leaves with no word that the room will lock and no offer to confer the duty", "no such answer",
        "the oracle reads rows, and what a client says before a row is signed is no row",
        shipped_source="CIRISClient 0.8.2 (formal/derivation/text_conflicts.tsv C608)"))
    E.append(stated("persist", 'accord:lifecycle:{kind}', "a lifecycle row held before its halt", 'count', ['C609'], 'CC 4.2.1.3',
        "A resumption held before the halt it names arrives keeps that halt from latching",
        "a lifecycle row counts only once its halt is held, and where a new bundle arrives between the two it never counts", "no such answer",
        "the oracle's rows carry no bundle, and it is handed no order in which a node received its rows",
        shipped_source="CIRISPersist 63.9.0 with CIRISVerify 27.4.0 (formal/derivation/text_conflicts.tsv C609)"))
    E.append(stated("persist", 'chat:message', "a post into a locked room is taken", 'door', ['C610'], 'CC 4.5.13',
        "One that adds content is refused at a holder's door with that reason",
        "a post into a room with no duty holder is taken", "no such answer",
        "what a holder's door refuses is the door's, and the oracle reads rows a door has passed",
        shipped_source="CIRISPersist 63.9.0 (formal/derivation/text_conflicts.tsv C610)"))
    E.append(stated("persist", '(row about a row)', "a row placed elsewhere counts", 'audience', ['C612'], 'CC 2.4.1.1',
        "Placed elsewhere it is kept, and it changes nothing about the row it names.",
        "a withdrawal, a recant, a vote or an objection counts although it is placed elsewhere than the row it names", "no such answer",
        "the oracle's rows carry no placement",
        shipped_source="CIRISPersist to its 63.11.0 (formal/derivation/text_conflicts.tsv C612)"))
    E.append(stated("agent", 'identity_amendment', "a later owner gets the template", 'fold', ['C614'], 'CC 3.3.6',
        "the amendments that its chain of identity amendments names by digest go with it to a later owner, and nothing else it kept does",
        "an approved amendment is not kept as a record of its own, so under a later owner the agent begins from its template", "no such answer",
        "what an agent loads as its profile is the agent's, and the oracle reads rows",
        shipped_source="CIRISAgent 3.1.6 (formal/derivation/text_conflicts.tsv C614)"))
    E.append(stated("agent", 'file:{version}', "no page shows the owner what the agent keeps", 'audience', ['C615'], 'CC 3.3.6',
        "So the owner's app and the agent read the same records, and the owner's reading asks nothing of the agent.",
        "the owner's devices can open what the agent keeps and take it back, and no route of the node and no page of the app does either", "no such answer",
        "what an app shows a person is no row",
        shipped_source="CIRISAgent 3.1.6 with CIRISServer 0.7.13 (formal/derivation/text_conflicts.tsv C615)"))
    E.append(stated("persist", 'observation:result:{kind}', "a silent call states an empty response", 'door', ['C616'], 'CC 3.1.9.4',
        "A call that brought nothing back states no response and cites nothing.",
        "the producer always states a response; for a call that brought nothing back it is the digest of no bytes with the size 0, and the row cites that digest", "no such answer",
        "the kernel's row form carries no payload member",
        shipped_source="CIRISPersist to its 63.11.0 (formal/derivation/text_conflicts.tsv C616)"))
    E.append(stated("persist", '(row about a row)', "a row waits for one that went whole", 'fold', ['C617'], 'CC 2.7.3',
        "A row that names it waits until the reader holds it, its withdrawal or its tombstone.",
        "at a reader that comes later a row that names a row that went whole waits for it for good, and so does every row that names that one", "no such answer",
        "the oracle is handed rows and never one that every holder has dropped",
        shipped_source="CIRISPersist to its 63.11.0 with the reference kernel, to its 0.19.0 (formal/derivation/text_conflicts.tsv C617)"))
    E.append(stated("persist", 'group:roster', "a withdrawn location proof is waited for", 'fold', ['C618'], 'CC 4.5.9.3',
        "A roster version that cites a proof the reader does not hold resolves that citation to the proof's withdrawal",
        "a version that cites a location proof the reader does not hold waits for it, also where the withdrawal of that proof is held", "no such answer",
        "the vendored kernel's seat rows carry no location proof",
        shipped_source="the reference kernel to its 0.19.0, asked by CIRISPersist (formal/derivation/text_conflicts.tsv C618)"))
    E.append(stated("persist", 'identity:occurrence', "a member passes no list on", 'audience', ['C619'], 'CC 3.3.6.4',
        "A member's node that gives another member a row of their family, room or community MUST give with it the list rows it holds that the row is read through.",
        "only the person's own nodes hand their device list over", "no such answer",
        "what one node gives another is no function of rows",
        shipped_source="CIRISPersist to its 63.11.0 with CIRISEdge 47.11.1 (formal/derivation/text_conflicts.tsv C619)"))
    E.append(stated("persist", 'act:ack', "a withdrawn receipt goes whole", 'lifecycle', ['C620'], 'CC 2.7.10',
        "A family whose rows a rule reads through another row keeps its signed statement, so its cell is `nothing` or `bytes_and_words` and never `row`.",
        "every holder drops a withdrawn receipt whole", "no such answer",
        "what a holder drops is the node's own storage, and the oracle is handed rows",
        shipped_source="CIRISPersist to its 63.11.0 (formal/derivation/text_conflicts.tsv C620)"))
    E.append(stated("persist", '(a row in a room)', "a row under a person's name is refused", 'door', ['C621'], 'CC 4.5.4',
        "It is kept, and it is nobody's.",
        "a row that a key signs under a person's name, in a room that has seated that key as a machine, is refused at the door where its past is held, and kept where it arrives first", "no such answer",
        "what a holder's door refuses is the door's, and the oracle reads rows a door has passed",
        shipped_source="CIRISPersist 63.11.0 (formal/derivation/text_conflicts.tsv C621)"))
    E.append(stated("persist", 'membership:{stage}', "a count that one voice met", 'fold', ['C622'], 'CC 2.6.1.7',
        "One count is read as a single act and needs the eviction to reach it.",
        "a count that one person's voice met is read as any other count, so what a device had met alone stands although its removal does not reach it", "no such answer",
        "the oracle's vendored kernel model reads such a count as the shipped one does",
        shipped_source="the reference kernel to its 0.19.0, asked by CIRISPersist (formal/derivation/text_conflicts.tsv C622)"))
    E.append(stated("persist", 'identity:occurrence', "removed before it was ever on the list", 'fold', ['C623'], 'CC 2.6.1.7',
        "A device added today can therefore sign a row written yesterday.",
        "a key that the list removed before it was ever on it, and added later, is not its person's on a row that does not name the list", "no such answer",
        "the oracle's vendored kernel model reads the list as the shipped one does",
        shipped_source="the reference kernel to its 0.19.0, asked by CIRISPersist (formal/derivation/text_conflicts.tsv C623)"))
    E.append(stated("persist", 'membership:{stage}', "a keeps row that cites an agent's leaving", 'fold', ['C624'], 'CC 3.1.3.2',
        "A `keeps` row that cites no removal or resignation row of that member, or more than one, concludes nothing, `keeps_cites_no_end`.",
        "a `keeps` row about a person that cites the leaving of an agent counts, where that person's device list names the agent's key", "no such answer",
        "the oracle's vendored kernel model has no row that keeps",
        shipped_source="the reference kernel to its 0.19.0, asked by CIRISPersist (formal/derivation/text_conflicts.tsv C624)"))
    E.append(stated("persist", '(a row in a room)', "a further key of a seated agent", 'fold', ['C625'], 'CC 4.5.4',
        "The same holds of a further key of a seated agent",
        "a further key of an agent that the room has seated signs there as the person whose device list names it", "no such answer",
        "the oracle's vendored kernel model reads no keys an owner adds to an agent",
        shipped_source="the reference kernel to its 0.19.0, asked by CIRISPersist (formal/derivation/text_conflicts.tsv C625)"))
    E.append(wording("persist", "(tombstoned record)", "purge_tombstoned", ["CLM-purge-whole-or-not"], "CC 4.5.3",
        "While a tombstone stands, a node never serves the record's bytes, reason `purge_tombstoned`, and keeps them only as long as its dwell, its basis's window or a live legal hold allows", "a tombstoned record is refused at every admission door and never served",
        "not serving the bytes while the tombstone stands and refusing them at the door have one outward effect until a reversal; the reason reported is purge_tombstoned in both",
        shipped_source="constitution/claims.tsv CLM-purge-whole-or-not (impl refuse_if_tombstoned_attestation; the summary before 6e90792)"))
    return E
