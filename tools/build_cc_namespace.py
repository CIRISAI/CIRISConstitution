#!/usr/bin/env python3
"""
CC (the CIRIS Constitution) — dimension-namespace catalog extractor.

Single-source-of-truth codegen. Parses CC Part 3 "The Namespace"
(constitution/part_3_the_namespace.md) and emits a deterministic, machine-readable
catalog of every dimension prefix family to manifests/namespace_registry.json — the file
downstream crates vendor.

Section CC 3.1 (`### 3.1.1` … `### 3.1.11`, minus the 3.1.7 summary) catalogs the prefix
families by owning component; section CC 3.4 (`### 3.4.1` …) defines the reserved-emit
rules that this generator cross-references onto each family.

The families appear in THREE source formats, all handled here:
  1. Markdown tables         `| Prefix | Description | Polarity | Reserved? |` — first cell.
  2. "Canonical leaves:" prose lines — each backtick token (3.1.3 persist, 3.1.4 edge).
  3. Inline backtick-prefix definitions — `a` / `b` / `c` — … Polarity: signed.
     (3.1.5.1 dma, 3.1.5.3 conscience, 3.1.6 ratchet, 3.1.8.2/3 detection/cohort).

stdlib only, Python 3, fully deterministic (families sorted by prefix; json sort_keys).
Does NOT commit. Run:  python3 tools/build_cc_namespace.py
"""
import json, os, re, hashlib, sys
from collections import OrderedDict

HERE = os.path.dirname(__file__)
SOURCE_REL = "constitution/part_3_the_namespace.md"
SOURCE = os.path.join(HERE, "..", SOURCE_REL)
VERSION_FILE = os.path.join(HERE, "..", "VERSION")
OUT = os.path.join(HERE, "..", "manifests", "namespace_registry.json")

# CC 3.1.7 R1 makes THIS GENERATED FILE the count of record for FAMILIES: the prose
# asserts no family count, so there is no normative number to diverge from. Kept
# as None so the family-delta machinery stays dormant rather than introducing a
# hard-coded claim that goes stale on every added family.
EXPECTED_FAMILIES = None
# The COMPONENT count is a different case: CC 3.1 (intro) still asserts it in words —
# "**Eight** owning components are committed by a sibling MISSION.md; **CIRISBench** is
# catalogued from a README and is the ninth." That claim is checkable and MUST NOT ride on
# EXPECTED_FAMILIES, which is None. The check below is independent of EXPECTED_FAMILIES, and
# it checks the claim the prose actually makes — the MISSION.md-committed set, not the
# catalogued total, which is legitimately 9.
EXPECTED_NORMATIVE_COMPONENTS = 8       # CC 3.1: components committed by a sibling MISSION.md
CATALOGUED_NOT_NORMATIVE = {"cirisbench", "holon", "study"}   # CC 3.1.10, CC 3.1.11, CC 3.1.12 — catalogued without a MISSION.md: the ninth, the tenth and the eleventh

# ---- owning components -------------------------------------------------------
# Every top-level `### 3.1.N` heading (N != 7 summary) is one owning component.
# slug + repo are parsed from the heading and cross-checked against this map.
COMPONENT_REPO = {
    "registry": "CIRISRegistry",
    "attestation": "CIRISVerify",
    "persist": "CIRISPersist",
    "transport-delivery": "CIRISEdge",
    "accord-agent": "CIRISAgent",
    "anti-sybil": "RATCHET",
    "lens": "CIRISLensCore",
    "node": "CIRISNodeCore",
    "cirisbench": "CIRISBench",
    "holon": "CIRISHolon",
    "study": "CIRISStudy",
}
# CC 3.1.7 R1 — a fold keeps the row and moves the owner. Previous owning repos per
# component, oldest first; the row carries `owning_repo_history` only when non-empty,
# so registry_sha256 is untouched until a fold actually lands.
COMPONENT_REPO_HISTORY = {
    # "registry": ["CIRISRegistry"],   # ← flip COMPONENT_REPO["registry"] to CIRISServer in the same cut
}
# The 8 owning components committed via a sibling MISSION.md (CIRISBench is cited from a
# README, not a MISSION.md, and is the 9th, catalogued-but-not-in-the-normative-8 slice).
NORMATIVE_8 = {"registry", "attestation", "persist", "transport-delivery",
               "accord-agent", "anti-sybil", "lens", "node"}

# ---- CC 3.4 reserved-emit rules (cross-referenced onto families) ------------
# Each entry: (predicate(prefix, component) -> bool, rule, cc_ref). First match wins;
# order is specificity-first. Component-scoped substrate-self-report rules come after the
# prefix-specific ones.
# Stems CC 3.4 reserves AS A WHOLE — every leaf beneath them, registered or not. Published
# as `_meta.case_rule.reserved_stems` so a consumer refuses an unregistered leaf under
# one (`capacity:not_a_leaf:v1`) as namespace_family_unregistered rather than routing it
# to the default authority. `licensure:` is deliberately absent: CC 3.4.9
# co-stewards the CIRIS-issued licence and says the family is open-emitter.
# A stem with an EMITTER RULE but no reservation (the family's own row says "No"): an
# unclaimed leaf beneath it still refuses, because the rule would otherwise be
# bypassed by an unminted leaf; the family's `reserved` flag is untouched.
GATED_STEMS = [
    ("age_self_declared:", "signed for the subject by its own or an admitted occurrence, not open-sender; no {level} token", "CC 3.4.11"),
    ("self:", "a cohort scope, never a dimension stem: closed to the two legacy labels", "CC 3.1.3"),
    ("device:", "closed: device:label is the only leaf", "CC 3.1.1"),
    ("community:", "closed: community:listing is the only leaf", "CC 3.1.1"),
    ("observation:", "closed: observation:reachability, observation:access_assumption:v1 and observation:result:{kind}:v1 are the only leaves", "CC 3.1.9.4"),
    ("takedown_notice:", "closed: takedown_notice:{basis}:v1 is the only family", "CC 3.1.1"),
]
# CC 2.4 — the row-type slot is closed: the five primitives and the
# registered carriers. A consumer builds its admission ALLOWLIST from this; the table in
# constitution/part_2_the_grammar.md is the authority and main() refuses to build if the two differ.
# Stems whose families are retired or renamed with no alias: no row claims a leaf beneath one,
# and a dimension beneath one is refused namespace_family_unregistered, never read as open
# vocabulary. Published beside the reserved and gated stems with `kind: retired`. Each is the
# retired family's own stem and no wider: `transparency_log:` as a whole stays open vocabulary.
RETIRED_STEMS = [
    ("transparency_log:cosigned:", "retired: no family; a Transparency Service's own signed act is its Receipt", "CC 3.4.10"),
    ("transparency_log:inclusion:", "retired: no family; an inclusion proof rides in a Receipt", "CC 3.4.10"),
    ("transparency_log:consistency:", "retired: no family; a Transparency Service's Receipt carries the proof", "CC 3.4.10"),
    ("lineage_witness:", "retired: no family; a charter names its Transparency Services", "CC 3.2"),
    ("delivery_receipt:", "renamed with no alias: the family is delivery_ack:{stream_id}", "CC 3.4.6"),
    ("cosign:", "retired: no family; a counted row short of its count is held as its own voices", "CC 3.3.4"),
]
ROW_TYPES_SOURCE_REL = "constitution/part_2_the_grammar.md"
STRUCTURAL_ROW_TYPES = ["scores", "delegates_to", "supersedes", "withdraws", "recants"]
CARRIER_ROW_TYPES = [   # (token, envelope kind, full-match pattern, sample) — EMPTY: the slot is the five
]


def _covered(pfx, families):
    """A declared prefix is covered by an exact family, by a registered wildcard on its stem, by
    any family under its stem when the row itself is `stem:*` (a reservation-rule shorthand,
    CC 3.4), or by a parameterised sibling whose placeholders absorb the row's literals
    (`consent:state:{stance}` covers `consent:state:expired`)."""
    if pfx in families:
        return True
    parts = pfx.split(":")
    if parts[-1] == "*":
        return any(f.startswith(parts[0] + ":") for f in families)
    for f in families:
        fp = f.split(":")
        if fp[-1] == "*" and parts[:len(fp) - 1] == fp[:-1] and len(parts) > len(fp) - 1:
            return True
        if len(fp) == len(parts) and all(a == b or (b.startswith("{") and b.endswith("}")) for a, b in zip(parts, fp)):
            return True
    return False


def check_declared_outside_catalog(lines, families):
    """A family declared in a `Prefix`-headed table anywhere in Part 3 outside the 3.1
    catalogue MUST be emitted (dual-declared under 3.1) or covered by an emitted wildcard
    parent; a family written only elsewhere would never reach a registry, so this fails
    the build."""
    sec = None; in_table = False; missing = []
    for ln in lines:
        hm = HEADING.match(ln)
        if hm:
            sec = hm.group(2); in_table = False; continue
        if not sec or sec.startswith("3.1"):
            continue
        if ln.startswith("|") and "prefix" in ln.lower() and "---" not in ln:
            in_table = True; continue
        if in_table and ln.startswith("|"):
            if re.match(r"^\s*\|[\s:|-]+\|\s*$", ln):
                continue
            cells = split_row(TABLE_ROW.match(ln).group(1)) if TABLE_ROW.match(ln) else []
            bt = BACKTICK.search(cells[0]) if cells else None
            if bt:
                pfx = bt.group(1)
                if ":" in pfx and not _covered(pfx, families):
                    missing.append((sec, pfx))
        elif in_table:
            in_table = False
    if missing:
        sys.stderr.write("FATAL: %d famil%s declared in a Prefix table outside the CC 3.1 catalogue with no registry "
                         "home (give each a 3.1.N catalogue row):\n  %s\n"
                         % (len(missing), "y" if len(missing) == 1 else "ies",
                            "\n  ".join("%s %s" % m for m in missing)))
        sys.exit(2)


def check_row_types_table():
    """The CC 2.4 carrier table and CARRIER_ROW_TYPES name the same rows, in the same order."""
    txt = open(os.path.join(HERE, "..", ROW_TYPES_SOURCE_REL), encoding="utf-8").read()
    i = txt.find("| Carrier type token |")
    if i < 0:
        if CARRIER_ROW_TYPES:
            raise SystemExit("CC 2.4 carrier table not found in %s" % ROW_TYPES_SOURCE_REL)
        return                                  # the slot is the five; no table, no carriers
    rows = []
    for ln in txt[i:].split("\n")[2:]:
        if not ln.startswith("|"):
            break
        cells = [c.strip() for c in ln.strip().strip("|").split(" | ")]
        rows.append((cells[0].strip("`"), cells[1].strip("`")))
    want = [(t, k) for t, k, _, _ in CARRIER_ROW_TYPES]
    if rows != want:
        raise SystemExit("CC 2.4 carrier table %r != CARRIER_ROW_TYPES %r — a carrier is added in the text "
                         "and here in the same commit, never in one alone" % (rows, want))
    for t, _, pat, sample in CARRIER_ROW_TYPES:
        if not re.fullmatch(pat.strip("^$"), sample):
            raise SystemExit("carrier %s: sample %r does not match its own pattern" % (t, sample))

RESERVED_STEMS = [
    ("accord:", "accord_holder-only", "CC 3.4.1"),
    ("detection:", "detector-only (the signer holds infra:detect)", "CC 3.4.8"),
    ("capacity:", "no-self-emit (attesting_key_id != attested_key_id)", "CC 3.4.5"),
    ("age_assurance:", "witness-reserved, subject-not-self", "CC 3.4.11"),
    ("capacity_assurance:", "witness-reserved, subject-not-self, attester != steward", "CC 3.4.12"),
]


def _reserved_rules():
    return [(lambda p, c, _s=stem: p.startswith(_s), rule, ref) for stem, rule, ref in RESERVED_STEMS] + [
        # (the prefix table above; family- and component-scoped rules follow)
        # CC 3.1.3.1: an OCCURRENCE self-report, not a substrate one — before the
        # component-wide persist rule so the manifest carries the rule the row states.
        (lambda p, c: p.startswith("session:"),
         "occurrence-self-report (attesting_key_id == attested_key_id == the claiming occurrence)", "CC 3.1.3.1"),
        # CC 3.1.1 / 3.2 public-room listing: a moderate-holder's row for the community.
        (lambda p, c: p.startswith("community:listing"),
         "moderate-holder-signed for the community it names; one live row per community; federation scope", "CC 3.2"),
        # CC 3.1.1 takedown notice as a row: duty-holder-signed, or cosigned by the trust root for steward_purge.
        (lambda p, c: p.startswith("takedown_notice:"),
         "duty-holder-signed under CC 4.5.5 for the legal bases; cosigned under the trust root's consensus_protocol for steward_purge, attester any seat, family derived from the verified signers", "CC 3.1.1"),
        # CC 3.1.1 device label: the owner's name for an owned occurrence.
        (lambda p, c: p.startswith("device:label"),
         "owner-signed, about an identity occurrence the signer owns; cohort_scope self only; confers nothing", "CC 3.1.1"),
        # CC 3.1.3 planes as rows: cosigned or possession-admitted, never substrate self-reports.
        (lambda p, c: p.startswith("group:roster"),
         "cosigned under the group's consensus_protocol; withdrawn only by a cosigned withdraws", "CC 3.1.3"),
        (lambda p, c: p.startswith("key:record"),
         "self only (attesting_key_id == attested_key_id == the key), admitted by proof of possession", "CC 3.1.3"),
        (lambda p, c: p.startswith("key:revocation"),
         "revoker-signed, judged without the subject's record; never withdrawn", "CC 3.1.3"),
        (lambda p, c: p.startswith("identity:occurrence"),
         "signed by the identity or a live occurrence of it (signer_acts_for)", "CC 3.1.3"),
        # CC 3.3.2 / 3.1.3 key wraps: sealer- or minter-signed, about the recipient voice, made to one key of it.
        (lambda p, c: p.startswith("key_grant:"),
         "sealer-only: attesting_key_id speaks for the content/stream owner (content, stream) or is the epoch's minter (epoch); attested_key_id = the recipient voice, recipient_key the one key of it the wrap is made to; never withdrawn", "CC 3.3.2"),
        # CC 3.3.3 / 4.5.9: a location proof is the subject's own act.
        (lambda p, c: p.startswith("location_proof:"),
         "subject-only (attesting_key_id is the subject; no delegation mints one)", "CC 4.5.9"),
        # CC 3.1.3 legacy delegation labels: not a substrate self-report.
        (lambda p, c: p.startswith("self:delegates_to"),
         "legacy label on an owner's own delegates_to row; claims no job, confers nothing; closed", "CC 3.1.3"),
        # CC 3.1.3.3 / 3.1.3.4: device custody receipts and authored file/collection rows —
        # not substrate self-reports.
        (lambda p, c: p.startswith("custody:"),
         "holder self-report (attesting_key_id is the device the receipt is about); within-cohort only", "CC 3.1.3.3"),
        (lambda p, c: p.startswith("file:"),
         "author-emitted (the file's author, or a device it acts through)", "CC 3.1.3.4"),
        (lambda p, c: p.startswith("collection:"),
         "author-emitted (the collection's creator; amendments by it or the cohort under consensus_protocol)", "CC 3.1.3.4"),
        # CC 3.1.9.4: a monitoring node's first-person probe result.
        (lambda p, c: p.startswith("observation:reachability") or p.startswith("observation:result"),
         "first-person observation (attesting_key_id == attested_key_id; witness_relation self; subject_key_ids empty)", "CC 3.1.9.4"),
        # CC 3.1.9.4 / 4.3: a WA's answer to one deferral is signed by the WA's own key.
        (lambda p, c: p.startswith("deferral:response"),
         "a key seated over the deferring party's deferrals in the live set at asserted_at (CC 4.3): the conferrer, the person seated, or an agent handed the answering; subject = the deferring party; references the deferral:request", "CC 3.1.9.4"),
        (lambda p, c: p.startswith("deferral:request"),
         "the deferring party's own key (an agent's occurrence key, or a person's key); audience = the party's cell", "CC 3.1.9.4"),
        # CC 3.1.5 / promise 5: an identity amendment is the agent's own row about its identity key, admitted only against an approved deferral response.
        (lambda p, c: p.startswith("identity_amendment"),
         "the agent's occurrence key about its identity key; admitted only citing an admitted deferral:response:approved by the conferrer of the agent's seat or the person holding its unscoped seat (identity_amendment_unauthorized otherwise)", "CC 3.1.5"),
        # CC 6.1.9 / 3.1.3: the mesh census and the secret poll — node-, seat- and member-emitted, never a substrate self-report.
        (lambda p, c: p.startswith("census:share:"),
         "the returning node's key (rooted owner binding); addressed: for_key_id = one of the period's two serve seats; reach is that seat only", "CC 6.1.9"),
        (lambda p, c: p.startswith("census:member:share"),
         "a member of the room; addressed: for_key_id = one of the period's two tally members drawn from the roster; reach is that member only", "CC 6.1.9"),
        (lambda p, c: p.startswith("census:partial:") or p.startswith("census:composite:"),
         "a serve seat acting as one of the period's two aggregators (census_partial_signer_not_seat / census_composite_signer_not_seat); federation scope", "CC 6.1.9"),
        (lambda p, c: p.startswith("census:member:partial") or p.startswith("census:expected_active") or p.startswith("ballot:tally"),
         "a tally member of the room for the period (the share-index-0 member for expected_active and the tally); recomputed by every member; community scope", "CC 6.1.9"),
        # CC 3.1.4: a receiver's per-period rendezvous route, self-signed by a fresh rendezvous key.
        (lambda p, c: p.startswith("rendezvous:route"),
         "self: attester == subject == the period's fresh rendezvous key (identity_type rendezvous; key record inline); federation-wide reach", "CC 3.1.4"),
        # CC 3.1.9.4: a witness's first-person record of the view it scored through.
        (lambda p, c: p.startswith("observation:access_assumption"),
         "first-person observation (attesting_key_id == attested_key_id; witness_relation self; subject_key_ids non-empty, the observed agent; never the subject itself)", "CC 3.1.9.4"),
        # CC 3.1.3.2: the membership ceremony — per-leaf emitter, not a substrate self-report.
        # CC 5.3.3.8: a stream's signed head, written by whoever produces the stream.
        (lambda p, c: p == "stream:head",
         "self: the signer is the row's author and the stream's producer, a member's key and never a node's; sub is stream: and the stream's id; no second signer", "CC 5.3.3.8"),
        # CC 2.7.5 / CC 2.4.1.1: a receipt of acts, by a voice at the head the acts name.
        (lambda p, c: p == "act:ack",
         "a voice at the head the acts name: the conferrer, another holder of the body the acts were done for, or a receipter an offer names; never the signer of an act it names, and never a node; one voice or the body's count", "CC 2.4.1.1"),
        # CC 2.7 / CC 3.3.6.4: the held row and the landing of a window that binds others.
        (lambda p, c: p == "window:{state}",
         "a key seated in the counted set at the head the opener names; for the self roster, a key of the roster; a landing by any other key concludes nothing", "CC 3.3.6.4"),
        # CC 4.5.13: a viewer's own consent to view an item behind the interstitial.
        (lambda p, c: p.startswith("view_consent:"),
         "self: attester == subject == the viewer; nobody signs one for another; placed where the item is placed", "CC 4.5.13"),
        (lambda p, c: p.startswith("membership:"),
         "per-leaf: proposal = an inviter (founder_only: an active founder; else any active member); acceptance/decline = the invitee only (signer_acts_for to subject_key_ids[0]); widening/removal = cosigned under the group's consensus_protocol; resignation = the leaving member; keeps = counted under the group's consensus_protocol", "CC 3.1.3.2"),
        # CC 3.4.6: a SUBSCRIBER's signed acknowledgement, membership-gated — the row says
        # "not a substrate-self-report", so it must come before the edge-wide rule.
        (lambda p, c: p.startswith("delivery_ack:"),
         "subscriber-only (attesting_key_id is a current subscriber/member of the named stream; not a substrate self-report)", "CC 3.4.6"),
        # CC 3.3.10.1: an in-grammar
        # ledger is owner-serialized content, not a substrate self-report — the table cell says so.
        (lambda p, c: p.startswith("ledger:"),
         "the ledger's single owner (the steward-bound identity of its ledger_id triple); a delegation confers no write on a ledger", "CC 3.3.10.1"),
        # CC 3.4.2 / 3.4.4: the hard-case kinds are open and the emitter is reserved to the substrate.
        (lambda p, c: p.startswith("hard_case:"),
         "substrate-emitted (the node that admitted or refused the row, under infra:attest); the kinds are open, the emitter is reserved; a non-substrate emission is a category error", "CC 3.4.4"),
        # CC 2.7.11, CC 4.5.13, CC 3.3.6.2: a person's or a holder's row in a substrate-owned family, never a substrate self-report.
        (lambda p, c: p == "admission:unit",
         "a person's key, alone or as a voice of the group whose head the row names; never a substrate self-report", "CC 2.7.11"),
        (lambda p, c: p == "ballot:moderator",
         "a member of the roster the election names, one ballot a person; never a substrate self-report", "CC 4.5.13"),
        (lambda p, c: p == "ballot:moderation_action",
         "a member of the roster the proposal names, one ballot a person; never a substrate self-report", "CC 4.5.13"),
        (lambda p, c: p == "ballot:moderator_acceptance",
         "the count's winner over the bound ballot set; never a substrate self-report", "CC 4.5.13"),
        (lambda p, c: p == "ballot:moderator_decline",
         "a candidate of the election, declining the seat by their own row; never a substrate self-report", "CC 4.5.13"),
        (lambda p, c: p == "duty_seat:end",
         "the members of the room, or its duty holders, as voices of one counted row; never a substrate self-report", "CC 4.5.13"),
        (lambda p, c: p == "transport:canonical_rebind",
         "the accord's holders, counted at a strict majority of the holders of the bundle in force; never a substrate self-report", "CC 3.3.6.2"),
        # CC 5.1: a Welcome is the committer's row, its sub the joiner; never a substrate self-report.
        (lambda p, c: p == "mls:welcome",
         "the committer of the standing Commit it follows, under its own key on the device; sub is the one joiner; never a substrate self-report", "CC 5.1"),
        # component-scoped: persist / edge dimensions are substrate-self-reports.
        (lambda p, c: c in ("persist", "transport-delivery"),
         "substrate-self-report", "CC 3.4.3"),
    ]

RESERVED_RULES = _reserved_rules()

# ---- CC 3.1.7 R3 — per-segment case classes ----------
# Every `{placeholder}` a catalogued prefix carries MUST be classified here; an
# unclassified one FAILS the build (no silent default — a wrong default would
# either refuse legitimate caller data or let a malformed vocab token through).
#   literal  — stem this Part fixes; lowercase by construction (gate below)
#   vocab    — CC-defined open/closed vocabulary; MUST match VOCAB_PATTERN; refuse, never fold
#   external — spelling fixed by an outside standard; verbatim canonical form (USD, PG-13, en-US)
#   value    — caller-supplied identity; verbatim, case-preserved (CC 2.3.2.1 {id} discipline)
#   hex      — CC 2.6.3 digest; lowercase
VOCAB_PATTERN = r"^[a-z0-9][a-z0-9_.-]*$"
LITERAL_PATTERN = r"^[a-z0-9][a-z0-9_]*$"
PLACEHOLDER_CLASS = {
    "vocab": {
        "allegation_type", "artifact", "aspect", "axis", "band", "basis", "category", "class",
        "detector", "domain", "entity_type", "factor", "form", "grounds", "job", "key", "kind", "language",
        "layer", "level", "network", "outcome", "period", "platform", "platform_or_target",
        "reason", "relation", "resource_type", "revision_field", "role", "scale", "scheme",
        "scope", "stage", "stance", "state", "subject_kind", "substrate_rung", "suite", "target_kind", "tier", "version",
    },
    "external": {"currency", "lang_code", "rating", "unit"},
    "value": {
        "approach_id", "authority", "authority_id", "cell", "cohort", "community_key_id",
        "contribution_id", "days", "drill_id", "forum", "goal_id", "halt_id", "id", "method_id", "model_id", "poll_id",
        "notify_id",
        "prior_contribution_id", "source", "stream_id", "subject", "target", "tree_size",
    },
    "hex": {"canonical_hash", "prefix"},
}
_CLASS_OF = {name: cls for cls, names in PLACEHOLDER_CLASS.items() for name in names}
# A placeholder whose VALUE has a shape beyond its class:
# the canonical-binding hash is a full SHA-256; the SLA window and the RFC 6962 tree
# size are numbers. Published as `pattern` on the segment; class stays as classified.
SEGMENT_PATTERNS = {
    "canonical_hash": "^[0-9a-f]{64}$",
    "days": "^[0-9]+$",
    "tree_size": "^[0-9]+$",
}
# A placeholder that names a key carries the key's bare thumbprint (CC 3.1, CC 2.6.1.1): the 43 unpadded base64url
# characters of its identity reference after urn:ietf:params:oauth:ckt:sha-256:, the last with zero trailing bits.
# Keyed by family, never by name, so `{subject}` of credits: stays a value. truth_grounding:{subject} is not here:
# its subject is not always a key (CC 3.4.9 writes truth_grounding:detection:correlated_action:{axis}).
KEY_PATTERN = "^[A-Za-z0-9_-]{42}[AEIMQUYcgkosw048]$"
KEY_PLACEHOLDERS = {
    "licensure:{authority_id}": "authority_id",
    "moderation_track_record:{community_key_id}": "community_key_id",
}
# A placeholder whose documented values carry `:` — it spans one OR MORE segments,
# each sub-segment obeying the placeholder's class. Keyed by family, never by name,
# so `{kind}` is multi-segment on consent:scope alone.
MULTI_PLACEHOLDERS = {
    "consent:scope:{kind}": "kind",                       # retain:90d — sub-scoping in the token
    "detection:correlated_action:{axis}": "axis",         # rights_asymmetry:{population}
    "provenance:skill_import:{source}": "source",         # registry:{registry_id} / direct:{url}
}
EXTERNAL_STANDARDS = {                      # name -> (standard, syntax pattern or None)
    "currency": ("ISO 4217 alphabetic code", "^[A-Z]{3}$"),
    # canonical casing per BCP 47 §2.1.1 (RFC 5646): language lowercase, script Titlecase,
    # region UPPERCASE or 3 digits, variants and extensions lowercase — one wire string per tag
    # RFC 5646 §2.1 langtag WITHOUT the extlang branch, or privateuse, canonical casing; plus
    # the five grandfathered tags the registry gives NO Preferred-Value (i-default, i-enochian,
    # i-mingo, cel-gaulish, zh-min), admitted literally. Every other extlang or grandfathered
    # form (zh-cmn-Hans-CN, i-klingon, zh-min-nan) has a §4.5 preferred value (cmn-Hans-CN,
    # tlh, nan), and that form is the one canonical spelling R3 admits — one wire string per tag.
    "lang_code": ("BCP 47 language tag — RFC 5646 langtag without extlang, or privateuse, canonical casing; "
                  "extlang and grandfathered forms with a §4.5 preferred value are written as that value; "
                  "the five grandfathered tags without one (i-default, i-enochian, i-mingo, cel-gaulish, zh-min) are admitted literally",
                  "^(?:[a-z]{2,3}(-[A-Z][a-z]{3})?(-(?:[A-Z]{2}|[0-9]{3}))?(-(?:[a-z0-9]{5,8}|[0-9][a-z0-9]{3}))*(-[a-wy-z0-9](-[a-z0-9]{2,8})+)*(-x(-[a-z0-9]{1,8})+)?|x(-[a-z0-9]{1,8})+|i-default|i-enochian|i-mingo|cel-gaulish|zh-min)$"),
    "rating": ("the scheme named in the sibling {scheme} segment", None),
    "unit": ("ISO 4217 code, or a unit the ledger declares", None),
}

# CC 3.1.7 R3 version segment: families that carry NO trailing
# `:v{N}` — the mechanism-named attestation ladder (CC 3.1.2; version lives in the
# attesting binary) and the canonical-binding claim (CC 3.3.14; the suffix is the hash).
VERSION_EXEMPT = [
    "attestation:agent_integrity", "attestation:hardware_rooted", "attestation:license_validity",
    "attestation:registry_consensus", "attestation:self_verify",
    "identity:canonical_binding:{canonical_hash}",
]


def classify_segments(prefix):
    """Return [{'segment': str, 'class': str}] for a catalogued prefix, or raise."""
    import re as _re
    if _re.fullmatch(r"v[0-9]+", prefix.split(":")[-1]):
        raise SystemExit(f"build_cc_namespace: {prefix!r} declares its version inside the prefix; declare the "
                         "family without it — the trailing version segment is implicit (CC 3.1.7 R3); a literal "
                         "version inside the prefix makes the matcher demand a second one and refuse every row.")
    out = []
    for seg in prefix.split(":"):
        if seg == "*":
            # A trailing `*` is VARIADIC — it matches one or
            # more remaining segments, never exactly one. CC 3.4.1 lists
            # `accord:invoke:notify:{notify_id}` (four segments) under `accord:*`,
            # so a consumer that pairs `*` with a single segment cannot name any
            # leaf the Constitution obliges it to distinguish. Carried as data so a
            # vendoring checker keys on the manifest, not on its own reading of `*`.
            out.append({"segment": "*", "class": "wildcard", "variadic": True})
        elif seg.startswith("{") and seg.endswith("}"):
            name = seg[1:-1]
            cls = _CLASS_OF.get(name)
            if cls is None:
                raise SystemExit(
                    f"R3: placeholder {{{name}}} in `{prefix}` has no class in "
                    f"PLACEHOLDER_CLASS (tools/build_cc_namespace.py) — classify it in "
                    f"the same change that adds the family (CC 3.1.7 R2(a)/R3)."
                )
            out.append({"segment": seg, "class": cls})
        else:
            if not re.match(LITERAL_PATTERN, seg):
                raise SystemExit(
                    f"R3: literal stem `{seg}` in `{prefix}` is not lowercase "
                    f"[a-z0-9_] — CC 3.1.7 R3 forbids a catalogued stem that is not."
                )
            out.append({"segment": seg, "class": "literal"})
    return out


BACKTICK = re.compile(r"`([^`]+)`")
HEADING = re.compile(r"^(#{2,6})\s+(3\.[0-9]+(?:\.[0-9]+)*)\s+(.*)$")
TABLE_ROW = re.compile(r"^\s*\|(.*)\|\s*$")


def clean_text(s):
    """Strip markdown links/bold/backticks; collapse whitespace."""
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)   # [text](url) -> text
    s = s.replace("**", "").replace("`", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def first_sentence(s, cap=240):
    s = clean_text(s)
    m = re.search(r"\.(?:\s|$)", s)
    if m:
        s = s[:m.start() + 1]
    return s[:cap].strip()


def split_row(row):
    # honor escaped pipes (`\|`) that appear inside enum cells like `a` \| `b`
    row = row.replace("\\|", "\x00")
    return [c.replace("\x00", "|").strip() for c in row.split("|")]


def heading_slug_repo(tail):
    """From a `### 3.1.N `slug` — Repo — desc` tail, return (slug, repo)."""
    m = BACKTICK.search(tail)
    slug = m.group(1) if m else None
    parts = [p.strip() for p in re.split(r"\s+[—–]\s+", tail)]
    repo = parts[1] if len(parts) > 1 else None
    return slug, repo


def apply_reserved(prefix, component):
    for pred, rule, ref in RESERVED_RULES:
        if pred(prefix, component):
            return True, {"rule": rule, "cc_ref": ref}
    return False, None


ENUM_DECL = re.compile(r"`\{([a-z_]+)\}`\s*(?:∈|in)\s*((?:`[^`]+`\s*(?:\\?\|)?\s*)+)")


def check_enum_case(lines, families):
    r"""CC 3.1.7 R3 dye test on the VALUES, not just the stems.

    classify_segments() refuses a non-lowercase literal stem, but a `vocab`
    placeholder's enumeration lives in the description cell as prose — `{tier}` ∈
    `L1_summary` \| … — and unless those tokens are checked against vocab_pattern
    the Constitution's own vocabulary could be unwritable on the wire. For every
    table row whose prefix registers with a `vocab`-classed placeholder, each
    backticked token in an in-row `{name}` ∈ … enumeration MUST match VOCAB_PATTERN.
    """
    bad = []
    for line in lines:
        m = TABLE_ROW.match(line)
        if not m:
            continue
        cells = split_row(line)
        first = BACKTICK.search(cells[1] if len(cells) > 1 else "")
        if not first or first.group(1) not in families:
            continue
        vocab = {seg["segment"][1:-1] for seg in families[first.group(1)]["segments"]
                 if seg["class"] == "vocab"}
        for em in ENUM_DECL.finditer(line):
            if em.group(1) not in vocab:
                continue
            for tok in BACKTICK.findall(em.group(2)):
                if not re.match(VOCAB_PATTERN, tok):
                    bad.append((first.group(1), em.group(1), tok))
    if bad:
        raise SystemExit(
            "R3: %d enumerated vocab value(s) would be refused on the wire as "
            "namespace_dimension_case_malformed — the Constitution's own vocabulary is "
            "lowercase (CC 3.1.7 R3):\n%s"
            % (len(bad), "\n".join("  %s  {%s} = `%s`" % b for b in bad)))


def main():
    raw = open(SOURCE, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    cc_version = open(VERSION_FILE).read().strip()
    lines = raw.decode("utf-8").split("\n")

    families = OrderedDict()          # prefix -> record  (first definition wins)
    per_section = OrderedDict()       # cc_section -> [prefixes]

    component = None                  # active top-level component slug
    repo = None
    cc_section = None                 # deepest active 3.1.N[.M] section
    in_fence = False
    i = 0

    def add_family(prefix, section, comp, crepo, description, polarity, reserved_hint, raw=""):
        prefix = prefix.strip()
        if not prefix:
            return
        per_section.setdefault(section, [])
        if prefix not in [p for p in per_section[section]]:
            per_section[section].append(prefix)
        if prefix in families:
            return  # first definition wins (e.g. agent_files joint claim 3.1.1 + 3.1.9.1)
        reserved, rule = apply_reserved(prefix, comp)
        # The table's own "Reserved? = No" beats the component-wide default (CC 3.1.3 `settlement:*`:
        # the payer signs, with a payee counter-attestation; it was never a substrate self-report).
        if reserved and rule and rule.get("cc_ref") == "CC 3.4.3" and reserved_hint \
                and reserved_hint.strip().lower().startswith("no"):
            reserved, rule = False, None
        if not reserved and reserved_hint and not reserved_hint.lower().startswith("no"):   # table "Reserved? = Yes ... CC 3.4.x"
            reserved = True
            m = re.search(r"CC\s*(3\.4\.\d+)", reserved_hint)
            rule = {"rule": "reserved (see table)", "cc_ref": "CC " + m.group(1)} if m \
                else {"rule": "reserved (see table)", "cc_ref": None}
        rec = OrderedDict()
        rec["prefix"] = prefix
        rec["owning_component"] = comp
        rec["owning_repo"] = crepo
        if COMPONENT_REPO_HISTORY.get(comp):
            rec["owning_repo_history"] = list(COMPONENT_REPO_HISTORY[comp])
        rec["cc_section"] = section
        rec["polarity"] = polarity or ""
        rec["segments"] = classify_segments(prefix)
        for seg in rec["segments"]:
            if seg["segment"].startswith("{"):
                pname = seg["segment"][1:-1]
                if pname in SEGMENT_PATTERNS:
                    seg["pattern"] = SEGMENT_PATTERNS[pname]
                if KEY_PLACEHOLDERS.get(prefix) == pname:
                    seg["pattern"] = KEY_PATTERN
                if MULTI_PLACEHOLDERS.get(prefix) == pname:
                    seg["multi"] = True
        for seg in rec["segments"]:               # R3 `external`: the standard travels with the segment
            if seg["class"] == "external":
                spec = EXTERNAL_STANDARDS.get(seg["segment"][1:-1])
                if spec:
                    seg["standard"] = spec[0]
                    if spec[1]:
                        seg["pattern"] = spec[1]
        # A `vocab` placeholder's canonical values, enumerated
        # in-row as `{name}` ∈ `a` \| `b` …, are published on the segment so a consumer
        # validates a value against the enumeration rather than only the pattern.
        # An enumeration is CLOSED only where the row says the word "closed" — most rows
        # enumerate canonical values of an open vocabulary (CC 4.5.1.1), and a partial
        # list read as closed would refuse legitimate traffic. Closing one is a per-row
        # decision, made by writing the word.
        if raw:
            enums = {m.group(1): BACKTICK.findall(m.group(2)) for m in ENUM_DECL.finditer(raw)}
            is_open = "closed" not in raw.lower()
            for seg in rec["segments"]:
                name = seg["segment"][1:-1] if seg["segment"].startswith("{") else None
                if seg["class"] == "vocab" and name in enums and enums[name]:
                    seg["values"] = enums[name]
                    seg["open"] = is_open
        rec["reserved"] = reserved
        if reserved:
            rec["reserved_rule"] = rule
        # the row's own words decide closure of a parameterized parent's leaf set (below)
        rec["_closed_leaves"] = bool(raw) and "closed in its leaves" in raw.lower()
        rec["description"] = description or ""
        families[prefix] = rec

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            in_fence = not in_fence
            i += 1
            continue
        if in_fence:
            i += 1
            continue

        hm = HEADING.match(line)
        if hm:
            hashes, num, tail = hm.group(1), hm.group(2), hm.group(3)
            if hashes == "##":
                # a `## 3.2`/`## 3.3`/... closes the 3.1 catalog region
                if not num.startswith("3.1"):
                    component = None
                    cc_section = None
            if num == "3.1.7":
                component = None      # summary — skip
                cc_section = None
            elif re.match(r"^3\.1\.\d+$", num):     # top-level component heading
                slug, hrepo = heading_slug_repo(tail)
                component = slug
                repo = hrepo or COMPONENT_REPO.get(slug)
                if slug in COMPONENT_REPO:
                    repo = COMPONENT_REPO[slug]
                cc_section = num
            elif num.startswith("3.1.") and component is not None:
                cc_section = num      # deeper subsection under an active component
            i += 1
            continue

        if component is None:
            i += 1
            continue

        # ---- format 1: markdown table -------------------------------------
        tm = TABLE_ROW.match(line)
        if tm and "prefix" in line.lower() and "---" not in line:
            header = split_row(tm.group(1))
            hlow = [h.lower() for h in header]
            try:
                pol_idx = next(k for k, h in enumerate(hlow) if "polarity" in h)
            except StopIteration:
                pol_idx = None
            try:
                res_idx = next(k for k, h in enumerate(hlow) if "reserved" in h)
            except StopIteration:
                res_idx = None
            desc_idx = 1 if len(header) > 1 else None
            i += 1
            # skip separator row
            if i < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i]):
                i += 1
            while i < len(lines):
                r = TABLE_ROW.match(lines[i])
                if not r:
                    break
                cells = split_row(r.group(1))
                bt = BACKTICK.search(cells[0]) if cells else None
                if bt:
                    prefix = bt.group(1)
                    polarity = clean_text(cells[pol_idx]) if pol_idx is not None and pol_idx < len(cells) else ""
                    resv = cells[res_idx] if res_idx is not None and res_idx < len(cells) else ""
                    resv = resv.strip() if resv else ""   # keep an explicit "No": it beats the component default
                    raw = cells[desc_idx] if desc_idx is not None and desc_idx < len(cells) else ""
                    desc = first_sentence(raw)
                    add_family(prefix, cc_section, component, repo, desc, polarity, resv, raw)
                i += 1
            continue

        # ---- format 2: "Canonical leaves:" prose --------------------------
        if "Canonical leaves:" in line:
            head, _, rest = line.partition("Canonical leaves:")
            body = rest.split("Polarity:")[0]
            pol_m = re.search(r"Polarity:\s*([A-Za-z0-9_\- ]+)", line)
            polarity = pol_m.group(1).strip().rstrip(".") if pol_m else ""
            for tok in BACKTICK.findall(body):
                add_family(tok, cc_section, component, repo, "", polarity, "")
            i += 1
            continue

        # ---- format 3: inline backtick-prefix definition ------------------
        if stripped.startswith("`") and "Polarity:" in line:
            body = line.split("Polarity:")[0]
            pol_m = re.search(r"Polarity:\s*([A-Za-z0-9_\- ]+)", line)
            polarity = pol_m.group(1).strip().rstrip(".") if pol_m else ""
            toks = BACKTICK.findall(body)
            # description = text after the last token group, before Polarity
            after = body
            last = None
            for mt in BACKTICK.finditer(body):
                last = mt
            desc = ""
            if last:
                tail = body[last.end():]
                tail = re.sub(r"^\s*[—–\-/.]+\s*", "", tail)
                desc = first_sentence(tail)
            for tok in toks:
                add_family(tok, cc_section, component, repo, desc, polarity, "")
            i += 1
            continue

        i += 1

    # ---- assemble deterministic output ----------------------------------
    fam_list = sorted(families.values(), key=lambda r: r["prefix"])
    # A wildcard family publishes the registered leaves beneath
    # it; a RESERVED wildcard family with leaves is CLOSED: a consumer refuses any other
    # leaf as namespace_family_unregistered (R2(b)), so a reserved prefix cannot be used
    # as a namespace for rows this Part never named.
    all_prefixes = [r["prefix"] for r in fam_list]
    for r in fam_list:
        closed_hint = r.pop("_closed_leaves", False)
        if r["segments"][-1]["class"] == "wildcard":
            stem = r["prefix"][:-1]            # "accord:*" -> "accord:"
            leaves = [p for p in all_prefixes if p != r["prefix"] and p.startswith(stem)]
            r["leaves"] = leaves
            r["leaves_closed"] = bool(leaves) and bool(r["reserved"])
        elif r["segments"][-1]["class"] == "vocab" and len(r["segments"]) == 2 and closed_hint:
            # a PARAMETERIZED parent (`consent:{kind}`) whose row says "closed in its leaves":
            # the `{kind}` position selects a catalogued leaf row, never a new one
            stem = r["prefix"].split(":")[0] + ":"
            leaves = [p for p in all_prefixes if p != r["prefix"] and p.startswith(stem)]
            r["leaves"] = leaves
            r["leaves_closed"] = bool(leaves)
    comps = OrderedDict()
    for r in fam_list:
        comps.setdefault(r["owning_component"], 0)
        comps[r["owning_component"]] += 1
    per_component = OrderedDict((k, comps[k]) for k in sorted(comps))

    n_families = len(fam_list)
    n_components = len(per_component)
    reserved_count = sum(1 for r in fam_list if r["reserved"])

    # ---- component check (independent of EXPECTED_FAMILIES) --------------------
    observed = set(per_component)
    normative_seen = sorted(observed & NORMATIVE_8)
    normative_missing = sorted(NORMATIVE_8 - observed)
    outside = sorted(observed - NORMATIVE_8)
    unexpected_outside = sorted(set(outside) - CATALOGUED_NOT_NORMATIVE)
    component_problems = []
    if len(NORMATIVE_8) != EXPECTED_NORMATIVE_COMPONENTS:
        component_problems.append(
            "the generator's NORMATIVE_8 table lists %d components; CC 3.1 asserts %d"
            % (len(NORMATIVE_8), EXPECTED_NORMATIVE_COMPONENTS))
    if normative_missing:
        component_problems.append(
            "MISSION.md-committed component(s) with no catalogued family in CC 3.1: %s"
            % ", ".join(normative_missing))
    if len(normative_seen) != EXPECTED_NORMATIVE_COMPONENTS:
        component_problems.append(
            "CC 3.1 asserts %d MISSION.md-committed owning components; this catalog extracts %d"
            % (EXPECTED_NORMATIVE_COMPONENTS, len(normative_seen)))
    if unexpected_outside:
        component_problems.append(
            "component(s) catalogued that are neither in the normative %d nor declared "
            "catalogued-only: %s" % (EXPECTED_NORMATIVE_COMPONENTS, ", ".join(unexpected_outside)))

    meta = OrderedDict()
    meta["cc_version"] = cc_version
    meta["source"] = SOURCE_REL
    meta["source_sha256"] = sha
    meta["n_families"] = n_families
    meta["n_components"] = n_components
    meta["n_components_normative"] = len(normative_seen)
    meta["components_outside_normative"] = outside
    meta["per_component"] = per_component
    meta["generator"] = "tools/build_cc_namespace.py"
    if component_problems:
        meta["component_discrepancy"] = OrderedDict([
            ("normative_n_components", EXPECTED_NORMATIVE_COMPONENTS),
            ("observed_n_components_normative", len(normative_seen)),
            ("observed_n_components_total", n_components),
            ("problems", component_problems),
        ])
    if EXPECTED_FAMILIES is not None and n_families != EXPECTED_FAMILIES:
        meta["discrepancy"] = OrderedDict([
            ("normative_n_families", EXPECTED_FAMILIES),
            ("observed_n_families", n_families),
            ("observed_n_components", n_components),
            ("note",
             "CC 3.1 intro + the 3.1.7 summary assert '83 prefix families across 8 owning "
             "components'. This catalog extracts every distinct backtick prefix family at "
             "leaf granularity (the granularity a vendoring crate needs), deduping the one "
             "cross-section joint claim (agent_files, CC 3.1.1 + CC 3.1.9.1). The observed "
             "count exceeds 83 because the normative summary does not count every family "
             "(e.g. CC 3.1.8.4/3.1.8.5 structural-injustice + distributive-access detectors, "
             "CC 3.1.9.4 health:liveness / watchlist / judge_model). CIRISBench (CC 3.1.10) is "
             "the 9th owning_component here but is cited from a README rather than a MISSION.md, "
             "so it is outside the normative 'is 8 owning components' (all MISSION.md-committed).")
        ])

    out = OrderedDict()
    meta["private_use_prefix"] = "x_private:"  # CC 3.1.7 R2 — the one literal, machine-readable
    meta["case_rule"] = OrderedDict([          # CC 3.1.7 R3
        ("policy", "case-sensitive; lowercase CC vocabulary; per-segment classes"),
        ("cc_ref", "CC 3.1.7 R3"),
        ("compare", "byte-exact; consumers MUST NOT case-fold"),
        ("match_semantics", "full-match: a segment pattern (vocab_pattern, literal_pattern, version_segment.pattern, "
                            "segments[].pattern, external_standards[].pattern) must match the WHOLE segment; "
                            "a `$` anchor does not admit a trailing newline"),
        ("refusal_token", "namespace_dimension_case_malformed"),
        ("vocab_pattern", VOCAB_PATTERN),
        ("literal_pattern", LITERAL_PATTERN),
        ("classes", OrderedDict([
            ("literal", "CC-fixed stem; lowercase (build-gated)"),
            ("vocab", "CC-defined vocabulary; MUST match vocab_pattern; refuse, never fold"),
            ("external", "outside-standard token; verbatim canonical form (ISO 4217, BCP 47, rating scheme)"),
            ("value", "caller-supplied identity; verbatim, case-preserved"),
            ("hex", "CC 2.6.3 digest; lowercase"),
            ("wildcard", "the `*` tail; not a segment value; VARIADIC — matches one or more remaining segments"),
        ])),
        ("version_segment", OrderedDict([        # CC 3.1.7 R3
            ("pattern", "^v[0-9]+(\\.[0-9]+)*$"),   # v1, v2 … and a dotted suite version (HE-300 v1.2)
            ("position", "trailing"),
            ("required", True),
            ("exempt", VERSION_EXEMPT),
            ("note", "Every scored dimension carries exactly one trailing version segment after its "
                     "family's own segments; a row whose last segment is `{version}` names that segment. "
                     "Matching strips it; a consumer keys the rule version from it. Families in `exempt` "
                     "need none — a tail is tolerated, never required (mechanism-named attestation ladder; the canonical-binding hash)."),
        ])),
        ("external_standards", OrderedDict(      # CC 3.1.7 R3 `external`
            (n, OrderedDict([("standard", s), ("pattern", p)])) for n, (s, p) in sorted(EXTERNAL_STANDARDS.items()))),
        ("reserved_stems", [OrderedDict([("stem", s), ("rule", r), ("cc_ref", c), ("kind", "reserved")]) for s, r, c in RESERVED_STEMS]
                         + [OrderedDict([("stem", s), ("rule", r), ("cc_ref", c), ("kind", "gated")]) for s, r, c in GATED_STEMS]
                         + [OrderedDict([("stem", s), ("rule", r), ("cc_ref", c), ("kind", "retired")]) for s, r, c in RETIRED_STEMS]),
        ("refusal_tokens", OrderedDict([         # the matcher's tokens — never bespoke
            ("case_malformed", "namespace_dimension_case_malformed"),
            ("vocab_value_unregistered", "namespace_vocab_value_unregistered"),
            ("family_unregistered", "namespace_family_unregistered"),
            ("private_use_not_federatable", "namespace_private_use_not_federatable"),
            ("missing_version_segment", "missing_version_segment"),
            ("attestation_type_unregistered", "attestation_type_unregistered"),
            ("score_outside_declared_polarity", "score_outside_declared_polarity"),   # CC 3.1.7 R4
            ("purge_unauthorised", "purge_unauthorised"),                         # CC 2.4.1.1
            ("purge_selection_digest_mismatch", "purge_selection_digest_mismatch"),
            ("purge_selection_count_mismatch", "purge_selection_count_mismatch"),
            ("purge_retraction_inadmissible", "purge_retraction_inadmissible"),
            ("purge_not_settled", "purge_not_settled"),
            ("purge_tombstoned", "purge_tombstoned"),
            ("asserted_at_stale", "asserted_at_stale"),                               # CC 2.6.7 W
            ("trace_run_kind_mock", "trace_run_kind_mock"),                           # CC 3.1.5
            ("trace_field_shape_violation", "trace_field_shape_violation"),
        ])),
        ("wildcard_rule", OrderedDict([          # CC 3.1.7 R3
            ("match", "one_or_more_segments"),
            ("cc_ref", "CC 3.1.7 R3"),
            ("note", "A family ending in `*` covers every dimension sharing its stem segments with at least one further "
                     "segment: `accord:*` covers `accord:invoke:notify:{notify_id}`. A consumer that requires "
                     "len(segments) == len(parts) for a wildcard family has misread the registry. The segments below "
                     "the wildcard are classed by the leaf's own row where one exists, else `vocab` unless the leaf "
                     "row says otherwise."),
        ])),
        ("placeholder_classes", OrderedDict(
            (name, cls) for name, cls in sorted(_CLASS_OF.items()))),
    ])
    meta["row_types"] = OrderedDict([          # CC 2.4 — closed; the admission allowlist
        ("cc_ref", "CC 2.4"),
        ("compare", "byte-exact, whole-string (full-match); anything else is refused attestation_type_unregistered"),
        ("refusal", "attestation_type_unregistered"),
        ("structural", STRUCTURAL_ROW_TYPES),
        ("carriers", [OrderedDict([("token", t), ("kind", k), ("pattern", p), ("sample", smp)])
                      for t, k, p, smp in CARRIER_ROW_TYPES]),
    ])
    meta["polarity_classes"] = OrderedDict([   # CC 3.1.7 R4 — a family's declared polarity is an admission rule
        ("signed", OrderedDict([("kind", "range"), ("min", -1.0), ("max", 1.0), ("min_inclusive", True)])),
        ("positive-only", OrderedDict([("kind", "range"), ("min", 0.0), ("max", 1.0), ("min_inclusive", False)])),
        ("boolean-via-score", OrderedDict([("kind", "points"), ("points", [-1.0, 1.0])])),
        ("+1.0 only", OrderedDict([("kind", "points"), ("points", [1.0])])),
        ("-1 only", OrderedDict([("kind", "points"), ("points", [-1.0])])),
        ("-1 / -0.5 only", OrderedDict([("kind", "points"), ("points", [-1.0, -0.5])])),
        ("enumerated", OrderedDict([("kind", "range"), ("min", -1.0), ("max", 1.0), ("min_inclusive", True),
                                    ("note", "the value rides the dimension's segment; the score is the assertion's strength")])),
        ("per-leaf", OrderedDict([("kind", "per_leaf"), ("note", "resolve the leaf's own row")])),
        ("_aliases", OrderedDict([
            ("see CC 3.4.1", "+1.0 only"),                                   # accord:* parent: every leaf is +1.0 only
            ("per-leaf (CC 3.3.1)", "per-leaf"),
        ])),
        ("refusal", "score_outside_declared_polarity"),
        ("note", "points are points, never intervals; a score outside the class is refused at admission (CC 3.1.7 R4)"),
    ])
    # The pin a consumer (CSD/3 `registry_sha256`) should carry:
    # the hash of the GRAMMAR (families + _meta without the prose hash), so a wording
    # edit anywhere in Part 3 does not invalidate every downstream pin.
    grammar = OrderedDict([("_meta", OrderedDict((k, v) for k, v in meta.items()
                                                 if k not in ("source_sha256", "registry_sha256", "cc_version"))),   # cc_version: a bump is not a grammar change
                           ("families", fam_list)])
    meta["registry_sha256"] = hashlib.sha256(
        json.dumps(grammar, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    out["_meta"] = meta
    out["families"] = fam_list

    # Removal gate: additions are cheap; SILENT removals
    # are the dangerous direction — a text edit that moves a table boundary can
    # orphan rows and families "leave" without anyone retiring them. A family may
    # only leave the manifest via an explicit entry here, with the retiring change.
    check_enum_case(lines, families)   # R3 on values, not just stems
    check_row_types_table()            # CC 2.4 carriers: text and generator agree
    check_declared_outside_catalog(lines, families)   # no Prefix-table row outside 3.1 without a registry home

    # The grammar round-trips through the reference matcher:
    # every family's class-conformant sample resolves to that family and no other,
    # with and without the version tail, and every refusal vector refuses as named.
    sys.path.insert(0, HERE)
    import cc_namespace_match as _match
    _problems = _match.self_test(json.loads(json.dumps(out)))
    if _problems:
        raise SystemExit("namespace grammar does not round-trip through tools/cc_namespace_match.py "
                         "(%d):\n  %s" % (len(_problems), "\n  ".join(_problems)))

    RETIRED_FAMILIES = {
        "age_self_declared:{band}:{version}",  # -> age_self_declared:band:{band}:{version} (the wire arity)
        "consent:duty_standing",               # catalogued and withdrawn within rc17 (the moderator election replaced it); never shipped
        "custody:{state}",                     # -> custody:{kind} = ack
        "holds_bytes:sha256:{prefix}",         # -> custody:ack:v1 at the content's scope
        "evidence:safety_battery:{kind}:{cell}:{prefix}",   # -> evidence:{suite}:{kind}:{cell}:{prefix}; the suite is a closed vocab segment
        # Families once declared with a literal :v1 inside the prefix, which made the matcher
        # demand a second version segment and refuse every row written as the prose says.
        # Renamed, not retired.
        "takedown_notice:{basis}:v1",          # -> takedown_notice:{basis}
        "retirement:{state}:v1",               # -> retirement:{state}
        "preserve_request:v1",                 # -> preserve_request
        "preserve_response:v1",                # -> preserve_response
        "archive_release:{basis}:v1",          # -> archive_release:{basis}
        "lawful_order:release:v1",             # -> lawful_order:release
        # The generator refuses a declared prefix whose last segment is a literal version.
        # Renamed, not retired.
        "ballot:tally:{poll_id}:v1",           # -> ballot:tally:{poll_id}
        "census:composite:{class}:v1",         # -> census:composite:{class}
        "census:expected_active:v1",           # -> census:expected_active
        "census:member:partial:v1",            # -> census:member:partial
        "census:member:share:v1",              # -> census:member:share
        "census:partial:{class}:v1",           # -> census:partial:{class}
        "census:share:{class}:v1",             # -> census:share:{class}
        "rendezvous:route:v1",                 # -> rendezvous:route
        "identity_amendment:v1",               # -> identity_amendment
        "deferral:request:v1",                 # -> deferral:request
        "deferral:response:{outcome}:v1",      # -> deferral:response:{outcome}
        "observation:access_assumption:v1",    # -> observation:access_assumption
        # Families that differed only in their final segment, folded into one row whose final
        # segment is a closed vocabulary. Every wire string resolves as it did.
        "accord:lifecycle:active",             # -> accord:lifecycle:{kind}
        "accord:lifecycle:confirmed",          # -> accord:lifecycle:{kind}
        "capacity:core_identity",              # -> capacity:{factor}
        "capacity:incompleteness_awareness",   # -> capacity:{factor}
        "capacity:integrity",                  # -> capacity:{factor}
        "capacity:resilience",                 # -> capacity:{factor}
        "capacity:sustained_coherence",        # -> capacity:{factor}
        "detection:conscience_override_rate",  # -> detection:{detector}
        "detection:cross_agent_divergence",    # -> detection:{detector}
        "detection:temporal_drift",            # -> detection:{detector}
        "credits:{domain}:{language}:substrate_building",   # -> credits:{domain}:{language}:{subject}; a {subject} value
        # The transparency plane is Transparency Services with their own logs and Receipts (CC 3.2 T6,
        # CC 5.3.1): no row family carries a cosignature, an inclusion proof or a consistency proof.
        "transparency_log:cosigned:{tree_size}",   # retired; its stem is fenced (RETIRED_STEMS)
        "transparency_log:inclusion",              # retired; its stem is fenced
        "transparency_log:consistency",            # retired; its stem is fenced
        "lineage_witness:{stage}",                 # retired; the stem is fenced
        "trust:blessing",                          # retired; a pipeline's grant is a trust:confers:v1 row
        "delivery_receipt:{stream_id}",            # -> delivery_ack:{stream_id}; no alias, the old stem is fenced
        # A counted row short of its count is held as its own voices (CC 3.3.4): no family collects them.
        "cosign:{state}",                          # retired; the stem is fenced
    }
    if os.path.exists(OUT):
        try:
            prev = {f_["prefix"] for f_ in json.load(open(OUT)).get("families", [])}
        except Exception:
            prev = set()
        now = {f_["prefix"] for f_ in fam_list}
        lost = prev - now - RETIRED_FAMILIES
        if lost:
            sys.stderr.write(
                "FATAL: %d famil%s left the registry with no explicit retirement: %s\n"
                "A generated artifact is not its own authority on whether generation was\n"
                "correct — if this removal is intended, add it to RETIRED_FAMILIES in the\n"
                "same commit; if not, a table boundary probably moved.\n"
                % (len(lost), "y" if len(lost)==1 else "ies", ", ".join(sorted(lost))))
            sys.exit(2)

    with open(OUT, "w") as f:
        f.write(json.dumps(out, sort_keys=True, indent=2))
        f.write("\n")

    # ---- stdout summary -------------------------------------------------
    print("CC namespace catalog  (cc_version %s)" % cc_version)
    print("source: %s  sha256=%s" % (SOURCE_REL, sha[:16] + "…"))
    print("-" * 60)
    print("per-component families:")
    for comp in sorted(per_component):
        star = "" if comp in NORMATIVE_8 else "   (README-cited; outside normative 8)"
        print("  %-20s %-14s %3d%s" % (comp, COMPONENT_REPO.get(comp, "?"),
                                       per_component[comp], star))
    print("-" * 60)
    print("total families   : %d   (registry of record — CC 3.1.7 R1)" % n_families)
    print("total components : %d   (normative/MISSION.md-committed: %d of %d%s)"
          % (n_components, len(normative_seen), EXPECTED_NORMATIVE_COMPONENTS,
             ("; catalogued-only: " + ", ".join(outside)) if outside else ""))
    print("reserved families: %d" % reserved_count)
    if component_problems:
        print("-" * 60)
        print("COMPONENT DISCREPANCY vs the CC 3.1 prose claim:")
        for p in component_problems:
            print("  - %s" % p)
        print("  (recorded in _meta.component_discrepancy)")
    if EXPECTED_FAMILIES is not None and n_families != EXPECTED_FAMILIES:
        print("-" * 60)
        print("DELTA vs 83 — per-section breakdown (families found):")
        def skey(s):
            return [int(x) for x in s.split(".")]
        for sec in sorted(per_section, key=skey):
            fams = per_section[sec]
            print("  %-9s %2d  %s" % (sec, len(fams),
                                      ", ".join(fams[:6]) + (" …" if len(fams) > 6 else "")))
        print("-" * 60)
        print("reconciliation: leaf-granularity catalog = %d distinct prefixes." % n_families)
        print("  - dedup: agent_files joint claim counted once (CC 3.1.1 + CC 3.1.9.1).")
        print("  - the normative '83' predates later-added detector/observability families;")
        print("    merging the explicit sub-leaf (provenance:build_manifest:*:locale) would net -1")
        print("    but does not reach 83.")
        print("  - honest count + discrepancy recorded in _meta.discrepancy.")
    print("wrote %s" % os.path.relpath(OUT, os.path.join(HERE, "..")))


if __name__ == "__main__":
    main()
