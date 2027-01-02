#!/usr/bin/env python3
"""
CC (the CIRIS Constitution) — the signed object of CC 2.6.1 (CBOR and COSE), its members table.

Sources:
  manifests/signed_object_v2.cddl     the normative schema, hand-written (RFC 8610 CDDL over CBOR)
  manifests/family_payloads_v2.cddl   OUTPUT: the payload rules of nine families (CC 2.6.1.4), emitted from this
                                      table's rows over the rules of the schema and read with it; kept apart so
                                      the Internet-Draft's copy of the schema (tools/build_ietf_draft.py) does
                                      not carry them until the two merge in its next revision
  constitution/signed_object_v2.tsv   one row per member: the CDDL rule and key that holds it, its
                                      logical name (the member name the Parts use), placement, type,
                                      when it is required, and the CC section that states its rule.
                                      A row whose rule is `-` names a logical name with no member of
                                      its own (the logical-name map) and is not read by the agreement check.

Placement vocabulary:
  statement           a position of the COSE_Sign1 array
  header:protected    a member of the protected header, covered by the signature
  header:cwt          a CWT claim inside the protected header (label 15)
  header:unprotected  a member of the unprotected header: never signed, read by no admission check
  payload             a member of the payload, covered by the signature and by the row id
  payload:refs        a member of the payload's `refs`, the one member that names rows
  payload:body        a member of the payload's `body`
  derived             computed by a verifier from the statement, never carried as such
  object              a member of a signed object that is not a row (its payload, under its own typ)
  none                a logical name with no member of its own (rule `-`)

Output: the body of the members table, written between the marker lines
  <!-- BEGIN GENERATED: signed_object_v2 -->  and  <!-- END GENERATED: signed_object_v2 -->
in whichever Part holds them (or, with no markers, the body of the section whose heading slug is
`signed-object-members`, from its heading to the next numbered heading).

Checks (every run, before writing):
  the table and the CDDL agree member for member: every (rule, key) the CDDL names in a map or an
  array is one row, with the same presence (`?` / required) and the same type; every row with a rule
  is a member of the CDDL; and two deliberate breaks (a row dropped, a CDDL member dropped) must be caught.
  The CDDL parses (the `cddl` gem, as tools/build_ietf_draft.py runs it; a plain message when absent),
  and a sample statement in deterministic CBOR, built here, validates against it. The sample is a
  schema check only and is no known-answer vector: the vectors are the verifier's.
  A reference reader of step 8 of CC 2.6.1.8 (a statement's key is a key of its iss, CC 2.6.1.7) runs over
  samples, each with the answer the text gives, and over deliberate breaks of the rotation record's shape
  (CC 3.1.3 `key:record`) that must each give their own answer.
  The payloads of nine families (CC 2.6.1.4): one valid payload of each family rule validates and broken ones are
  refused; the rules the CDDL cannot state (a member required on one stage, axis or state; a dimension leaf equal to
  its member) refuse edition2_payload_invalid, over deliberate breaks; a receipt of more than 256 acts is refused
  ack_names_too_many, as more than 64 tips are refused trusted_through_too_many. A statement labelled with a retired family
  (cosign:{state}, CC 3.1.3) is refused namespace_family_unregistered before any payload rule, over a deliberate break.
  --check   check, and compare the block with what the Part holds; write nothing (exit 1 when stale)

stdlib only. Run:  python3 tools/build_cc_signed_object_v2.py [--check]
"""
import base64, csv, glob, hashlib, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "constitution", "signed_object_v2.tsv")
CDDL = os.path.join(ROOT, "manifests", "signed_object_v2.cddl")
FAMILY_CDDL = os.path.join(ROOT, "manifests", "family_payloads_v2.cddl")
NAME = "signed_object_v2"
SLUG = "signed-object-members"
BEGIN = f"<!-- BEGIN GENERATED: {NAME} -->"
END = f"<!-- END GENERATED: {NAME} -->"
COLS = ["object", "rule", "member", "logical_name", "placement", "type", "required_when", "cc_ref", "note"]
PLACEMENTS = ["statement", "header:protected", "header:cwt", "header:unprotected", "payload", "payload:refs",
              "payload:body", "derived", "object", "none"]
OBJECTS = [
    ("statement", "The statement: one `COSE_Sign1` per signer"),
    ("protected", "The protected header"),
    ("cwt", "The CWT claims (protected header, label 15)"),
    ("unprotected", "The unprotected header"),
    ("payload", "The payload"),
    ("refs", "`refs`: every row a row names"),
    ("row_id", "The row id and the names it is built from"),
    ("statement_id", "The statement id"),
    ("key", "The composite key"),
    ("key_record", "The key record: the payload of a `key:record` row"),
    ("object", "A signed object that is not a row, and its object id"),
    ("snapshot", "The revocation snapshot (typ `ceg-revocation-snapshot/2`)"),
    ("genesis", "The genesis bundle (typ `ceg-genesis-bundle/2`)"),
    ("accord", "The accord's rows: an invocation and a lifecycle row"),
    ("roster", "The roster version: the payload of a `group:roster` row"),
    ("membership", "A membership change, a keeps row, a resignation and a reply: the payloads of a `membership:{stage}` row at the stages `widening`, `removal`, `keeps`, `resignation`, `acceptance` and `decline`"),
    ("occurrence_revocation", "An occurrence revocation: the payload of an `identity:occurrence_revocation` row"),
    ("revocation", "An entity revocation: the payload of a `revocation:{entity_type}:{reason}` row"),
    ("takedown", "A takedown notice: the payload of a `takedown_notice:{basis}` row"),
    ("reconsideration", "A reconsideration: the payload of a `reconsideration:{grounds}` row, a filing or a ruling"),
    ("quarantine", "A quarantine marker: the payload of a `quarantine:{state}` row"),
    ("slashing", "A slashing verdict: the payload of a `slashing:{outcome}` row"),
    ("content_class", "A content class: the payload of a `content_class:{class}` row"),
    ("custody", "A custody report: the payload of a `custody:{kind}` row"),
    ("key_grant", "A key grant: the payload of a `key_grant:{axis}` row"),
    ("delivery_ack", "A delivery ack: the payload of a `delivery_ack:{stream_id}` row"),
    ("trust_accepts", "An acceptance edge: the members this form names of a `trust:accepts` row"),
    ("build_manifest", "A build manifest: the payload of a `provenance:build_manifest:{target}` row"),
    ("file_manifest", "A file-tree manifest: the payload of a `provenance:file_manifest:{target}` row"),
    ("build_approval", "A pipeline's approval of an agent's build or installer: the payload of an `agent_files:build:{target}` or `agent_files:installer:{platform}` row a pipeline signs"),
    ("grant", "A grant: the members this form names of a `trust:confers` row"),
    ("grant_withdrawal", "The holders' withdrawal of a grant: the payload of a counted `withdraws` row"),
    ("duty_seat_end", "The end of one duty seat by a count: the payload of a `duty_seat:end` row"),
    ("duty_lay_down", "A holder's laying down of a duty: the payload of the holder's own `withdraws` of the row that seated them"),
    ("receipt", "A receipt: the payload of an `act:ack` row"),
    ("objection", "An objection vote: the payload of an `objection:{state}` row"),
    ("moderator_ballot", "A ballot in a moderator election: the payload of a `ballot:moderator` row"),
    ("moderator_decline", "A decline in a moderator election: the payload of a `ballot:moderator_decline` row"),
    ("moderator_acceptance", "The winner's acceptance: the payload of a `ballot:moderator_acceptance` row"),
    ("moderation_ballot", "A ballot on a moderation action: the payload of a `ballot:moderation_action` row"),
    ("window_step", "A step of a window: the payload of a `window:{state}` row"),
    ("mesh_config", "A mesh configuration: the payload of a `mesh_config:{key}` row"),
    ("consent_replication", "A replication grant: the payload of a `consent:replication:{version}` row"),
    ("consent", "A consent row of any other leaf: the payload of a `consent:*` row other than `consent:replication`"),
    ("config", "A node's configuration: the payload of a `config:{scope}` row"),
    ("capacity_factor", "A capacity factor: the payload of a `capacity:{factor}` row, and an entry of its `consent_basis`"),
    ("capacity_composite", "The capacity composite: the payload of a `capacity:composite` row"),
    ("capacity_relay", "A relay's measured delivery: the payload of a `capacity:relay_delivery` row"),
    ("owner_binding", "An owner-binding: the payload of an `ownership:{relation}:{target_kind}:{version}` row"),
    ("holon_claim", "A holon claim: the payload of a `holon:claim` row"),
    ("holon_stake", "A holon stake: the payload of a `holon:stake` row"),
    ("study_statement", "A study statement: the payload of a `study:statement` row"),
    ("study_comparison", "A study comparison: the payload of a `study:comparison` row"),
    ("study_link", "A study link: the payload of a `study:link` row"),
    ("study_use", "A study use: the payload of a `study:use` row"),
    ("observation_result", "What an adapter was answered: the payload of an `observation:result:{kind}` row, and a descriptor of bytes"),
    ("trace", "A trace: the members this form names of a `trace:complete` row"),
    ("leaf_vouch", "A leaf vouch: the payload of an `mls:leaf_vouch` row"),
    ("mls_key_package", "A KeyPackage: the payload of an `mls:key_package` row"),
    ("mls_commit", "A Commit: the payload of an `mls:commit` row"),
    ("mls_welcome", "A Welcome: the payload of an `mls:welcome` row"),
    ("content_body", "The body of a room's content row: a private room's, and a public room's message by its form"),
    ("location_proof", "A location proof: the payload of a `location_proof:{version}` row"),
    ("view_consent", "A viewer's consent to view: the payload of a `view_consent:{class}` row"),
    ("occurrence", "An occurrence: the payload of an `identity:occurrence` row"),
    ("amendment", "An identity amendment: the payload of an `identity_amendment` row"),
    ("admission", "An admission of a unit: the members of an `admission:unit` row"),
    ("deferral", "A deferral response: the members this form names of a `deferral:response:{outcome}` row"),
    ("deferral_request", "A deferral request: the members this form names of a `deferral:request` row"),
    ("rebind", "A canonical re-bind: the payload of a `transport:canonical_rebind` row"),
    ("binding", "The transport destination binding (`identity:occurrence`)"),
    ("room", "The seat commitment of a room key"),
    ("room_binding", "The binding of a voice to its person, and what a wrap to a room key seals"),
    ("mls_group", "A room's MLS group ids: what each is derived from"),
    ("group_id", "The id of a group: what its first version derives it from"),
    ("chunk_manifest", "The manifest of a chunked file: a JSON blob named by its digest, at version 1 and at version 4"),
    ("disclosure", "A disclosure of a blinded member"),
    ("logical", "Logical names with no member of their own"),
]


def find_tool(name):
    for d in glob.glob(os.path.expanduser("~/.local/share/gem/ruby/*/bin")) + os.environ.get("PATH", "").split(os.pathsep):
        p = os.path.join(d, name)
        if os.access(p, os.X_OK):
            return p
    return None


def load_rows(path=SRC):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    objs = [o for o, _ in OBJECTS]
    seen, bad = set(), []
    for r in rows:
        if list(r.keys()) != COLS:
            raise SystemExit(f"{path}: columns {list(r.keys())} are not {COLS}")
        key = (r["rule"], r["member"]) if r["rule"] != "-" else ("-", r["logical_name"])
        if key in seen:
            bad.append(f"duplicate row {key}")
        seen.add(key)
        if r["placement"] not in PLACEMENTS:
            bad.append(f"{key}: unknown placement {r['placement']!r}")
        if r["object"] not in objs:
            bad.append(f"{key}: unknown object {r['object']!r}")
        if (r["rule"] == "-") != (r["placement"] == "none" or r["object"] == "logical"):
            bad.append(f"{key}: rule `-` goes with object logical and placement none, and only with them")
        for dec in r["cc_ref"].split():
            if not re.fullmatch(r"\d+(\.\d+)*", dec):
                bad.append(f"{key}: cc_ref {dec!r}")
    if bad:
        raise SystemExit(f"{path}:\n  " + "\n  ".join(bad))
    return rows


# ---------------------------------------------------------------- the CDDL, read for its members
def strip_comments(text):
    out = []
    for line in text.split("\n"):
        s, q = [], False
        for ch in line:
            if ch == '"':
                q = not q
            if ch == ";" and not q:
                break
            s.append(ch)
        out.append("".join(s))
    return "\n".join(out)


def rules(text):
    """{rule name: its right-hand side}, for every rule `name = ...` starting in column 0."""
    out, cur = {}, None
    for line in strip_comments(text).split("\n"):
        m = re.match(r"^([A-Za-z_][\w-]*)\s*=\s*(.*)$", line)
        if m:
            cur = m.group(1)
            out[cur] = m.group(2)
        elif cur and line.strip():
            out[cur] += " " + line.strip()
    return out


def split_top(s):
    """Split at the commas of nesting depth zero (strings respected)."""
    parts, depth, q, buf = [], 0, False, []
    for ch in s:
        if ch == '"':
            q = not q
        elif not q and ch in "[{(":
            depth += 1
        elif not q and ch in "]})":
            depth -= 1
        if ch == "," and depth == 0 and not q:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))
    return [p.strip() for p in parts if p.strip()]


def body_of(rhs):
    """The inside of the rule's outer map or array, or None when the rule is neither."""
    m = re.match(r"^\s*(?:#6\.\d+\()?\s*([\[{])", rhs)
    if not m:
        return None, None
    i = m.end(1) - 1
    opener = rhs[i]
    closer = "]" if opener == "[" else "}"
    depth, q = 0, False
    for j in range(i, len(rhs)):
        ch = rhs[j]
        if ch == '"':
            q = not q
        elif not q and ch in "[{(":
            depth += 1
        elif not q and ch in "]})":
            depth -= 1
            if depth == 0:
                if ch != closer:
                    return None, None
                tail = rhs[j + 1:].strip().rstrip(")").strip()
                if tail:          # a choice of two maps, or anything else: not one map or array
                    return None, None
                return opener, rhs[i + 1:j]
    return None, None


ENTRY = re.compile(r'^(\?\s*)?("[^"]*"|-?\d+|[A-Za-z_][\w-]*)\s*(?::|=>)\s*(.*)$', re.S)


def members(text):
    """{(rule, key): (required, type)} for every named member of a map or an array the CDDL defines.
    A member whose type is an inline map is `map`, and its own members follow under `key.child`."""
    out = {}

    def walk(rule, prefix, inner):
        for part in split_top(inner):
            m = ENTRY.match(part)
            if not m:
                continue                       # `* tstr => any`, a positional literal, a group choice
            key, typ = m.group(2), " ".join(m.group(3).split())
            full = prefix + key
            op, sub = body_of(typ)
            if op == "{" and not re.match(r"^\s*[+*]", sub.strip()):
                out[(rule, full)] = (m.group(1) is None, "map")
                walk(rule, full + ".", sub)
            else:
                out[(rule, full)] = (m.group(1) is None, typ)

    for name, rhs in rules(text).items():
        op, inner = body_of(rhs)
        if op:
            walk(name, "", inner)
    return out


def required_flag(r):
    return r["required_when"] == "always"


def agree(rows, text):
    """The disagreements between the table and the CDDL, as lines."""
    cd = members(text)
    tb = {(r["rule"], r["member"]): r for r in rows if r["rule"] != "-"}
    bad = []
    for k, (req, typ) in sorted(cd.items()):
        r = tb.get(k)
        if r is None:
            bad.append(f"CDDL {k[0]} member {k[1]} has no row in the table")
            continue
        if required_flag(r) != req:
            bad.append(f"{k[0]} {k[1]}: the CDDL makes it {'required' if req else 'optional'}, the table says {r['required_when']!r}")
        if " ".join(r["type"].split()) != typ:
            bad.append(f"{k[0]} {k[1]}: the CDDL types it {typ!r}, the table {r['type']!r}")
    for k in sorted(tb):
        if k not in cd:
            bad.append(f"table row {k[0]} {k[1]} is not a member in the CDDL")
    return bad


def agreement_with_breaks(rows, text):
    bad = agree(rows, text)
    # deliberate break 1: a row dropped from the table must be caught
    victim = next(r for r in rows if r["rule"] != "-")
    if not agree([r for r in rows if r is not victim], text):
        bad.append("deliberate break not caught: a table row dropped")
    # deliberate break 2: a member dropped from the CDDL must be caught
    planted = text.replace('? "salt": bstr .size 16,', "", 1)
    if planted == text:
        bad.append("deliberate break not planted: no `salt` member in the CDDL")
    elif not agree(rows, planted):
        bad.append("deliberate break not caught: a CDDL member dropped")
    # deliberate break 3: a member made optional in the CDDL must be caught
    planted = text.replace('"asserted_at": ms-time,', '? "asserted_at": ms-time,', 1)
    if planted == text or not agree(rows, planted):
        bad.append("deliberate break not caught: a presence changed in the CDDL")
    return bad


# ---------------------------------------------------------------- deterministic CBOR, for the schema sample
def _head(major, n):
    if n < 24:
        return bytes([major << 5 | n])
    for ai, size in ((24, 1), (25, 2), (26, 4), (27, 8)):
        if n < 1 << (8 * size):
            return bytes([major << 5 | ai]) + n.to_bytes(size, "big")
    raise ValueError("integer too large")


class Simple:
    def __init__(self, value):
        self.value = value


class Tag:
    def __init__(self, tag, value):
        self.tag, self.value = tag, value


def _welcome_message_ok(m):
    """A Welcome row's message is the deterministic encoding of [enc, ct]: enc a byte string of exactly 1120
    bytes, ct a byte string, and nothing after them (CC 5.4.4)."""
    if not isinstance(m, (bytes, bytearray)) or len(m) < 4 or m[0] != 0x82 or m[1:4] != b"\x59\x04\x60":
        return False
    rest = bytes(m[4 + 1120:])
    if len(m) < 4 + 1120 or not rest or rest[0] >> 5 != 2:
        return False
    n, ai = rest[0] & 0x1f, 1
    if n == 24: n, ai = rest[1], 2
    elif n == 25: n, ai = int.from_bytes(rest[1:3], "big"), 3
    elif n == 26: n, ai = int.from_bytes(rest[1:5], "big"), 5
    elif n > 26: return False
    return len(rest) == ai + n and cde(rest[ai:]) == rest


def cde(v):
    """CBOR deterministic encoding for the types the sample uses: shortest heads, definite lengths,
    map keys sorted by their encoded bytes."""
    if v is None:
        return b"\xf6"
    if isinstance(v, bool):
        return b"\xf5" if v else b"\xf4"
    if isinstance(v, int):
        return _head(0, v) if v >= 0 else _head(1, -1 - v)
    if isinstance(v, bytes):
        return _head(2, len(v)) + v
    if isinstance(v, str):
        b = v.encode("utf-8")
        return _head(3, len(b)) + b
    if isinstance(v, list):
        return _head(4, len(v)) + b"".join(cde(x) for x in v)
    if isinstance(v, dict):
        items = sorted((cde(k), cde(x)) for k, x in v.items())
        return _head(5, len(items)) + b"".join(k + x for k, x in items)
    if isinstance(v, Tag):
        return _head(6, v.tag) + cde(v.value)
    if isinstance(v, Simple):
        return bytes([0xF8, v.value]) if v.value >= 32 else bytes([0xE0 | v.value])
    raise TypeError(type(v))


ISS = "urn:ietf:params:oauth:ckt:sha-256:" + "A" * 43
CTY = "application/vnd.ciris.row+cbor"


def statement(payload, sig=3373, iss=ISS, cty=CTY, rtype="scores", family="custody:.kind", unprotected=None):
    """A row statement in deterministic CBOR (no real key): the protected header of CC 2.6.1.1."""
    prot = {1: -70100, 3: cty, 4: bytes(32), 15: {1: iss, 2: "sample-sub", 6: 1763078400, -70003: 2},
            16: "ceg-row/2", -70001: rtype, -70002: family}
    prot = {k: v for k, v in prot.items() if v is not None}
    return cde(Tag(18, [cde(prot), unprotected or {}, cde(payload), bytes(sig)]))


def sample_statement():
    """A counted row, an authored row, and an erasable row with a disclosure presented: schema samples."""
    digest = [-16, bytes(32)]
    refs = {"head": [2, digest], "further_heads": sorted([[2, [-16, bytes([1]) * 32]], [2, [-16, bytes([2]) * 32]]], key=cde)}
    payload = {"refs": refs, "asserted_at": 1763078400000, "score": -250000, "confidence": 1000000,
               "body": {"note": "schema sample"}}
    disclosure = cde([bytes(16), "schema sample", "note"])
    erasable = {"asserted_at": 1763078400000, "body": {Simple(59): [bytes(32)]},
                "evidence_refs": [digest], "tags": ["kept", Tag(60, bytes(32))]}
    return [("counted", statement(payload)), ("authored", statement(dict(payload, author=ISS))),
            ("erasable", statement(erasable, unprotected={17: [disclosure]}))]


def broken_samples():
    """Statements the schema must refuse, each one change away from a valid sample."""
    base = {"asserted_at": 1763078400000}
    return [
        ("a null member", statement(dict(base, x=None))),
        ("an empty refs", statement(dict(base, refs={}))),
        ("a one-half signature", statement(base, sig=64)),
        ("an iss with non-zero trailing bits", statement(base, iss=ISS[:-1] + "B")),
        ("a total of zero", statement(dict(base, passed=0, total=0))),
        ("a quoted family", statement(base, family='"custody:ack"')),
        ("a cty with parameters", statement(base, cty=CTY + ";type=scores;family=custody:ack")),
        ("a missing family label", statement(base, family=None)),
        ("a leaf with uppercase as the family", statement(base, family="ledger:head:USD")),
        ("a tag other than 60", statement(dict(base, tags=[Tag(61, bytes(32))]))),
    ]


def iref(n):
    """A schema-sample identity reference: 42 base64url characters and a last one with zero trailing bits."""
    return "urn:ietf:params:oauth:ckt:sha-256:" + chr(ord("A") + n) * 42 + "A"


def genesis_payload(**change):
    """A first genesis bundle's payload (CC 2.6.1.11): three holders, two seats, placeholder row ids."""
    holders = [iref(0), iref(1), iref(2)]
    cites = sorted(([2, [-16, bytes([n]) * 32]] for n in range(1, 8)), key=cde)
    payload = {"refs": {"also": {"cites": cites}}, "version": 1, "asserted_at": 1763078400000,
               "family_key_id": "humanity-accord", "holders": holders, "serve_nodes": [iref(3), iref(4)],
               "charter": {"recovery_commitments": {h: [-16, bytes([9]) * 32] for h in holders},
                           "scope": ["infra:serve", "infra:attest"]}}     # a set, in CDE order: the shorter first
    for k, v in change.items():
        if v is None:
            payload.pop(k, None)
        else:
            payload[k] = v
    return cde(payload)


def genesis_samples():
    """(valid, broken): genesis bundle payloads, each broken one a single change away from the valid."""
    charter = {"recovery_commitments": {iref(0): [-16, bytes(32)]}, "scope": ["infra:serve"]}
    return genesis_payload(), [
        ("a bundle with no holder", genesis_payload(holders=[])),
        ("a bundle at version 0", genesis_payload(version=0)),
        ("a bundle with no refs", genesis_payload(refs=None)),
        ("a bundle naming a head", genesis_payload(refs={"head": [2, [-16, bytes(32)]], "also": {"cites": [[2, [-16, bytes(32)]]]}})),
        ("a bundle carrying the earlier authorizations", genesis_payload(authorizations=[bytes(64)])),
        ("a holder named by a key id", genesis_payload(holders=["A1"])),
        ("a recovery commitment in hex", genesis_payload(charter=dict(charter, recovery_commitments={iref(0): "00" * 32}))),
        ("a charter with no scope", genesis_payload(charter={"recovery_commitments": charter["recovery_commitments"]})),
        ("a witness quorum of 1", genesis_payload(charter=dict(charter, receipt_quorum=1))),
        ("a bundle with an author", genesis_payload(author=iref(0))),
        ("a bundle with a count member", genesis_payload(count="majority")),
    ]


def key_record_samples():
    """(valid, broken): key record payloads with their custody member (CC 4.2.2.1)."""
    key = {1: 7, 3: -70100, -1: bytes(1984)}
    ev = {"hardware_class": "YubiKey_5_FIPS", "pq_custody": "removable_offline", "chain": [bytes(8), bytes(9)]}
    rec = lambda **e: cde({"key": key, "identity_type": ["accord_holder"], "asserted_at": 1763078400000,
                           "attestation_evidence": dict(ev, **e)})
    return rec(), [
        ("a pq_custody outside the three", rec(pq_custody="token")),
        ("a chain in hex", rec(chain=["3082"])),
        ("an empty chain", rec(chain=[])),
    ]


def room_key_record(**change):
    """The record of a room key (CC 3.1.3.2, CC 2.6.1.11): an agent's, with its room, its KEM key and its seat commitment, and no end."""
    return dict({"key": {1: 7, 3: -70100, -1: bytes(1984)}, "identity_type": ["agent"], "asserted_at": 1763078400000,
                 "room": gref(5), "kem_xwing_pubkey": bytes([4]) * 1216, "seat_commitment": [-16, bytes([7]) * 32]}, **change)


def room_key_record_samples():
    """(valid, broken): the record of a room key, one member changed in each broken one."""
    return cde(room_key_record()), [
        ("a room named by a key id", cde(room_key_record(room="A1"))),
        ("a room named by an identity reference", cde(room_key_record(room=iref(1)))),
        ("a room key's KEM key of 1215 bytes", cde(room_key_record(kem_xwing_pubkey=bytes(1215)))),
        ("a room key's KEM key as the earlier pair", cde(room_key_record(kem_xwing_pubkey={"x25519": bytes(32), "ml_kem_768": bytes(1184)}))),
        ("a seat commitment in hex", cde(room_key_record(seat_commitment="07" * 32))),
    ]


def room_binding_samples():
    """[(root, (valid, broken), what)]: the info and the opening of a binding's confirmation, and the sealed map of a wrap."""
    kid, com = bytes([1]) * 32, [-16, bytes([7]) * 32]
    info = ["CEG-binding/2", gref(5), kid, bytes([2]) * 32, com, bytes([3]) * 32]
    opening = [iref(1), bytes([4]) * 32]
    sealed = {"dek": bytes([5]) * 32, "claim": {"person": iref(1), "occurrence": [bytes(64), bytes(64)]},
              "challenge": bytes(1120), "confirmation": {"enc": bytes(1120), "ct": bytes(130)}}
    return [
        ("binding-info-input", (cde(info), [
            ("a binding info under the seat label", cde(["CEG-seat/2"] + info[1:])),
            ("a binding info naming its room by a key id", cde([info[0], "A1"] + info[2:])),
            ("a binding info naming the addressee by an identity reference", cde(info[:3] + [iref(2)] + info[4:])),
            ("a binding info with no binding key", cde(info[:5]))]), "info of a binding's confirmation"),
        ("binding-opening", (cde(opening), [
            ("an opening with a nonce of 31 bytes", cde([iref(1), bytes(31)])),
            ("an opening naming its person by a key id", cde(["A1", bytes(32)]))]), "opening of a binding"),
        ("room-sealed", (cde(sealed), [
            ("a challenge of 1119 bytes", cde(dict(sealed, challenge=bytes(1119)))),
            ("a confirmation with no ciphertext", cde(dict(sealed, confirmation={"enc": bytes(1120)}))),
            ("a confirmation whose encapsulation is the earlier pair's", cde(dict(sealed, confirmation={"enc": bytes(1088), "ct": bytes(130)}))),
            ("a claim that names no person", cde(dict(sealed, claim={"occurrence": [bytes(64)]}))),
            ("a wrapped key of 31 bytes", cde(dict(sealed, dek=bytes(31)))),
            ("a tag beside the confirmation", cde(dict(sealed, tag=bytes(32))))]), "sealed map of a wrap to a room key"),
    ]


def leaf_and_group_samples():
    """[(root, (valid, broken), what)]: what a leaf vouch's element discloses, and the inputs of a room's MLS group ids."""
    entry = [bytes([6]) * 32, gref(5), 77]
    return [
        ("leaf-vouch-entry", (cde(entry), [
            ("an entry with a leaf key of 31 bytes", cde([bytes(31), gref(5), 77])),
            ("an entry naming its room by a key id", cde([bytes(32), "A1", 77])),
            ("an entry under another suite", cde([bytes(32), gref(5), 1])),
            ("an entry with a leaf key of 1983 bytes", cde([bytes(1983), gref(5), 61517])),
            ("an entry that names an epoch", cde(entry + [3]))]), "entry of a leaf vouch"),
        ("mls-group-id-input", (cde(["CEG-mls-group/3", gref(5), 0]), [
            ("a chat group id under the call label", cde(["CEG-mls-call-group/3", gref(5), 0])),
            ("a chat group id with no generation", cde(["CEG-mls-group/3", gref(5)])),
            ("a chat group id under the earlier label", cde(["CEG-mls-group/2", gref(5)])),
            ("a chat group id over a room string", cde(["CEG-mls-group/3", "chat:room:v1:abc", 0]))]), "chat group id input"),
        ("mls-call-group-id-input", (cde(["CEG-mls-call-group/3", gref(5), bytes(32), 1]), [
            ("a call group id with no call", cde(["CEG-mls-call-group/3", gref(5), 1])),
            ("a call group id with no generation", cde(["CEG-mls-call-group/3", gref(5), bytes(32)])),
            ("a call id of 31 bytes", cde(["CEG-mls-call-group/3", gref(5), bytes(31), 1])),
            ("a call id as its hex text", cde(["CEG-mls-call-group/3", gref(5), "00" * 32, 1])),
            ("a call group id under the chat label", cde(["CEG-mls-group/3", gref(5), bytes(32), 1]))]), "call group id input"),
    ] + chunk_manifest_samples()


def chunk_manifest_samples():
    """[(root, (valid, broken), what)]: the manifest of a chunked file (CC 3.1.3.4), versions 1 and 4. The manifest is
    JSON; its rules are checked here over the same data model in CBOR, which the schema reads alike."""
    sha = lambda n: format(n, "02x") * 32
    v1 = {"chunks": [{"sha": sha(1), "size": 524288}, {"sha": sha(2), "size": 100}], "total_size": 524388, "v": 1}
    c4 = [{"epoch": 0, "seq": 0, "sha": sha(1), "size": 524316}, {"epoch": 0, "seq": 1, "sha": sha(2), "size": 128}]
    v4 = {"chunk_keys": "stream_epoch", "chunk_tier": "community_dek", "chunks": c4,
          "stream_id": "file-" + "ab" * 32, "total_size": 524444, "v": 4}
    return [
        ("chunk-manifest", (cde(v1), [
            ("a version 1 manifest with no chunks", cde(dict(v1, chunks=[]))),
            ("a chunk address in upper-case hex", cde(dict(v1, chunks=[{"sha": "AB" * 32, "size": 1}]))),
            ("a chunk address of 31 bytes", cde(dict(v1, chunks=[{"sha": "ab" * 31, "size": 1}]))),
            ("a version 1 manifest that names its stream", cde(dict(v1, stream_id="file-" + "ab" * 32))),
            ("a version 1 chunk that carries a seq", cde(dict(v1, chunks=[{"seq": 0, "sha": sha(1), "size": 1}]))),
            ("a manifest of version 2", cde(dict(v1, v=2)))]), "chunk manifest of version 1"),
        ("chunk-manifest", (cde(v4), [
            ("a version 4 manifest with no chunk_keys", cde(_without(v4, "chunk_keys"))),
            ("a version 4 manifest naming no stream", cde(_without(v4, "stream_id"))),
            ("a stream id in its av- form", cde(dict(v4, stream_id="av-" + "ab" * 32))),
            ("a version 4 chunk with no epoch", cde(dict(v4, chunks=[{"seq": 0, "sha": sha(1), "size": 1}]))),
            ("a version 4 chunk with no seq", cde(dict(v4, chunks=[{"epoch": 0, "sha": sha(1), "size": 1}]))),
            ("a tier outside the three", cde(dict(v4, chunk_tier="community")))]), "chunk manifest of version 4"),
    ]


def room_key_record_rule(p):
    """The rule of a room key's record the schema cannot state (CC 2.6.1.11): room marks the record, and the KEM key
    and the commitment are present exactly where room is."""
    if len({m in p for m in ("room", "kem_xwing_pubkey", "seat_commitment")}) != 1:
        return PAYLOAD_INVALID
    return None


ROOM_BINDING_REUSE = ("room_binding_ml_kem_768_reuse", "room_binding_x25519_reuse")


def room_binding_reuse_rule(p):
    """CC 3.3.6.1: neither half of an identity's binding key repeats a half of another KEM key on the same occurrence,
    or the transport x25519. The first half is the ML-KEM-768 key (bytes 0..1184), the second the X25519 key."""
    k = p.get("room_binding_xwing_pubkey")
    if k is None:
        return None
    enc, td = p.get("encryption_pubkeys", {}), p.get("transport_destination", {})
    others = [p[m] for m in ("transit_xwing_pubkey", "onion_hop_xwing_pubkey") if m in p]
    if k[:1184] in [o[:1184] for o in others] + [enc.get("ml_kem_768")]:
        return ROOM_BINDING_REUSE[0]
    if k[1184:] in [o[1184:] for o in others] + [enc.get("x25519"), td.get("reticulum_x25519_pubkey")]:
        return ROOM_BINDING_REUSE[1]
    return None


def accord_samples():
    """(valid, broken) for the accord's invocation and lifecycle payloads (CC 4.2.1.1, CC 4.2.1.3)."""
    inv = {"author": ISS, "accord_root": "humanity-accord", "invocation_id": "halt-1", "nonce": bytes(32), "asserted_at": 1763078400000,
           "valid_until": 1763164800000}
    ref = lambda n: [2, [-16, bytes([n]) * 32]]
    life = {"refs": {"head": ref(1), "target": ref(2)}, "dimension": "accord:lifecycle:active:v1", "accord_root": "humanity-accord",
            "invocation_id": "resume-1", "nonce": bytes(32), "asserted_at": 1763078400000, "valid_until": 1763164800000}
    return [("accord-invocation", cde(inv), [
                ("an invocation carrying invocation_kind", cde(dict(inv, invocation_kind="constitutional"))),
                ("an invocation with a nonce of 31 bytes", cde(dict(inv, nonce=bytes(31)))),
                ("an invocation with no author", cde({k: v for k, v in inv.items() if k != "author"})),
                ("an invocation carrying the earlier payload_sha256", cde(dict(inv, payload_sha256="00" * 32))),
                ("an invocation with no accord_root", cde({k: v for k, v in inv.items() if k != "accord_root"})),
                ("a notify's payload_digest in hex", cde(dict(inv, payload_digest="00" * 32))),
                ("an invocation with valid_until as text", cde(dict(inv, valid_until="2026-11-15T00:00:00.000Z")))]),
            ("accord-lifecycle", cde(life), [
                ("a lifecycle row with an author", cde(dict(life, author=ISS))),
                ("a lifecycle row naming no halt", cde(dict(life, refs={"head": ref(1)}))),
                ("a lifecycle row naming its halt by an id string", cde(dict(life, resumes_halt_id="halt-1"))),
                ("a lifecycle row naming an earlier-form halt", cde(dict(life, refs={"head": ref(1), "target": [1, [-16, bytes(32)]]})))])]


def end_rule(p):
    """The rule the CDDL cannot state, for every payload that states valid_until (CC 2.6.2, step 4 of CC 2.6.1.8): it
    is later than asserted_at, since a record covers asserted_at <= t < valid_until and an equal one covers nothing."""
    if "valid_until" in p and p["valid_until"] <= p["asserted_at"]:
        return "valid_until_not_after_asserted_at"
    return None


def family_ids():
    """Every registry prefix as a family id (CC 2.6.1.1): each {name} written .name and each * written ."""
    import json, re as _re
    reg = json.load(open(os.path.join(ROOT, "manifests", "namespace_registry.json"), encoding="utf-8"))
    return {_re.sub(r"\{([a-z_]+)\}", r".\1", f["prefix"]).replace("*", ".") for f in reg["families"]}


def retired_stems():
    """The stems the registry marks `kind: retired` (CC 3.1.7): no family stands under one."""
    import json
    reg = json.load(open(os.path.join(ROOT, "manifests", "namespace_registry.json"), encoding="utf-8"))
    return [s["stem"] for s in reg["_meta"]["case_rule"]["reserved_stems"] if s.get("kind") == "retired"]


def family_checks():
    """(line, problems): the samples' family ids are registry family ids, the lifecycle sample's dimension matches its
    family with no refusal, and the accord rule refuses a valid_until not after asserted_at."""
    import cc_namespace_match as NM
    bad = []
    ids = family_ids()
    for fam in ("custody:.kind",):
        if fam not in ids:
            bad.append(f"sample family id {fam} is not a registry family id")
    man = NM.load_manifest()
    dim = "accord:lifecycle:active:v1"
    got = NM.match_family(man, dim)
    if not got or got[0] != "accord:lifecycle:{kind}" or got[2] is not None:
        bad.append(f"sample dimension {dim} does not match its family: {got}")
    if NM.match_family(man, "accord:lifecycle:active")[2] is None:
        bad.append("deliberate break not caught: a lifecycle dimension with no version segment matched")
    ok = {"author": ISS, "asserted_at": 1763078400000, "valid_until": 1763164800000}
    node_rec = {"key": {1: 7}, "identity_type": ["node"], "asserted_at": 1763078400000, "valid_until": 1794614400000}
    for what, good in (("an invocation", ok), ("a node key record", node_rec)):
        if end_rule(good) is not None or end_rule(dict(good, valid_until=good["asserted_at"])) != "valid_until_not_after_asserted_at":
            bad.append(f"deliberate break not caught: {what} whose valid_until equals its asserted_at")
    return ("sample families are registry family ids; the lifecycle dimension matches; a valid_until not after "
            "asserted_at is refused, for an invocation and for a key record"), bad


def binding_samples():
    """(valid, broken) for the transport destination binding (CC 3.3.6.2)."""
    td = {"reticulum_x25519_pubkey": bytes(32), "reticulum_ed25519_pubkey": bytes([1]) * 32, "app_name": "ciris",
          "aspects": ["node", "transit"], "destination_hash": bytes(16)}
    rec = [2, [-16, bytes([4]) * 32]]             # the seat's own key record: the head a first bind names, and its citation
    b = {"author": iref(3), "identity_key_id": iref(3), "occurrence_key_id": iref(3), "device_class": "server",
         "asserted_at": 1763078400000, "transport_destination": td, "transit_xwing_pubkey": bytes([2]) * 1216,
         "onion_hop_xwing_pubkey": bytes([3]) * 1216, "refs": {"head": rec, "also": {"cites": [rec]}}}
    return cde(b), [
        ("a binding with no transport_destination", cde({k: v for k, v in b.items() if k != "transport_destination"})),
        ("a transit key of 1184 bytes", cde(dict(b, transit_xwing_pubkey=bytes(1184)))),
        ("an X-Wing key inside transport_destination", cde(dict(b, transport_destination=dict(td, transit_xwing_pubkey=bytes(1216))))),
        ("a destination_hash in hex", cde(dict(b, transport_destination=dict(td, destination_hash="00" * 16)))),
        ("an opt-out marker of false", cde(dict(b, onion_relay={"opt_out": False}))),
    ]


def _seat_binding_without_head():
    """The binding sample with refs.head removed: refused alone, as identity:occurrence's rule requires a head."""
    import copy
    td = {"reticulum_x25519_pubkey": bytes(32), "reticulum_ed25519_pubkey": bytes([1]) * 32, "app_name": "ciris",
          "aspects": ["node", "transit"], "destination_hash": bytes(16)}
    rec = [2, [-16, bytes([4]) * 32]]
    return {"author": iref(3), "identity_key_id": iref(3), "occurrence_key_id": iref(3), "device_class": "server",
            "asserted_at": 1763078400000, "transport_destination": td, "transit_xwing_pubkey": bytes([2]) * 1216,
            "onion_hop_xwing_pubkey": bytes([3]) * 1216, "refs": {"also": {"cites": [rec]}}}


def recovery_samples():
    key = {1: 7, 3: -70100, -1: bytes(1984)}
    return cde(["CEG-recovery/2", [key]]), [("a commitment over no key", cde(["CEG-recovery/2", []]))]


# ---------------------------------------------------------------- the payloads of nine families (CC 2.6.1.4)
PAYLOAD_INVALID = "edition2_payload_invalid"
# The family payloads that are rows: each states cohort_scope (CC 2.1). Filled from family_payloads() on first use.
class _Placed(set):
    def __contains__(self, root):
        if not len(self):
            self.update(family_payloads())
        return set.__contains__(self, root)
PLACED_ROOTS = _Placed()
GROUP_ROOTS = ("group-roster", "membership-change", "membership-keeps", "membership-resignation")   # each carries group_kind and group
TRACE_SHAPE = "trace_field_shape_violation"           # a trace:complete payload that breaks its shape (CC 3.1.5)
LEAF_VOUCH_MAX_MS = 2592000 * 1000                       # leaf_vouch_max_secs (CC 5.1)
XWING_WRAP = "xwing_hpke_aes256_gcm_hkdf_sha256"         # the wrap_algorithm of a wrap to a room key (CC 2.6.1.11)
TIPS_MAX, TIPS_TOO_MANY = 64, "trusted_through_too_many"   # refs.trusted_through on any row (CC 3.1.3.2)
ELECTION_ID_KNOWN = ("00b2d883995568ffcda0e4aa59a6a4df18b43dd623dc19fe4a219f89c224aceb", "52a8a035ddceff5c995de9665ba7ed6c5436bc345cd826291761c30d621fcf61")   # the election id of the known room: two seatings; never seated (CC 4.5.13)
ACK_MAX, ACK_TOO_MANY = 256, "ack_names_too_many"          # the acts one receipt names under refs.also.ack (CC 3.1.3)
FAMILY_UNREGISTERED = "namespace_family_unregistered"   # a family label under a retired stem (CC 3.1.7)
MESH_CONFIG_EMERGENCY_MS = 259200 * 1000                  # mesh_config_emergency_ttl_secs (CC 4.2.1 rule (3), constants.tsv)


def _ref(n):
    return [2, [-16, bytes([n]) * 32]]


CAPACITY_FACTORS = ("core_identity", "integrity", "resilience", "incompleteness_awareness", "sustained_coherence")   # CC 3.1.8.1
CAPACITY_WINDOW = ("projection", "window_from", "window_to", "rows_excluded", "distinct_requesters", "distinct_requesters_floor")
CAPACITY_SERVED = ("models", "model_locations", "owner_binding", "m1_answers")   # what the counted traces say of the service (CC 3.1.8.1)
MODEL_LOCATIONS = ("this_device", "own_network", "hosted")
CAPACITY_INDETERMINATE = ("consent_basis", "sample_size", "feature_dim", "n_eff_pr", "n_eff_h", "window", "rows_excluded",
                          "distinct_requesters", "window_from", "window_to", "projection")   # the evidence row (CC 3.1.8.1)


def _capacity_common(t):
    """The members every capacity:* row carries: one subject, a result, and the grant it relies on, named twice."""
    return {"author": iref(2), "subject_key_ids": [iref(4)], "score": 412000, "confidence": 800000,
            "consent_basis": [{"principal": iref(4), "paths": sorted(["subject", "delegates_to"], key=cde), "grant": _ref(40)}],
            "cohort_scope": "self", "refs": {"also": {"cites": [_ref(40)]}}, "asserted_at": t}


def _capacity_window(t):
    """A trace window's measures (CC 3.1.8.1), with two configured gates set."""
    return {"sample_size": 120, "feature_dim": 9, "n_eff_pr": Tag(4, [-1, 485]), "n_eff_h": 51, "window": 131,
            "rows_excluded": 11, "distinct_requesters": 7, "window_from": t - 604800000, "window_to": t,
            "projection": "trace_features:v2", "sample_size_gate": 100, "n_eff_floor": 30,
            "models": ["model-a"], "model_locations": sorted(["hosted", "this_device"], key=cde), "m1_answers": 40}


def family_payloads():
    """{root: (family id, valid payload)}: one valid payload of each family rule, placeholder ids and digests."""
    t, dig = 1763078400000, [-16, bytes([7]) * 32]
    members = sorted([{"key": iref(0), "joined_at": t, "role": "founder"}, {"key": iref(1), "joined_at": t}], key=cde)
    return {
        "group-roster": ("group:roster", {
            "group_kind": "community", "group": gref(5), "name": "Austin", "version": 2, "members": members,
            "founded_at": t, "consensus_protocol": "majority", "consensus_protocol_entrenched": False,
            "cohort_subkind": "geographic", "membership": "public", "mls": {"gen": 0, "suite": 77},
            "cohort_scope": "community", "community_id": gref(5),
            "refs": {"head": _ref(1), "also": {"cites": [_ref(2)]}}, "asserted_at": t}),
        "membership-change": ("membership:.stage", {
            "dimension": "membership:widening:v1", "group_kind": "family", "group": gref(5), "member": iref(2),
            "cohort_scope": "family", "family_id": gref(5),
            "joined_at": t, "effective_at": t, "refs": {"head": _ref(1), "also": {"cites": [_ref(3)]}}, "asserted_at": t}),
        "membership-keeps": ("membership:.stage", {
            "dimension": "membership:keeps:v1", "group_kind": "community", "group": gref(5), "member": iref(2),
            "cohort_scope": "community", "community_id": gref(5),
            "refs": {"head": _ref(1), "also": {"cites": [_ref(16)]}, "trusted_through": sorted([_ref(17), _ref(18)], key=cde)},
            "asserted_at": t}),
        "membership-resignation": ("membership:.stage", {
            "author": iref(2), "dimension": "membership:resignation:v1", "group_kind": "community", "group": gref(5),
            "member": iref(2), "cohort_scope": "community", "community_id": gref(5),
            "refs": {"head": _ref(1), "also": {"cites": [_ref(24)]}}, "asserted_at": t}),
        "consent-replication": ("consent:replication:.version", {
            "author": iref(3), "dimension": "consent:replication:v1", "subject_kind": "consent_replication",
            "grants": "replication", "attestation_prefixes": sorted(["capacity:", "observation:"], key=cde),
            "subject_key_ids": [iref(4)], "cohort_scope": "federation", "refs": {"also": {"cites": sorted([_ref(31), _ref(32)], key=cde)}},
            "asserted_at": t, "valid_until": t + 86400000}),
        "consent-leaf": ("consent:.leaf", {
            "author": iref(2), "dimension": "consent:state:granted:v1", "scope": sorted(["analyze", "retain"], key=cde),
            "cohort_scope": "self", "asserted_at": t}),
        "config-row": ("config:.scope", {
            "author": iref(3), "dimension": "config:load:v1", "body": {"state": "shedding"}, "cohort_scope": "self",
            "asserted_at": t}),
        "capacity-factor": ("capacity:.factor", dict(_capacity_common(t), dimension="capacity:integrity:v1", **_capacity_window(t))),
        "capacity-composite": ("capacity:composite", dict(_capacity_common(t), dimension="capacity:composite:v1", **_capacity_window(t))),
        "capacity-relay-delivery": ("capacity:relay_delivery", dict(
            _capacity_common(t), dimension="capacity:relay_delivery:v1", advertiser_key_id=iref(8), stream_id="stream-7",
            epoch=3, sample_size=40, feature_dim=6, n_eff_pr=Tag(4, [-1, 215]), n_eff_h=22, window=40)),
        "occurrence-revocation": ("identity:occurrence_revocation", {
            "author": iref(0), "identity_key_id": iref(0), "occurrence_key_id": iref(3), "revoked_at": t, "effective_at": t,
            "refs": {"head": _ref(10), "also": {"cites": sorted([_ref(13), _ref(14)], key=cde)}}, "cohort_scope": "self",
            "asserted_at": t}),
        "entity-revocation": ("revocation:.entity_type:.reason", {
            "author": iref(0), "dimension": "revocation:agent:compromised:v1", "revoked_at": t, "effective_at": t,
            "cohort_scope": "federation", "asserted_at": t}),
        "takedown-notice": ("takedown_notice:.basis", {
            "author": iref(0), "dimension": "takedown_notice:dmca512:v1", "legal_basis": "dmca512", "claimant": iref(0),
            "content_sha256": dig, "content_holders": [iref(1)], "jurisdiction": "US", "good_faith_statement": "sample",
            "claim_text": "sample", "evidence_refs": [dig], "cohort_scope": "community", "community_id": gref(5),
            "refs": {"head": _ref(37), "target": _ref(38)}, "asserted_at": t}),
        "reconsideration-row": ("reconsideration:.grounds", {
            "author": iref(2), "dimension": "reconsideration:new_evidence:v1", "cohort_scope": "community", "community_id": gref(5),
            "refs": {"target": _ref(39)}, "asserted_at": t}),
        "quarantine-marker": ("quarantine:.state", {
            "author": iref(1), "dimension": "quarantine:withhold:v1", "cohort_scope": "community", "community_id": gref(5),
            "asserted_at": t}),
        "slashing-verdict": ("slashing:.outcome", {
            "author": iref(1), "dimension": "slashing:proven_rogue:v1", "cohort_scope": "community", "community_id": gref(5),
            "refs": {"also": {"cites": [_ref(40)]}}, "asserted_at": t}),
        "content-class-label": ("content_class:.class", {
            "author": iref(2), "dimension": "content_class:reported:v1", "cohort_scope": "community", "community_id": gref(5),
            "refs": {"also": {"cites": [_ref(38)]}}, "asserted_at": t}),
        "custody-ack": ("custody:.kind", {
            "author": iref(1), "dimension": "custody:ack:v1", "custody_state": "here", "evidence_refs": [dig], "size": 4096,
            "cohort_scope": "self", "asserted_at": t}),
        "key-grant": ("key_grant:.axis", {
            "author": iref(0), "dimension": "key_grant:epoch:v1", "axis": "epoch", "recipient_key": iref(3),
            "wrap_algorithm": "x25519_mlkem768_aes256_gcm_hkdf_sha256", "wrapped_dek": bytes(40), "community": gref(5),
            "minter": iref(0), "epoch": 3, "cohort_scope": "community", "community_id": gref(5), "asserted_at": t}),
        "identity-occurrence": ("identity:occurrence", {
            "author": iref(0), "identity_key_id": iref(0), "occurrence_key_id": iref(3), "device_class": "phone",
            "encryption_pubkeys": {"x25519": bytes([5]) * 32, "ml_kem_768": bytes([6]) * 1184},
            "room_binding_xwing_pubkey": bytes([9]) * 1216, "build_manifest_hash": dig, "refs": {"head": _ref(10), "further_heads": [_ref(11)], "also": {"cites": [_ref(4)]}},
            "cohort_scope": "self", "asserted_at": t, "valid_until": t + 1}),
        "identity-amendment": ("identity_amendment", {
            "author": iref(3), "amendment_digest": dig, "cohort_scope": "self", "refs": {"also": {"cites": [_ref(5)]}}, "asserted_at": t}),
        "deferral-response": ("deferral:response:.outcome", {
            "author": iref(1), "dimension": "deferral:response:approved:v1", "amendment_digest": dig,
            "deferral_id": "d-17", "cohort_scope": "self", "refs": {"answers": _ref(6)}, "asserted_at": t}),
        "deferral-request": ("deferral:request", {
            "author": iref(3), "deferral_id": "d-17", "reason_digest": dig, "cohort_scope": "self", "asserted_at": t,
            "valid_until": t + 86400000}),
        "canonical-rebind": ("transport:canonical_rebind", {
            "refs": {"head": _ref(9)}, "transport_destination": {
                "reticulum_x25519_pubkey": bytes(32), "reticulum_ed25519_pubkey": bytes([1]) * 32, "app_name": "ciris",
                "aspects": ["node", "transit"], "destination_hash": bytes(16)},
            "transit_xwing_pubkey": bytes([2]) * 1216, "onion_hop_xwing_pubkey": bytes([3]) * 1216,
            "cohort_scope": "federation", "asserted_at": t}),
        "admission-unit": ("admission:unit", {
            "author": iref(0), "unit": dig, "capabilities": ["read", "compute"], "cohort_scope": "self", "asserted_at": t,
            "valid_until": t + 86400000}),
        "trust-accepts": ("trust:accepts", {
            "author": iref(0), "dimension": "trust:accepts:v1", "attached_head_digest": dig, "trust_depth": 1,
            "cohort_scope": "self", "asserted_at": t}),
        "delivery-ack": ("delivery_ack:.stream_id", {
            "author": iref(1), "dimension": "delivery_ack:s1:v1", "stream_id": "s1", "epoch": 3, "k": 12,
            "chunk_root": dig, "cohort_scope": "self", "asserted_at": t}),
        "build-manifest-row": ("provenance:build_manifest:.target", {
            "author": iref(4), "dimension": "provenance:build_manifest:x86_64-unknown-linux-gnu:v1",
            "build": {"project": "ciris-verify", "version": "1.2.3", "manifest_hash": dig, "manifest_size": 2048},
            "evidence_refs": [dig], "cohort_scope": "federation", "refs": {"head": _ref(9), "also": {"stands_on": [_ref(15)]}}, "asserted_at": t}),
        "file-manifest-row": ("provenance:file_manifest:.target", {
            "author": iref(4), "dimension": "provenance:file_manifest:python-any:v1",
            "tree": {"project": "ciris-agent", "version": "1.2.3", "manifest_hash": dig, "manifest_size": 4096},
            "evidence_refs": [dig], "cohort_scope": "federation",
            "refs": {"head": _ref(9), "also": {"stands_on": [_ref(15)], "cites": [_ref(16)]}}, "asserted_at": t}),
        "build-approval-row": ("agent_files:build:.target", {
            "author": iref(4), "dimension": "agent_files:build:python-any:v1", "evidence_refs": [dig], "cohort_scope": "federation",
            "refs": {"head": _ref(9), "also": {"stands_on": [_ref(15)], "cites": [_ref(17)]}}, "asserted_at": t}),
        "trust-confers": ("trust:.job:.version", {
            "dimension": "trust:confers:v1", "scope": [PIPELINE_SCOPE],
            "projects": sorted(["ciris-agent", "ciris-verify"], key=cde), "cohort_scope": "federation", "refs": {"head": _ref(9)},
            "asserted_at": t}),
        "membership-reply": ("membership:.stage", {
            "author": iref(2), "dimension": "membership:acceptance:v1", "group_kind": "family", "group": gref(5),
            "role": "member", "cohort_scope": "family", "family_id": gref(5), "refs": {"answers": _ref(20)}, "asserted_at": t}),
        "grant-withdrawal": ("trust:.job:.version", {
            "refs": {"head": _ref(9), "target": _ref(15)}, "lifts": True, "cohort_scope": "federation", "asserted_at": t}),
        "duty-seat-end": ("duty_seat:end", {
            "dimension": "duty_seat:end:v1", "cohort_scope": "community", "community_id": gref(5), "holder": iref(3), "duty": "moderate",
            "refs": {"head": _ref(9)}, "asserted_at": t}),
        "duty-lay-down": ("group:roster", {
            "author": iref(3), "cohort_scope": "community", "community_id": gref(5), "duty": "moderate",
            "refs": {"target": _ref(1), "head": _ref(9)}, "asserted_at": t}),
        "act-ack": ("act:ack", {
            "author": iref(1), "dimension": "act:ack:v1", "cohort_scope": "self",
            "refs": {"also": {"ack": sorted([_ref(21), _ref(22)], key=cde)}}, "asserted_at": t}),
        "objection-vote": ("objection:.state", {
            "author": iref(1), "dimension": "objection:raised:v1", "cohort": "self", "cohort_key_id": "fed-1",
            "cohort_scope": "self", "grounds": "sample", "refs": {"answers": _ref(23)}, "asserted_at": t}),
        "moderator-ballot": ("ballot:moderator", dict(_election_row("ballot:moderator:v1", t), ranks=[iref(2), iref(0)])),
        "moderator-decline": ("ballot:moderator_decline", _election_row("ballot:moderator_decline:v1", t)),
        "moderator-acceptance": ("ballot:moderator_acceptance", dict(_election_row("ballot:moderator_acceptance:v1", t), author=iref(2), adult=True, refs={
            "head": _ref(9), "also": {"ack": sorted([_ref(43), _ref(44), _ref(45)], key=cde), "cites": sorted([_ref(41), _ref(42), _ref(46)], key=cde)}})),
        "moderation-ballot": ("ballot:moderation_action", {
            "author": iref(1), "dimension": "ballot:moderation_action:v1", "cohort_scope": "community", "community_id": gref(0),
            "choice": "for", "refs": {"answers": _ref(23)}, "asserted_at": t}),
        "window-step": ("window:.state", {
            "author": iref(1), "dimension": "window:held:v1", "cohort_scope": "self", "refs": {"target": _ref(27)}, "asserted_at": t}),
        "mesh-config-row": ("mesh_config:.key", {
            "author": iref(1), "dimension": "mesh_config:antientropy.round_secs:v1", "mesh_config_key": "antientropy.round_secs",
            "value": 120, "root_ref": "sample-root", "form": "emergency", "valid_until": t + MESH_CONFIG_EMERGENCY_MS,
            "grounds": "sample", "cohort_scope": "federation", "refs": {"head": _ref(9)}, "asserted_at": t}),
        "owner-binding": ("ownership:.relation:.target_kind:.version", {
            "author": iref(0), "dimension": "ownership:responsible_party:node:v1", "delegation_purpose": "owner_binding",
            "scope": sorted(["infra:attest", "infra:serve"], key=cde), "delegation_valid_until": t + 86400000,
            "cohort_scope": "self", "asserted_at": t}),
        "leaf-vouch": ("mls:leaf_vouch", {
            "author": iref(1), "dimension": "mls:leaf_vouch:v1", "suite": 77, "leaves": [Tag(60, bytes([i]) * 32) for i in range(8)],
            "cohort_scope": "self", "valid_from": t, "valid_until": t + LEAF_VOUCH_MAX_MS, "asserted_at": t}),
        "mls-key-package": ("mls:key_package", {
            "author": iref(1), "dimension": "mls:key_package:v1", "message": bytes([0, 1, 0, 5]) + bytes(60), "suite": 77,
            "cohort_scope": "community", "community_id": gref(5), "asserted_at": t}),
        "mls-commit": ("mls:commit", {
            "author": iref(1), "dimension": "mls:commit:v1", "message": bytes([0, 1, 0, 1]) + bytes(60),
            "mls": {"gen": 0, "suite": 77}, "cohort_scope": "community", "community_id": gref(5),
            "refs": {"head": _ref(1), "prev": _ref(33), "also": {"cites": [_ref(34)]}}, "asserted_at": t}),
        "mls-welcome": ("mls:welcome", {
            "author": iref(1), "dimension": "mls:welcome:v1", "message": cde([bytes(1120), bytes(3373 + 64)]),
            "cohort_scope": "self", "refs": {"also": {"cites": [_ref(35)]}}, "asserted_at": t}),
        "location-proof": ("location_proof:.version", {
            "author": iref(1), "dimension": "location_proof:v1", "cell_id": "872830828ffffff", "cell_resolution": 7,
            Simple(59): [bytes([9]) * 32], "cohort_scope": "federation", "asserted_at": t}),
        "view-consent": ("view_consent:.class", {
            "author": iref(1), "dimension": "view_consent:reported:v1", "cohort_scope": "community", "community_id": gref(5),
            "refs": {"also": {"cites": [_ref(44)]}}, "asserted_at": t}),
        "holon-claim": ("holon:claim", {
            "author": iref(1), "dimension": "holon:claim:v1", "cohort_scope": "federation", "spec": "ciris/hsl/0", "holon": "sample.holon",
            "read": "sample.read", "readers": ["sample.reader"], "of": "reader", "reader": "sample.reader", "joint": "single",
            "kind": "bound", "cut": [-16, bytes([6]) * 32], "declaration": dig,
            "evidence_refs": [dig, [-16, bytes([6]) * 32], [-16, bytes([8]) * 32]], "score": 1000000, "confidence": 900000,
            "body": {"bound": Tag(4, [-2, 5]), "unit": "ratio", "basis": "price"}, "asserted_at": t}),
        "trace-complete": ("trace:.form:.version", {
            "trace": {"trace_level": "generic", "components": []}, "run_kind": "production", "cohort_scope": "federation",
            "refs": {"head": _ref(24), "also": {"cites": [_ref(25)]}}}),
        "holon-stake": ("holon:stake", {
            "author": iref(1), "dimension": "holon:stake:v1", "cohort_scope": "federation", "spec": "ciris/hsl/0", "stake": "sample.stake",
            "evidence_refs": [[-16, bytes([5]) * 32], [-16, bytes([4]) * 32]], "score": 1000000, "asserted_at": t}),
        "study-statement": ("study:statement", {
            "author": iref(1), "dimension": "study:statement:v1", "cohort_scope": "federation", "spec": "ciris/study/0", "record": "sample.statement",
            "evidence_refs": [[-16, bytes([5]) * 32]], "score": 1000000, "asserted_at": t}),
        "study-comparison": ("study:comparison", {
            "author": iref(1), "dimension": "study:comparison:v1", "cohort_scope": "federation", "spec": "ciris/study/0", "record": "sample.comparison",
            "evidence_refs": [[-16, bytes([5]) * 32]], "score": 1000000, "asserted_at": t}),
        "study-link": ("study:link", {
            "author": iref(1), "dimension": "study:link:v1", "cohort_scope": "federation", "spec": "ciris/study/0", "record": "sample.link",
            "evidence_refs": [[-16, bytes([5]) * 32]], "score": 1000000, "asserted_at": t}),
        "study-use": ("study:use", {
            "author": iref(1), "dimension": "study:use:v1", "cohort_scope": "federation", "spec": "ciris/study/0", "record": "sample.use",
            "evidence_refs": [[-16, bytes([5]) * 32]], "score": 1000000, "asserted_at": t}),
        "observation-result": ("observation:result:.kind", {
            "author": iref(3), "dimension": "observation:result:http:v1", "cohort_scope": "self", "witness_relation": "self",
            "call": [-16, bytes([1]) * 32], "unit": [-16, bytes([2]) * 32], "endpoint": "api.example.org/forecast",
            "request": {"digest": [-16, bytes([3]) * 32], "size": 41}, "response": {"digest": dig, "size": 812},
            "status": "answered", "score": 1000000, "evidence_refs": [dig], "refs": {"head": _ref(24)}, "asserted_at": t}),
    }


def observation_silent(**change):
    """A call that brought nothing back (CC 3.1.9.4): it failed, states no response and cites nothing."""
    p = _without(family_payloads()["observation-result"][1], "response", "evidence_refs")
    return dict(p, **dict({"status": "failed", "score": -1000000}, **change))


def service_edge(**change):
    """An acceptance edge to a Transparency Service (CC 2.7.11): the class transparency and the service's key; it
    attaches no root, so it names no head digest."""
    p = _without(family_payloads()["trust-accepts"][1], "attached_head_digest", "trust_depth")
    return dict(dict(p, trust_classes=["transparency"], service_key={1: 2, 3: -7, -1: 1, -2: bytes(32), -3: bytes(32)}), **change)


def admission_edge(**change):
    """An acceptance edge on the admission walk (CC 2.7.11): the class admission; its subject is an author or a group."""
    p = _without(family_payloads()["trust-accepts"][1], "attached_head_digest", "trust_depth")
    return dict(dict(p, trust_classes=["admission"]), **change)


def purge_notice():
    """A steward purge (CC 2.4.1.1): counted over the holders of the bundle in force, with no author and no claimant."""
    p = _without(family_payloads()["takedown-notice"][1], "author", "claimant")
    p = _without(p, "community_id")
    return dict(p, dimension="takedown_notice:steward_purge:v1", legal_basis="steward_purge", content_holders=[],
                cohort_scope="federation", refs={"head": _ref(9)})


def contact_code():
    """A `node` FedCode of CC 2.6.8 in its CIRIS-V4- text form, as a contact hands it: version 4, kind node, a
    thumbprint, a transport identity and no hint, then CRC-16-CCITT big-endian, in RFC 4648 base32 unpadded."""
    payload = bytes([0x04, 3]) + bytes([0x11]) * 32 + bytes([0x22]) * 64 + bytes([0])
    crc = 0xFFFF
    for b in payload:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return "CIRIS-V4-" + base64.b32encode(payload + crc.to_bytes(2, "big")).decode().rstrip("=")


def org_binding(**change):
    """An owner-binding of a key held for an organisation (CC 3.2): an agent's, placed in a community, naming the
    organisation's affiliation and that affiliation's roster version."""
    p = _without(family_payloads()["owner-binding"][1], "scope")
    return dict(dict(p, dimension="ownership:responsible_party:agent:v1", cohort_scope="community", community_id=gref(5),
                     on_behalf_of=gref(6), refs={"head": _ref(24)}), **change)


def holon_follows(**change):
    """A holon claim that follows an earlier row of its signer for the same claim (CC 3.1.11): it names that row in refs.prev."""
    return dict(dict(family_payloads()["holon-claim"][1], refs={"prev": _ref(25)}), **change)


def holon_set(**change):
    """A holon claim for the readers together (CC 3.1.11): three readers read in sequence, the order authored, of set,
    no reader, the joint held, and an exact value carried as its enclosure."""
    p = _without(family_payloads()["holon-claim"][1], "reader")
    return dict(dict(p, readers=["sample.a", "sample.b", "sample.c"], among="sequence", order=["sample.c", "sample.a", "sample.b"],
                     of="set", joint="held", body={"bound_lo": Tag(4, [-3, 125]), "bound_hi": Tag(4, [-3, 126]), "exact": "q_sqrt2",
                                                   "unit": "ratio", "basis": "price"}), **change)


def holon_staked(**change):
    """A holon claim that follows a stake (CC 3.1.11): it names the stake's row under the also role cites."""
    return dict(dict(family_payloads()["holon-claim"][1], refs={"also": {"cites": [_ref(36)]}}), **change)


ELECTION_RANKS = 3                                       # a ballot ranks one to three members (CC 4.5.13)


def election_id(community, seatings):
    """CC 4.5.13: an election's id, written as a row id is. community: the room's group id as the row states it;
    seatings: the latest seating rows in the past of the row that states the id, or the founding record alone where
    that past holds no seating row: row references, a set."""
    return [-16, hashlib.sha256(cde(["CEG-election/1", community, sorted({cde(r): r for r in seatings}.values(), key=cde)])).digest()]


def _election_row(dimension, t):
    """The members a ballot, a decline and an acceptance share: the room, the id and the rows the id is the digest of."""
    seatings = [_ref(41), _ref(42)]
    return {"author": iref(1), "dimension": dimension, "cohort_scope": "community", "community_id": gref(0),
            "election_id": election_id(gref(0), seatings), "refs": {"also": {"cites": sorted(seatings, key=cde)}}, "asserted_at": t}


def election_window(**change):
    """The held row of an election's ballot window (CC 4.5.13): it states the id where an opener would stand."""
    seatings = [_ref(41), _ref(42)]
    return dict({"author": iref(1), "dimension": "window:held:v1", "cohort_scope": "community", "community_id": gref(0),
                 "election_id": election_id(gref(0), seatings), "refs": {"also": {"cites": sorted(seatings, key=cde)}},
                 "asserted_at": 1763078400000}, **change)


def window_landing(**change):
    """The landing of a window (CC 3.3.6.4): it names the opener, its signer's held row under prev and the rows it counted."""
    return dict(dict(family_payloads()["window-step"][1], dimension="window:landed:v1", asserted_at=1763078400000 + 86400000,
                     refs={"target": _ref(27), "prev": _ref(28), "also": {"cites": sorted([_ref(29), _ref(30)], key=cde)}}), **change)


def grant_reply(**change):
    """The reply to a grant (CC 3.1.2.1): the membership-reply payload with no group members, by the grantee's owner."""
    p = _without(family_payloads()["membership-reply"][1], "group_kind", "group", "role", "family_id")
    return dict(dict(p, author=iref(0), cohort_scope="federation", refs={"answers": _ref(15), "also": {"cites": [_ref(20)]}}), **change)


def _without(p, *keys):
    return {k: v for k, v in p.items() if k not in keys}


def family_payload_samples():
    """[(root, what, valid bytes, [(why, broken bytes)])]: each broken payload one change away from the valid one,
    refused by the schema."""
    P = {k: v for k, (_, v) in family_payloads().items()}
    W = lambda root, **c: cde(dict(P[root], **c))
    D = lambda root, *k: cde(_without(P[root], *k))
    return [
        ("group-roster", "group:roster payload", cde(P["group-roster"]), [
            ("a row placed at no scope", D("group-roster", "cohort_scope")),
            ("a roster version with no members", D("group-roster", "members")),
            ("a roster version that states no MLS group", D("group-roster", "mls")),
            ("a roster version under a suite outside the two", W("group-roster", mls={"gen": 0, "suite": 1})),
            ("a roster version whose generation is text", W("group-roster", mls={"gen": "0", "suite": 77})),
            ("a member named by a key id", W("group-roster", members=[{"key": "A1", "joined_at": 1763078400000}])),
            ("an entrenchment written as text", W("group-roster", consensus_protocol_entrenched="true")),
            ("a member's joined_at as text", W("group-roster", members=[{"key": iref(0), "joined_at": "2026-11-14T00:00:00Z"}]))]),
        ("membership-change", "membership:{stage} payload", cde(P["membership-change"]), [
            ("a row placed at no scope", D("membership-change", "cohort_scope")),
            ("a widening with no refs", D("membership-change", "refs")),
            ("a change to a group of another kind", W("membership-change", group_kind="room")),
            ("a reason in free text", W("membership-change", reason="spam"))]),
        ("membership-keeps", "membership:keeps payload", cde(P["membership-keeps"]), [
            ("a row placed at no scope", D("membership-keeps", "cohort_scope")),
            ("a keeps row naming no member", D("membership-keeps", "member")),
            ("a keeps row with no refs", D("membership-keeps", "refs")),
            ("a keeps row in a group of another kind", W("membership-keeps", group_kind="room")),
            ("tips as one bare reference", W("membership-keeps", refs=dict(P["membership-keeps"]["refs"], trusted_through=_ref(17)))),
            ("an empty set of tips", W("membership-keeps", refs=dict(P["membership-keeps"]["refs"], trusted_through=[])))]),
        ("consent-replication", "consent:replication payload", cde(P["consent-replication"]), [
            ("a grant with no prefixes", W("consent-replication", attestation_prefixes=[])),
            ("a grant naming two peers", W("consent-replication", subject_key_ids=[iref(4), iref(5)])),
            ("a grant of another kind", W("consent-replication", grants="analysis")),
            ("a grant with no author", D("consent-replication", "author")),
            ("a grant with no cohort_scope", D("consent-replication", "cohort_scope")),
            ("a cohort of an unknown scope", W("consent-replication", for_key_id=iref(6), cohorts=[{"scope": "federation", "target": gref(5)}])),
            ("a cohort with a further member", W("consent-replication", for_key_id=iref(6), cohorts=[{"scope": "self", "note": "x"}]))]),
        ("consent-leaf", "consent:state:granted payload", cde(P["consent-leaf"]), [
            ("a consent row with no author", D("consent-leaf", "author")),
            ("a consent row at an unknown scope", W("consent-leaf", cohort_scope="world")),
            ("a scope as a number", W("consent-leaf", scope=3)),
            ("a consent row with no instant", D("consent-leaf", "asserted_at"))]),
        ("config-row", "config:{scope} payload", cde(P["config-row"]), [
            ("a configuration with no value", D("config-row", "body")),
            ("a configuration with no author", D("config-row", "author")),
            ("a configuration placed at no scope", D("config-row", "cohort_scope")),
            ("a configuration value as bare text", W("config-row", body="shedding"))]),
        ("capacity-factor", "capacity:{factor} payload", cde(P["capacity-factor"]), [
            ("a factor row naming no grant", D("capacity-factor", "refs")),
            ("a factor row with no author", D("capacity-factor", "author")),
            ("an effective sample size as a decimal with a non-negative exponent", W("capacity-factor", n_eff_pr=Tag(4, [0, 48]))),
            ("an effective sample size as text", W("capacity-factor", n_eff_h="51")),
            ("a window start as RFC 3339 text", W("capacity-factor", window_from="2026-11-07T00:00:00.000Z")),
            ("a negative people count", W("capacity-factor", distinct_requesters=-1)),
            ("a model location outside the three", W("capacity-factor", model_locations=["cloud"])),
            ("an empty set of models", W("capacity-factor", models=[])),
            ("a score above 10^6", W("capacity-factor", score=1000001)),
            ("a grant named by a bare digest", W("capacity-factor", consent_basis=[dict(P["capacity-factor"]["consent_basis"][0], grant=bytes([40]) * 32)])),
            ("a basis entry with no paths", W("capacity-factor", consent_basis=[{"principal": iref(4), "paths": [], "grant": _ref(40)}])),
            ("a path outside the three", W("capacity-factor", consent_basis=[{"principal": iref(4), "paths": ["owner"], "grant": _ref(40)}]))]),
        ("capacity-composite", "capacity:composite payload", cde(P["capacity-composite"]), [
            ("an indeterminate composite", D("capacity-composite", "score", "confidence")),
            ("a composite with no confidence", D("capacity-composite", "confidence")),
            ("a composite naming no grant", D("capacity-composite", "refs"))]),
        ("capacity-relay-delivery", "capacity:relay_delivery payload", cde(P["capacity-relay-delivery"]), [
            ("a measurement keyed to no claim", D("capacity-relay-delivery", "advertiser_key_id")),
            ("a measurement with no epoch", D("capacity-relay-delivery", "epoch")),
            ("an indeterminate measurement", D("capacity-relay-delivery", "score", "confidence")),
            ("an epoch as text", W("capacity-relay-delivery", epoch="3"))]),
        ("membership-resignation", "membership:resignation payload", cde(P["membership-resignation"]), [
            ("a resignation with no refs", D("membership-resignation", "refs")),
            ("a resignation naming no member", D("membership-resignation", "member")),
            ("a resignation with no author", D("membership-resignation", "author")),
            ("a resignation with no cohort_scope", D("membership-resignation", "cohort_scope")),
            ("a resignation from a group of another kind", W("membership-resignation", group_kind="room")),
            ("a reason in free text", W("membership-resignation", reason="moving"))]),
        ("occurrence-revocation", "identity:occurrence_revocation payload addressed to one contact", W("occurrence-revocation", for_key_id=iref(6)), [
            ("a contact named by a bare key", W("occurrence-revocation", for_key_id=bytes(32)))]),
        ("occurrence-revocation", "identity:occurrence_revocation payload of an eviction naming the evicted key's rows held good",
         W("occurrence-revocation", refs=dict(P["occurrence-revocation"]["refs"], trusted_through=sorted([_ref(15), _ref(16)], key=cde))), [
            ("rows held good as one bare reference", W("occurrence-revocation", refs=dict(P["occurrence-revocation"]["refs"], trusted_through=_ref(15)))),
            ("an eviction naming a role outside its refs", W("occurrence-revocation", refs=dict(P["occurrence-revocation"]["refs"], target=_ref(15))))]),
        ("occurrence-revocation", "identity:occurrence_revocation payload", cde(P["occurrence-revocation"]), [
            ("a revocation with no occurrence_key_id", D("occurrence-revocation", "occurrence_key_id")),
            ("a revocation that states no cohort_scope", D("occurrence-revocation", "cohort_scope")),
            ("an effective_at as text", W("occurrence-revocation", effective_at="2026-11-14T00:00:00Z")),
            ("a revocation naming no self-roster head", D("occurrence-revocation", "refs")),
            ("a revocation whose refs name tips but no head", W("occurrence-revocation", refs={"further_heads": [_ref(11)], "also": {"cites": [_ref(13)]}})),
            ("an eviction without its signer's proof", W("occurrence-revocation", refs={"head": _ref(10)})),
            ("an eviction whose proof is under another role", W("occurrence-revocation", refs={"head": _ref(10), "also": {"ack": [_ref(13)]}}))]),
        ("entity-revocation", "revocation:{entity_type}:{reason} payload", cde(P["entity-revocation"]), [
            ("a row placed at no scope", D("entity-revocation", "cohort_scope")),
            ("an entity revocation with no author", D("entity-revocation", "author")),
            ("an entity revocation with revoked_at as text", W("entity-revocation", revoked_at="2026-11-14T00:00:00Z"))]),
        ("takedown-notice", "takedown_notice:{basis} payload", cde(P["takedown-notice"]), [
            ("a notice on an unlisted basis", W("takedown-notice", legal_basis="DMCA512")),
            ("a content digest in hex", W("takedown-notice", content_sha256="00" * 32)),
            ("a claimant that is a key id", W("takedown-notice", claimant="A1")),
            ("a notice with no refs", D("takedown-notice", "refs")),
            ("a notice placed at no scope", D("takedown-notice", "cohort_scope"))]),
        ("reconsideration-row", "reconsideration:{grounds} payload of a filing", cde(P["reconsideration-row"]), [
            ("a filing naming no action", D("reconsideration-row", "refs")),
            ("a filing with no author", D("reconsideration-row", "author")),
            ("an outcome outside the three", W("reconsideration-row", outcome="dismissed"))]),
        ("reconsideration-row", "reconsideration:{grounds} payload of a ruling",
         W("reconsideration-row", outcome="reversed", refs={"head": _ref(41), "target": _ref(39)}), [
            ("a ruling placed at no scope", cde(_without(dict(P["reconsideration-row"], outcome="reversed"), "cohort_scope")))]),
        ("quarantine-marker", "quarantine:{state} payload", cde(P["quarantine-marker"]), [
            ("a marker with no author", D("quarantine-marker", "author")),
            ("a marker placed at no scope", D("quarantine-marker", "cohort_scope"))]),
        ("slashing-verdict", "slashing:{outcome} payload", cde(P["slashing-verdict"]), [
            ("a verdict with no author", D("slashing-verdict", "author")),
            ("a verdict with no instant", D("slashing-verdict", "asserted_at"))]),
        ("content-class-label", "content_class:{class} payload", cde(P["content-class-label"]), [
            ("a label with no author", D("content-class-label", "author")),
            ("a label placed at no scope", D("content-class-label", "cohort_scope"))]),
        ("takedown-notice", "takedown_notice:steward_purge payload", cde(purge_notice()), [
            ("a purge whose refs are a bare reference", cde(dict(purge_notice(), refs=_ref(9))))]),
        ("custody-ack", "custody:{kind} payload", cde(P["custody-ack"]), [
            ("a row placed at no scope", D("custody-ack", "cohort_scope")),
            ("a report on two blobs", W("custody-ack", evidence_refs=[[-16, bytes([7]) * 32], [-16, bytes([8]) * 32]])),
            ("a custody_state outside the two", W("custody-ack", custody_state="lost"))]),
        ("key-grant", "key_grant:{axis} payload", cde(P["key-grant"]), [
            ("a row placed at no scope", D("key-grant", "cohort_scope")),
            ("a grant under the v1 wrap", W("key-grant", wrap_algorithm="hpke_rfc9180_base_x25519_aes_gcm")),
            ("a wrapped key in base64", W("key-grant", wrapped_dek="AAAA")),
            ("a grant with no axis", D("key-grant", "axis")),
            ("a grant that names no key of the voice", D("key-grant", "recipient_key")),
            ("a key named by a bare key", W("key-grant", recipient_key=bytes(32)))]),
        ("key-grant", "key_grant:{axis} payload of a wrap to a room key",
         W("key-grant", wrap_algorithm=XWING_WRAP, wrapped_dek=bytes(1120 + 16 + 40)), [
            ("a wrap under an unnamed X-Wing string", W("key-grant", wrap_algorithm="xwing_aes256_gcm"))]),
        ("identity-occurrence", "a seat's binding as an identity:occurrence", binding_samples()[0], [
            ("a seat binding without refs.head", cde(_seat_binding_without_head()))]),
        ("identity-occurrence", "identity:occurrence payload addressed to one contact", W("identity-occurrence", for_key_id=iref(6)), [
            ("a contact named by a bare key", W("identity-occurrence", for_key_id=bytes(32)))]),
        ("identity-occurrence", "identity:occurrence payload", cde(P["identity-occurrence"]), [
            ("an occurrence of an unlisted device class", W("identity-occurrence", device_class="tablet")),
            ("an ML-KEM-768 key of 1183 bytes", W("identity-occurrence", encryption_pubkeys={"x25519": bytes(32), "ml_kem_768": bytes(1183)})),
            ("a build manifest hash in hex", W("identity-occurrence", build_manifest_hash="00" * 32)),
            ("a binding key of 1215 bytes", W("identity-occurrence", room_binding_xwing_pubkey=bytes(1215))),
            ("a binding key as the content pair", W("identity-occurrence", room_binding_xwing_pubkey={"x25519": bytes(32), "ml_kem_768": bytes(1184)})),
            ("an occurrence naming no self-roster head", W("identity-occurrence", refs={"also": {"cites": [_ref(4)]}})),
            ("an occurrence whose refs carry a role a self-roster row does not", W("identity-occurrence", refs={"head": _ref(10), "answers": _ref(12)}))]),
        ("identity-amendment", "identity_amendment payload", cde(P["identity-amendment"]), [
            ("a row placed at no scope", D("identity-amendment", "cohort_scope")),
            ("an amendment digest in hex, the earlier form", W("identity-amendment", amendment_digest="cd" * 32)),
            ("an amendment naming no approval", D("identity-amendment", "refs"))]),
        ("deferral-response", "deferral:response:{outcome} payload", cde(P["deferral-response"]), [
            ("a row placed at no scope", D("deferral-response", "cohort_scope")),
            ("an approval's amendment digest in hex", W("deferral-response", amendment_digest="cd" * 32)),
            ("a response naming no request", D("deferral-response", "refs")),
            ("a response with no deferral_id", D("deferral-response", "deferral_id"))]),
        ("deferral-request", "deferral:request payload", cde(P["deferral-request"]), [
            ("a row placed at no scope", D("deferral-request", "cohort_scope")),
            ("a reason digest in hex", W("deferral-request", reason_digest="ab" * 32)),
            ("a request with no end", D("deferral-request", "valid_until")),
            ("a request with no reason_digest", D("deferral-request", "reason_digest")),
            ("a request with no deferral_id", D("deferral-request", "deferral_id"))]),
        ("canonical-rebind", "transport:canonical_rebind payload", cde(P["canonical-rebind"]), [
            ("a row placed at no scope", D("canonical-rebind", "cohort_scope")),
            ("a re-bind naming no bundle", D("canonical-rebind", "refs")),
            ("a re-bind with a transit key of 1184 bytes", W("canonical-rebind", transit_xwing_pubkey=bytes(1184)))]),
        ("admission-unit", "admission:unit payload", cde(P["admission-unit"]), [
            ("a row placed at no scope", D("admission-unit", "cohort_scope")),
            ("a unit digest in hex", W("admission-unit", unit="ab" * 32)),
            ("a capability outside the closed set", W("admission-unit", capabilities=["compute", "shell"])),
            ("an admission with no capability", W("admission-unit", capabilities=[])),
            ("an admission with no lease end", D("admission-unit", "valid_until"))]),
        ("body-decimal", "body decimal 0.5", cde(Tag(4, [-1, 5])), [
            ("a decimal with a non-negative exponent", cde(Tag(4, [0, 5]))),
            ("a decimal of three members", cde(Tag(4, [-1, 5, 0])))]),
        ("ceg-statement", "an admission:unit statement with a Transparency Service's receipt",
         statement(P["admission-unit"], rtype="scores", family="admission:unit", unprotected={394: [cde(_receipt())]}), [
            ("receipts as one byte string, not an array", statement(P["admission-unit"], rtype="scores", family="admission:unit",
                                                                    unprotected={394: cde(_receipt())}))]),
        # a statement's validity never depends on its receipts: these stay valid, and the host's rule ignores the receipts
        ("ceg-statement", "an admission:unit statement with an empty receipts array",
         statement(P["admission-unit"], rtype="scores", family="admission:unit", unprotected={394: []}), []),
        ("ceg-statement", "an admission:unit statement whose receipt is no COSE_Sign1",
         statement(P["admission-unit"], rtype="scores", family="admission:unit", unprotected={394: [cde([bytes(4), {}, None, bytes(64)])]}), []),
        ("trust-accepts", "an acceptance edge that attaches a root", cde(family_payloads()["trust-accepts"][1]), [
            ("a row placed at no scope", D("trust-accepts", "cohort_scope")),
            ("an attached head digest as hex text", cde(dict(family_payloads()["trust-accepts"][1], attached_head_digest="07" * 32))),
            ("a trust depth of 6", cde(dict(family_payloads()["trust-accepts"][1], trust_depth=6)))]),
        ("trust-accepts", "a transparency edge carrying its service's COSE key", cde(service_edge()), [
            ("a service key that is a key id, not an identity reference", cde(service_edge(service_key="A1"))),
            ("an empty set of classes", cde(service_edge(trust_classes=[])))]),
        ("trust-accepts", "an edge on the admission walk", cde(admission_edge()), [
            ("an edge with no author", cde(_without(admission_edge(), "author")))]),
        ("delivery-ack", "delivery_ack:{stream_id} payload", cde(P["delivery-ack"]), [
            ("a row placed at no scope", D("delivery-ack", "cohort_scope")),
            ("an ack with no chunk index", D("delivery-ack", "k")),
            ("a chunk root as bare bytes", W("delivery-ack", chunk_root=bytes(32)))]),
        ("build-manifest-row", "provenance:build_manifest:{target} payload", cde(P["build-manifest-row"]), [
            ("a build manifest with no build descriptor", D("build-manifest-row", "build")),
            ("a descriptor with no project", W("build-manifest-row", build=_without(P["build-manifest-row"]["build"], "project"))),
            ("a descriptor with no version", W("build-manifest-row", build=_without(P["build-manifest-row"]["build"], "version"))),
            ("a manifest hash as bare bytes", W("build-manifest-row", build=dict(P["build-manifest-row"]["build"], manifest_hash=bytes(32)))),
            ("a manifest size as text", W("build-manifest-row", build=dict(P["build-manifest-row"]["build"], manifest_size="2048"))),
            ("a descriptor with a fifth member", W("build-manifest-row", build=dict(P["build-manifest-row"]["build"], generated_at=1763078400000))),
            ("a build manifest citing no blob", D("build-manifest-row", "evidence_refs")),
            ("a build manifest naming no bundle", D("build-manifest-row", "refs")),
            ("a build manifest placed at no scope", D("build-manifest-row", "cohort_scope"))]),
        ("file-manifest-row", "provenance:file_manifest:{target} payload", cde(P["file-manifest-row"]), [
            ("a file-tree manifest with no tree descriptor", D("file-manifest-row", "tree")),
            ("a tree descriptor with no project", W("file-manifest-row", tree=_without(P["file-manifest-row"]["tree"], "project"))),
            ("a tree descriptor with a fifth member", W("file-manifest-row", tree=dict(P["file-manifest-row"]["tree"], file_count=12))),
            ("a file-tree manifest citing no blob", D("file-manifest-row", "evidence_refs")),
            ("a file-tree manifest naming no bundle", D("file-manifest-row", "refs")),
            ("a file-tree manifest placed at no scope", D("file-manifest-row", "cohort_scope"))]),
        ("build-approval-row", "agent_files:build:{target} payload, a pipeline's", cde(P["build-approval-row"]), [
            ("an approval citing no blob", D("build-approval-row", "evidence_refs")),
            ("an approval naming no bundle", D("build-approval-row", "refs")),
            ("an approval placed at no scope", D("build-approval-row", "cohort_scope")),
            ("an approval placed in a room", W("build-approval-row", cohort_scope="community")),
            ("an approval with no author", D("build-approval-row", "author"))]),
        ("trust-confers", "trust:confers payload of a build pipeline's grant", cde(P["trust-confers"]), [
            ("a grant with no scope", D("trust-confers", "scope")),
            ("a scope as a bare token", W("trust-confers", scope=PIPELINE_SCOPE)),
            ("an empty projects set", W("trust-confers", projects=[])),
            ("a grant naming no bundle", D("trust-confers", "refs"))]),
        ("membership-reply", "membership:acceptance payload answering a proposal", cde(P["membership-reply"]), [
            ("a reply with no author", D("membership-reply", "author")),
            ("a reply with no refs", D("membership-reply", "refs")),
            ("a reply to a group of another kind", W("membership-reply", group_kind="room")),
            ("a reply whose group is a key id", W("membership-reply", group="A1")),
            ("a reply with no cohort_scope", D("membership-reply", "cohort_scope"))]),
        ("membership-reply", "membership:acceptance payload answering a grant", cde(grant_reply()), [
            ("an acceptance of a grant with no author", cde(_without(grant_reply(), "author"))),
            ("an acceptance naming no grant", cde(_without(grant_reply(), "refs")))]),
        ("grant-withdrawal", "the payload of a counted withdraws of a grant", cde(P["grant-withdrawal"]), [
            ("a row placed at no scope", D("grant-withdrawal", "cohort_scope")),
            ("a withdrawal naming nothing", D("grant-withdrawal", "refs")),
            ("lifts written as false", W("grant-withdrawal", lifts=False))]),
        ("duty-seat-end", "duty_seat:end payload", cde(P["duty-seat-end"]), [
            ("an end naming no holder", D("duty-seat-end", "holder")),
            ("an end naming no duty", D("duty-seat-end", "duty")),
            ("an end naming no room", D("duty-seat-end", "community_id")),
            ("an end placed at no scope", D("duty-seat-end", "cohort_scope")),
            ("a duty written as a number", W("duty-seat-end", duty=1))]),
        ("duty-lay-down", "the payload of a holder's own withdraws of a duty seat", cde(P["duty-lay-down"]), [
            ("a lay-down with no author", D("duty-lay-down", "author")),
            ("a lay-down with no refs", D("duty-lay-down", "refs")),
            ("a duty that is a number", W("duty-lay-down", duty=1)),
            ("a lay-down placed at federation scope", W("duty-lay-down", cohort_scope="federation"))]),
        ("act-ack", "act:ack payload", cde(P["act-ack"]), [
            ("a row placed at no scope", D("act-ack", "cohort_scope")),
            ("a receipt with no refs", D("act-ack", "refs")),
            ("a receipt with no dimension", D("act-ack", "dimension")),
            ("acts as one bare reference", W("act-ack", refs={"also": {"ack": _ref(21)}})),
            ("an empty set of acts", W("act-ack", refs={"also": {"ack": []}}))]),
        ("owner-binding", "ownership:responsible_party:node payload addressed to one contact", W("owner-binding", for_key_id=iref(6)), [
            ("a contact named by a bare key", W("owner-binding", for_key_id=bytes(32))),
            ("two contacts", W("owner-binding", for_key_id=[iref(6), iref(7)]))]),
        ("owner-binding", "ownership:responsible_party:node payload addressed to one contact added from a code",
         W("owner-binding", for_key_id=iref(6), contact_code=contact_code()), [
            ("a contact code as bytes", W("owner-binding", for_key_id=iref(6), contact_code=contact_code().encode()))]),
        ("owner-binding", "ownership:responsible_party:node payload", cde(P["owner-binding"]), [
            ("a binding with no author", D("owner-binding", "author")),
            ("a binding with no purpose", D("owner-binding", "delegation_purpose")),
            ("a purpose other than owner_binding", W("owner-binding", delegation_purpose="act_on_behalf")),
            ("a scope as a bare token", W("owner-binding", scope="infra:attest")),
            ("an empty scope", W("owner-binding", scope=[])),
            ("a binding with no cohort_scope", D("owner-binding", "cohort_scope")),
            ("a cohort_scope outside the seven", W("owner-binding", cohort_scope="room")),
            ("an end as text", W("owner-binding", delegation_valid_until="2027-01-01T00:00:00.000Z"))]),
        ("owner-binding", "ownership:responsible_party:agent payload of a key held for an organisation", cde(org_binding()), [
            ("an organisation named by a key id", cde(org_binding(on_behalf_of="A1"))),
            ("a community named by a key id", cde(org_binding(community_id="A1")))]),
        ("holon-claim", "holon:claim payload", cde(P["holon-claim"]), [
            ("a claim with no author", D("holon-claim", "author")),
            ("a claim with no spec", D("holon-claim", "spec")),
            ("a claim naming no holon", D("holon-claim", "holon")),
            ("a claim naming no read", D("holon-claim", "read")),
            ("a claim naming no readers", D("holon-claim", "readers")),
            ("an empty readers", W("holon-claim", readers=[])),
            ("a reader that is not text", W("holon-claim", readers=[7])),
            ("a claim that states no of", D("holon-claim", "of")),
            ("an of outside the two", W("holon-claim", of="pair")),
            ("a claim that states no joint", D("holon-claim", "joint")),
            ("a joint outside the four", W("holon-claim", joint="partial")),
            ("an among outside the three", W("holon-claim", among="all")),
            ("a claim naming no cut", D("holon-claim", "cut")),
            ("a cut digest in hex", W("holon-claim", cut="06" * 32)),
            ("a view in place of a read", cde(dict(_without(P["holon-claim"], "read"), view="sample.view"))),
            ("a claim with no kind", D("holon-claim", "kind")),
            ("a kind of 65 bytes", W("holon-claim", kind="k" * 65)),
            ("a holon id of 129 bytes", W("holon-claim", holon="h" * 129)),
            ("a claim naming no declaration", D("holon-claim", "declaration")),
            ("a declaration digest in hex", W("holon-claim", declaration="07" * 32)),
            ("a claim citing no evidence", D("holon-claim", "evidence_refs")),
            ("an empty evidence_refs", W("holon-claim", evidence_refs=[])),
            ("an evidence_refs of the declaration alone", W("holon-claim", evidence_refs=[[-16, bytes([7]) * 32]])),
            ("a path as evidence", W("holon-claim", evidence_refs=["engine/holon.py"])),
            ("a claim with no score", D("holon-claim", "score")),
            ("a score as text", W("holon-claim", score="+1")),
            ("a bound as an integer", W("holon-claim", body={"bound": 5, "unit": "ratio", "basis": "price"})),
            ("a bound with no unit", W("holon-claim", body={"bound": Tag(4, [-2, 5]), "basis": "price"})),
            ("a basis outside the two", W("holon-claim", body={"bound": Tag(4, [-2, 5]), "unit": "ratio", "basis": "model"})),
            ("a realised value as an integer", W("holon-claim", body={"bound": Tag(4, [-2, 5]), "realised": 1, "unit": "ratio", "basis": "realised"}))]),
        ("holon-claim", "holon:claim payload of a claim that did not hold, on a realised basis",
         cde(dict(P["holon-claim"], score=-1000000, body={"bound": Tag(4, [-2, -5]), "realised": Tag(4, [-1, 3]), "unit": "ratio", "basis": "realised"})), [
            ("a body that is a bare decimal", W("holon-claim", body=Tag(4, [-2, 5])))]),
        ("holon-claim", "holon:claim payload of a claim that follows an earlier row of its signer", cde(holon_follows()), [
            ("a prev that is a bare digest", cde(holon_follows(refs={"prev": [-16, bytes([25]) * 32]}))),
            ("an empty refs", cde(holon_follows(refs={})))]),
        ("holon-claim", "holon:claim payload of a claim of exact agreement", D("holon-claim", "body"), [
            ("an exact claim with a score as a decimal", cde(dict(_without(P["holon-claim"], "body"), score=Tag(4, [-1, 5]))))]),
        ("holon-claim", "holon:claim payload placed in a community", W("holon-claim", cohort_scope="community", community_id=gref(5)), [
            ("a claim that states no cohort_scope", D("holon-claim", "cohort_scope"))]),
        ("holon-claim", "holon:claim payload of a claim for three readers together, in sequence, with an exact value's enclosure", cde(holon_set()), [
            ("an order that is not an array", cde(holon_set(order="sample.c"))),
            ("an enclosure end as an integer", cde(holon_set(body={"bound_lo": 1, "bound_hi": Tag(4, [-3, 126]), "exact": "q_sqrt2", "unit": "ratio", "basis": "price"}))),
            ("an exact field that is not text", cde(holon_set(body={"bound_lo": Tag(4, [-3, 125]), "bound_hi": Tag(4, [-3, 126]), "exact": 2, "unit": "ratio", "basis": "price"})))]),
        ("holon-claim", "holon:claim payload of a claim over a blob of ciris/holon-decl/0", W("holon-claim", spec="ciris/holon-decl/0", read="sample.view/sample.consumer"), [
            ("a spec of 129 bytes", W("holon-claim", spec="s" * 129))]),
        ("holon-claim", "holon:claim payload of a claim that follows a stake", cde(holon_staked()), [
            ("a stake's row named as a bare reference", cde(holon_staked(refs={"also": {"cites": _ref(36)}})))]),
        ("trace-complete", "trace:complete payload, the trace inline", cde(P["trace-complete"]), [
            ("a row placed at no scope", D("trace-complete", "cohort_scope")),
            ("a trace that states no run_kind", D("trace-complete", "run_kind")),
            ("a run_kind outside the six", W("trace-complete", run_kind="test")),
            ("a trace that is not a map", W("trace-complete", trace="a trace as text")),
            ("an owner-binding as a bare digest", W("trace-complete", refs={"head": [-16, bytes([24]) * 32]}))]),
        ("trace-complete", "trace:complete payload of the oversize form, of an agent with no owner",
         cde(dict(_without(P["trace-complete"], "trace", "refs"), run_kind="qa",
                  manifest={"schema": "trace_manifest:v1", "content_hash": "sha256:" + "ab" * 32, "byte_len": 70000, "component_count": 12})), [
            ("a manifest of another schema", cde(dict(_without(P["trace-complete"], "trace", "refs"),
                                                      manifest={"schema": "trace_manifest:v2", "content_hash": "sha256:" + "ab" * 32, "byte_len": 70000, "component_count": 12}))),
            ("a content_hash with no prefix", cde(dict(_without(P["trace-complete"], "trace", "refs"),
                                                       manifest={"schema": "trace_manifest:v1", "content_hash": "ab" * 32, "byte_len": 70000, "component_count": 12}))),
            ("a content_hash in upper case", cde(dict(_without(P["trace-complete"], "trace", "refs"),
                                                      manifest={"schema": "trace_manifest:v1", "content_hash": "sha256:" + "AB" * 32, "byte_len": 70000, "component_count": 12}))),
            ("a byte_len of zero", cde(dict(_without(P["trace-complete"], "trace", "refs"),
                                            manifest={"schema": "trace_manifest:v1", "content_hash": "sha256:" + "ab" * 32, "byte_len": 0, "component_count": 12}))),
            ("a negative component_count", cde(dict(_without(P["trace-complete"], "trace", "refs"),
                                                    manifest={"schema": "trace_manifest:v1", "content_hash": "sha256:" + "ab" * 32, "byte_len": 70000, "component_count": -1}))),
            ("a manifest with no byte_len", cde(dict(_without(P["trace-complete"], "trace", "refs"),
                                                     manifest={"schema": "trace_manifest:v1", "content_hash": "sha256:" + "ab" * 32, "component_count": 12})))]),
        ("holon-stake", "holon:stake payload", cde(P["holon-stake"]), [
            ("a stake with no author", D("holon-stake", "author")),
            ("a stake with no spec", D("holon-stake", "spec")),
            ("a stake naming no stake", D("holon-stake", "stake")),
            ("a stake id of 129 bytes", W("holon-stake", stake="s" * 129)),
            ("a stake citing no evidence", D("holon-stake", "evidence_refs")),
            ("a stake citing its statement alone", W("holon-stake", evidence_refs=[[-16, bytes([5]) * 32]])),
            ("a stake statement's digest in hex", W("holon-stake", evidence_refs=["05" * 32, [-16, bytes([4]) * 32]])),
            ("a path as evidence", W("holon-stake", evidence_refs=["stakes/drift1.md", [-16, bytes([4]) * 32]])),
            ("a stake with no score", D("holon-stake", "score")),
            ("a score as text", W("holon-stake", score="+1")),
            ("a stake that states no cohort_scope", D("holon-stake", "cohort_scope"))]),
        ("holon-stake", "holon:stake payload of a stake that did not hold, with two amendments, placed in a family",
         W("holon-stake", score=-1000000, cohort_scope="family", family_id=gref(6),
           evidence_refs=[[-16, bytes([5]) * 32], [-16, bytes([4]) * 32], [-16, bytes([3]) * 32], [-16, bytes([2]) * 32]]), [
            ("a stake with a score as a decimal", W("holon-stake", score=Tag(4, [-1, 5])))]),
        ("study-statement", "study:statement payload", cde(P["study-statement"]), [
            ("a study statement with no author", D("study-statement", "author")),
            ("a study statement with no spec", D("study-statement", "spec")),
            ("a study statement naming no record", D("study-statement", "record")),
            ("a study statement with a record id of 129 bytes", W("study-statement", record="r" * 129)),
            ("a study statement citing no evidence", D("study-statement", "evidence_refs")),
            ("a study statement whose record's digest is in hex", W("study-statement", evidence_refs=["05" * 32])),
            ("a study statement with a path as evidence", W("study-statement", evidence_refs=["records/one.json"])),
            ("a study statement with no score", D("study-statement", "score")),
            ("a study statement with a score as text", W("study-statement", score="+1")),
            ("a study statement that states no cohort_scope", D("study-statement", "cohort_scope"))]),
        ("study-statement", "study:statement payload of a record whose checks did not hold, citing two rows and two files, placed in a family",
         W("study-statement", score=-1000000, cohort_scope="family", family_id=gref(6), refs={"also": {"cites": [_ref(36), _ref(37)]}},
           evidence_refs=[[-16, bytes([5]) * 32], [-16, bytes([4]) * 32], [-16, bytes([3]) * 32]]), [
            ("a study statement with a score as a decimal", W("study-statement", score=Tag(4, [-1, 5])))]),
        ("study-comparison", "study:comparison payload", cde(P["study-comparison"]), [
            ("a study comparison with no author", D("study-comparison", "author")),
            ("a study comparison with no spec", D("study-comparison", "spec")),
            ("a study comparison naming no record", D("study-comparison", "record")),
            ("a study comparison with a record id of 129 bytes", W("study-comparison", record="r" * 129)),
            ("a study comparison citing no evidence", D("study-comparison", "evidence_refs")),
            ("a study comparison whose record's digest is in hex", W("study-comparison", evidence_refs=["05" * 32])),
            ("a study comparison with a path as evidence", W("study-comparison", evidence_refs=["records/one.json"])),
            ("a study comparison with no score", D("study-comparison", "score")),
            ("a study comparison with a score as text", W("study-comparison", score="+1")),
            ("a study comparison that states no cohort_scope", D("study-comparison", "cohort_scope"))]),
        ("study-comparison", "study:comparison payload of a record whose checks did not hold, citing two rows and two files, placed in a family",
         W("study-comparison", score=-1000000, cohort_scope="family", family_id=gref(6), refs={"also": {"cites": [_ref(36), _ref(37)]}},
           evidence_refs=[[-16, bytes([5]) * 32], [-16, bytes([4]) * 32], [-16, bytes([3]) * 32]]), [
            ("a study comparison with a score as a decimal", W("study-comparison", score=Tag(4, [-1, 5])))]),
        ("study-link", "study:link payload", cde(P["study-link"]), [
            ("a study link with no author", D("study-link", "author")),
            ("a study link with no spec", D("study-link", "spec")),
            ("a study link naming no record", D("study-link", "record")),
            ("a study link with a record id of 129 bytes", W("study-link", record="r" * 129)),
            ("a study link citing no evidence", D("study-link", "evidence_refs")),
            ("a study link whose record's digest is in hex", W("study-link", evidence_refs=["05" * 32])),
            ("a study link with a path as evidence", W("study-link", evidence_refs=["records/one.json"])),
            ("a study link with no score", D("study-link", "score")),
            ("a study link with a score as text", W("study-link", score="+1")),
            ("a study link that states no cohort_scope", D("study-link", "cohort_scope"))]),
        ("study-link", "study:link payload of a record whose checks did not hold, citing two rows and two files, placed in a family",
         W("study-link", score=-1000000, cohort_scope="family", family_id=gref(6), refs={"also": {"cites": [_ref(36), _ref(37)]}},
           evidence_refs=[[-16, bytes([5]) * 32], [-16, bytes([4]) * 32], [-16, bytes([3]) * 32]]), [
            ("a study link with a score as a decimal", W("study-link", score=Tag(4, [-1, 5])))]),
        ("study-use", "study:use payload", cde(P["study-use"]), [
            ("a study use with no author", D("study-use", "author")),
            ("a study use with no spec", D("study-use", "spec")),
            ("a study use naming no record", D("study-use", "record")),
            ("a study use with a record id of 129 bytes", W("study-use", record="r" * 129)),
            ("a study use citing no evidence", D("study-use", "evidence_refs")),
            ("a study use whose record's digest is in hex", W("study-use", evidence_refs=["05" * 32])),
            ("a study use with a path as evidence", W("study-use", evidence_refs=["records/one.json"])),
            ("a study use with no score", D("study-use", "score")),
            ("a study use with a score as text", W("study-use", score="+1")),
            ("a study use that states no cohort_scope", D("study-use", "cohort_scope"))]),
        ("study-use", "study:use payload of a record whose checks did not hold, citing two rows and two files, placed in a family",
         W("study-use", score=-1000000, cohort_scope="family", family_id=gref(6), refs={"also": {"cites": [_ref(36), _ref(37)]}},
           evidence_refs=[[-16, bytes([5]) * 32], [-16, bytes([4]) * 32], [-16, bytes([3]) * 32]]), [
            ("a study use with a score as a decimal", W("study-use", score=Tag(4, [-1, 5])))]),
        ("observation-result", "observation:result payload", cde(P["observation-result"]), [
            ("a result with no author", D("observation-result", "author")),
            ("a result that states no cohort_scope", D("observation-result", "cohort_scope")),
            ("a result that is not its signer's own observation", W("observation-result", witness_relation="external")),
            ("a result with no fingerprint", D("observation-result", "call")),
            ("a fingerprint in hex", W("observation-result", call="01" * 32)),
            ("a result naming no adapter", D("observation-result", "unit")),
            ("an endpoint with no words", W("observation-result", endpoint="")),
            ("an endpoint of 2049 bytes", W("observation-result", endpoint="e" * 2049)),
            ("a result with no request", D("observation-result", "request")),
            ("a request as its bytes", W("observation-result", request=b"GET api.example.org/forecast")),
            ("a request with no size", W("observation-result", request={"digest": [-16, bytes([3]) * 32]})),
            ("a response that carries a third member", W("observation-result", response={"digest": [-16, bytes([7]) * 32], "size": 812, "type": "text/html"})),
            ("a response whose size is text", W("observation-result", response={"digest": [-16, bytes([7]) * 32], "size": "812"})),
            ("a status outside the three", W("observation-result", status="ok")),
            ("a result with no score", D("observation-result", "score")),
            ("evidence in hex", W("observation-result", evidence_refs=["07" * 32]))]),
        ("observation-result", "observation:result payload of a call that brought nothing back, of a node with no owner",
         cde(_without(observation_silent(dimension="observation:result:search:v1"), "refs")), [
            ("a result with a score as a decimal", cde(observation_silent(score=Tag(4, [-1, 5]))))]),
        ("leaf-vouch", "mls:leaf_vouch payload", cde(P["leaf-vouch"]), [
            ("a vouch with no author", D("leaf-vouch", "author")),
            ("a vouch with no suite", D("leaf-vouch", "suite")),
            ("a vouch under another suite", W("leaf-vouch", suite=1)),
            ("a vouch under the second suite's signature scheme number", W("leaf-vouch", suite=0xFE4D)),
            ("a suite as text", W("leaf-vouch", suite="0x004D")),
            ("a vouch with no end", D("leaf-vouch", "valid_until")),
            ("a vouch with no start", D("leaf-vouch", "valid_from")),
            ("a vouch with no leaves", D("leaf-vouch", "leaves")),
            ("an empty leaves", W("leaf-vouch", leaves=[])),
            ("seven leaves", W("leaf-vouch", leaves=[Tag(60, bytes([i]) * 32) for i in range(7)])),
            ("nine leaves", W("leaf-vouch", leaves=[Tag(60, bytes([i]) * 32) for i in range(9)])),
            ("thirty-three leaves", W("leaf-vouch", leaves=[Tag(60, bytes([i]) * 32) for i in range(33)])),
            ("a leaf entry in the clear", W("leaf-vouch", leaves=[[bytes(32), gref(5), 77]])),
            ("a bare digest for an entry", W("leaf-vouch", leaves=[bytes(32)]))]),
        ("leaf-vouch", "mls:leaf_vouch payload of a room key's vouch, one entry",
         W("leaf-vouch", leaves=[Tag(60, bytes(32))], cohort_scope="community", community_id=gref(5), refs={"also": {"voice": [_ref(30)]}}), [
            ("a digest of 31 bytes", W("leaf-vouch", leaves=[Tag(60, bytes(31))])),
            ("a vouch placed at no scope", D("leaf-vouch", "cohort_scope")),
            ("a vouch placed at a scope outside the seven", W("leaf-vouch", cohort_scope="room"))]),
        ("leaf-vouch", "mls:leaf_vouch payload of thirty-two entries",
         W("leaf-vouch", leaves=[Tag(60, bytes([i]) * 32) for i in range(32)]), []),
        ("mls-key-package", "mls:key_package payload of a last-resort KeyPackage", W("mls-key-package", last_resort=True), [
            ("a last_resort written as false", W("mls-key-package", last_resort=False)),
            ("a last_resort as text", W("mls-key-package", last_resort="true"))]),
        ("mls-key-package", "mls:key_package payload", cde(P["mls-key-package"]), [
            ("a KeyPackage row with no author", D("mls-key-package", "author")),
            ("a KeyPackage row with no suite", D("mls-key-package", "suite")),
            ("a KeyPackage row under a suite outside the two", W("mls-key-package", suite=1)),
            ("a KeyPackage row carrying no message", D("mls-key-package", "message")),
            ("a KeyPackage as text", W("mls-key-package", message="AAEABQ==")),
            ("a KeyPackage row placed at no scope", D("mls-key-package", "cohort_scope"))]),
        ("mls-key-package", "mls:key_package payload of a joiner outside a private room, with its static X-Wing key",
         W("mls-key-package", kem_xwing_pubkey=bytes([7]) * 1216), [
            ("a static key of 1215 bytes", W("mls-key-package", kem_xwing_pubkey=bytes([7]) * 1215)),
            ("a static key as the content pair", W("mls-key-package", kem_xwing_pubkey={"x25519": bytes(32), "ml_kem_768": bytes(1184)}))]),
        ("mls-commit", "mls:commit payload", cde(P["mls-commit"]), [
            ("a Commit with no author", D("mls-commit", "author")),
            ("a Commit carrying no message", D("mls-commit", "message")),
            ("a Commit naming no row", D("mls-commit", "refs")),
            ("a Commit placed at no scope", D("mls-commit", "cohort_scope")),
            ("a predecessor named as a sequence", W("mls-commit", refs=dict(P["mls-commit"]["refs"], prev=[_ref(33)])))]),
        ("mls-commit", "mls:commit payload of a Commit a roster key of a self signs, naming its key-roster head",
         W("mls-commit", refs=dict(P["mls-commit"]["refs"], also={"cites": [_ref(34)], "voice": [_ref(30)]})), [
            ("a key-roster head named as one bare reference", W("mls-commit", refs=dict(P["mls-commit"]["refs"], also={"cites": [_ref(34)], "voice": _ref(30)}))),
            ("a key-roster head named as text", W("mls-commit", refs=dict(P["mls-commit"]["refs"], also={"cites": [_ref(34)], "voice": ["head"]})))]),
        ("mls-key-package", "mls:key_package payload of a KeyPackage a roster key of a self signs, naming its key-roster head",
         W("mls-key-package", refs={"also": {"voice": [_ref(30)]}}), [
            ("a key-roster head named as one bare reference", W("mls-key-package", refs={"also": {"voice": _ref(30)}}))]),
        ("mls-key-package", "mls:key_package payload naming the Commit its signer joined at",
         W("mls-key-package", refs={"also": {"cites": [_ref(33)]}}), [
            ("the Commit named as one bare reference", W("mls-key-package", refs={"also": {"cites": _ref(33)}})),
            ("the Commit named as text", W("mls-key-package", refs={"also": {"cites": ["commit"]}}))]),
        ("mls-key-package", "mls:key_package payload of a KeyPackage a roster key of a self signs, naming its key-roster head and the Commit its signer joined at",
         W("mls-key-package", refs={"also": {"cites": [_ref(33)], "voice": [_ref(30)]}}), [
            ("a key-roster head named as one bare reference beside the Commit", W("mls-key-package", refs={"also": {"cites": [_ref(33)], "voice": _ref(30)}})),
            ("the Commit named as one bare reference beside the head", W("mls-key-package", refs={"also": {"cites": _ref(33), "voice": [_ref(30)]}}))]),
        ("mls-commit", "mls:commit payload of a call group's Commit under the second suite",
         W("mls-commit", call=bytes([3]) * 32, mls={"gen": 1, "suite": 61517}, evidence_refs=[[-16, bytes([8]) * 32]]), [
            ("a Commit naming two tree blobs", W("mls-commit", call=bytes([3]) * 32, mls={"gen": 1, "suite": 61517}, evidence_refs=[[-16, bytes([8]) * 32], [-16, bytes([9]) * 32]])),
            ("a tree blob named by a bare digest", W("mls-commit", call=bytes([3]) * 32, mls={"gen": 1, "suite": 61517}, evidence_refs=[bytes(32)])),
            ("a Commit with no mls", D("mls-commit", "mls")),
            ("an mls with no suite", W("mls-commit", mls={"gen": 1})),
            ("an mls under a suite outside the two", W("mls-commit", mls={"gen": 1, "suite": 1})),
            ("an mls with a member beside gen and suite", W("mls-commit", mls={"gen": 1, "suite": 77, "group": bytes(32)})),
            ("a call id of 31 bytes", W("mls-commit", call=bytes([3]) * 31)),
            ("a call id as its hex text", W("mls-commit", call="03" * 32))]),
        ("mls-commit", "mls:commit payload of a Commit that names two branches",
         W("mls-commit", refs=dict(P["mls-commit"]["refs"], further_prev=[_ref(36)])), [
            ("a further branch as one bare reference", W("mls-commit", refs=dict(P["mls-commit"]["refs"], further_prev=_ref(36))))]),
        ("content-body-private", "a private room's content body", cde({"epoch": 3, "minter": iref(1), Simple(59): [bytes(32)]}), [
            ("a body with no epoch", cde({"minter": iref(1), Simple(59): [bytes(32)]})),
            ("a negative epoch", cde({"epoch": -1, "minter": iref(1), Simple(59): [bytes(32)]})),
            ("a body with no minter", cde({"epoch": 3, Simple(59): [bytes(32)]}))]),
        ("content-body-private", "a private room's content body with its ciphertext disclosed", cde({"epoch": 3, "minter": iref(1), "sealed": bytes(48)}), [
            ("ciphertext as text", cde({"epoch": 3, "minter": iref(1), "sealed": "AAAA"}))]),
        ("chat-body-text", "a public room's message", cde({"t": "text", Simple(59): [bytes(32)]}), [
            ("a message of another form", cde({"t": "video", Simple(59): [bytes(32)]})),
            ("a message with no form", cde({Simple(59): [bytes(32)]}))]),
        ("chat-body-reaction", "a public room's reaction", cde({"t": "reaction", "emoji": "x"}), [
            ("a reaction as bytes", cde({"t": "reaction", "emoji": b"x"}))]),
        ("chat-body-call", "a public room's call", cde({"t": "call", "call_id": "0c" * 32, "video": True, "alert": False}), [
            ("a call with no id", cde({"t": "call", "video": True, "alert": False})),
            ("a call id that is not 64 hex digits", cde({"t": "call", "call_id": "c-1", "video": True, "alert": False})),
            ("a call id as bytes", cde({"t": "call", "call_id": bytes(32), "video": True, "alert": False})),
            ("video as text", cde({"t": "call", "call_id": "0c" * 32, "video": "yes", "alert": False}))]),
        ("location-proof", "location_proof payload", cde(P["location-proof"]), [
            ("a proof with no author", D("location-proof", "author")),
            ("a cell id of 16 characters", W("location-proof", cell_id="0872830828ffffff")),
            ("a resolution of 8", W("location-proof", cell_resolution=8)),
            ("an end written as null", W("location-proof", valid_until=None))]),
        ("view-consent", "view_consent payload", cde(P["view-consent"]), [
            ("a viewer's row with no author", D("view-consent", "author")),
            ("a viewer's row naming no item", D("view-consent", "refs"))]),
        ("mls-welcome", "mls:welcome payload", cde(P["mls-welcome"]), [
            ("a Welcome with no author", D("mls-welcome", "author")),
            ("a Welcome carrying no message", D("mls-welcome", "message")),
            ("a Welcome naming no Commit", D("mls-welcome", "refs")),
            ("a Welcome placed in a room", W("mls-welcome", cohort_scope="community", community_id=gref(5)))]),
        ("objection-vote", "objection:{state} payload", cde(P["objection-vote"]), [
            ("a vote with no author", D("objection-vote", "author")),
            ("a vote with no cohort", D("objection-vote", "cohort")),
            ("a vote with no cohort_key_id", D("objection-vote", "cohort_key_id")),
            ("a vote with no refs", D("objection-vote", "refs")),
            ("a vote placed at no scope", D("objection-vote", "cohort_scope")),
            ("grounds as a number", W("objection-vote", grounds=7))]),
        ("mesh-config-row", "mesh_config:{key} payload of an emergency relief", cde(P["mesh-config-row"]), [
            ("a row placed at no scope", D("mesh-config-row", "cohort_scope")),
            ("a relief with no value", D("mesh-config-row", "value")),
            ("a value as text", W("mesh-config-row", value="120")),
            ("a form outside the two", W("mesh-config-row", form="standing")),
            ("a relief with no bundle", D("mesh-config-row", "refs"))]),
        ("window-step", "window:{state} payload of a held row", cde(P["window-step"]), [
            ("a row placed at no scope", D("window-step", "cohort_scope")),
            ("a held row with no author", D("window-step", "author")),
            ("a held row with no refs", D("window-step", "refs")),
            ("a held row with no dimension", D("window-step", "dimension")),
            ("a held row with no instant", D("window-step", "asserted_at")),
            ("an opener that is a bare digest", W("window-step", refs={"target": [-16, bytes([27]) * 32]}))]),
        ("window-step", "window:{state} payload of a landing", cde(window_landing()), [
            ("a held row named as a sequence", cde(window_landing(refs={"target": _ref(27), "prev": [_ref(28)]}))),
            ("counted rows as one bare reference", cde(window_landing(refs={"target": _ref(27), "prev": _ref(28), "also": {"cites": _ref(29)}}))),
            ("an instant as text", cde(window_landing(asserted_at="2026-11-14")))]),
        ("window-step", "window:{state} payload of a landing that counted no row",
         cde(window_landing(dimension="window:refused:v1", refs={"target": _ref(27), "prev": _ref(28)})), [
            ("a landing with no author", cde(_without(window_landing(), "author")))]),
        ("window-step", "window:{state} payload of the held row of an election's ballot window", cde(election_window()), [
            ("an election id that is a bare byte string", cde(election_window(election_id=bytes(32)))),
            ("a candidate that is a key id of another form", cde(election_window(candidate="key-1")))]),
        ("window-step", "window:{state} payload of the held row of a candidate's grace", cde(election_window(candidate=iref(2))), []),
        ("moderator-ballot", "ballot:moderator payload", cde(P["moderator-ballot"]), [
            ("a ballot with no election id", D("moderator-ballot", "election_id")),
            ("a ballot with no ranks", D("moderator-ballot", "ranks")),
            ("a ballot that ranks nobody", W("moderator-ballot", ranks=[])),
            ("a ballot that ranks four", W("moderator-ballot", ranks=[iref(0), iref(1), iref(2), iref(3)])),
            ("an election id that is a bare byte string", W("moderator-ballot", election_id=bytes(32))),
            ("a ballot placed at federation scope", W("moderator-ballot", cohort_scope="federation"))]),
        ("moderator-decline", "ballot:moderator_decline payload", cde(P["moderator-decline"]), [
            ("a decline with no election id", D("moderator-decline", "election_id")),
            ("a decline with no refs", D("moderator-decline", "refs"))]),
        ("moderator-acceptance", "ballot:moderator_acceptance payload", cde(P["moderator-acceptance"]), [
            ("an acceptance with no election id", D("moderator-acceptance", "election_id")),
            ("an acceptance with no author", D("moderator-acceptance", "author"))]),
        ("moderation-ballot", "ballot:moderation_action payload", cde(P["moderation-ballot"]), [
            ("a ballot with no choice", D("moderation-ballot", "choice")),
            ("a choice outside the two", W("moderation-ballot", choice="abstain")),
            ("a ballot with no refs", D("moderation-ballot", "refs"))]),
    ]


def _strip_none(p):
    return {k: v for k, v in p.items() if v is not None}


HOLON_ID = re.compile(r"[a-z0-9_]+(\.[a-z0-9_]+)*")   # a holon's id (CC 3.1.11)


def _segment(dim, i):
    s = dim.split(":")
    return s[i] if len(s) > i else None


def family_payload_rule(root, p, family=None):
    """The rules of a family's payload the CDDL cannot state, checked in prose: None, or edition2_payload_invalid.
    `family` is the statement's family label. A label under a stem the registry marks retired is refused
    namespace_family_unregistered before any payload rule is read (CC 3.1.7): cosign:{state} is retired (CC 3.1.3)."""
    if family is not None and any(family.startswith(stem) for stem in retired_stems()):
        return FAMILY_UNREGISTERED                        # no family stands under the stem: the payload is never read
    dim = p.get("dimension", "")
    cs = p.get("cohort_scope")
    if cs is None and root in PLACED_ROOTS and not (root == "identity-occurrence" and "transport_destination" in p):
        return PAYLOAD_INVALID                            # every row states its placement (CC 2.1); a seat's binding waits
    if cs is not None and (("community_id" in p) != (cs in ("community", "affiliations")) or ("family_id" in p) != (cs == "family")):
        return PAYLOAD_INVALID                            # the group member the scope asks, and no other (CC 2.1)
    if root in GROUP_ROOTS and cs is not None:
        kind, here = (("family", p.get("family_id")) if cs == "family" else
                      ("community", p.get("community_id")) if cs in ("community", "affiliations") else (None, None))
        if kind is None or p.get("group_kind") != kind or p.get("group") != here:
            return PAYLOAD_INVALID                        # a row of a group is placed in that group, and names it once (CC 2.1)
    if root == "key-grant" and p.get("axis") == "epoch" and cs in ("community", "affiliations") and p.get("community") != p.get("community_id"):
        return PAYLOAD_INVALID                            # an epoch grant placed in a community is placed in the epoch's own (CC 2.1)
    if len(p.get("refs", {}).get("trusted_through", [])) > TIPS_MAX:
        return TIPS_TOO_MANY                              # at most 64 tips on any row (CC 3.1.3.2)
    if root == "membership-keeps":
        r = p.get("refs", {})
        if dim != "membership:keeps:v1" or "author" in p or "head" not in r:
            return PAYLOAD_INVALID                        # counted over the roster head refs.head names, with no author
        if not r.get("also", {}).get("cites") or not r.get("trusted_through"):
            return PAYLOAD_INVALID                        # at least one row cited (which is the end is the fold's), and 1 to 64 tips
    if root == "consent-replication":
        if dim.split(":")[:2] != ["consent", "replication"] or len(p.get("subject_key_ids", [])) != 1:
            return PAYLOAD_INVALID
        if p.get("attestation_prefixes") != sorted(set(p.get("attestation_prefixes", [])), key=cde):
            return PAYLOAD_INVALID                        # a set (CC 2.6.1.2)
        if "cohorts" in p:
            c = p["cohorts"]
            if "for_key_id" not in p or c != sorted({cde(e): e for e in c}.values(), key=cde):
                return PAYLOAD_INVALID                    # on an owner's grant only, and a set (CC 3.3.7)
            if any((e.get("scope") == "self") == ("target" in e) for e in c):
                return PAYLOAD_INVALID                    # target absent on self, present on every other scope
        if "valid_until" in p and p["valid_until"] <= p["asserted_at"]:
            return PAYLOAD_INVALID                        # later than asserted_at
    if root == "consent-leaf":
        if not dim.startswith("consent:") or dim.startswith("consent:replication:"):
            return PAYLOAD_INVALID                        # a replication grant has its own rule
        if dim.startswith("consent:state:granted:") != ("scope" in p):
            return PAYLOAD_INVALID                        # scope on a granted row, and on no other (CC 3.3.1)
        if "valid_until" in p and p["valid_until"] <= p["asserted_at"]:
            return PAYLOAD_INVALID
    if root == "config-row" and not dim.startswith("config:"):
        return PAYLOAD_INVALID
    if root in ("capacity-factor", "capacity-composite", "capacity-relay-delivery"):
        seg = dim.split(":")
        leaf = {"capacity-composite": "composite", "capacity-relay-delivery": "relay_delivery"}.get(root)
        if len(seg) != 3 or seg[0] != "capacity" or (seg[1] != leaf if leaf else seg[1] not in CAPACITY_FACTORS):
            return PAYLOAD_INVALID                        # the family's own leaf, with its version (CC 3.1.8.1, CC 3.1.4)
        if len(p.get("subject_key_ids", [])) != 1 or ("score" in p) != ("confidence" in p):
            return PAYLOAD_INVALID                        # one subject; score and confidence both or neither
        cites = p.get("refs", {}).get("also", {}).get("cites", [])
        if not cites or cites != sorted({cde(c): c for c in cites}.values(), key=cde):
            return PAYLOAD_INVALID                        # the grants under cites: a set of at least one (CC 3.4.5)
        basis = p.get("consent_basis")
        if basis is not None:
            if any(e.get("paths") != sorted(set(e.get("paths", [])), key=cde) for e in basis):
                return PAYLOAD_INVALID                    # paths a set (CC 2.6.1.2)
            named = {cde(e.get("grant")) for e in basis} | ({cde(p["owner_binding"])} if "owner_binding" in p else set())
            if named != {cde(c) for c in cites}:
                return PAYLOAD_INVALID                    # refs cites the grants consent_basis names, the owner-binding, and no other row
        if "owner_binding" in p and cde(p["owner_binding"]) not in {cde(c) for c in cites}:
            return PAYLOAD_INVALID                        # the owner-binding is a row refs names (CC 3.1.8.1)
        for m in ("models", "model_locations"):
            if m in p and (not p[m] or p[m] != sorted(set(p[m]), key=cde)):
                return PAYLOAD_INVALID                    # a set of at least one (CC 2.6.1.2)
        if any(v not in MODEL_LOCATIONS for v in p.get("model_locations", [])):
            return PAYLOAD_INVALID                        # the three places, closed (CC 3.1.8.1)
        if "window_from" in p and "window_to" in p and p["window_from"] >= p["window_to"]:
            return PAYLOAD_INVALID
        if root == "capacity-factor" and "score" not in p and any(m not in p for m in CAPACITY_INDETERMINATE):
            return PAYLOAD_INVALID                        # the evidence row carries the window's eleven (CC 3.1.8.1)
        if root != "capacity-factor" and "score" not in p:
            return PAYLOAD_INVALID                        # no indeterminate composite, and no indeterminate measurement
        if root == "capacity-relay-delivery" and any(m in p for m in CAPACITY_WINDOW + CAPACITY_SERVED):
            return PAYLOAD_INVALID                        # the trace-window members are refused on a relay's measurement
    if root == "membership-resignation":
        if dim != "membership:resignation:v1" or "head" not in p.get("refs", {}):
            return PAYLOAD_INVALID                        # the member's own end, naming the head it acts from (CC 2.4.1.1)
        if p.get("author") != p.get("member"):
            return PAYLOAD_INVALID                        # signed by the leaving member alone, with no count (CC 3.3.4)
    if root == "membership-change":
        stage = _segment(dim, 1)
        if stage not in ("widening", "removal"):
            return PAYLOAD_INVALID
        if (stage == "widening") != ("joined_at" in p) or (stage == "removal") != ("removed_at" in p):
            return PAYLOAD_INVALID
        if "head" not in p.get("refs", {}):
            return PAYLOAD_INVALID
    if root == "custody-ack" and (p.get("custody_state") == "here") != ("size" in p):
        return PAYLOAD_INVALID
    if root == "key-grant":
        need = {"content": ("at_rest_sha256", "owner"), "epoch": ("community", "minter", "epoch"),
                "stream": ("stream_id", "epoch", "owner")}.get(p.get("axis"), ())
        if _segment(dim, 1) != p.get("axis") or any(m not in p for m in need):
            return PAYLOAD_INVALID
        if "recipient_key" not in p:
            return PAYLOAD_INVALID                        # the one key of the voice in sub the wrap is made to, on every axis (CC 3.3.2)
        if p.get("wrap_algorithm") == XWING_WRAP and len(p.get("wrapped_dek", b"")) <= 1120 + 16:
            return PAYLOAD_INVALID                        # the encapsulation, then a ciphertext that holds more than its tag (CC 2.6.1.11)
    if root == "delivery-ack" and _segment(dim, 1) != p.get("stream_id"):
        return PAYLOAD_INVALID
    if root == "takedown-notice":
        if _segment(dim, 1) != p.get("legal_basis"):
            return PAYLOAD_INVALID
        purge = p.get("legal_basis") == "steward_purge"
        if purge and ("author" in p or "claimant" in p or "head" not in p.get("refs", {})):
            return PAYLOAD_INVALID                        # counted over the holders of the bundle in force (CC 2.4.1.1)
        if not purge and "claimant" not in p:
            return PAYLOAD_INVALID                        # every other notice names the identity that issues it
        if not purge and "target" not in p.get("refs", {}):
            return PAYLOAD_INVALID                        # the content row it reaches, under target (CC 4.5.5)
    if root == "reconsideration-row":
        r = p.get("refs", {})
        if not dim.startswith("reconsideration:") or "target" not in r:
            return PAYLOAD_INVALID                        # the action contested, under target
        if "outcome" in p and "head" not in r:
            return PAYLOAD_INVALID                        # a ruling names the head of the review standing it exercises
    if root == "quarantine-marker":
        if not dim.startswith("quarantine:"):
            return PAYLOAD_INVALID
        if _segment(dim, 1) == "release" and "target" not in p.get("refs", {}):
            return PAYLOAD_INVALID                        # a release names the withhold it lifts (CC 3.1.9.2)
    if root == "slashing-verdict" and not dim.startswith("slashing:"):
        return PAYLOAD_INVALID
    if root == "content-class-label":
        if not dim.startswith("content_class:"):
            return PAYLOAD_INVALID
        if _segment(dim, 1) == "reported" and not p.get("refs", {}).get("also", {}).get("cites"):
            return PAYLOAD_INVALID                        # reported is signed against a row (CC 3.3.12)
    if root == "deferral-response" and "reason_digest" in p:
        return PAYLOAD_INVALID                            # the reason is the request's; a response carries none
    if root == "canonical-rebind" and "head" not in p.get("refs", {}):
        return PAYLOAD_INVALID                            # counted over the bundle in force, named in refs.head
    if root == "group-roster" and (p.get("version") == 1) != ("head" not in p.get("refs", {})):
        return PAYLOAD_INVALID
    if root == "group-roster" and group_id_rule(p) is not None:
        return PAYLOAD_INVALID                            # a first version's id is derived from it (group_id_rule gives the token)
    refs = p.get("refs", {})
    voice = refs.get("also", {}).get("voice") if isinstance(refs.get("also"), dict) else None
    if voice is not None:                                 # a row of a private room names its signer's voice head (CC 2.6.1.11)
        if len(voice) != 1:
            return PAYLOAD_INVALID                        # a set of exactly one
        also = {k: v for k, v in refs["also"].items() if k != "voice"}
        refs = dict({k: v for k, v in refs.items() if k != "also"}, **({"also": also} if also else {}))
        p = dict(p, refs=refs) if refs else _without(p, "refs")   # each family's own rule is read with that head set aside
    if root in ("build-manifest-row", "file-manifest-row"):
        stem, desc = ("build_manifest", "build") if root == "build-manifest-row" else ("file_manifest", "tree")
        if dim.split(":")[:2] != ["provenance", stem] or "head" not in refs:
            return PAYLOAD_INVALID                        # the bundle in force when the row is signed, in refs.head
        if len(refs.get("also", {}).get("stands_on", [])) != 1:
            return PAYLOAD_INVALID                        # the one acceptance of the grant the row stands on (CC 2.4.1.1)
        if p.get(desc, {}).get("manifest_hash") not in p.get("evidence_refs", []):
            return PAYLOAD_INVALID                        # the blob the descriptor names is the blob the row cites
    if root == "build-approval-row":
        if dim.split(":")[:2] not in (["agent_files", "build"], ["agent_files", "installer"]) or "head" not in refs:
            return PAYLOAD_INVALID                        # the bundle in force when the row is signed, in refs.head
        if len(refs.get("also", {}).get("stands_on", [])) != 1:
            return PAYLOAD_INVALID                        # the one acceptance of the grant the row stands on, as its manifest row
        if not refs.get("also", {}).get("cites"):
            return PAYLOAD_INVALID                        # the manifest row of the build the agent runs on (CC 3.1.2.1)
    if root == "trust-confers":
        if dim != "trust:confers:v1" or "head" not in refs or "author" in p:
            return PAYLOAD_INVALID                        # counted over the bundle in force, with no author
        for m in ("scope", "projects"):
            if m in p and p[m] != sorted(set(p[m]), key=cde):
                return PAYLOAD_INVALID                    # each a set (CC 2.6.1.2)
    if root == "membership-reply":
        if dim not in ("membership:acceptance:v1", "membership:decline:v1"):
            return PAYLOAD_INVALID                        # a reply is an acceptance or a decline
        if "answers" not in refs or "head" in refs or "target" in refs or "proposal_hash" in p:
            return PAYLOAD_INVALID                        # names the one row it answers and nothing else (CC 3.1.3.2)
    if root == "trust-accepts":
        if "head" in p.get("refs", {}) or "scope" in p:
            return PAYLOAD_INVALID                        # the edge names no head and carries no scope (CC 3.2 T4a)
        if ("service_key" in p) != ("transparency" in p.get("trust_classes", [])):
            return PAYLOAD_INVALID                        # the service's key on an edge of the class transparency, and on no other
        if "service_key" in p and "attached_head_digest" in p:
            return PAYLOAD_INVALID                        # an edge to a service attaches no root (CC 2.7.11)
    if root == "owner-binding":
        if not dim.startswith("ownership:"):
            return PAYLOAD_INVALID
        if "scope" in p and p["scope"] != sorted(set(p["scope"]), key=cde):
            return PAYLOAD_INVALID                        # a set (CC 2.6.1.2)
        if "delegation_valid_until" in p and p["delegation_valid_until"] <= p.get("delegation_valid_from", p["asserted_at"]):
            return PAYLOAD_INVALID                        # the end is later than the start
        cs = p.get("cohort_scope")
        if ("community_id" in p) != (cs in ("community", "affiliations")) or ("family_id" in p) != (cs == "family"):
            return PAYLOAD_INVALID                        # the group member the placement asks, and no other (CC 2.1)
        if ("on_behalf_of" in p) != ("refs" in p) or (refs and set(refs) != {"head"}):
            return PAYLOAD_INVALID                        # an organisation's binding names that affiliation's head, and no row else
        if "contact_code" in p and "for_key_id" not in p:
            return PAYLOAD_INVALID                        # a contact's code only on a row addressed to that contact (CC 2.6.8)
    if root == "trace-complete":
        if ("trace" in p) == ("manifest" in p):
            return TRACE_SHAPE                            # exactly one of an inline trace and a manifest (CC 3.1.5)
        if "refs" in p and "head" not in p["refs"] and not p["refs"].get("also", {}).get("cites"):
            return TRACE_SHAPE                            # its owner-binding under head, its signer's occurrence row under cites, or no refs (CC 3.1.5)
    if root in ("holon-claim", "holon-stake"):
        if dim != ("holon:claim:v1" if root == "holon-claim" else "holon:stake:v1"):
            return PAYLOAD_INVALID                        # the one leaf of each family (CC 3.1.11)
        if not set(refs) <= {"prev", "further_prev", "target", "also"} or ("further_prev" in refs and "prev" not in refs):
            return PAYLOAD_INVALID                        # only rows of its own group: those it follows and the one it acts on; no head
        if "also" in refs and (root != "holon-claim" or set(refs["also"]) != {"cites"} or len(refs["also"]["cites"]) != 1):
            return PAYLOAD_INVALID                        # a claim names the one stake's row it follows, under cites, and no other role
        if p.get("score") not in (1000000, -1000000):
            return PAYLOAD_INVALID                        # held, or run and not held; an undecided result is no row
    if root == "holon-claim":
        if p.get("evidence_refs", [])[:2] != [p.get("declaration"), p.get("cut")]:
            return PAYLOAD_INVALID                        # the declaration first, the cut second (CC 3.1.11)
        if not HOLON_ID.fullmatch(p.get("holon", "")):
            return PAYLOAD_INVALID                        # lower-case words joined by full stops
        rs = p.get("readers", [])
        if rs != sorted(set(rs), key=cde):
            return PAYLOAD_INVALID                        # a set (CC 2.6.1.2)
        if ("among" in p) != (len(rs) > 1) or ("order" in p) != (p.get("among") == "sequence"):
            return PAYLOAD_INVALID                        # among on a read of two readers or more; order exactly on a sequence
        if ("reader" in p) != (p.get("of") == "reader"):
            return PAYLOAD_INVALID                        # the one reader exactly when the claim is for one reader
        b = p.get("body", {})
        if ("realised" in b) != (b.get("basis") == "realised"):
            return PAYLOAD_INVALID                        # a realised value only on a realised basis, and always there
        enclosure = [k in b for k in ("bound_lo", "bound_hi", "exact")]
        if "body" in p and (any(enclosure) != all(enclosure) or all(enclosure) == ("bound" in b)):
            return PAYLOAD_INVALID                        # a bound, or an exact value's enclosure of three members, never both
    if root.startswith("study-"):
        if dim != "study:" + root[6:] + ":v1":
            return PAYLOAD_INVALID                        # the one leaf of each family (CC 3.1.12)
        if not set(refs) <= {"prev", "further_prev", "target", "also"} or ("further_prev" in refs and "prev" not in refs):
            return PAYLOAD_INVALID                        # rows of its own group and the rows it cites; no head
        if "also" in refs and (set(refs["also"]) != {"cites"} or not refs["also"]["cites"]):
            return PAYLOAD_INVALID                        # the rows it cites, under cites, and no other role
        if p.get("score") not in (1000000, -1000000):
            return PAYLOAD_INVALID                        # held, or run and not held; an undecided result is no row
    if root == "leaf-vouch":
        if dim != "mls:leaf_vouch:v1" or refs:
            return PAYLOAD_INVALID                        # the one leaf; it names no row but a room key's voice head, set aside above
        if not p["valid_from"] < p["valid_until"] <= p["valid_from"] + LEAF_VOUCH_MAX_MS:
            return PAYLOAD_INVALID                        # a required end, at most leaf_vouch_max_secs after the start (CC 5.1)
        if len(p["leaves"]) not in (1, 8, 32) or len(set(cde(x) for x in p["leaves"])) != len(p["leaves"]):
            return PAYLOAD_INVALID                        # exactly 1, 8 or 32 digests, no two alike
    if root == "mls-key-package":
        if dim != "mls:key_package:v1":
            return PAYLOAD_INVALID                        # the one leaf
        if refs and (set(refs) != {"also"} or set(refs["also"]) != {"cites"} or not isinstance(refs["also"]["cites"], list)
                     or len(refs["also"]["cites"]) != 1):
            return PAYLOAD_INVALID                        # beside the voice head set aside above, only the Commit its signer joined at, under cites (CC 5.1)
        # A reference alone cannot tell a Commit from another row: a cite of another family closes nothing, and no reader refuses the row for it.
    if root == "mls-commit":
        if dim != "mls:commit:v1" or "author" not in p or "head" not in refs:
            return PAYLOAD_INVALID                        # one member's, never counted; the roster head it realises (CC 5.1)
        if not set(refs) <= {"head", "prev", "further_prev", "also"} or ("further_prev" in refs and "prev" not in refs):
            return PAYLOAD_INVALID                        # the Commit it extends under prev, the other branch beside it
        if "also" in refs and set(refs["also"]) != {"cites"}:
            return PAYLOAD_INVALID                        # the KeyPackages it spends and the vouch withdrawals it follows stand under cites, and under no other role
        if "evidence_refs" in p and (p.get("mls") or {}).get("suite") != 61517:
            return PAYLOAD_INVALID                        # a tree blob only under the second suite (CC 5.1)
    if root == "observation-result":
        if not re.fullmatch(r"observation:result:(llm|search|http):v1", dim) or "subject_key_ids" in p:
            return PAYLOAD_INVALID                        # the three kinds; the node's own row, about no other key (CC 3.1.9.4)
        if "?" in p.get("endpoint", "") or p.get("endpoint", "").startswith("urn:ietf:params:oauth:ckt:"):
            return PAYLOAD_INVALID                        # a label: never the query, which can hold the question, and never a key
        if p.get("score") != {"answered": 1000000, "refused": 0, "failed": -1000000}.get(p.get("status")):
            return PAYLOAD_INVALID                        # the score is the one the status gives
        if ("response" in p) != ("evidence_refs" in p) or (p.get("status") == "answered" and "response" not in p):
            return PAYLOAD_INVALID                        # a call that brought nothing back states no response and cites nothing
        if "response" in p and p["response"]["digest"] not in p["evidence_refs"]:
            return PAYLOAD_INVALID                        # the bytes described are bytes the row cites
    if root == "location-proof":
        cid = p.get("cell_id", "")
        if dim != "location_proof:v1" or "refs" in p or not (isinstance(cid, str) and len(cid) == 15 and all(ch in "0123456789abcdef" for ch in cid)):
            return PAYLOAD_INVALID                        # the subject's own; 15 lower-case hex characters; names no row (CC 3.3.3)
        if (int(cid, 16) >> 52) & 0xF != p.get("cell_resolution"):
            return PAYLOAD_INVALID                        # the resolution is the one decoded from cell_id (CC 3.3.3)
        if "valid_until" in p and not p["valid_until"] > p["asserted_at"]:
            return PAYLOAD_INVALID                        # an end after its instant
    if root == "view-consent":
        if not re.fullmatch(r"view_consent:[a-z0-9][a-z0-9_.-]*:v[1-9][0-9]*", dim) or set(refs) != {"also"} or set(refs["also"]) != {"cites"} or len(refs["also"]["cites"]) != 1:
            return PAYLOAD_INVALID                        # names the one item it answers under cites, and no other row (CC 4.5.13)
    if root == "group-roster" and isinstance(p.get("cohort_subkind_payload", {}).get("geographic_constraint"), dict):
        g = p["cohort_subkind_payload"]["geographic_constraint"]
        cid = g.get("cell_id", "")
        if not (isinstance(cid, str) and len(cid) == 15 and all(ch in "0123456789abcdef" for ch in cid)) or (int(cid, 16) >> 52) & 0xF != g.get("cell_resolution"):
            return PAYLOAD_INVALID                        # the community's cell, its resolution the one decoded from it (CC 3.2)
    if root == "mls-welcome":
        if dim != "mls:welcome:v1" or set(refs) != {"also"} or set(refs["also"]) != {"cites"} or len(refs["also"]["cites"]) != 1:
            return PAYLOAD_INVALID                        # names the one Commit it follows under cites, and no head (CC 5.1)
        if not _welcome_message_ok(p.get("message")):
            return PAYLOAD_INVALID                        # [enc, ct], enc exactly 1120 bytes (CC 5.4.4)
    if root == "act-ack":
        acks = refs.get("also", {}).get("ack", [])
        if len(acks) > ACK_MAX:
            return ACK_TOO_MANY                           # at most 256 acts in one receipt (CC 3.1.3)
        if dim != "act:ack:v1" or not acks or "head" in refs:
            return PAYLOAD_INVALID                        # names the acts it acknowledges, and no head
    if root == "mesh-config-row":
        if dim != "mesh_config:%s:v1" % p.get("mesh_config_key") or "head" not in refs:
            return PAYLOAD_INVALID                        # the dimension's leaf is the key; the bundle in force under head (CC 4.2.1)
        if p["form"] == "emergency" and ("author" not in p or not p["asserted_at"] < p.get("valid_until", 0) <= p["asserted_at"] + MESH_CONFIG_EMERGENCY_MS):
            return PAYLOAD_INVALID                        # one holder's relief, ended at most 72 h after its instant (CC 4.2.1 rule (3))
        if p["form"] == "durable" and "author" in p:
            return PAYLOAD_INVALID                        # a durable setting is counted over the holders, with no author (CC 4.2.1)
    if root == "window-step":
        if dim not in ("window:held:v1", "window:landed:v1", "window:refused:v1"):
            return PAYLOAD_INVALID                        # the states are closed at held, landed and refused
        if dim == "window:held:v1" and ("election_id" in p) == ("target" in refs):
            return PAYLOAD_INVALID                        # the opener under target, or for an election its id and no opener (CC 4.5.13)
        if "election_id" in p and (dim != "window:held:v1" or not refs.get("also", {}).get("cites")):
            return PAYLOAD_INVALID                        # a held row alone states the id, and names the rows it is the digest of
        if "candidate" in p and "election_id" not in p:
            return PAYLOAD_INVALID                        # a grace is a window of an election
        if "head" in refs:
            return PAYLOAD_INVALID                        # neither a held row nor a landing names a head
        if dim == "window:held:v1":
            if "prev" in refs:
                return PAYLOAD_INVALID                    # a held row names no row under prev; it may name other rows
        else:
            if "prev" not in refs or set(refs) - {"target", "prev", "also"}:
                return PAYLOAD_INVALID                    # a landing names its signer's held row, and the opener where its window has one
            if "also" in refs and (set(refs["also"]) != {"cites"} or not refs["also"]["cites"]):
                return PAYLOAD_INVALID                    # the rows a landing counted stand under cites, and under no other role (the voice head is set aside above)
    if root == "objection-vote":
        if dim not in ("objection:assent:v1", "objection:raised:v1") or "answers" not in refs:
            return PAYLOAD_INVALID                        # the states are closed at assent and raised (CC 3.1.9.2)
        if "objects_to_attestation_id" in p or "dismisses_objection_id" in p:
            return PAYLOAD_INVALID                        # the row answered stands in refs.answers and nowhere else
    if root in ("moderator-ballot", "moderator-decline", "moderator-acceptance"):
        also = refs.get("also", {})
        want = {"moderator-ballot": "ballot:moderator:v1", "moderator-decline": "ballot:moderator_decline:v1",
                "moderator-acceptance": "ballot:moderator_acceptance:v1"}[root]
        if dim != want or not also.get("cites") or set(refs) - {"head", "further_heads", "also"}:
            return PAYLOAD_INVALID                        # the rows its id is the digest of under cites; no target (CC 4.5.13)
        if root != "moderator-acceptance" and ("head" in refs or "further_heads" in refs or "ack" in also):
            return PAYLOAD_INVALID                        # a ballot and a decline name no head and no set
        if root == "moderator-ballot" and len(p.get("ranks", [])) > ELECTION_RANKS:
            return PAYLOAD_INVALID                        # one to three ranks
        if root == "moderator-acceptance" and ("head" not in refs or not also.get("ack")):
            return PAYLOAD_INVALID                        # the roster under head, and the set it was counted over under ack
    if root == "moderation-ballot":
        if dim != "ballot:moderation_action:v1" or "answers" not in refs or set(refs) - {"answers", "head", "further_heads", "also"}:
            return PAYLOAD_INVALID                        # it answers one report; a head makes a for an approve-to-keep (CC 4.5.13)
    if root == "duty-lay-down" and ("target" not in refs or "head" not in refs or set(refs) - {"target", "head", "further_heads", "also"}):
        return PAYLOAD_INVALID                            # the row that seated the holder, and the roster head it acts from (CC 4.5.13)
    if root == "duty-seat-end":
        if dim != "duty_seat:end:v1" or "author" in p or "head" not in refs or "target" in refs or p.get("cohort_scope") != "community" or "score" in p:
            return PAYLOAD_INVALID                        # counted, with no author; it names the roster heads and no target (CC 4.5.13)
    if root == "grant-withdrawal" and ("target" not in refs or "head" not in refs or "author" in p):
        return PAYLOAD_INVALID                            # the grant withdrawn and the head the count acts from
    return None


UNIT_LEASE_MAX_MS = 86400 * 1000                         # unit_lease_max_secs (CC 2.7.11)
CAPS = ("compute", "read", "net_send", "submit", "sign", "store_write", "actuate")
EFFECTS = ("net_send", "submit", "sign", "store_write", "actuate")


def admission_unit_rule(p):
    """The static checks of an admission:unit payload (CC 2.7.11, CC 2.6.1.8 step 5): None, or its token."""
    if ("author" in p) == ("head" in p.get("refs", {})):
        return "admission_unit_malformed"
    caps = p.get("capabilities", [])
    if not caps or any(c not in CAPS for c in caps):
        return "admission_capability_unknown"
    if not p["asserted_at"] < p["valid_until"] <= p["asserted_at"] + UNIT_LEASE_MAX_MS:
        return "admission_lease_out_of_window"
    if "author" in p and any(c in EFFECTS for c in caps) and p.get("cohort_scope") != "self":
        return "admission_owner_row_not_self"               # an owner-alone row admits only on its author's own hosts
    return None


def admission_samples():
    """[(what, payload, expected)]: an authored and a counted row that pass, and one refusal per token.
    The answers that read other rows (the issuer's standing, a count not met, a head not held, which waits) are the
    host's and are run by formal/admission."""
    base = family_payloads()["admission-unit"][1]
    t = base["asserted_at"]
    counted = dict(_without(base, "author"), capabilities=["compute", "net_send"], refs={"head": _ref(8)})
    return [
        ("one person admits a unit that reads and computes, for a day", base, None),
        ("a group counts an effect over its head", counted, None),
        ("an author and a head both", dict(counted, author=iref(0)), "admission_unit_malformed"),
        ("neither an author nor a head", _without(base, "author"), "admission_unit_malformed"),
        ("a capability outside the seven", dict(base, capabilities=["compute", "shell"]), "admission_capability_unknown"),
        ("a lease of a day and a millisecond", dict(base, valid_until=t + UNIT_LEASE_MAX_MS + 1), "admission_lease_out_of_window"),
        ("a lease that ends as it opens", dict(base, valid_until=t), "admission_lease_out_of_window"),
        ("the owner's own row names an effect at self scope: it admits only on the owner's own hosts", dict(base, capabilities=["compute", "net_send"], cohort_scope="self"), None),
        ("a counted row at federation scope: a registry's admission for every host that accepts it", dict(counted, cohort_scope="federation"), None),
        ("one person's row names an effect at federation scope", dict(base, capabilities=["compute", "net_send"], cohort_scope="federation"), "admission_owner_row_not_self"),
    ]


def _receipt(service=b"ts-1"):
    """A schema-sample COSE receipt (RFC 9942): vds 1 (RFC9162_SHA256) protected, one inclusion proof under vdp."""
    return Tag(18, [cde({1: -7, 395: 1, 4: service}), {396: {-1: [bytes(32)]}}, None, bytes(64)])


def group_id(group_kind, founders, founded_at, nonce):
    """CC 3.3.4: a group's id, derived from its first version. founders: the key of every member it lists, a set."""
    pre = cde(["CEG-group/2", group_kind, sorted(set(founders), key=cde), founded_at, nonce])
    return "group-" + base64.urlsafe_b64encode(hashlib.sha256(pre).digest()).decode().rstrip("=")


def election_id_checks():
    """(line, problems): the id is a function of the room and the set of seatings, and of nothing else."""
    bad = []
    room = group_id("community", [iref(0), iref(1)], 1763078400000, bytes(range(32)))
    two, founding = [_ref(41), _ref(42)], [_ref(40)]
    known = {"two seatings": (election_id(room, two), ELECTION_ID_KNOWN[0]), "never seated": (election_id(room, founding), ELECTION_ID_KNOWN[1])}
    for what, (got, want) in known.items():
        if got[1].hex() != want:
            bad.append(f"election id known answer, {what}: {got[1].hex()}")
    if election_id(room, two) != election_id(room, list(reversed(two))) or election_id(room, two) != election_id(room, two + [two[0]]):
        bad.append("the election id moves with the order of its seatings, or with one named twice")
    if election_id(room, two) == election_id(room, founding) or election_id(room, two) == election_id(gref(1), two):
        bad.append("the election id does not move with its seatings or with its room")
    plant = lambda community, seatings: [-16, hashlib.sha256(cde(["CEG-election/1", community, list(seatings)])).digest()]
    if plant(room, two) == plant(room, list(reversed(two))):
        bad.append("deliberate break not caught: an id over the seatings as given did not move with their order")
    return ("election id: two known answers hold (two seatings; a room never seated); the id is one for every order of "
            "its seatings and moves with the room and the seatings; the planted break is caught"), bad


def gref(n):
    """A schema-sample group id: the form of group_id, over placeholder bytes."""
    return "group-" + chr(ord("A") + n) * 42 + "A"


GROUP_ID_NOT_OF_FOUNDING = "group_id_not_of_founding"


def group_id_rule(p):
    """CC 3.3.4, the rule of a group:roster payload the CDDL cannot state: None, or its token. A first version (the one
    that names no head) carries `nonce` and its `group` is the id derived from its own members; a later version
    carries no `nonce` and is judged by its descent."""
    first = "head" not in p.get("refs", {})
    if not first:
        return PAYLOAD_INVALID if "nonce" in p else None
    n = p.get("nonce")
    if not isinstance(n, bytes) or len(n) != 32:
        return PAYLOAD_INVALID
    want = group_id(p.get("group_kind"), [m["key"] for m in p.get("members", [])], p.get("founded_at"), n)
    return None if p.get("group") == want else GROUP_ID_NOT_OF_FOUNDING


def group_id_samples():
    """(what, payload, expected): a founding and the ways it is refused."""
    t = 1763078400000
    mem = sorted([{"key": iref(0), "joined_at": t, "role": "founder"}, {"key": iref(1), "joined_at": t, "role": "founder"}], key=cde)
    nonce = bytes(range(32))
    base = {"group_kind": "community", "name": "Austin", "version": 1, "members": mem, "founded_at": t,
            "consensus_protocol": "majority", "nonce": nonce, "asserted_at": t}
    gid = group_id("community", [iref(0), iref(1)], t, nonce)
    first = dict(base, group=gid)
    later = dict(_without(first, "nonce"), version=2, refs={"head": _ref(1)})
    return [
        ("a founding whose id is derived from it", first, None),
        ("the same founding with its members listed in the other order", dict(first, members=list(reversed(mem))), None),
        ("a later version, which carries no nonce", later, None),
        ("a founding under an id its founders chose", dict(first, group=gref(5)), GROUP_ID_NOT_OF_FOUNDING),
        ("a founding under the id of another kind of group", dict(first, group_kind="family"), GROUP_ID_NOT_OF_FOUNDING),
        ("a founding under the id of another founding instant", dict(first, founded_at=t + 1), GROUP_ID_NOT_OF_FOUNDING),
        ("a founding that lists a member its id does not cover", dict(first, members=sorted(mem + [{"key": iref(2), "joined_at": t}], key=cde)), GROUP_ID_NOT_OF_FOUNDING),
        ("a founding with no nonce", _without(first, "nonce"), PAYLOAD_INVALID),
        ("a founding whose nonce is 16 bytes", dict(first, nonce=bytes(16)), PAYLOAD_INVALID),
        ("a later version that carries a nonce", dict(later, nonce=nonce), PAYLOAD_INVALID),
    ]


def group_id_checks():
    """(line, problems): every sample gives its expected answer; a planted rule that trusts the id as given must be
    caught by at least one sample."""
    S, bad = group_id_samples(), []
    for what, p, want in S:
        if group_id_rule(p) != want:
            bad.append(f"group id sample: {what}: {group_id_rule(p)} where {want} was expected")
    # The known answer three implementations agree on (this generator, the verifier's, the store's): CIRISVerify
    # group_id_v1.json at commit 9518060, sha256 c796353db656a32110fdb7e9c429c9f3e015f396d992751d13030723e49c1249.
    known = group_id("community", [iref(0), iref(1)], 1763078400000, bytes(range(32)))
    if known != "group-8ezU3QIqqrhTRYMAeKoBxdDL3mmvmAnKC1_wsrnJ3hI":
        bad.append(f"group id known answer: {known}")
    if group_id("family", [iref(1), iref(0)], 1763078400000, bytes(range(32))) != "group-ODjNYdkE6CL7viHGk4mFJRvuPtXGic_pxf-1iMrufE0":
        bad.append("group id known answer for a family differs")
    planted = lambda p: None if group_id_rule(p) == GROUP_ID_NOT_OF_FOUNDING else group_id_rule(p)
    if all(planted(p) == want for _, p, want in S):
        bad.append("deliberate break not caught: a rule that takes a group's id as given passed every sample")
    return (f"group:roster id: {sum(w is None for *_, w in S)} samples pass, "
            f"{sum(w is not None for *_, w in S)} refused, each with its token; the planted break is caught"), bad


RECEIPT_MISSING = "admission_receipt_missing"


def receipt_rule(receipts, trusted):
    """CC 2.7.11: admitted code runs only once a receipt from a Transparency Service the host trusts is held.
    receipts: [{"wellformed", "service", "alg", "verifies"}] held for a statement of the admission:unit row; a receipt that
    is not a well-formed COSE receipt is ignored, never a fault of the statement. trusted: {service: alg} from the host
    owner's own edges of the class transparency (one hop, at the host's self scope). None, or (RECEIPT_MISSING, detail)."""
    held = [r for r in receipts if r.get("wellformed")]
    if not held:
        return RECEIPT_MISSING, "none"
    if any(r["service"] in trusted and r["alg"] == trusted[r["service"]] and r["verifies"] for r in held):
        return None
    if any(r["service"] in trusted for r in held):
        return RECEIPT_MISSING, "unverifiable"
    return RECEIPT_MISSING, "untrusted_service"


def receipt_checks():
    """(line, problems): a trusted receipt lets the unit run; none, an empty array, a malformed one (ignored), one under
    another alg, an unverifiable one and one from a service the host does not trust each wait; a planted rule that
    admits any receipt must be caught."""
    trusted = {"ts-1": -7}
    ok = lambda s="ts-1", alg=-7, v=True: {"wellformed": True, "service": s, "alg": alg, "verifies": v}
    malformed = {"wellformed": False}
    cases = [("a receipt from a service the host trusts", [ok()], None),
             ("a malformed receipt beside a trusted one", [malformed, ok()], None),
             ("no receipts member", [], (RECEIPT_MISSING, "none")),
             ("an empty receipts array", [], (RECEIPT_MISSING, "none")),
             ("a receipt that is no COSE_Sign1, ignored", [malformed], (RECEIPT_MISSING, "none")),
             ("a trusted service's receipt under another algorithm", [ok(alg=-8)], (RECEIPT_MISSING, "unverifiable")),
             ("a trusted service's receipt that does not verify", [ok(v=False)], (RECEIPT_MISSING, "unverifiable")),
             ("a receipt from a service the host does not trust", [ok(s="ts-9")], (RECEIPT_MISSING, "untrusted_service"))]
    bad = [f"receipt rule: {w}: {receipt_rule(r, trusted)} where {want} was expected"
           for w, r, want in cases if receipt_rule(r, trusted) != want]
    planted = lambda r, t: None if r else (RECEIPT_MISSING, "none")
    if all(planted(r, trusted) == want for _, r, want in cases):
        bad.append("deliberate break not caught: a rule admitting any receipt passed every receipt sample")
    return (f"receipts before admitted code runs: {sum(w is None for *_, w in cases)} run, "
            f"{sum(w is not None for *_, w in cases)} wait ({RECEIPT_MISSING}), a malformed receipt ignored; the planted break is caught"), bad


def admission_checks():
    """(line, problems): every sample gives its expected answer; a planted rule that drops the lease's bound must be
    caught by at least one sample."""
    S, bad = admission_samples(), []
    for what, p, want in S:
        if admission_unit_rule(p) != want:
            bad.append(f"admission sample: {what}: {admission_unit_rule(p)} where {want} was expected")
    planted = lambda p: None if admission_unit_rule(p) == "admission_lease_out_of_window" else admission_unit_rule(p)
    if all(planted(p) == want for _, p, want in S):
        bad.append("deliberate break not caught: a lease with no bound passed every admission sample")
    return (f"admission:unit: {sum(w is None for *_, w in S)} samples pass, "
            f"{sum(w is not None for *_, w in S)} refused, each with its token; the planted break is caught"), bad


def family_payload_rule_checks():
    """(line, problems): each valid payload passes its prose rules; each deliberate break is refused with the token."""
    bad, P = [], family_payloads()
    for root, (fam, p) in P.items():
        if family_payload_rule(root, p, fam) is not None:
            bad.append(f"{root} sample breaks its prose rule")
    if family_payload_rule("membership-reply", grant_reply(), "membership:.stage") is not None:
        bad.append("the reply to a grant breaks its prose rule")
    if family_payload_rule("membership-reply", grant_reply(dimension="membership:decline:v1")) is not None:
        bad.append("the decline of a grant breaks its prose rule")
    if family_payload_rule("capacity-factor", _without(P["capacity-factor"][1], "score", "confidence")) is not None:
        bad.append("an indeterminate factor row carrying the window's eleven breaks its prose rule")
    if family_payload_rule("capacity-factor", _without(P["capacity-factor"][1], "score", "confidence", "sample_size_gate", "n_eff_floor")) is not None:
        bad.append("an indeterminate factor row with no configured gate breaks its prose rule")
    if family_payload_rule("capacity-factor", dict(P["capacity-factor"][1], owner_binding=_ref(41),
                                                   refs={"also": {"cites": sorted([_ref(40), _ref(41)], key=cde)}})) is not None:
        bad.append("a factor row naming its owner-binding under cites breaks its prose rule")
    if family_payload_rule("holon-claim", holon_follows()) is not None:
        bad.append("a holon claim that names the row it follows breaks its prose rule")
    if family_payload_rule("holon-claim", holon_follows(refs={"prev": _ref(25), "further_prev": [_ref(26)]})) is not None:
        bad.append("a holon claim that names two heads of its group breaks its prose rule")
    if family_payload_rule("holon-claim", holon_follows(refs={"target": _ref(25)})) is not None:
        bad.append("a holon claim that supersedes the row it names breaks its prose rule")
    if family_payload_rule("holon-claim", holon_set()) is not None:
        bad.append("a holon claim for three readers together, with an enclosure, breaks its prose rule")
    if family_payload_rule("holon-claim", _without(holon_set(among="together"), "order")) is not None:
        bad.append("a holon claim for readers that read together breaks its prose rule")
    if family_payload_rule("holon-claim", holon_staked()) is not None:
        bad.append("a holon claim that names the stake it follows breaks its prose rule")
    if family_payload_rule("holon-claim", holon_staked(refs={"prev": _ref(25), "also": {"cites": [_ref(36)]}})) is not None:
        bad.append("a holon claim that follows its group's row and a stake breaks its prose rule")
    if family_payload_rule("holon-stake", dict(P["holon-stake"][1], refs={"prev": _ref(36)})) is not None:
        bad.append("a holon stake that names the row it follows breaks its prose rule")
    if family_payload_rule("leaf-vouch", dict(P["leaf-vouch"][1], leaves=[Tag(60, bytes(32))], refs={"also": {"voice": [_ref(30)]}})) is not None:
        bad.append("a room key's vouch of one entry breaks its prose rule")
    if family_payload_rule("leaf-vouch", dict(P["leaf-vouch"][1], valid_until=P["leaf-vouch"][1]["valid_from"] + 1)) is not None:
        bad.append("a vouch with a short term breaks its prose rule")
    if family_payload_rule("mls-commit", dict(P["mls-commit"][1], refs={"head": _ref(1), "also": {"cites": [_ref(34)]}})) is not None:
        bad.append("a group's first Commit breaks its prose rule")
    if family_payload_rule("mls-commit", dict(P["mls-commit"][1], mls={"gen": 1, "suite": 61517}, evidence_refs=[[-16, bytes([8]) * 32]])) is not None:
        bad.append("a second-suite Commit that names its tree blob breaks its prose rule")
    if family_payload_rule("mls-commit", dict(P["mls-commit"][1], refs=dict(P["mls-commit"][1]["refs"], further_prev=[_ref(36)]))) is not None:
        bad.append("a Commit that names two branches breaks its prose rule")
    if family_payload_rule("membership-reply", dict(P["membership-reply"][1], refs={"answers": _ref(20), "also": {"cites": [_ref(43)]}})) is not None:
        bad.append("an acceptance that names the joiner's KeyPackage breaks its prose rule")
    if family_payload_rule("location-proof", dict(P["location-proof"][1], valid_until=1763078400001, cohort_scope="community", community_id=gref(5))) is not None:
        bad.append("a location proof with an end, placed in a community, breaks its prose rule")
    if family_payload_rule("observation-result", observation_silent()) is not None:
        bad.append("a call that brought nothing back breaks its prose rule")
    if family_payload_rule("observation-result", dict(P["observation-result"][1], status="refused", score=0, response={"digest": [-16, bytes([7]) * 32], "size": 0})) is not None:
        bad.append("a refusal with an empty body breaks its prose rule")
    if family_payload_rule("observation-result", dict(P["observation-result"][1], evidence_refs=[[-16, bytes([6]) * 32], [-16, bytes([7]) * 32]])) is not None:
        bad.append("a result that cites further evidence beside its response breaks its prose rule")
    if family_payload_rule("observation-result", dict(P["observation-result"][1], cohort_scope="community", community_id=gref(5), refs={"head": _ref(1), "target": _ref(40)})) is not None:
        bad.append("a result placed in a room, replacing its signer's earlier row, breaks its prose rule")
    if family_payload_rule("view-consent", dict(P["view-consent"][1], dimension="view_consent:infohazard:v1")) is not None:
        bad.append("a viewer's consent to an infohazard breaks its prose rule")
    if family_payload_rule("group-roster", dict(P["group-roster"][1], cohort_subkind_payload={"geographic_constraint": {"cell_id": "85283473fffffff", "cell_resolution": 5}})) is not None:
        bad.append("a geographic community's constraint breaks its prose rule")
    if family_payload_rule("mls-key-package", dict(P["mls-key-package"][1], refs={"also": {"voice": [_ref(30)]}})) is not None:
        bad.append("a room key's KeyPackage breaks its prose rule")
    if family_payload_rule("mls-key-package", dict(P["mls-key-package"][1], refs={"also": {"cites": [_ref(33)]}})) is not None:
        bad.append("a KeyPackage that names the Commit its signer joined at breaks its prose rule")
    if family_payload_rule("mls-key-package", dict(P["mls-key-package"][1], refs={"also": {"cites": [_ref(33)], "voice": [_ref(30)]}})) is not None:
        bad.append("a KeyPackage that names its key-roster head and the Commit its signer joined at breaks its prose rule")
    if family_payload_rule("mls-commit", dict(P["mls-commit"][1], refs=dict(P["mls-commit"][1]["refs"], also={"cites": [_ref(34)], "voice": [_ref(30)]}))) is not None:
        bad.append("a Commit a roster key of a self signs, naming its key-roster head, breaks its prose rule")
    if family_payload_rule("mls-welcome", dict(P["mls-welcome"][1], refs={"also": {"cites": [_ref(35)], "voice": [_ref(30)]}})) is not None:
        bad.append("a Welcome a roster key of a self signs, naming its key-roster head, breaks its prose rule")
    if family_payload_rule("reconsideration-row", dict(P["reconsideration-row"][1], outcome="reversed", refs={"head": _ref(41), "target": _ref(39)})) is not None:
        bad.append("a ruling on a reconsideration breaks its prose rule")
    if family_payload_rule("quarantine-marker", dict(P["quarantine-marker"][1], dimension="quarantine:release:v1", refs={"target": _ref(42)})) is not None:
        bad.append("a quarantine release breaks its prose rule")
    if family_payload_rule("content-class-label", dict(_without(P["content-class-label"][1], "refs"), dimension="content_class:generated:v1")) is not None:
        bad.append("a producer's content class breaks its prose rule")
    if family_payload_rule("act-ack", dict(P["act-ack"][1], refs={"also": dict(P["act-ack"][1]["refs"]["also"], voice=[_ref(30)])})) is not None:
        bad.append("a receipt of a private room that names its signer's voice head breaks its prose rule")
    if family_payload_rule("objection-vote", dict(P["objection-vote"][1], dimension="objection:assent:v1")) is not None:
        bad.append("an assent breaks its prose rule")
    if family_payload_rule("mesh-config-row", P["mesh-config-row"][1]) is not None:
        bad.append("an emergency relief breaks its prose rule")
    if family_payload_rule("mesh-config-row", dict(_without(P["mesh-config-row"][1], "author", "valid_until"), form="durable")) is not None:
        bad.append("a durable setting breaks its prose rule")
    for what, q in (("the held row of an election's ballot window", election_window()),
                    ("the held row of a candidate's grace", election_window(candidate=iref(2))),
                    ("the landing of an election's window", window_landing(refs={"prev": _ref(28)})),
                    ("a landing in a private room, which names its voice head", window_landing(refs={"target": _ref(27), "prev": _ref(28), "also": {"cites": sorted([_ref(29), _ref(30)], key=cde), "voice": [_ref(31)]}})),
                    ("a landing in a private room that counted no row", window_landing(refs={"target": _ref(27), "prev": _ref(28), "also": {"voice": [_ref(31)]}})),
                    ("an approve-to-keep", dict(P["moderation-ballot"][1], refs={"answers": _ref(23), "head": _ref(9)})),
                    ("a ballot in a private room", dict(P["moderator-ballot"][1], refs={"also": dict(P["moderator-ballot"][1]["refs"]["also"], voice=[_ref(30)])}))):
        root = "window-step" if "window" in q["dimension"] else "moderation-ballot" if "moderation" in q["dimension"] else "moderator-ballot"
        if family_payload_rule(root, q) is not None:
            bad.append(f"{what} breaks its prose rule")
    for what, root, q in (
            ("a lay-down that names no seating row", "duty-lay-down", dict(P["duty-lay-down"][1], refs={"head": _ref(9)})),
            ("a lay-down that names no roster head", "duty-lay-down", dict(P["duty-lay-down"][1], refs={"target": _ref(1)})),
            ("an election's held row that names an opener", "window-step", election_window(refs={"target": _ref(27), "also": {"cites": [_ref(41)]}})),
            ("an election's held row that names no seating row", "window-step", election_window(refs={"also": {"voice": [_ref(30)]}})),
            ("a grace of no election", "window-step", dict(P["window-step"][1], candidate=iref(2))),
            ("a landing that states an election id", "window-step", window_landing(refs={"prev": _ref(28)}, election_id=election_id(gref(0), [_ref(41)]))),
            ("a landing with no held row", "window-step", window_landing(refs={"target": _ref(27)})),
            ("a landing that names two voice heads", "window-step", window_landing(refs={"target": _ref(27), "prev": _ref(28), "also": {"cites": [_ref(29)], "voice": sorted([_ref(31), _ref(32)], key=cde)}})),
            ("a landing in a private room that names a further role", "window-step", window_landing(refs={"target": _ref(27), "prev": _ref(28), "also": {"cites": [_ref(29)], "voice": [_ref(31)], "ack": [_ref(43)]}})),
            ("a ballot that names a head", "moderator-ballot", dict(P["moderator-ballot"][1], refs=dict(P["moderator-ballot"][1]["refs"], head=_ref(9)))),
            ("a ballot that names no seating row", "moderator-ballot", dict(P["moderator-ballot"][1], refs={"also": {"voice": [_ref(30)]}})),
            ("a ballot that names a set", "moderator-ballot", dict(P["moderator-ballot"][1], refs={"also": {"cites": [_ref(41)], "ack": [_ref(43)]}})),
            ("a decline under the ballot's dimension", "moderator-decline", dict(P["moderator-decline"][1], dimension="ballot:moderator:v1")),
            ("an acceptance with no roster", "moderator-acceptance", dict(P["moderator-acceptance"][1], refs=_without(P["moderator-acceptance"][1]["refs"], "head"))),
            ("an acceptance with no set", "moderator-acceptance", dict(P["moderator-acceptance"][1], refs={"head": _ref(9), "also": {"cites": [_ref(41)]}})),
            ("an acceptance that names a target", "moderator-acceptance", dict(P["moderator-acceptance"][1], refs=dict(P["moderator-acceptance"][1]["refs"], target=_ref(27)))),
            ("a moderation ballot that answers nothing", "moderation-ballot", dict(P["moderation-ballot"][1], refs={"head": _ref(9)})),
            ("a moderation ballot that names a target", "moderation-ballot", dict(P["moderation-ballot"][1], refs={"answers": _ref(23), "target": _ref(27)}))):
        if family_payload_rule(root, q) != PAYLOAD_INVALID:
            bad.append(f"deliberate break not caught: {what}")
    if family_payload_rule("window-step", window_landing()) is not None:
        bad.append("a landing breaks its prose rule")
    if family_payload_rule("window-step", window_landing(dimension="window:refused:v1", refs={"target": _ref(27), "prev": _ref(28)})) is not None:
        bad.append("a landing that counted no row breaks its prose rule")
    if family_payload_rule("window-step", dict(P["window-step"][1], refs={"target": _ref(27), "also": {"cites": [_ref(29)]}})) is not None:
        bad.append("a held row that names other rows breaks its prose rule")
    if family_payload_rule("trace-complete", dict(P["trace-complete"][1], refs={"also": {"cites": [_ref(25)]}})) is not None:
        bad.append("a trace of an agent with an occurrence row and no owner breaks its prose rule")
    if family_payload_rule("trace-complete", dict(P["trace-complete"][1], refs={"head": _ref(24)})) is not None:
        bad.append("a trace of an agent with an owner and no occurrence row breaks its prose rule")
    if family_payload_rule("membership-keeps", dict(P["membership-keeps"][1], refs=dict(P["membership-keeps"][1]["refs"], also={"cites": sorted([_ref(16), _ref(19)], key=cde)}))) is not None:
        bad.append("a keeps row that cites a second row breaks its prose rule")
    breaks = [
        ("membership-change", dict(P["membership-change"][1], dimension="membership:proposal:v1"), None),
        ("membership-change", _without(P["membership-change"][1], "joined_at"), None),
        ("membership-change", dict(P["membership-change"][1], refs={"also": {"cites": [_ref(3)]}}), None),
        ("group-roster", dict(P["group-roster"][1], community_id=gref(6)), None),                       # two groups in one row
        ("group-roster", dict(P["group-roster"][1], group_kind="family"), None),                        # a family's roster placed at community
        ("membership-change", dict(_without(P["membership-change"][1], "family_id"), cohort_scope="self"), None),   # a row of a group placed outside it
        ("membership-change", dict(P["membership-change"][1], family_id=gref(6)), None),
        ("membership-keeps", dict(P["membership-keeps"][1], community_id=gref(6)), None),
        ("membership-resignation", dict(P["membership-resignation"][1], community_id=gref(6)), None),
        ("key-grant", dict(P["key-grant"][1], community_id=gref(6)), None),                             # an epoch grant placed in another community
        ("custody-ack", _without(P["custody-ack"][1], "cohort_scope"), None),                           # a row placed at no scope
        ("act-ack", _without(P["act-ack"][1], "cohort_scope"), None),
        ("membership-keeps", dict(P["membership-keeps"][1], author=iref(0)), None),
        ("membership-keeps", dict(P["membership-keeps"][1], refs=_without(P["membership-keeps"][1]["refs"], "head")), None),
        ("membership-keeps", dict(P["membership-keeps"][1], refs=_without(P["membership-keeps"][1]["refs"], "also")), None),
        ("membership-keeps", dict(P["membership-keeps"][1], refs=_without(P["membership-keeps"][1]["refs"], "trusted_through")), None),
        ("membership-keeps", dict(P["membership-keeps"][1], dimension="membership:removal:v1"), None),
        ("membership-resignation", dict(P["membership-resignation"][1], dimension="membership:removal:v1"), None),
        ("membership-resignation", _without(P["membership-resignation"][1], "community_id"), None),
        ("membership-reply", dict(P["membership-reply"][1], cohort_scope="community"), None),
        ("config-row", dict(P["config-row"][1], family_id=gref(5)), None),
        ("consent-replication", dict(P["consent-replication"][1], attestation_prefixes=["observation:", "capacity:"]), None),
        ("consent-replication", dict(P["consent-replication"][1], cohorts=[{"scope": "self"}]), None),
        ("consent-replication", dict(P["consent-replication"][1], for_key_id=iref(6), cohorts=[{"scope": "family"}]), None),
        ("consent-replication", dict(P["consent-replication"][1], for_key_id=iref(6), cohorts=[{"scope": "self", "target": gref(5)}]), None),
        ("consent-replication", dict(P["consent-replication"][1], valid_until=P["consent-replication"][1]["asserted_at"]), None),
        ("consent-leaf", _without(P["consent-leaf"][1], "scope"), None),
        ("consent-leaf", dict(P["consent-leaf"][1], dimension="consent:state:revoked:v1"), None),
        ("consent-leaf", dict(P["consent-leaf"][1], dimension="consent:replication:v1"), None),
        ("config-row", dict(P["config-row"][1], dimension="capacity:load:v1"), None),
        ("capacity-factor", dict(P["capacity-factor"][1], dimension="capacity:honesty:v1"), None),
        ("capacity-factor", dict(P["capacity-factor"][1], dimension="capacity:composite:v1"), None),
        ("capacity-factor", dict(P["capacity-factor"][1], subject_key_ids=[iref(4), iref(5)]), None),
        ("capacity-factor", _without(P["capacity-factor"][1], "confidence"), None),
        ("capacity-factor", dict(P["capacity-factor"][1], refs={"also": {"cites": [_ref(41)]}}), None),
        ("capacity-factor", dict(P["capacity-factor"][1], refs={"also": {"cites": [_ref(40), _ref(40)]}}), None),
        ("capacity-factor", dict(P["capacity-factor"][1], consent_basis=[{"principal": iref(4), "paths": ["subject", "subject"], "grant": _ref(40)}]), None),
        ("capacity-factor", dict(P["capacity-factor"][1], window_from=P["capacity-factor"][1]["window_to"]), None),
        ("capacity-factor", _without(P["capacity-factor"][1], "score", "confidence", "projection"), None),
        ("capacity-composite", _without(P["capacity-composite"][1], "score", "confidence"), None),
        ("capacity-factor", dict(P["capacity-factor"][1], owner_binding=_ref(41)), None),
        ("capacity-relay-delivery", dict(P["capacity-relay-delivery"][1], models=["model-a"]), None),
        ("capacity-relay-delivery", dict(P["capacity-relay-delivery"][1], projection="trace_features:v2"), None),
        ("capacity-relay-delivery", dict(P["capacity-relay-delivery"][1], distinct_requesters=3), None),
        ("capacity-relay-delivery", dict(P["capacity-relay-delivery"][1], dimension="capacity:integrity:v1"), None),
        ("membership-resignation", dict(P["membership-resignation"][1], refs={"also": {"cites": [_ref(24)]}}), None),
        ("membership-resignation", dict(P["membership-resignation"][1], author=iref(0)), None),
        ("custody-ack", _without(P["custody-ack"][1], "size"), None),
        ("key-grant", _without(P["key-grant"][1], "minter"), None),
        ("key-grant", _without(P["key-grant"][1], "recipient_key"), None),
        ("key-grant", _without(dict(P["key-grant"][1], dimension="key_grant:content:v1", axis="content", at_rest_sha256=[-16, bytes(32)], owner=iref(0)), "recipient_key"), None),
        ("key-grant", dict(P["key-grant"][1], dimension="key_grant:content:v1"), None),
        ("key-grant", dict(P["key-grant"][1], wrap_algorithm=XWING_WRAP, wrapped_dek=bytes(1120)), None),
        ("key-grant", dict(P["key-grant"][1], wrap_algorithm=XWING_WRAP, wrapped_dek=bytes(1120 + 16)), None),
        ("delivery-ack", dict(P["delivery-ack"][1], stream_id="s2"), None),
        ("takedown-notice", dict(P["takedown-notice"][1], dimension="takedown_notice:steward_purge:v1",
                                 legal_basis="steward_purge"), None),
        ("takedown-notice", dict(purge_notice(), claimant=iref(0)), None),
        ("takedown-notice", _without(purge_notice(), "refs"), None),
        ("takedown-notice", _without(P["takedown-notice"][1], "claimant"), None),
        ("takedown-notice", dict(P["takedown-notice"][1], refs={"head": _ref(37)}), None),
        ("takedown-notice", _without(P["takedown-notice"][1], "community_id"), None),
        ("reconsideration-row", dict(P["reconsideration-row"][1], refs={"head": _ref(41)}), None),
        ("reconsideration-row", dict(P["reconsideration-row"][1], outcome="upheld"), None),
        ("reconsideration-row", dict(P["reconsideration-row"][1], dimension="moderation:rogue_vote:v1"), None),
        ("quarantine-marker", dict(P["quarantine-marker"][1], dimension="quarantine:release:v1"), None),
        ("quarantine-marker", dict(P["quarantine-marker"][1], family_id=gref(5)), None),
        ("slashing-verdict", dict(P["slashing-verdict"][1], dimension="quarantine:withhold:v1"), None),
        ("content-class-label", dict(P["content-class-label"][1], refs={"answers": _ref(38)}), None),
        ("content-class-label", dict(P["content-class-label"][1], dimension="cw_class:horror:v1"), None),
        ("group-roster", dict(P["group-roster"][1], version=1), None),
        ("canonical-rebind", dict(P["canonical-rebind"][1], refs={"also": {"cites": [_ref(9)]}}), None),
        ("deferral-response", dict(P["deferral-response"][1], reason_digest=[-16, bytes([7]) * 32]), None),
        ("build-manifest-row", dict(P["build-manifest-row"][1], refs={"also": {"cites": [_ref(9)]}}), None),
        ("build-manifest-row", dict(P["build-manifest-row"][1], evidence_refs=[[-16, bytes([8]) * 32]]), None),
        ("build-manifest-row", dict(P["build-manifest-row"][1], dimension="provenance:slsa:3:v1"), None),
        ("file-manifest-row", dict(P["file-manifest-row"][1], refs={"also": {"cites": [_ref(9)]}}), None),
        ("file-manifest-row", dict(P["file-manifest-row"][1], evidence_refs=[[-16, bytes([8]) * 32]]), None),
        ("file-manifest-row", dict(P["file-manifest-row"][1], dimension="provenance:build_manifest:python-any:v1"), None),
        ("build-approval-row", dict(P["build-approval-row"][1], refs={"head": _ref(9), "also": {"stands_on": [_ref(15)]}}), None),
        ("build-approval-row", dict(P["build-approval-row"][1], refs={"also": {"stands_on": [_ref(15)], "cites": [_ref(17)]}}), None),
        ("build-approval-row", dict(P["build-approval-row"][1], dimension="agent_files:adapter:python-any:v1"), None),
        ("trust-confers", dict(P["trust-confers"][1], refs={"also": {"cites": [_ref(9)]}}), None),
        ("trust-confers", dict(P["trust-confers"][1], author=iref(0)), None),
        ("trust-confers", dict(P["trust-confers"][1], projects=["ciris-verify", "ciris-verify"]), None),
        ("trust-confers", dict(P["trust-confers"][1], dimension="trust:accepts:v1"), None),
        ("membership-reply", dict(P["membership-reply"][1], refs={"also": {"cites": [_ref(20)]}}), None),
        ("membership-reply", dict(P["membership-reply"][1], refs={"answers": _ref(20), "target": _ref(20)}), None),
        ("membership-reply", dict(P["membership-reply"][1], refs={"answers": _ref(20), "head": _ref(1)}), None),
        ("membership-reply", dict(P["membership-reply"][1], proposal_hash=[-16, bytes([7]) * 32]), None),
        ("membership-reply", dict(P["membership-reply"][1], dimension="membership:proposal:v1"), None),
        ("membership-reply", grant_reply(refs={"answers": _ref(15), "head": _ref(9)}), None),
        ("membership-reply", grant_reply(refs={"also": {"cites": [_ref(15)]}}), None),
        ("trust-accepts", dict(P["trust-accepts"][1], refs={"head": _ref(9)}), None),
        ("trust-accepts", dict(P["trust-accepts"][1], scope=["infra:serve"]), None),
        ("trust-accepts", service_edge(attached_head_digest=[-16, bytes([7]) * 32]), None),
        ("trust-accepts", _without(service_edge(), "service_key"), None),
        ("trust-accepts", dict(admission_edge(), service_key={1: 2, 3: -7, -1: 1, -2: bytes(32), -3: bytes(32)}), None),
        ("owner-binding", dict(P["owner-binding"][1], dimension="self:delegates_to:v1"), None),
        ("owner-binding", dict(P["owner-binding"][1], scope=["infra:serve", "infra:attest", "infra:serve"]), None),
        ("owner-binding", dict(P["owner-binding"][1], delegation_valid_until=P["owner-binding"][1]["asserted_at"]), None),
        ("owner-binding", dict(P["owner-binding"][1], delegation_valid_from=P["owner-binding"][1]["asserted_at"] + 2 * 86400000), None),
        ("owner-binding", dict(P["owner-binding"][1], community_id=gref(5)), None),
        ("owner-binding", dict(P["owner-binding"][1], cohort_scope="family"), None),
        ("owner-binding", dict(P["owner-binding"][1], refs={"head": _ref(24)}), None),
        ("owner-binding", org_binding(refs={"head": _ref(24), "also": {"cites": [_ref(9)]}}), None),
        ("owner-binding", _without(org_binding(), "refs"), None),
        ("owner-binding", _without(org_binding(), "community_id"), None),
        ("owner-binding", dict(P["owner-binding"][1], contact_code=contact_code()), None),
        ("holon-claim", dict(P["holon-claim"][1], dimension="holon:claim:v2"), None),
        ("holon-claim", dict(P["holon-claim"][1], dimension="holon:declaration:v1"), None),
        ("holon-claim", dict(P["holon-claim"][1], declaration=[-16, bytes([9]) * 32]), None),
        ("holon-claim", dict(P["holon-claim"][1], cut=[-16, bytes([9]) * 32]), None),
        ("holon-claim", dict(P["holon-claim"][1], evidence_refs=[[-16, bytes([6]) * 32], [-16, bytes([7]) * 32], [-16, bytes([8]) * 32]]), None),
        ("holon-claim", dict(P["holon-claim"][1], readers=["sample.b", "sample.a"]), None),
        ("holon-claim", dict(P["holon-claim"][1], readers=["sample.a", "sample.a"]), None),
        ("holon-claim", dict(P["holon-claim"][1], among="together"), None),
        ("holon-claim", _without(holon_set(), "among"), None),
        ("holon-claim", _without(holon_set(), "order"), None),
        ("holon-claim", holon_set(among="any"), None),
        ("holon-claim", dict(P["holon-claim"][1], order=["sample.reader"]), None),
        ("holon-claim", _without(P["holon-claim"][1], "reader"), None),
        ("holon-claim", holon_set(reader="sample.a"), None),
        ("holon-claim", holon_set(body={"bound": Tag(4, [-2, 5]), "bound_lo": Tag(4, [-3, 125]), "bound_hi": Tag(4, [-3, 126]), "exact": "q_sqrt2", "unit": "ratio", "basis": "price"}), None),
        ("holon-claim", holon_set(body={"bound_lo": Tag(4, [-3, 125]), "bound_hi": Tag(4, [-3, 126]), "unit": "ratio", "basis": "price"}), None),
        ("holon-claim", holon_set(body={"bound_lo": Tag(4, [-3, 125]), "exact": "q_sqrt2", "unit": "ratio", "basis": "price"}), None),
        ("holon-claim", holon_set(body={"unit": "ratio", "basis": "price"}), None),
        ("holon-claim", holon_staked(refs={"also": {"cites": [_ref(36), _ref(37)]}}), None),
        ("holon-claim", holon_staked(refs={"also": {"ack": [_ref(36)]}}), None),
        ("holon-claim", holon_staked(refs={"also": {"cites": [_ref(36)], "ack": [_ref(37)]}}), None),
        ("trace-complete", dict(P["trace-complete"][1], manifest={"schema": "trace_manifest:v1", "content_hash": "sha256:" + "ab" * 32, "byte_len": 70000, "component_count": 12}), None),
        ("trace-complete", _without(P["trace-complete"][1], "trace"), None),
        ("trace-complete", dict(P["trace-complete"][1], refs={"target": _ref(24)}), None),
        ("holon-stake", dict(P["holon-stake"][1], dimension="holon:claim:v1"), None),
        ("holon-stake", dict(P["holon-stake"][1], dimension="holon:stake:v2"), None),
        ("holon-stake", dict(P["holon-stake"][1], score=0), None),
        ("holon-stake", dict(P["holon-stake"][1], score=500000), None),
        ("holon-stake", dict(P["holon-stake"][1], refs={"head": _ref(9)}), None),
        ("holon-stake", dict(P["holon-stake"][1], refs={"also": {"cites": [_ref(36)]}}), None),
        ("holon-stake", dict(P["holon-stake"][1], refs={"further_prev": [_ref(26)]}), None),
        ("holon-stake", dict(P["holon-stake"][1], cohort_scope="community"), None),
        ("study-statement", dict(P["study-statement"][1], dimension="study:statement:v2"), None),
        ("study-statement", dict(P["study-statement"][1], dimension="holon:stake:v1"), None),
        ("study-statement", dict(P["study-statement"][1], score=0), None),
        ("study-statement", dict(P["study-statement"][1], refs={"head": _ref(9)}), None),
        ("study-statement", dict(P["study-statement"][1], refs={"also": {"stands_on": [_ref(36)]}}), None),
        ("study-statement", dict(P["study-statement"][1], refs={"further_prev": [_ref(26)]}), None),
        ("study-statement", dict(P["study-statement"][1], cohort_scope="community"), None),
        ("study-comparison", dict(P["study-comparison"][1], dimension="study:comparison:v2"), None),
        ("study-comparison", dict(P["study-comparison"][1], dimension="holon:stake:v1"), None),
        ("study-comparison", dict(P["study-comparison"][1], score=0), None),
        ("study-comparison", dict(P["study-comparison"][1], refs={"head": _ref(9)}), None),
        ("study-comparison", dict(P["study-comparison"][1], refs={"also": {"stands_on": [_ref(36)]}}), None),
        ("study-comparison", dict(P["study-comparison"][1], refs={"further_prev": [_ref(26)]}), None),
        ("study-comparison", dict(P["study-comparison"][1], cohort_scope="community"), None),
        ("study-link", dict(P["study-link"][1], dimension="study:link:v2"), None),
        ("study-link", dict(P["study-link"][1], dimension="holon:stake:v1"), None),
        ("study-link", dict(P["study-link"][1], score=0), None),
        ("study-link", dict(P["study-link"][1], refs={"head": _ref(9)}), None),
        ("study-link", dict(P["study-link"][1], refs={"also": {"stands_on": [_ref(36)]}}), None),
        ("study-link", dict(P["study-link"][1], refs={"further_prev": [_ref(26)]}), None),
        ("study-link", dict(P["study-link"][1], cohort_scope="community"), None),
        ("study-use", dict(P["study-use"][1], dimension="study:use:v2"), None),
        ("study-use", dict(P["study-use"][1], dimension="holon:stake:v1"), None),
        ("study-use", dict(P["study-use"][1], score=0), None),
        ("study-use", dict(P["study-use"][1], refs={"head": _ref(9)}), None),
        ("study-use", dict(P["study-use"][1], refs={"also": {"stands_on": [_ref(36)]}}), None),
        ("study-use", dict(P["study-use"][1], refs={"further_prev": [_ref(26)]}), None),
        ("study-use", dict(P["study-use"][1], cohort_scope="community"), None),
        ("observation-result", dict(P["observation-result"][1], dimension="observation:result:mail:v1"), None),
        ("observation-result", dict(P["observation-result"][1], dimension="observation:reachability:v1"), None),
        ("observation-result", dict(P["observation-result"][1], subject_key_ids=[iref(4)]), None),
        ("observation-result", dict(P["observation-result"][1], endpoint="api.example.org/search?q=a+question"), None),
        ("observation-result", dict(P["observation-result"][1], endpoint=iref(4)), None),
        ("observation-result", dict(P["observation-result"][1], score=0), None),
        ("observation-result", dict(P["observation-result"][1], status="failed"), None),
        ("observation-result", _without(P["observation-result"][1], "response", "evidence_refs"), None),
        ("observation-result", _without(P["observation-result"][1], "evidence_refs"), None),
        ("observation-result", observation_silent(evidence_refs=[[-16, bytes([7]) * 32]]), None),
        ("observation-result", dict(P["observation-result"][1], evidence_refs=[[-16, bytes([6]) * 32]]), None),
        ("observation-result", dict(P["observation-result"][1], cohort_scope="community"), None),
        ("holon-claim", dict(P["holon-claim"][1], score=0), None),
        ("holon-claim", dict(P["holon-claim"][1], score=500000), None),
        ("holon-claim", dict(P["holon-claim"][1], refs={"head": _ref(9)}), None),
        ("holon-claim", holon_follows(refs={"prev": _ref(25), "head": _ref(9)}), None),
        ("holon-claim", dict(P["holon-claim"][1], refs={"target": _ref(25), "head": _ref(9)}), None),
        ("holon-claim", dict(P["holon-claim"][1], refs={"answers": _ref(25)}), None),
        ("holon-claim", dict(P["holon-claim"][1], refs={"further_prev": [_ref(26)]}), None),
        ("holon-claim", dict(P["holon-claim"][1], body=dict(P["holon-claim"][1]["body"], realised=Tag(4, [-1, 3]))), None),
        ("holon-claim", dict(P["holon-claim"][1], body=dict(P["holon-claim"][1]["body"], basis="realised")), None),
        ("holon-claim", dict(P["holon-claim"][1], holon="Sample.Holon"), None),
        ("leaf-vouch", dict(P["leaf-vouch"][1], dimension="mls:leaf_vouch:v2"), None),
        ("leaf-vouch", dict(P["leaf-vouch"][1], valid_until=P["leaf-vouch"][1]["valid_from"] + LEAF_VOUCH_MAX_MS + 1), None),
        ("leaf-vouch", dict(P["leaf-vouch"][1], valid_until=P["leaf-vouch"][1]["valid_from"]), None),
        ("leaf-vouch", dict(P["leaf-vouch"][1], refs={"head": _ref(9)}), None),
        ("leaf-vouch", dict(P["leaf-vouch"][1], refs={"also": {"cites": [_ref(9)]}}), None),
        ("leaf-vouch", dict(P["leaf-vouch"][1], leaves=[Tag(60, bytes(32))] * 8), None),
        ("leaf-vouch", dict(P["leaf-vouch"][1], leaves=[Tag(60, bytes([i]) * 32) for i in range(2)]), None),
        ("mls-key-package", dict(P["mls-key-package"][1], dimension="mls:key_package:v2"), None),
        ("mls-key-package", dict(P["mls-key-package"][1], refs={"also": {"cites": sorted([_ref(33), _ref(34)], key=cde)}}), None),
        ("mls-key-package", dict(P["mls-key-package"][1], refs={"also": {"cites": _ref(33)}}), None),
        ("mls-key-package", dict(P["mls-key-package"][1], refs={"also": {"ack": [_ref(33)]}}), None),
        ("mls-key-package", dict(P["mls-key-package"][1], refs={"head": _ref(33)}), None),
        ("mls-key-package", dict(P["mls-key-package"][1], refs={"prev": _ref(33)}), None),
        ("mls-key-package", dict(P["mls-key-package"][1], refs={"target": _ref(33), "also": {"cites": [_ref(33)]}}), None),
        ("mls-key-package", _without(P["mls-key-package"][1], "community_id"), None),
        ("mls-commit", dict(P["mls-commit"][1], dimension="mls:welcome:v1"), None),
        ("mls-commit", _without(P["mls-commit"][1], "author"), None),
        ("mls-commit", dict(P["mls-commit"][1], refs={"prev": _ref(33)}), None),
        ("mls-commit", dict(P["mls-commit"][1], refs={"head": _ref(1), "further_prev": [_ref(36)]}), None),
        ("mls-commit", dict(P["mls-commit"][1], refs=dict(P["mls-commit"][1]["refs"], answers=_ref(33))), None),
        ("mls-commit", dict(P["mls-commit"][1], refs=dict(P["mls-commit"][1]["refs"], also={"ack": [_ref(34)]})), None),
        ("mls-commit", dict(P["mls-commit"][1], evidence_refs=[[-16, bytes([8]) * 32]]), None),
        ("mls-commit", dict(P["mls-commit"][1], refs=dict(P["mls-commit"][1]["refs"], also={"cites": [_ref(34)], "voice": [_ref(30), _ref(31)]})), None),
        ("mls-key-package", dict(P["mls-key-package"][1], refs={"also": {"voice": [_ref(30), _ref(31)]}}), None),
        ("mls-welcome", dict(P["mls-welcome"][1], refs={"also": {"cites": [_ref(35)], "voice": [_ref(30), _ref(31)]}}), None),
        ("location-proof", dict(P["location-proof"][1], cell_resolution=5), None),
        ("location-proof", dict(P["location-proof"][1], cell_id="872830828FFFFFF"), None),
        ("location-proof", dict(P["location-proof"][1], dimension="location_proof:v2"), None),
        ("location-proof", dict(P["location-proof"][1], valid_until=1763078400000), None),
        ("location-proof", dict(P["location-proof"][1], refs={"also": {"cites": [_ref(44)]}}), None),
        ("view-consent", dict(P["view-consent"][1], refs={"also": {"cites": sorted([_ref(44), _ref(45)], key=cde)}}), None),
        ("view-consent", dict(P["view-consent"][1], refs={"target": _ref(44)}), None),
        ("view-consent", dict(P["view-consent"][1], dimension="view_consent:reported"), None),
        ("group-roster", dict(P["group-roster"][1], cohort_subkind_payload={"geographic_constraint": {"cell_id": "85283473fffffff", "cell_resolution": 7}}), None),
        ("mls-welcome", dict(P["mls-welcome"][1], dimension="mls:commit:v1"), None),
        ("mls-welcome", dict(P["mls-welcome"][1], refs={"head": _ref(1), "also": {"cites": [_ref(35)]}}), None),
        ("mls-welcome", dict(P["mls-welcome"][1], refs={"also": {"cites": sorted([_ref(35), _ref(36)], key=cde)}}), None),
        ("mls-welcome", dict(P["mls-welcome"][1], refs={"prev": _ref(35)}), None),
        ("mls-welcome", dict(P["mls-welcome"][1], message=bytes(1120 + 3373 + 64)), None),
        ("mls-welcome", dict(P["mls-welcome"][1], message=cde([bytes(1119), bytes(64)])), None),
        ("mls-welcome", dict(P["mls-welcome"][1], message=cde([bytes(1120), bytes(64), bytes(1)])), None),
        ("mls-welcome", dict(P["mls-welcome"][1], message=cde([bytes(1120), "ct"])), None),
        ("act-ack", dict(P["act-ack"][1], refs={"also": {"cites": [_ref(21)]}}), None),
        ("act-ack", dict(P["act-ack"][1], refs={"also": dict(P["act-ack"][1]["refs"]["also"], voice=sorted([_ref(30), _ref(31)], key=cde))}), None),
        ("act-ack", dict(P["act-ack"][1], refs={"also": {"voice": [_ref(30)]}}), None),
        ("act-ack", dict(P["act-ack"][1], refs=dict(P["act-ack"][1]["refs"], head=_ref(1))), None),
        ("objection-vote", dict(P["objection-vote"][1], refs={"also": {"cites": [_ref(23)]}}), None),
        ("objection-vote", dict(P["objection-vote"][1], objects_to_attestation_id="a-1"), None),
        ("objection-vote", dict(P["objection-vote"][1], dismisses_objection_id="a-1"), None),
        ("objection-vote", dict(P["objection-vote"][1], dimension="objection:proposal:v1"), None),
        ("objection-vote", dict(P["objection-vote"][1], dimension="objection:dismissed:v1"), None),
        ("mesh-config-row", dict(P["mesh-config-row"][1], mesh_config_key="antientropy.page_limit"), None),
        ("mesh-config-row", dict(P["mesh-config-row"][1], refs={"also": {"stands_on": [_ref(15)]}}), None),
        ("mesh-config-row", _without(P["mesh-config-row"][1], "valid_until"), None),
        ("mesh-config-row", dict(P["mesh-config-row"][1], valid_until=P["mesh-config-row"][1]["asserted_at"] + MESH_CONFIG_EMERGENCY_MS + 1), None),
        ("mesh-config-row", _without(P["mesh-config-row"][1], "author"), None),
        ("mesh-config-row", dict(P["mesh-config-row"][1], form="durable"), None),
        ("window-step", dict(P["window-step"][1], refs={"target": _ref(27), "prev": _ref(28)}), None),
        ("window-step", dict(P["window-step"][1], refs={"target": _ref(27), "head": _ref(9)}), None),
        ("window-step", dict(P["window-step"][1], refs={"also": {"ack": [_ref(27)]}}), None),
        ("window-step", dict(P["window-step"][1], dimension="window:open:v1"), None),
        ("window-step", dict(P["window-step"][1], dimension="window:lapsed:v1"), None),
        ("window-step", window_landing(dimension="window:confirmed:v1"), None),
        ("window-step", window_landing(refs={"target": _ref(27)}), None),
        ("window-step", window_landing(refs={"target": _ref(27), "also": {"cites": [_ref(29)]}}), None),
        ("window-step", window_landing(refs={"target": _ref(27), "prev": _ref(28), "head": _ref(9)}), None),
        ("window-step", window_landing(refs={"target": _ref(27), "prev": _ref(28), "answers": _ref(29)}), None),
        ("window-step", window_landing(refs={"target": _ref(27), "prev": _ref(28), "also": {"ack": [_ref(28)]}}), None),
        ("window-step", window_landing(refs={"target": _ref(27), "prev": _ref(28), "also": {"cites": [_ref(29)], "ack": [_ref(28)]}}), None),
        ("window-step", window_landing(refs={"target": _ref(27), "prev": _ref(28), "further_prev": [_ref(31)]}), None),
        ("duty-seat-end", dict(P["duty-seat-end"][1], author=iref(1)), None),
        ("duty-seat-end", dict(P["duty-seat-end"][1], refs={"head": _ref(9), "target": _ref(15)}), None),
        ("duty-seat-end", dict(P["duty-seat-end"][1], refs={}), None),
        ("duty-seat-end", dict(P["duty-seat-end"][1], score=1000000), None),
        ("grant-withdrawal", dict(P["grant-withdrawal"][1], refs={"target": _ref(15)}), None),
        ("grant-withdrawal", dict(P["grant-withdrawal"][1], refs={"head": _ref(9)}), None),
        ("holon-claim", dict(P["holon-claim"][1], cohort_scope="community"), None),
    ]
    caught = 0
    for root, p, fam in breaks:
        if family_payload_rule(root, p, fam) == (TRACE_SHAPE if root == "trace-complete" else PAYLOAD_INVALID):
            caught += 1
        else:
            bad.append(f"deliberate break not caught: a {root} payload the prose refuses passed")
    # A retired family (CC 3.1.3): a valid payload under its label is refused by the label, before any payload rule.
    if family_payload_rule("membership-change", P["membership-change"][1], "cosign:.state") != FAMILY_UNREGISTERED:
        bad.append("deliberate break not caught: a statement labelled cosign:.state was not refused as an unregistered family")
    # At most 64 tips on any row (CC 3.1.3.2): 64 pass, 65 are refused by name, on a keeps row and on a removal.
    tips = lambda n: sorted([_ref(100 + i) for i in range(n)], key=cde)
    keeps, change = P["membership-keeps"][1], P["membership-change"][1]
    removal = dict(_without(change, "joined_at"), dimension="membership:removal:v1", removed_at=change["effective_at"])
    with_tips = lambda p, n: dict(p, refs=dict(p["refs"], trusted_through=tips(n)))
    for what, root, p in (("keeps row", "membership-keeps", keeps), ("removal", "membership-change", removal),
                          ("eviction", "occurrence-revocation", P["occurrence-revocation"][1])):
        if family_payload_rule(root, with_tips(p, TIPS_MAX)) is not None:
            bad.append(f"a {what} with {TIPS_MAX} tips breaks its prose rule")
        if family_payload_rule(root, with_tips(p, TIPS_MAX + 1)) != TIPS_TOO_MANY:
            bad.append(f"deliberate break not caught: a {what} with {TIPS_MAX + 1} tips was not refused {TIPS_TOO_MANY}")
    # At most 256 acts in one receipt (CC 3.1.3): 256 pass, 257 are refused by name.
    acks = lambda n: dict(P["act-ack"][1], refs={"also": {"ack": sorted([[2, [-16, i.to_bytes(32, "big")]] for i in range(n)], key=cde)}})
    if family_payload_rule("act-ack", acks(ACK_MAX)) is not None:
        bad.append(f"a receipt of {ACK_MAX} acts breaks its prose rule")
    if family_payload_rule("act-ack", acks(ACK_MAX + 1)) != ACK_TOO_MANY:
        bad.append(f"deliberate break not caught: a receipt of {ACK_MAX + 1} acts was not refused {ACK_TOO_MANY}")
    return (f"family payload rules: {len(P)} samples pass; {caught} breaks refused {PAYLOAD_INVALID}, or {TRACE_SHAPE} on a trace; "
            f"{TIPS_MAX + 1} tips on a keeps row, a removal and an eviction refused {TIPS_TOO_MANY}, {TIPS_MAX} pass; "
            f"a receipt of {ACK_MAX + 1} acts refused {ACK_TOO_MANY}, {ACK_MAX} pass; "
            f"a statement labelled with the retired family cosign:.state is refused {FAMILY_UNREGISTERED}"), bad


def family_cddl_checks(text, ftext):
    """(lines, problems): the family payload rules (FAMILY_CDDL, over the rules of CDDL) parse, and one valid payload of
    each validates and the broken ones are refused, with the `cddl` gem when present."""
    tool = find_tool("cddl")
    if not tool:
        return [f"cddl not installed: {os.path.relpath(FAMILY_CDDL, ROOT)} is not parsed here"], []
    lines, bad, ok_n, ref_n = [], [], 0, 0
    both = text + "\n" + ftext
    with tempfile.TemporaryDirectory() as d:
        src, f = os.path.join(d, "both.cddl"), os.path.join(d, "sample.cbor")
        open(src, "w", encoding="utf-8").write(both)
        r = subprocess.run([tool, src, "generate"], capture_output=True, text=True)
        if r.returncode:
            return lines, [f"{os.path.relpath(FAMILY_CDDL, ROOT)} does not parse with the schema: {(r.stderr or r.stdout).strip()[:300]}"]
        lines.append(f"{os.path.relpath(FAMILY_CDDL, ROOT)} parses with the schema")
        fam = list(family_payload_samples())
        jobs = []
        for root, what, ok, broken in fam:
            rp = os.path.join(d, root + ".cddl")
            if not os.path.exists(rp):
                open(rp, "w", encoding="utf-8").write(f"sample-root = {root}\n" + both)
            jobs.append((rp, ok))
            jobs += [(rp, blob) for _, blob in broken]
        res = iter(validate_all(tool, jobs))
        for root, what, ok, broken in fam:
            rc, msg = next(res)
            if rc:
                bad.append(f"{what} sample does not validate: {msg}")
            else:
                ok_n += 1
            for why, blob in broken:
                if next(res)[0] == 0:
                    bad.append(f"deliberate break not caught: {why} validated")
                else:
                    ref_n += 1
    lines.append(f"{ok_n} family payload samples validate, one per family rule; {ref_n} broken ones are refused")
    return lines, bad


# ---------------------------------------------------------------- the family payload schema, emitted from the table
FAMILY_OBJECTS = ("roster", "membership", "occurrence_revocation", "revocation", "takedown", "custody", "key_grant", "delivery_ack",
                  "occurrence", "amendment", "deferral", "deferral_request", "rebind", "admission", "trust_accepts",
                  "build_manifest", "file_manifest", "build_approval", "grant", "grant_withdrawal", "duty_seat_end", "duty_lay_down", "receipt", "objection", "moderator_ballot", "moderator_decline", "moderator_acceptance", "moderation_ballot", "owner_binding", "holon_claim", "holon_stake", "study_statement", "study_comparison", "study_link", "study_use", "observation_result", "trace", "leaf_vouch", "window_step", "mesh_config",
                  "consent_replication", "consent", "config", "capacity_factor", "capacity_composite", "capacity_relay", "mls_key_package", "mls_commit", "mls_welcome",
                  "reconsideration", "quarantine", "slashing", "content_class", "content_body", "location_proof", "view_consent")
FAMILY_RULE_HEAD = {
    "group-roster": "group:roster: a counted row, with no author; sub is the group's identity reference.",
    "roster-member": "A member of a roster version: a closed map.",
    "membership-change": "membership:{stage}, the stages widening and removal: counted, with no author; sub is the member.",
    "membership-keeps": "membership:keeps (CC 3.1.3.2): counted over the roster head refs.head names, with no author; sub is the member whose content it keeps. Among the rows it cites, exactly one is a removal or resignation row of that member, and it names 1 to 64 tips.",
    "membership-resignation": "membership:resignation (CC 3.1.3.2, CC 3.3.4): authored by the leaving member alone, with no count; author and sub are the member. It names the roster head it acts from in refs.head, and is no head itself.",
    "consent-replication": "consent:replication:{version} (CC 3.3.7): authored by the granting node, or by the owner on an owner's grant, which names its node in for_key_id; type scores; sub is the recipient peer, the one entry of subject_key_ids. At federation it cites the federation owner-binding of each of its two nodes.",
    "replication-cohort": "An entry of an owner's cohort allow list (CC 3.3.7): a closed map; target is absent on self.",
    "consent-leaf": "consent:{leaf} other than replication (CC 3.3.1): authored by the emitter the leaf's class names; type scores; sub is the subject. scope is on consent:state:granted and on no other leaf.",
    "config-row": "config:{scope} (CC 3.1.9, CC 3.4.5): authored by the node or its live owner; type scores; sub is the node. The configuration value is the body.",
    "capacity-factor": "capacity:{factor} (CC 3.1.8.1, CC 3.4.5): authored by the scorer, never the subject; type scores; sub is the subject, the one entry of subject_key_ids. score and confidence both or neither; neither is an indeterminate result, which carries consent_basis and the ten measures of the window. refs cites each grant consent_basis names, the owner-binding where the row names one, and no other row; window_from is before window_to. models and model_locations are sets.",
    "consent-basis": "An entry of consent_basis (CC 2.1): paths a set of at least one; grant a row refs names under the also role cites.",
    "capacity-composite": "capacity:composite (CC 3.1.8.1, CC 3.4.5): the members of capacity:{factor}, scored only; an indeterminate composite is refused.",
    "capacity-relay-delivery": "capacity:relay_delivery (CC 3.1.4, CC 3.4.5): authored by the consumer that measured; sub is the relay. Keyed to the relay's own claim by advertiser_key_id, stream_id and epoch; scored only. The trace-window members and the four members of the service are refused on it.",
    "occurrence-revocation": "identity:occurrence_revocation: authored by the revoker, or counted over a user self's roster at the head refs names.",
    "self-roster-refs": "The refs of a self-roster row (CC 3.3.6.4): the head it stands on, required; a closed map.",
    "eviction-refs": "The refs of an eviction (CC 2.6.1.7, CC 3.3.6.4): the head, and the proof of its signers, both required; the evicted key's rows held good, at most 64 (CC 4.4.3.30); a closed map.",
    "trace-complete": "trace:complete (CC 3.1.5): the agent's own trace, signed under its owner-binding; exactly one of an inline trace and a manifest; run_kind always; its owner-binding under refs.head and its signer's occurrence row under the also role cites, and no refs where the agent has neither. The members whose types the text does not state are not named here.",
    "trace-manifest": "trace_manifest:v1 (CC 3.1.5): the oversize form of a trace, a payload schema and not a family.",
    "eviction-proof": "The proof an eviction carries (CC 2.6.1.7): the rows that resolve its voices; a closed map.",
    "entity-revocation": "revocation:{entity_type}:{reason}: authored by the revoker; sub is the revoked entity.",
    "takedown-notice": "takedown_notice:{basis}: authored, or counted where an affiliation has one deciding seat (CC 4.4.3.12), with sub the claimant; or on a steward purge counted over the holders of the bundle in force, with no author and no claimant, sub the lineage's name and the bundle in refs.head. Every other notice names the content row in refs.target, and is placed where that content is placed.",
    "reconsideration-row": "reconsideration:{grounds} (CC 3.1.9.2, CC 4.5.5): authored by the filer, or on a ruling by a holder of the review duty; type scores. It names the action contested in refs.target; a ruling states its outcome and names the head of the review standing in refs.head. Placed as the action it contests.",
    "quarantine-marker": "quarantine:{state} (CC 3.1.9.2): authored by a holder of the slash duty; type scores; sub is the subject the marker is scoped to. A release names the withhold it lifts in refs.target.",
    "slashing-verdict": "slashing:{outcome} (CC 3.1.9.2): authored by a holder of the slash duty; type scores; sub is the subject of the verdict.",
    "content-class-label": "content_class:{class} (CC 3.3.12): authored by the producer, or on reported by the member of the room who raises it; type scores. The row it labels stands under the also role cites; a reported row is placed at the room's scope.",
    "custody-ack": "custody:{kind}: the device's own report; author, iss and sub are the device.",
    "key-grant": "key_grant:{axis}: authored by the sealer; sub is the recipient voice, and recipient_key the one key of it the wrap is made to.",
    "delivery-ack": "delivery_ack:{stream_id}: authored by the subscriber; author, iss and sub are the subscriber.",
    "trust-accepts": "trust:accepts (CC 3.2 T3, CC 4.4.3.34, CC 2.7.11): the owner's edge, signed by any live key of the owner's roster; a node's own edge is read only while its owner has signed none. sub is what the edge accepts: a lineage's name where it attaches a root, a Transparency Service's key thumbprint or identity, or on the admission walk an author's identity or a group's id. The edge names no refs.head and carries no scope. The members this form names; its further members are the store's.",
    "build-manifest-row": "provenance:build_manifest:{target} (CC 3.1.2.1): authored by the pipeline's key; one claim, type scores; the manifest blob is unsigned and cited by its digest.",
    "file-manifest-row": "provenance:file_manifest:{target} (CC 3.1.2.1): authored by the pipeline's key; one claim, type scores; the tree blob is unsigned and cited by its digest. It names the manifest row of each build it bundles under the also role cites.",
    "build-approval-row": "agent_files:build:{target} where a pipeline signs it (CC 3.1.2.1): authored by the pipeline's key; one claim, type scores, with no score, no subject_key_ids and no descriptor. It cites the tree blob by its digest and names under the also role cites the manifest row of the build the agent runs on.",
    "build-descriptor": "The descriptor of a manifest blob (CC 3.1.2.1, CC 5.3.2.11): a closed map of exactly four members.",
    "trust-confers": "trust:confers (CC 3.1.2.1, CC 4.2.1): a delegates_to row counted over the holders of the bundle in force, with no author; sub is the key the grant names.",
    "membership-reply": "membership:acceptance and membership:decline (CC 3.1.3.2, CC 3.1.2.1): a reply answers one row, a membership proposal, a duty conferral or a root's grant, and is placed as the row it answers. On a reply to a proposal or a conferral, author and sub are the one replying. On a reply to a root's grant (trust:confers) the author is the owner of the key the grant names, the sub is the grantee, and the row is placed at federation. Which of the three it is, is read with the answered row held, never from the absence of group. It names the one row it answers in refs.answers, and no head and no target.",
    "grant-withdrawal": "The withdraws row that ends a grant (CC 4.2.1, CC 2.4.1.1): counted over the holders of the bundle in force, with no author.",
    "duty-seat-end": "duty_seat:end (CC 4.5.13, CC 3.1.3): counted, with no author; type scores, with no score; sub is the holder. It is placed at community scope and names the room, the one holder and the one duty, the newest counted roster heads under refs.head, and no target. It ends that holder's seat for that duty and nothing else.",
    "duty-lay-down": "A holder's own withdraws of the row that seated them (CC 4.5.13, CC 2.4.1.1): authored by the holder, with no count. It ends the holder's seat for one duty and nothing else. It names the seating row under refs.target and the roster head it acts from under refs.head. duty is required where the target is a founding record.",
    "act-ack": "act:ack (CC 3.1.3, CC 2.7.5): a receipt, type scores; one voice's, or a body's count with no author. It names 1 to 256 acts under refs.also ack, and no head. In a private room a seated duty holder's receipt of a joiner's acceptance, under its room key, is its acknowledgement of that joiner's binding, and the widening cites it (CC 4.5.5).",
    "owner-binding": "ownership:{relation}:{target_kind}:{version} (CC 3.2): the owner-binding, a delegates_to row authored by the owner; sub is the key owned, whose own statement over the same payload is the first-binding cosign. Its placement is cohort_scope with the group member that scope asks; a key held for an organisation names its affiliation in on_behalf_of.",
    "holon-claim": "holon:claim (CC 3.1.11): authored by the signer under its own name; one claim, type scores; sub is the holon's id as text. The declaration and the cut statement are unsigned blobs cited by their digests, the first and the second of evidence_refs. In refs it names only rows of its own group: those it follows, under prev and further_prev, and on a supersedes the row it replaces, under target; and the one stake's row it follows, under the also role cites; no head.",
    "holon-claim-body": "The body of a holon:claim that states a bound (CC 3.1.11): a bound, or an exact value's enclosure of bound_lo, bound_hi and exact, never both; a claim of exact agreement carries no body.",
    "holon-stake": "holon:stake (CC 3.1.11): authored by the signer under its own name; one stake, type scores; sub is the stake's id as text. The stake statement is an unsigned blob cited by its digest, the first of evidence_refs, and the frozen stake file the second. In refs it names only rows of its own group: those it follows, under prev and further_prev, and on a supersedes the row it replaces, under target; no head.",
    "study-statement": "study:statement (CC 3.1.12): authored by the signer under its own name; one statement of a study, type scores; sub is the record's id as text. The record is an unsigned blob cited by its digest, the first of evidence_refs. In refs it names rows of its own group, those it follows under prev and further_prev and the one it acts on under target, and the rows it cites under the also role cites; no head.",
    "study-comparison": "study:comparison (CC 3.1.12): authored by the signer under its own name; one comparison of a study, type scores; sub is the record's id as text. The record is an unsigned blob cited by its digest, the first of evidence_refs. In refs it names rows of its own group, those it follows under prev and further_prev and the one it acts on under target, and the rows it cites under the also role cites; no head.",
    "study-link": "study:link (CC 3.1.12): authored by the signer under its own name; one link of a study, type scores; sub is the record's id as text. The record is an unsigned blob cited by its digest, the first of evidence_refs. In refs it names rows of its own group, those it follows under prev and further_prev and the one it acts on under target, and the rows it cites under the also role cites; no head.",
    "study-use": "study:use (CC 3.1.12): authored by the signer under its own name; one use of a study, type scores; sub is the record's id as text. The record is an unsigned blob cited by its digest, the first of evidence_refs. In refs it names rows of its own group, those it follows under prev and further_prev and the one it acts on under target, and the rows it cites under the also role cites; no head.",
    "observation-result": "observation:result:{kind} (CC 3.1.9.4): authored by the node whose adapter asked; author, iss and sub are that node; one row for a call, type scores. It names no subject_key_ids and no second signer. The bytes it describes are cited by their digest and never carried. In a private room its signer is the node's room key.",
    "bytes-descriptor": "A descriptor of bytes (CC 5.3.2.11): their digest and their length, a closed map of exactly two members.",
    "leaf-vouch": "mls:leaf_vouch (CC 5.1, CC 3.1.4): authored by the member whose leaf it is and signed under that member's device key; type scores; author, iss and sub are the member. It vouches for the device's MLS leaf key in each room it names, as blinded elements; a presentation discloses one. It names no row, but for a room key the head of its voice roster.",
    "content-body-private": "The body of a content row in a private room (CC 3.1.3.2): the epoch and the minter sealed, the ciphertext minted blind.",
    "chat-body-text": "A message's body in a public room (CC 3.1.3.2), the form text: its words minted blind.",
    "chat-body-reaction": "A reaction's body in a public room (CC 3.1.3.2): the emoji minted blind.",
    "chat-body-call": "A call's body in a public room (CC 3.1.3.2): nothing blind.",
    "location-proof": "location_proof:{version} (CC 3.3.3, CC 4.5.9): authored by its subject alone, author and sub the subject; type scores. Its cell is 15 lower-case hex characters, at resolution 7 or coarser and equal to the one decoded from the cell. Its evidence is minted blind, and it names no row. Only its signer's withdrawal ends it.",
    "view-consent": "view_consent:{class} (CC 4.5.13, CC 3.1.9.2): authored by the viewer, author and sub the viewer, and by nobody for another; type scores. It names the one item it answers under the also role cites, and is placed where the item is placed.",
    "geographic-constraint": "A geographic community's constraint (CC 3.2): its H3 cell, at any resolution of 0 to 15, equal to the one decoded from the cell.",
    "mls-key-package": "mls:key_package (CC 5.1, CC 3.1.4): authored by the member whose leaf it is, under that member's device key; type scores; author, iss and sub are the member. The KeyPackage inside is signed by the leaf key the device's vouch names, and a last-resort one carries RFC 9420's last_resort extension inside it. It names no row but the head of its signer's key roster under also.voice and, under also.cites, the one Commit its signer joined at; a cite of a row that is not an mls:commit closes nothing, and no reader refuses the row for it.",
    "mls-state": "The MLS group a room's roster version states, and a Commit states (CC 5.1): its generation and suite, a closed map.",
    "mls-commit": "mls:commit (CC 5.1, CC 3.1.4): authored by one member's device, never counted; type scores. It states its group's mls, and a call group's Commit its call. It names the roster version it realises in refs.head, the Commit it extends in refs.prev, the other branch it decides in refs.further_prev, and each KeyPackage it spends and each vouch withdrawal it follows under the also role cites.",
    "mls-welcome": "mls:welcome (CC 5.1, CC 5.4.4): authored by the committer, whose row signature is the Welcome's sender authentication; type scores; sub is the one joiner. Placed at self with the joiner named. It names the one Commit it follows under the also role cites, and no head. Its message is the deterministic encoding of [enc, ct], enc exactly 1120 bytes.",
    "window-step": "window:{state}, the states held, landed and refused (CC 3.1.3, CC 3.3.6.4): authored by a key seated in the counted set at the head the opener names; type scores, with no score. It names the opener under refs.target, and no head. A window of an election has no opener: its held row states election_id and names the rows that id is the digest of under cites, and its landing names no target. A held row on a proposal that changes a key roster names rows of that roster under prev and further_prev, any other held row names none there, and either MAY name other rows. A landing names its signer's held row under prev and every row it counted under the also role cites, and in a private room its voice head under the also role voice.",
    "mesh-config-row": "mesh_config:{key} (CC 4.2.1, CC 3.1.9.2): the emergency form is one holder's relief, authored and bounded by valid_until; the durable form is counted over a strict majority of the holders of the bundle in force, with no author. Type scores, with no score; it names the bundle in force under refs.head.",
    "objection-vote": "objection:{state}, the states assent and raised (CC 3.1.9.2, CC 3.3.6.4): authored by the voter; it names in refs.answers the one proposal it answers or act it objects to.",
    "moderator-ballot": "ballot:moderator (CC 3.1.4, CC 4.5.13): authored by a member of the room; it states the election's id and ranks one to three members, best first. It names the rows the id is the digest of under the also role cites, and no head.",
    "moderator-decline": "ballot:moderator_decline (CC 3.1.4, CC 4.5.13): authored by the candidate; it states the election's id and names the rows that id is the digest of under the also role cites, and no head.",
    "moderator-acceptance": "ballot:moderator_acceptance (CC 3.1.4, CC 4.5.13): authored by the winner. It names the roster under refs.head, the set it was counted over under the also role ack, and under cites the rows its id is the digest of, the landing it rests on and the end of the last duty seat where a holder withdrew the seat's row.",
    "moderation-ballot": "ballot:moderation_action (CC 3.1.4, CC 4.5.13): authored by a member of the room; it answers one report under refs.answers with for or against. A for that names a head is a moderator's approve-to-keep and never a vote.",
    "identity-occurrence": "identity:occurrence (CC 3.3.6): authored by a live roster key of the identity, or by the owner of an agent; the occurrence key's own statement is the second voice. Its binding members (the X-Wing keys, the opt-out) are those of transport-destination-binding.",
    "encryption-pubkeys": "The content-KEM keys of an occurrence (CC 3.3.6.1): a closed map.",
    "deferral-request": "deferral:request (CC 3.1.9.3, CC 4.3): authored by the deferring party; the request's further members are the store's.",
    "canonical-rebind": "transport:canonical_rebind (CC 3.1.3, CC 3.3.6.2): counted by a strict majority of the holders of the bundle in force; sub is the seated node.",
    "identity-amendment": "identity_amendment (CC 3.1.5): authored by the agent's occurrence key; sub is the agent's identity.",
    "deferral-response": "deferral:response:{outcome} (CC 3.1.9.3, CC 4.3): the members this form names; the response's further members are the store's.",
    "admission-unit": "admission:unit (CC 2.7.11, CC 3.1.3): authored by one person, or counted over refs.head with no author; one person's row naming an effect admits only on that person's own host; sub is the unit's digest as canonical:sha256:{hex}.",
}
FAMILY_CLOSED = {"replication-cohort", "roster-member", "mls-state", "encryption-pubkeys", "self-roster-refs", "eviction-refs", "eviction-proof", "build-descriptor", "bytes-descriptor"}            # every other family rule keeps a member it does not name (CC 2.1.1)
FAMILY_EXTRA = {"admission-unit": [
    "; The capabilities of CC 2.7.11: a closed set; the last five are effects.",
    'capability = "compute" / "read" / "net_send" / "submit" / "sign" / "store_write" / "actuate"'],
    "takedown-notice": [         # rules a member's type names, stated with the rule that uses them
    "; The legal bases of CC 3.3.2, by their wire strings: a closed set.",
    'legal-basis = "dmca512" / "dsa_article16" / "tvec_terrorist" / "ncmec_csam" / "gifct_cip"',
    '            / "community_standards" / "perceptual_hash_csam" / "osa_illegal_content"',
    '            / "avmsd_age_inappropriate" / "court_order" / "steward_purge"']}
FAMILY_PREAMBLE = """; CC 2.6.1.4: the payload rules of the families it names, over the rules of manifests/signed_object_v2.cddl and read
; with it. GENERATED by tools/build_cc_signed_object_v2.py from constitution/signed_object_v2.tsv; do not edit.
; The two files are one schema; signed_object_v2.cddl stays as the Internet-Draft's -01 carries it.
;
; Each rule is the payload of an ordinary row, so its members are members of the row's attestation-envelope, as a
; key record's are. Each carries the members its family names one to one and embeds no signed object. What a
; family's record carried as a co-signature is a further statement over the same payload, a counted voice
; (CC 2.6.1.9), never a member. A payload that breaks its family's rule is refused edition2_payload_invalid
; (CC 2.6.1.8 step 3). A member required only on one stage, axis or state is optional here and checked in prose."""


def family_cddl_text(rows):
    """The text of FAMILY_CDDL, from the table's rows of the family objects, rule by rule in table order."""
    rules = {}
    for r in rows:
        if r["object"] in FAMILY_OBJECTS:
            rules.setdefault(r["rule"], []).append(r)
    out = [FAMILY_PREAMBLE]
    for rule, rs in rules.items():
        out += ["", "; " + FAMILY_RULE_HEAD.get(rule, rule), rule + " = {"]
        for r in rs:
            sep = " =>" if r["member"] == "redacted_claim_keys" else ":"   # a key named by its rule: simple(59)
            entry = f'  {"" if r["required_when"] == "always" else "? "}{r["member"]}{sep} {r["type"]},'
            when = "" if r["required_when"] == "always" else f" ({r['required_when']})"
            out.append(f"{entry:<43} ; {r['note']}{when}")
        if rule not in FAMILY_CLOSED:
            out.append("  * tstr => ceg-value,")
        out.append("}")
        if rule in FAMILY_EXTRA:
            out += FAMILY_EXTRA[rule]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- decimal fractions in free-form bodies (CC 2.6.1.2)
NUMBER_UNREPRESENTABLE = "body_number_unrepresentable"
CBOR_INT = (-(1 << 64), (1 << 64) - 1)       # CBOR's integer range, uint or nint


def decimal_rule(v):
    """None for a body value whose every number is a plain integer or a normalised tag 4; "schema" for a second encoding
    (a float, a tag-4 value with a non-negative exponent or a mantissa divisible by 10), refused at step 3;
    body_number_unrepresentable for a mantissa outside CBOR's integer range."""
    if isinstance(v, float):
        return "schema"
    if isinstance(v, Tag) and v.tag == 4:
        if not (isinstance(v.value, list) and len(v.value) == 2 and all(isinstance(x, int) and not isinstance(x, bool) for x in v.value)):
            return "schema"
        e, m = v.value
        if not CBOR_INT[0] <= m <= CBOR_INT[1]:
            return NUMBER_UNREPRESENTABLE
        if e >= 0 or m % 10 == 0:
            return "schema"
        return None
    if isinstance(v, list):
        return next((r for r in map(decimal_rule, v) if r), None)
    if isinstance(v, dict):
        return next((r for r in map(decimal_rule, v.values()) if r), None)
    return None


def decimal_checks():
    """(line, problems): 0.5 and -1.25 pass as tag 4, 2 as a plain integer; 2.0 as tag 4, 0.50 as [-2, 50], a float and a
    mantissa past 64 bits are refused."""
    bad = []
    cases = [("0.5 as 4([-1, 5])", {"detail": {"ratio": Tag(4, [-1, 5])}}, None),
             ("-1.25 as 4([-2, -125])", {"detail": [Tag(4, [-2, -125])]}, None),
             ("2 as a plain integer", {"detail": {"count": 2}}, None),
             ("2.0 as 4([-1, 20])", {"detail": {"count": Tag(4, [-1, 20])}}, "schema"),
             ("0.50 as 4([-2, 50]), not normalised", {"detail": {"ratio": Tag(4, [-2, 50])}}, "schema"),
             ("5 as 4([0, 5]), a non-negative exponent", {"detail": {"ratio": Tag(4, [0, 5])}}, "schema"),
             ("a float", {"detail": {"ratio": 0.5}}, "schema"),
             ("a mantissa of 2^64", {"detail": {"ratio": Tag(4, [-1, 1 << 64])}}, NUMBER_UNREPRESENTABLE),
             ("a mantissa of -2^64 - 1", {"detail": {"ratio": Tag(4, [-1, -(1 << 64) - 1])}}, NUMBER_UNREPRESENTABLE)]
    for why, body, want in cases:
        if decimal_rule(body) != want:
            bad.append(f"decimal rule: {why} gives {decimal_rule(body)}, the text gives {want}")
    for why, body, _ in cases[:3]:
        try:
            cde(body)
        except Exception as e:                        # the deterministic encoder must carry tag 4
            bad.append(f"decimal sample {why} does not encode: {e}")
    n_ok = sum(1 for c in cases if c[2] is None)
    return (f"decimal fractions in bodies: {n_ok} pass, {len(cases) - n_ok} refused (a second encoding at step 3, "
            f"or {NUMBER_UNREPRESENTABLE})"), bad


# ---------------------------------------------------------------- two rules that read a second row (CC 3.1.5, CC 3.3.6)
AMENDMENT_MISMATCH = "amendment_digest_mismatch"
OCCURRENCE_MIXED = "occurrence_mixes_person_and_machine"
PERSON, MACHINE = {"user", "accord_holder"}, {"node", "agent"}


def amendment_rule(amendment, response):
    """CC 3.1.5: an identity_amendment concludes nothing unless its amendment_digest equals the one the approving
    response carries; a response that carries none equals no digest. One token for both."""
    return None if response.get("amendment_digest") == amendment["amendment_digest"] else AMENDMENT_MISMATCH


def occurrence_rule(p, types):
    """CC 3.3.6: an occurrence never places a machine's key under a person's identity, or a person's under a machine's;
    device_class agent stands only under an agent's own identity. `types` maps an identity reference to the
    identity_type set its held key record states."""
    ident, occ = types.get(p["identity_key_id"], set()), types.get(p["occurrence_key_id"], set())
    if (ident & PERSON and occ & MACHINE) or (ident & MACHINE and occ & PERSON):
        return OCCURRENCE_MIXED
    if p.get("device_class") == "agent" and "agent" not in ident:
        return OCCURRENCE_MIXED
    return None


def occurrence_class_rule(p):
    """CC 3.3.7: an occurrence states its device_class where it is placed at self and addressed to no contact. On any
    other row the member is optional. A seat's binding a genesis bundle names states server, which the genesis reader
    checks (CC 2.6.1.11)."""
    if p.get("cohort_scope") == "self" and "for_key_id" not in p and "device_class" not in p:
        return PAYLOAD_INVALID
    return None


OCCURRENCE_TRANSPORT = "occurrence_transport_not_node"
TRANSPORT_MEMBERS = ("transport_destination", "transit_xwing_pubkey", "onion_hop_xwing_pubkey", "onion_relay", "dial_hints")


def occurrence_transport_rule(p, types):
    """CC 3.3.6.2: an occurrence carries a transport member only where the identity_type set of its identity_key_id
    contains node; any other carrying one is refused at admission. `types` as for occurrence_rule."""
    if any(m in p for m in TRANSPORT_MEMBERS) and "node" not in types.get(p["identity_key_id"], set()):
        return OCCURRENCE_TRANSPORT
    return None


def second_row_checks():
    """(line, problems): the amendment's digest against its approval, and the occurrence's person/machine rule."""
    bad, P = [], family_payloads()
    am, rs = P["identity-amendment"][1], P["deferral-response"][1]
    cases = [("an amendment matching its approval", am, rs, None),
             ("an amendment whose digest differs from its approval's",
              dict(am, amendment_digest=[-16, bytes([8]) * 32]), rs, AMENDMENT_MISMATCH),
             ("an amendment citing an approval that carries no digest", am, _without(rs, "amendment_digest"), AMENDMENT_MISMATCH)]
    for why, a, r, want in cases:
        if amendment_rule(a, r) != want:
            bad.append(f"amendment rule: {why} gives {amendment_rule(a, r)}, the text gives {want}")
    occ = P["identity-occurrence"][1]
    user, phone, agent = iref(0), iref(3), iref(7)
    types = {user: {"user"}, phone: {"user"}, agent: {"agent"}, iref(8): {"agent"}}
    ocases = [("a person's phone under the person", occ, None),
              ("an agent's key under a user identity", dict(occ, occurrence_key_id=agent, device_class="agent"), OCCURRENCE_MIXED),
              ("device_class agent under a user identity", dict(occ, device_class="agent"), OCCURRENCE_MIXED),
              ("an agent's own key under the agent's identity",
               dict(occ, identity_key_id=iref(8), occurrence_key_id=agent, device_class="agent"), None)]
    for why, p, want in ocases:
        if occurrence_rule(p, types) != want:
            bad.append(f"occurrence rule: {why} gives {occurrence_rule(p, types)}, the text gives {want}")
    noclass = _without(occ, "device_class")
    ccases = [("an occurrence at self with its class", occ, None),
              ("an occurrence at self with no class", noclass, PAYLOAD_INVALID),
              ("an occurrence addressed to one contact with no class", dict(noclass, for_key_id=iref(6)), None),
              ("an occurrence placed at federation with no class", dict(noclass, cohort_scope="federation"), None),
              ("an occurrence placed in a family with no class", dict(noclass, cohort_scope="family", family_id=gref(5)), None)]
    for why, p, want in ccases:
        if occurrence_class_rule(p) != want:
            bad.append(f"occurrence class rule: {why} gives {occurrence_class_rule(p)}, the text gives {want}")
    node, td = iref(9), {"reticulum_x25519_pubkey": bytes([1]) * 32}
    ttypes = dict(types, **{node: {"node"}})
    tcases = [("a node's occurrence with its destination", dict(occ, identity_key_id=node, transport_destination=td), None),
              ("a person's occurrence with no transport member", occ, None)]
    tcases += [(f"an agent's occurrence carrying {m}", dict(occ, identity_key_id=iref(8), occurrence_key_id=agent, device_class="agent", **{m: td}),
                OCCURRENCE_TRANSPORT) for m in TRANSPORT_MEMBERS]
    tcases += [("a person's occurrence carrying dial_hints", dict(occ, dial_hints=[[0, b"x"]]), OCCURRENCE_TRANSPORT)]
    for why, p, want in tcases:
        if occurrence_transport_rule(p, ttypes) != want:
            bad.append(f"occurrence transport rule: {why} gives {occurrence_transport_rule(p, ttypes)}, the text gives {want}")
    bk = bytes([9]) * 1216
    bocc = dict(occ, room_binding_xwing_pubkey=bk)
    bcases = [("an occurrence with a binding key of its own", bocc, None),
              ("an occurrence with no binding key", _without(occ, "room_binding_xwing_pubkey"), None),
              ("a binding key whose first half is the content ML-KEM key",
               dict(bocc, room_binding_xwing_pubkey=occ["encryption_pubkeys"]["ml_kem_768"] + bytes([9]) * 32), ROOM_BINDING_REUSE[0]),
              ("a binding key whose second half is the content x25519 key",
               dict(bocc, room_binding_xwing_pubkey=bytes([9]) * 1184 + occ["encryption_pubkeys"]["x25519"]), ROOM_BINDING_REUSE[1]),
              ("a binding key that is the transit key", dict(bocc, transit_xwing_pubkey=bk), ROOM_BINDING_REUSE[0]),
              ("a binding key whose second half is the hop key's", dict(bocc, onion_hop_xwing_pubkey=bytes([8]) * 1184 + bk[1184:]), ROOM_BINDING_REUSE[1]),
              ("a binding key whose second half is the transport x25519",
               dict(bocc, transport_destination={"reticulum_x25519_pubkey": bk[1184:]}), ROOM_BINDING_REUSE[1])]
    for why, p, want in bcases:
        if room_binding_reuse_rule(p) != want:
            bad.append(f"binding key reuse rule: {why} gives {room_binding_reuse_rule(p)}, the text gives {want}")
    rcases = [("a room key's record", room_key_record(), None),
              ("a record of a key that is no room key", _without(room_key_record(), "room", "kem_xwing_pubkey", "seat_commitment"), None),
              ("a room key's record with no commitment", _without(room_key_record(), "seat_commitment"), PAYLOAD_INVALID),
              ("a room named and nothing else", _without(room_key_record(), "seat_commitment", "kem_xwing_pubkey"), PAYLOAD_INVALID),
              ("a KEM key alone", _without(room_key_record(), "room", "seat_commitment"), PAYLOAD_INVALID),
              ("a room key's record with no KEM key", _without(room_key_record(), "kem_xwing_pubkey"), PAYLOAD_INVALID),
              ("a KEM key on a record that names no room", _without(room_key_record(), "room"), PAYLOAD_INVALID),
              ("a commitment on a record that names no room", _without(room_key_record(), "room", "kem_xwing_pubkey"), PAYLOAD_INVALID)]
    for why, p, want in rcases:
        if room_key_record_rule(p) != want:
            bad.append(f"room key record rule: {why} gives {room_key_record_rule(p)}, the text gives {want}")
    return (f"rules over a second row: {len(cases)} amendment cases ({AMENDMENT_MISMATCH} on a differing and on an absent digest), "
            f"{len(ocases)} occurrence cases ({OCCURRENCE_MIXED} on an agent key or device_class agent under a person), "
            f"{len(ccases)} class cases ({PAYLOAD_INVALID} on a row at self that states no class and is addressed to no contact), "
            f"{len(tcases)} transport cases ({OCCURRENCE_TRANSPORT} on a transport member under any identity but a node's)"), bad


# ---------------------------------------------------------------- a build pipeline's standing (CC 3.1.2.1, CC 4.2.1)
ATTEST, PIPELINE_SCOPE = "infra:attest", "infra:attest:provenance:build_manifest"
FILE_SCOPE, APPROVAL_SCOPE = "infra:attest:provenance:file_manifest", "infra:attest:agent_files:build"
INSTALLER_SCOPE = "infra:attest:agent_files:installer"
GRANT_OUT_OF_ROLE = "pipeline_grant_out_of_role"
PROJECT_NOT_GRANTED = "build_manifest_project_not_granted"
MANIFEST_EQUIVOCATION = "build_manifest_equivocation"
DESCRIPTOR_MISMATCH = "build_manifest_descriptor_mismatch"
BLOB_FORMAT = "ciris-binary-manifest/1"


def pipeline_grant_rule(p, sub_roles=()):
    """CC 4.2.1 bound (1), decided by the grant's payload alone: None, or its token. A grant is a pipeline's where it
    carries `projects` (no key record states a pipeline role); its scope holds the attest capability, whole or
    sub-scoped to a family a pipeline signs (the build manifest, the file-tree manifest, the approval of an agent's build),
    and no other token. An unrecognised sub-scope is not widened to its
    parent (CC 4.5.5). `sub_roles` is the kind of the key named, which decides nothing."""
    if "projects" not in p:
        return None
    return None if set(p.get("scope", [])) <= {ATTEST, PIPELINE_SCOPE, FILE_SCOPE, APPROVAL_SCOPE, INSTALLER_SCOPE} else GRANT_OUT_OF_ROLE


def build_manifest_rule(row, grant):
    """CC 3.1.2.1, over two rows: a build-manifest row and the grant its pipeline stands on. None, or the token. A grant
    with no `projects` member confers a build manifest for no project."""
    return None if row["build"]["project"] in grant.get("projects", []) else PROJECT_NOT_GRANTED


def build_target(row):
    """The target of a build-manifest row: its dimension less the family's two literals and the version segment."""
    return ":".join(row["dimension"].split(":")[2:-1])


def descriptor_rule(row, blob):
    """CC 3.1.2.1, over a row and the blob it cites (`blob` is the map; its bytes are its deterministic encoding): None,
    or the one token for any disagreement of length, digest, project, version or target."""
    raw, b = cde(blob), row["build"]
    if b["manifest_size"] != len(raw) or b["manifest_hash"] != [-16, hashlib.sha256(raw).digest()]:
        return DESCRIPTOR_MISMATCH
    if (b["project"], b["version"], build_target(row)) != (blob.get("project"), blob.get("version"), blob.get("target")):
        return DESCRIPTOR_MISMATCH
    return None


def equivocation_rule(a, b, supersedes=False):
    """CC 3.1.2.1, over two build-manifest rows: None, or the token where one pipeline states two descriptors for one
    project, version and target and neither row supersedes the other."""
    key = lambda r: (r["author"], r["build"]["project"], r["build"]["version"], build_target(r))
    return MANIFEST_EQUIVOCATION if key(a) == key(b) and a["build"] != b["build"] and not supersedes else None


def functions_root(functions):
    """CC 3.1.2.1: the Merkle root over a function table. Leaves in the byte order of the function names, each the
    deterministic encoding of {name, offset, size, hash} under the leaf prefix 0x00; the last leaf repeated to the next
    power of two; a parent is SHA-256 over 0x01, left, right."""
    level = [hashlib.sha256(b"\x00" + cde(f)).digest() for f in sorted(functions, key=lambda f: f["name"].encode("utf-8"))]
    while len(level) & (len(level) - 1):
        level.append(level[-1])
    while len(level) > 1:
        level = [hashlib.sha256(b"\x01" + level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0]


def build_blob(row_target="x86_64-unknown-linux-gnu", **change):
    """A schema-sample manifest blob: exactly the members CC 3.1.2.1 lists, its digests plain 32-byte strings."""
    fns = [{"name": n, "offset": 4096 * (i + 1), "size": 512, "hash": bytes([i + 1]) * 32} for i, n in enumerate(("main", "init", "verify"))]
    blob = {"format": BLOB_FORMAT, "project": "ciris-verify", "version": "1.2.3", "target": row_target,
            "binary_hash": bytes([9]) * 32, "functions_root": functions_root(fns), "functions": fns, "tool": "ciris-manifest-tool 1.0.0"}
    return dict(blob, **change)


def row_for(blob, **change):
    """The build-manifest sample row, its descriptor that of `blob`."""
    row, raw = family_payloads()["build-manifest-row"][1], cde(blob)
    dig = [-16, hashlib.sha256(raw).digest()]
    row = dict(row, evidence_refs=[dig], build={"project": blob["project"], "version": blob["version"],
                                                "manifest_hash": dig, "manifest_size": len(raw)})
    return dict(row, **change)


def build_manifest_checks():
    """(line, problems): the pipeline's grant, the manifest against its grant, the descriptor against its blob, two
    manifests of one build, and the function table's root; every sample gives the answer the text gives, and a planted
    fault of each rule must be caught by at least one sample."""
    bad, P = [], family_payloads()
    grant, blob = P["trust-confers"][1], build_blob()
    row = row_for(blob)
    plain = _without(grant, "projects")
    gcases = [("a pipeline's grant under the sub-scope", grant, (), None),
              ("a pipeline's grant under the bare capability", dict(grant, scope=[ATTEST]), (), None),
              ("a pipeline's grant under all three sub-scopes", dict(grant, scope=sorted([PIPELINE_SCOPE, FILE_SCOPE, APPROVAL_SCOPE], key=cde)), (), None),
              ("a pipeline's grant under the installer sub-scope", dict(grant, scope=[INSTALLER_SCOPE]), (), None),
              ("a pipeline's grant under every kind of agent_files", dict(grant, scope=["infra:attest:agent_files"]), (), GRANT_OUT_OF_ROLE),
              ("a pipeline's grant that also carries infra:serve", dict(grant, scope=sorted([PIPELINE_SCOPE, "infra:serve"], key=cde)), (), GRANT_OUT_OF_ROLE),
              ("a pipeline's grant under another family's sub-scope", dict(grant, scope=["infra:attest:licensure:X"]), (), GRANT_OUT_OF_ROLE),
              ("a pipeline's grant under a narrower sub-scope nobody registered", dict(grant, scope=[PIPELINE_SCOPE + ":x86"]), (), GRANT_OUT_OF_ROLE),
              ("a grant of infra:serve to a key that is no pipeline", dict(plain, scope=["infra:serve"]), ("node",), None),
              ("a grant of infra:serve with no projects, which is no pipeline's grant", dict(plain, scope=["infra:serve"]), ("agent",), None)]
    for why, g, roles, want in gcases:
        if pipeline_grant_rule(g, roles) != want:
            bad.append(f"pipeline grant: {why} gives {pipeline_grant_rule(g, roles)}, the text gives {want}")
    prefix = lambda g, roles=(): None if all(s.startswith(ATTEST) for s in g.get("scope", [])) else pipeline_grant_rule(g, roles)
    if all(prefix(g, r) == want for _, g, r, want in gcases):
        bad.append("deliberate break not caught: a prefix test on a pipeline's scope passed every grant sample")
    pcases = [("a manifest of a listed project", row, grant, None),
              ("a manifest of a project the grant does not list", dict(row, build=dict(row["build"], project="ciris-node")), grant, PROJECT_NOT_GRANTED),
              ("a manifest under a grant with no projects member", row, plain, PROJECT_NOT_GRANTED)]
    for why, r, g, want in pcases:
        if build_manifest_rule(r, g) != want:
            bad.append(f"build manifest and grant: {why} gives {build_manifest_rule(r, g)}, the text gives {want}")
    lax = lambda r, g: None if "projects" not in g else build_manifest_rule(r, g)
    if all(lax(r, g) == want for _, r, g, want in pcases):
        bad.append("deliberate break not caught: a rule reading an absent projects member as every project passed every sample")
    dcases = [("a row whose descriptor is its blob's", row, blob, None),
              ("a size one byte short", dict(row, build=dict(row["build"], manifest_size=row["build"]["manifest_size"] - 1)), blob, DESCRIPTOR_MISMATCH),
              ("a digest of another blob", dict(row, build=dict(row["build"], manifest_hash=[-16, bytes([8]) * 32])), blob, DESCRIPTOR_MISMATCH),
              ("a project the blob does not state", row_for(blob, build=dict(row["build"], project="ciris-agent")), blob, DESCRIPTOR_MISMATCH),
              ("a version the blob does not state", row_for(blob, build=dict(row["build"], version="1.2.4")), blob, DESCRIPTOR_MISMATCH),
              ("a row on another target's family", dict(row, dimension="provenance:build_manifest:aarch64-apple-darwin:v1"), blob, DESCRIPTOR_MISMATCH)]
    for why, r, b, want in dcases:
        if descriptor_rule(r, b) != want:
            bad.append(f"descriptor: {why} gives {descriptor_rule(r, b)}, the text gives {want}")
    bytes_only = lambda r, b: None if (r["build"]["manifest_size"], r["build"]["manifest_hash"]) == (len(cde(b)), [-16, hashlib.sha256(cde(b)).digest()]) else DESCRIPTOR_MISMATCH
    if all(bytes_only(r, b) == want for _, r, b, want in dcases):
        bad.append("deliberate break not caught: a rule comparing size and digest alone passed every descriptor sample")
    other = row_for(build_blob(binary_hash=bytes([10]) * 32))
    ecases = [("the same row twice", row, row, False, None),
              ("two descriptors for one project, version and target", row, other, False, MANIFEST_EQUIVOCATION),
              ("a rebuild that supersedes the first", row, other, True, None),
              ("another pipeline's manifest of the same build", row, dict(other, author=iref(6)), False, None),
              ("the next version", row, row_for(build_blob(version="1.2.4")), False, None),
              ("another target", row, row_for(build_blob("aarch64-apple-darwin"), dimension="provenance:build_manifest:aarch64-apple-darwin:v1"), False, None)]
    for why, a, b, sup, want in ecases:
        if equivocation_rule(a, b, sup) != want:
            bad.append(f"equivocation: {why} gives {equivocation_rule(a, b, sup)}, the text gives {want}")
    if all(want is None for *_, want in ecases):
        bad.append("deliberate break not caught: a rule that never reports an equivocation passed every sample")
    fns = blob["functions"]
    if functions_root(fns) != functions_root(list(reversed(fns))):
        bad.append("function table: the root depends on the order the table is listed in")
    last = max(fns, key=lambda f: f["name"].encode())
    four = [hashlib.sha256(b"\x00" + cde(f)).digest() for f in sorted(fns, key=lambda f: f["name"].encode())] + [hashlib.sha256(b"\x00" + cde(last)).digest()]
    want_root = hashlib.sha256(b"\x01" + hashlib.sha256(b"\x01" + four[0] + four[1]).digest() + hashlib.sha256(b"\x01" + four[2] + four[3]).digest()).digest()
    if functions_root(fns) != want_root:
        bad.append("function table: three leaves are not padded by repeating the last to four")
    if functions_root(fns) == functions_root([dict(f, size=f["size"] + 1) if f is last else f for f in fns]):
        bad.append("deliberate break not caught: a function's changed size leaves the root unchanged")
    if set(blob) != {"format", "project", "version", "target", "binary_hash", "functions_root", "functions", "tool"}:
        bad.append("the sample blob's members are not those the text lists")
    import cc_namespace_match as NM
    got = NM.match_family(NM.load_manifest(), row["dimension"])
    if not got or got[0] != "provenance:build_manifest:{target}" or got[2] is not None:
        bad.append(f"sample dimension {row['dimension']} does not match its family: {got}")
    return (f"a build pipeline's standing: {len(gcases)} grants ({GRANT_OUT_OF_ROLE}), {len(pcases)} manifests against a grant "
            f"({PROJECT_NOT_GRANTED}), {len(dcases)} descriptors against a blob ({DESCRIPTOR_MISMATCH}), {len(ecases)} pairs "
            f"({MANIFEST_EQUIVOCATION}), the function table's root over three leaves padded to four; the planted faults are caught"), bad


# ---------------------------------------------------------------- the bundle's prose rules, as a reference reader
GENESIS_TYP = "ceg-genesis-bundle/2"


def object_id(typ, payload_bytes):
    return [-16, hashlib.sha256(cde(["CEG-object/2", typ, None, payload_bytes])).digest()]


def recovery_commitment(key):
    """CC 3.2 T3: [-16, SHA-256(CDE(["CEG-recovery/2", keys]))] over one composite key."""
    return [-16, hashlib.sha256(cde(["CEG-recovery/2", [key]])).digest()]


def is_set(xs):
    enc = [cde(x) for x in xs]
    return enc == sorted(set(enc)) and len(enc) == len(set(enc))


def read_bundle(payload, statements, rows, anchor, prev=None):
    """CC 2.6.1.11 over one bundle, structure only (no signature is computed here), in the order of verification.
    `statements` are the voices as (voice, iat), each taken as verified: a holder's identity reference, or
    ("recovery", iss, key) for a recovery key's statement (iss the holder, key the recovery key). `rows` maps a cited row id to (family, author, extra).
    `prev` is None for a first bundle or a prev not held, "not_valid" for a prev held and not Valid, or the
    predecessor's Valid placement. Returns ("Valid", placement), ("Invalid", detail) with the token
    genesis_bundle_malformed, ("Waiting", ids) or ("nothing", token)."""
    P = payload
    # 1. each statement alone: one whose iat disagrees is refused alone, and the rest are read
    voices = [v for v, iat in statements if iat == P["asserted_at"] // 1000]
    # 2. the payload against its rule
    H, S = set(P["holders"]), set(P["serve_nodes"])
    W = set(P["charter"].get("transparency_services", []))
    later = "prev" in P["refs"]
    if later != (P["version"] != 1):
        return "Invalid", "version_prev_mismatch"
    for xs in (P["holders"], P["serve_nodes"], P["charter"]["scope"], P["charter"].get("transparency_services", []),
               P["refs"]["also"]["cites"]):
        if not is_set(xs):
            return "Invalid", "federation_set_semantics_unsorted"
    if H & S or H & W or S & W:
        return "Invalid", "holders_seats_overlap"
    if set(P["charter"]["recovery_commitments"]) != H:
        return "Invalid", "recovery_commitments_not_holders"
    if not {"infra:attest", "infra:serve"} <= set(P["charter"]["scope"]):
        return "Invalid", "scope_missing_infra"
    # 3. the anchor, or prev
    if later:
        if prev is None:
            return "Waiting", ["prev"]
        if prev == "not_valid":
            return "nothing", "genesis_bundle_prev_not_valid"
        if P["version"] != prev["version"] + 1:
            return "Invalid", "version_prev_mismatch"
        if P["family_key_id"] != prev["family_key_id"]:
            return "Invalid", "family_key_id_changed"
    else:
        kind, value = anchor
        if (kind == "thumbprints" and set(value) != H) or (kind == "object_id" and value != object_id(GENESIS_TYP, cde(P))):
            return "nothing", "genesis_bundle_not_anchored"
    # 4. the named rows
    rvoices = [v for v in voices if not isinstance(v, str)]          # ("recovery", iss, recovery key)
    cites = P["refs"]["also"]["cites"]
    missing = [c for c in cites if c[1][1] not in rows]
    if missing:
        return "Waiting", missing
    place = {}
    for c in cites:
        fam, author, extra = rows[c[1][1]]
        if (fam == "key:record" and later and ("recovery_key", author) not in place
                and any(v[1] == author and v[2] == extra.get("key") for v in rvoices)):
            slot = ("recovery_key", author)          # the recovery key's own record, named for self-containment
        elif fam == "key:record" and author in H | S | W:
            slot = ("record", author)
        elif fam == "identity:occurrence" and author in S:
            slot = ("binding", author)
        else:
            return "nothing", "genesis_bundle_row_unplaced"
        if slot in place:
            return "nothing", "genesis_bundle_row_unplaced"
        place[slot] = (c, extra)
    for party in H | S | W:
        if ("record", party) not in place:
            return "nothing", "genesis_bundle_row_unplaced"
    for seat in S:
        if ("binding", seat) not in place:
            return "nothing", "genesis_bundle_row_unplaced"
        rec_ref, rec = place[("record", seat)]
        _, binding = place[("binding", seat)]
        if rec.get("valid_until", 0) <= P["asserted_at"] or binding.get("cites") != rec_ref or binding.get("head") != rec_ref:
            return "nothing", "genesis_bundle_row_invalid"
        if (binding.get("identity_key_id"), binding.get("occurrence_key_id"), binding.get("device_class")) != (seat, seat, "server"):
            return "nothing", "genesis_bundle_row_invalid"     # the seat's binding is an identity:occurrence of the seat, a server
    keys = {h: place[("record", h)][1].get("key") for h in H}
    coms = dict(P["charter"]["recovery_commitments"])
    spent = set(prev["spent"]) if later else set()
    ever = set(prev["ever"]) if later else set()
    recovery = later and len(voices) == 1 and len(rvoices) == 1
    if recovery:
        # the end of step 4: a recovery's Invalid rules, once its records are placed
        PH, h, rk = set(prev["holders"]), rvoices[0][1], rvoices[0][2]
        changed = {x for x in H | PH if keys.get(x) != prev["keys"].get(x) or coms.get(x) != prev["coms"].get(x)}
        if (changed - {h} or H != PH or S != set(prev["seats"])
                or {k: v for k, v in P["charter"].items() if k != "recovery_commitments"} != prev["charter_rest"]):
            return "Invalid", "recovery_changes_other_seat"
        if keys.get(h) == rk or cde(recovery_commitment(keys.get(h))) in ever:
            return "Invalid", "recovery_key_is_signing_key"
        if keys.get(h) == prev["keys"].get(h):
            return "Invalid", "recovery_reuses_signing_key"
    # then, for every later bundle: no holder re-seated at a key its lineage retired or its in-force recovery key.
    # It reads the cited records and the predecessor only, never the statements held.
    retired = {x: set(v) for x, v in prev.get("retired", {}).items()} if later else {}
    moved = set()
    if later:
        for x in H & set(prev["holders"]):
            if keys.get(x) != prev["keys"].get(x):
                moved.add(x)
                if (cde(keys.get(x)) in retired.get(x, set())
                        or recovery_commitment(keys.get(x)) == prev["coms"].get(x)):
                    return "Invalid", "holder_key_retired"
    # 5. the custody gate
    for x in H:
        ev = place[("record", x)][1]
        if not ev.get("chain_verifies") or ev.get("pq_custody") != "removable_offline":
            return "nothing", "genesis_holder_custody"
    # 6. the count, or a recovery's one statement
    if not later:
        if not H <= {v for v in voices if isinstance(v, str)}:
            return "nothing", "genesis_bundle_count_unmet"
    else:
        PH = set(prev["holders"])
        if any(cde(x) in spent for x in coms.values()):
            return "nothing", "genesis_bundle_count_unmet:recovery_commitment_spent"   # never returns
        if recovery:
            if cde(recovery_commitment(rk)) in spent or coms[h] == prev["coms"].get(h):
                return "nothing", "genesis_bundle_count_unmet:recovery_commitment_spent"
            if ("recovery_key", h) not in place or prev["coms"].get(h) != recovery_commitment(rk):
                return "nothing", "genesis_bundle_count_unmet:recovery_commitment_mismatch"
            spent.add(cde(prev["coms"][h]))
            retired.setdefault(h, set()).add(cde(rk))
        else:
            yes = {v for v in voices if isinstance(v, str)}
            if not moved <= yes:              # a routine rotation: the holder's own counted voice, current key
                return "nothing", "genesis_bundle_row_invalid"
            added = H - PH
            recom = {x for x in H & PH if coms[x] != prev["coms"][x]}
            if len(yes & PH) * 2 <= len(PH) or not (added | recom) <= yes:
                return "nothing", "genesis_bundle_count_unmet"
    ever |= {cde(x) for x in coms.values()}
    for x in moved:
        retired.setdefault(x, set()).add(cde(prev["keys"][x]))
    return "Valid", {"retired": retired, "holders": sorted(H), "seats": {s: place[("binding", s)][1]["xwing"] for s in sorted(S)},
                     "version": P["version"], "family_key_id": P["family_key_id"], "keys": keys, "coms": coms,
                     "spent": spent, "ever": ever,
                     "charter_rest": {k: v for k, v in P["charter"].items() if k != "recovery_commitments"}}


def reader_samples():
    """The reference reader over a valid first bundle, later bundles on it, and one break per rule it states; each
    break must give its own answer, never Valid."""
    H = [iref(0), iref(1), iref(2)]
    S = [iref(3), iref(4)]
    D = iref(5)
    key = lambda n: {1: 7, 3: -70100, -1: bytes([n]) * 1984}
    rid = lambda n: [2, [-16, bytes([n]) * 32]]
    rows = {}
    for n, h in enumerate(H + [D]):
        rows[bytes([0x10 + n]) * 32] = ("key:record", h, {"chain_verifies": True, "pq_custody": "removable_offline", "key": key(n)})
    for n, s_ in enumerate(S):
        rows[bytes([0x20 + n]) * 32] = ("key:record", s_, {"valid_until": 1794614400000})
        rows[bytes([0x30 + n]) * 32] = ("identity:occurrence", s_, {"xwing": ("transit-%d" % n, "onion-%d" % n),
                                                                     "cites": rid(0x20 + n), "head": rid(0x20 + n), "identity_key_id": s_,
                                                                     "occurrence_key_id": s_, "device_class": "server"})
    # A's rotated record (key 7) and the record of a key that is A's recovery key (key 50)
    rows[bytes([0x17]) * 32] = ("key:record", H[0], {"chain_verifies": True, "pq_custody": "removable_offline", "key": key(7)})
    rows[bytes([0x18]) * 32] = ("key:record", H[0], {"chain_verifies": True, "pq_custody": "removable_offline", "key": key(50)})
    rows[bytes([0x1A]) * 32] = ("key:record", H[0], {"chain_verifies": True, "pq_custody": "removable_offline", "key": key(50)})
    base = [0x10, 0x11, 0x12, 0x20, 0x21, 0x30, 0x31]
    cites_of = lambda ids: sorted((rid(n) for n in ids), key=cde)
    rc = lambda n: recovery_commitment(key(n))
    coms0 = {H[0]: rc(50), H[1]: rc(51), H[2]: rc(52)}

    def payload(cites=base, coms=coms0, holders=H, **ch):
        p = {"refs": {"also": {"cites": cites_of(cites)}}, "version": 1, "asserted_at": 1763078400000,
             "family_key_id": "humanity-accord", "holders": sorted(holders, key=cde), "serve_nodes": S,
             "charter": {"recovery_commitments": dict(coms), "scope": ["infra:serve", "infra:attest"]}}
        p.update(ch)
        return p
    voices = [(h, 1763078400) for h in H]
    anchor = ("thumbprints", H)
    bad_custody = dict(rows)
    bad_custody[bytes([0x10]) * 32] = ("key:record", H[0], {"chain_verifies": True, "pq_custody": "software_wrapped"})
    no_chain = dict(rows)
    no_chain[bytes([0x11]) * 32] = ("key:record", H[1], {"chain_verifies": False, "pq_custody": "removable_offline"})
    short_seat = dict(rows)
    short_seat[bytes([0x20]) * 32] = ("key:record", S[0], {"valid_until": 1763078400000})
    good = payload()
    g_ans, g_place = read_bundle(good, voices, rows, anchor)
    gid = object_id(GENESIS_TYP, cde(good))
    later = lambda cites=base, coms=coms0, holders=H, **ch: payload(cites, coms, holders, version=2,
                                                                     refs={"prev": gid, "also": {"cites": cites_of(cites)}}, **ch)
    addD = later(base + [0x13], {**coms0, D: rc(53)}, H + [D])
    REC = [0x17, 0x18, 0x11, 0x12, 0x20, 0x21, 0x30, 0x31]     # A's new record and its recovery key's record
    rec = later(REC, {**coms0, H[0]: rc(60)})
    rec_v = [(("recovery", H[0], key(50)), 1763078400)]
    breaks = [
        ("a missing holder signature", (good, voices[:2], rows, anchor), ("nothing", "genesis_bundle_count_unmet")),
        ("an iat not floor(asserted_at / 1000), refused alone", (good, voices[:2] + [(H[2], 1763078401)], rows, anchor),
         ("nothing", "genesis_bundle_count_unmet")),
        ("a seat whose binding is not in cites", (payload(cites=[n for n in base if n != 0x31]), voices, rows, anchor),
         ("nothing", "genesis_bundle_row_unplaced")),
        ("holders and serve_nodes overlapping", (payload(serve_nodes=[H[0], S[0]]), voices, rows, anchor), ("Invalid", "holders_seats_overlap")),
        ("a holder not removable_offline", (good, voices, bad_custody, anchor), ("nothing", "genesis_holder_custody")),
        ("a holder whose chain does not verify", (good, voices, no_chain, anchor), ("nothing", "genesis_holder_custody")),
        ("a holder set unlike the anchor", (good, voices, rows, ("thumbprints", H[:2] + [iref(6)])), ("nothing", "genesis_bundle_not_anchored")),
        ("an object id unlike the anchor", (good, voices, rows, ("object_id", [-16, bytes(32)])), ("nothing", "genesis_bundle_not_anchored")),
        ("a cited row not held", (good, voices, {k: v for k, v in rows.items() if k != bytes([0x20]) * 32}, anchor), ("Waiting", None)),
        ("a version 2 with no prev", (payload(version=2), voices, rows, anchor), ("Invalid", "version_prev_mismatch")),
        ("a scope out of set order", (payload(charter={"recovery_commitments": coms0, "scope": ["infra:attest", "infra:serve"]}),
                                      voices, rows, anchor), ("Invalid", "federation_set_semantics_unsorted")),
        ("a seat whose record ends before the bundle", (good, voices, short_seat, anchor), ("nothing", "genesis_bundle_row_invalid")),
        ("a seat whose binding does not name its record",
         (good, voices, {**rows, bytes([0x30]) * 32: ("identity:occurrence", S[0], {"xwing": ("transit-0", "onion-0"), "identity_key_id": S[0],
                                                                                    "occurrence_key_id": S[0], "device_class": "server"})}, anchor),
         ("nothing", "genesis_bundle_row_invalid")),
        ("a seat binding with no identity_key_id",
         (good, voices, {**rows, bytes([0x30]) * 32: ("identity:occurrence", S[0], {k: v for k, v in rows[bytes([0x30]) * 32][2].items()
                                                                                    if k != "identity_key_id"})}, anchor),
         ("nothing", "genesis_bundle_row_invalid")),
        ("a seat binding without refs.head",
         (good, voices, {**rows, bytes([0x30]) * 32: ("identity:occurrence", S[0], {k: v for k, v in rows[bytes([0x30]) * 32][2].items()
                                                                                    if k != "head"})}, anchor),
         ("nothing", "genesis_bundle_row_invalid")),
        ("a seat binding of device_class phone",
         (good, voices, {**rows, bytes([0x30]) * 32: ("identity:occurrence", S[0], dict(rows[bytes([0x30]) * 32][2], device_class="phone"))}, anchor),
         ("nothing", "genesis_bundle_row_invalid")),
        # later bundles
        ("a later bundle whose prev is not held", (addD, voices + [(D, 1763078400)], rows, anchor, None), ("Waiting", None)),
        ("a later bundle whose prev is not Valid", (addD, voices + [(D, 1763078400)], rows, anchor, "not_valid"),
         ("nothing", "genesis_bundle_prev_not_valid")),
        ("a later bundle changing family_key_id", (dict(addD, family_key_id="another-accord"), voices + [(D, 1763078400)], rows, anchor, g_place),
         ("Invalid", "family_key_id_changed")),
        ("an added holder who did not sign", (addD, voices, rows, anchor, g_place), ("nothing", "genesis_bundle_count_unmet")),
        ("a change on a minority", (addD, voices[:1] + [(D, 1763078400)], rows, anchor, g_place), ("nothing", "genesis_bundle_count_unmet")),
        ("a recovery under the holder's signing key", (later([0x17, 0x10, 0x11, 0x12, 0x20, 0x21, 0x30, 0x31], {**coms0, H[0]: rc(60)}),
                                                       [(("recovery", H[0], key(0)), 1763078400)], rows, anchor, g_place),
         ("nothing", "genesis_bundle_count_unmet:recovery_commitment_mismatch")),
        ("a recovery keeping its signing key", (later([0x10, 0x18, 0x11, 0x12, 0x20, 0x21, 0x30, 0x31], {**coms0, H[0]: rc(60)}),
                                                rec_v, rows, anchor, g_place), ("Invalid", "recovery_reuses_signing_key")),
        ("a recovery that also re-commits another holder", (later(REC, {**coms0, H[0]: rc(60), H[1]: rc(61)}),
                                                             rec_v, rows, anchor, g_place), ("Invalid", "recovery_changes_other_seat")),
        ("a recovery seating its own recovery key", (later([0x18, 0x1A, 0x11, 0x12, 0x20, 0x21, 0x30, 0x31], {**coms0, H[0]: rc(60)}),
                                                     rec_v, rows, anchor, g_place), ("Invalid", "recovery_key_is_signing_key")),
        ("a recovery keeping the spent commitment", (later(REC, coms0), rec_v, rows, anchor, g_place),
         ("nothing", "genesis_bundle_count_unmet:recovery_commitment_spent")),
        ("a recovery whose recovery key's record is not named", (later([0x17, 0x11, 0x12, 0x20, 0x21, 0x30, 0x31], {**coms0, H[0]: rc(60)}),
                                                                 rec_v, rows, anchor, g_place),
         ("nothing", "genesis_bundle_count_unmet:recovery_commitment_mismatch")),
    ]
    later_ok = [("a roster change adding a holder, signed by a majority and the added holder",
                 (addD, voices[:2] + [(D, 1763078400)], rows, anchor, g_place)),
                ("a recovery by the recovery key alone", (rec, rec_v, rows, anchor, g_place))]
    return (good, voices, rows, anchor), (cde(good), gid), breaks, later_ok


# ---------------------------------------------------------------- step 8: the key of iss (CC 2.6.1.7)
IREF = "urn:ietf:params:oauth:ckt:sha-256:"


def thumb(n):
    """A sample key's 32-byte thumbprint."""
    return hashlib.sha256(b"sample key %d" % n).digest()


def iref_of(t):
    """The identity reference of the key with thumbprint t (CC 2.6.1.1): the thumbprint URI, base64url, no padding."""
    import base64
    return IREF + base64.urlsafe_b64encode(t).decode().rstrip("=")


KEY_BREAK = set()   # deliberate breaks of the reader, switched on by key_iss_checks


def read_kid_of_iss(kid, iss, records, lineage=None, occs=()):
    """Step 8 of CC 2.6.1.8 for one statement: ("Valid", None), ("Waiting", row id) or ("Invalid", "kid_not_of_iss"),
    with the detail "kid_not_of_iss:rotation_after_revocation" where a link fails only by its predecessor's own
    revoked_after. records: row id -> {"key", "iss", "target" (the predecessor's record, a rotation), "supersedes" (the
    key's own earlier record, a renewal), "voices" (the keys that signed it), "in_span" (the predecessor's statement
    is made inside the predecessor's record), "after_revocation" (it is made at or after the predecessor's own
    revoked_after, CC 2.4.1.1)}. lineage: None (no accord lineage held), ("not held", object id) where the bundle in
    force is not held, or ("held", seats, counted) for the bundle in force. occs: the identity:occurrence rows of iss the
    reader holds, each {"id", "okey", "own_voice", "admitted", "signer_of_iss", "covers" (the statement's instant,
    half-open), "evicted", "machine_under_person"}. A rotation record missing a voice waits on that record ("voice:"),
    since a counted row gains voices without changing its row id. With no record of kid held, step 6 has already
    answered Waiting."""
    if iref_of(kid) == iss or "any_key" in KEY_BREAK:
        return "Valid", None                          # (a) kid is the thumbprint inside iss
    if "genesis_only" in KEY_BREAK:
        return "Invalid", "kid_not_of_iss"
    waiting = revoked = None
    if lineage and lineage[0] == "held":              # (c) the bundle in force seats kid for iss
        if (lineage[2] or "uncounted_bundle" in KEY_BREAK) and lineage[1].get(iss) == kid:
            return "Valid", None
    elif lineage:
        waiting = lineage[1]                          # the bundle in force is not held: Waiting on it
    for o in occs if "skip_occurrence" not in KEY_BREAK else ():   # (d) a live occurrence of iss binds kid
        if o["okey"] != kid:
            continue
        if not o["own_voice"]:
            waiting = waiting or "voice:" + o["id"]   # the bound key's own voice is not held: Waiting on it
        elif (o["admitted"] and (o["signer_of_iss"] or "occ_any_signer" in KEY_BREAK) and o["covers"]
              and not o["evicted"] and (not o["machine_under_person"] or "occ_agent_as_person" in KEY_BREAK)):
            return "Valid", None
    mine = [rid for rid, r in records.items() if r["key"] == kid]
    if not mine:
        return "Waiting", waiting or kid              # step 6: the key record is not held
    for rid in mine:
        r, seen = records[rid], set()
        while True:
            if iref_of(r["key"]) == iss:
                return "Valid", None                  # (b) the chain reached iss's genesis key's record
            if (r["iss"] != iss and "any_identity" not in KEY_BREAK) or rid in seen:
                break                                 # a record of another identity
            seen.add(rid)
            if r.get("supersedes"):                   # a renewal: the chain does not move
                nxt = r["supersedes"]
            elif r.get("target"):                     # a rotation: the predecessor's record, and its statement
                nxt = r["target"]
            else:
                if "any_identity" in KEY_BREAK:
                    return "Valid", None
                break                                 # a first record of a key that is not iss's genesis key
            if nxt not in records:
                waiting = waiting or nxt              # a link not held: Waiting on that row
                break
            p = records[nxt]
            if r.get("target") and not r.get("in_span", True):
                break                                 # the predecessor's statement lies outside its record: fixed by bytes
            if r.get("target") and ((p["key"] not in r["voices"] and "no_predecessor_statement" not in KEY_BREAK)
                                    or r["key"] not in r["voices"]):
                waiting = waiting or "voice:" + rid   # a voice is not held: the record waits for it
                break
            if r.get("target") and not handed_on(rid, records):
                break                                 # a rival rotation of the same predecessor: nothing is handed on
            if r.get("target") and r.get("after_revocation"):
                revoked = True                        # made at or after the predecessor's own revoked_after
                break
            if r.get("supersedes") and p["key"] != r["key"]:
                break
            rid, r = nxt, p
    if waiting:
        return "Waiting", waiting
    return "Invalid", "kid_not_of_iss:rotation_after_revocation" if revoked else "kid_not_of_iss"


def handed_on(rid, records):
    """A rotation hands on only where the frontier of its predecessor's rotations names its key alone (CC 2.4.1.1).
    A rival counts only where it names a record of the predecessor covering its own instant ("in_span") and carries
    the predecessor's statement; a rotation that "names" others has them in its past."""
    if "rivals_ignored" in KEY_BREAK:
        return True
    old = records[records[rid]["target"]]["key"]
    rots = {i: x for i, x in records.items() if x.get("target") in records and records[x["target"]]["key"] == old
            and (old in x["voices"] or "no_predecessor_statement" in KEY_BREAK) and (x.get("in_span", True) or "uncovered_rival" in KEY_BREAK)}
    named = {n for x in rots.values() for n in x.get("names", ())}
    return {x["key"] for i, x in rots.items() if i not in named} == {records[rid]["key"]}


def key_iss_samples():
    """(name, kid, iss, records, answer, lineage, occurrences): the samples of step 8, with the answer the text gives."""
    gA, kB, kC, gE = thumb(1), thumb(2), thumb(3), thumb(9)
    A = iref_of(gA)
    pA = {"key": gA, "iss": A, "voices": {gA}}
    qB = {"key": kB, "iss": A, "target": "pA", "voices": {kB, gA}}
    rB = {"key": kB, "iss": A, "supersedes": "qB", "voices": {kB}}
    qC = {"key": kC, "iss": A, "target": "qB", "voices": {kC, kB}}
    pE = {"key": gE, "iss": iref_of(gE), "voices": {gE}}
    kR, kT = thumb(4), thumb(6)
    qT = {"key": kT, "iss": A, "target": "pA", "voices": {kT, gA}}
    pR = {"key": kR, "iss": A, "voices": {kR}}        # a recovery key's record: no rotation record, no old key
    valid = [
        ("the genesis key signing as itself, no record held", gA, A, {}),
        ("the genesis key signing as itself", gA, A, {"pA": pA}),
        ("a successor reached by one rotation record", kB, A, {"pA": pA, "qB": qB}),
        ("a successor under its own renewal", kB, A, {"pA": pA, "qB": qB, "rB": rB}),
        ("a successor two rotations on", kC, A, {"pA": pA, "qB": qB, "qC": qC}),
        ("a key with a record of another identity beside one that reaches", kB, A,
         {"pA": pA, "qB": qB, "xB": {"key": kB, "iss": iref_of(gE), "voices": {kB}}}),
    ]
    other = [
        ("an unrelated held key whose record names another identity", gE, A, {"pA": pA, "pE": pE}, ("Invalid", "kid_not_of_iss")),
        ("a successor whose rotation record is not held", kB, A, {"pA": pA}, ("Waiting", kB)),
        ("a rotation record whose predecessor's record is not held", kB, A, {"qB": qB}, ("Waiting", "pA")),
        ("a record of another identity beside a chain that waits", kB, A,
         {"qB": qB, "xB": {"key": kB, "iss": iref_of(gE), "voices": {kB}}}, ("Waiting", "pA")),
        ("a record claiming iss with no rotation", gE, A, {"pA": pA, "xE": {"key": gE, "iss": A, "voices": {gE}}},
         ("Invalid", "kid_not_of_iss")),
        ("a rotation record without the predecessor's statement", kB, A, {"pA": pA, "qB": dict(qB, voices={kB})},
         ("Waiting", "voice:qB")),
        ("a rotation record whose predecessor's statement is outside its record", kB, A, {"pA": pA, "qB": dict(qB, in_span=False)},
         ("Invalid", "kid_not_of_iss")),
        ("a rotation record signed after the predecessor's own revoked_after", kB, A, {"pA": pA, "qB": dict(qB, after_revocation=True)},
         ("Invalid", "kid_not_of_iss:rotation_after_revocation")),
        ("a rotation record without the new key's own statement", kB, A, {"pA": pA, "qB": dict(qB, voices={gA})},
         ("Waiting", "voice:qB")),
        ("two rival rotations of one predecessor", kB, A, {"pA": pA, "qB": qB, "qT": qT}, ("Invalid", "kid_not_of_iss")),
        ("a key only a bundle not counted seats", kR, A, {"pR": pR}, ("Invalid", "kid_not_of_iss"), ("held", {A: kR}, False)),
        ("a key a superseded bundle seated, the bundle in force seating another", kR, A, {"pR": pR}, ("Invalid", "kid_not_of_iss"),
         ("held", {A: thumb(5)}, True)),
        ("a recovered key whose bundle in force is not held", kR, A, {"pR": pR}, ("Waiting", "bundle-2"), ("not held", "bundle-2")),
        ("a key rotated from another identity", kC, A, {"pE": pE, "qC": {"key": kC, "iss": iref_of(gE), "target": "pE", "voices": {kC, gE}}},
         ("Invalid", "kid_not_of_iss")),
    ]
    valid += [("two rivals settled by a rotation naming both", kB, A,
               {"pA": pA, "qB": qB, "qT": qT, "dB": dict(qB, names=("qB", "qT"))}),
              ("a rival naming no record of the predecessor that covers its instant blocks nothing", kB, A,
               {"pA": pA, "qB": qB, "qT": dict(qT, in_span=False)})]
    valid.append(("a recovered key the bundle in force seats for iss", kR, A, {"pR": pR}, ("held", {A: kR}, True)))
    out = [(n, k, i, r, ("Valid", None), None) for n, k, i, r in valid[:-1]] + [valid[-1][:4] + (("Valid", None), valid[-1][4])]
    out = [o + ((),) for o in out] + [(o if len(o) == 6 else o + (None,)) + ((),) for o in other]
    kD, kG = thumb(7), thumb(8)
    pD = {"key": kD, "iss": A, "voices": {kD}}
    oD = {"id": "oD", "okey": kD, "own_voice": True, "admitted": True, "signer_of_iss": True, "covers": True,
          "evicted": False, "machine_under_person": False}
    inv = ("Invalid", "kid_not_of_iss")
    out += [
        ("a person's second device bound by a live admitted occurrence", kD, A, {"pD": pD}, ("Valid", None), None, (oD,)),
        ("an occurrence the roster door evicted", kD, A, {"pD": pD}, inv, None, (dict(oD, evicted=True),)),
        ("an occurrence signed by a key that is no key of iss", kD, A, {"pD": pD}, inv, None, (dict(oD, signer_of_iss=False),)),
        ("an occurrence the roster door did not admit", kD, A, {"pD": pD}, inv, None, (dict(oD, admitted=False),)),
        ("a statement at or after the occurrence's end", kD, A, {"pD": pD}, inv, None, (dict(oD, covers=False),)),
        ("an agent key bound under a person's identity", kG, A, {"pG": {"key": kG, "iss": A, "voices": {kG}}}, inv, None,
         (dict(oD, okey=kG, machine_under_person=True),)),
        ("an occurrence without the bound key's own voice", kD, A, {"pD": pD}, ("Waiting", "voice:oD"), None,
         (dict(oD, own_voice=False),)),
    ]
    return out


def key_iss_checks():
    """(line, problems): every sample gives the answer the text gives."""
    bad = []
    for name, kid, iss, recs, want, lin, occs in key_iss_samples():
        got = read_kid_of_iss(kid, iss, recs, lin, occs)
        if got != want:
            bad.append(f"reference key reader: {name} gives {got}, the text gives {want}")
    caught = 0
    for brk in ("any_key", "any_identity", "no_predecessor_statement", "genesis_only", "uncounted_bundle",
                "rivals_ignored", "uncovered_rival", "skip_occurrence", "occ_any_signer", "occ_agent_as_person"):
        KEY_BREAK.add(brk)
        if any(read_kid_of_iss(k, i, r, lin, oc) != w for _, k, i, r, w, lin, oc in key_iss_samples()):
            caught += 1
        else:
            bad.append(f"deliberate break not caught: the key reader with {brk}")
        KEY_BREAK.discard(brk)
    n = len(key_iss_samples())
    nv = sum(1 for s in key_iss_samples() if s[4][0] == "Valid")
    return (f"reference key reader (step 8): {nv} statements Valid, {n - nv} give their own answer "
            f"(Waiting or kid_not_of_iss); {caught} broken readers caught"), bad


def reader_checks():
    """(line, problems) for the reference reader: the valid bundle is Valid under both anchors with its placement, the
    valid later bundles are Valid, and each break gives its own answer."""
    bad = []
    (g, v, r, a), (_, oid), breaks, later_ok = reader_samples()
    for anc in (a, ("object_id", oid)):
        ans, out = read_bundle(g, v, r, anc)
        if ans != "Valid" or out["seats"].get(iref(3)) != ("transit-0", "onion-0") or len(out["holders"]) != 3:
            bad.append(f"reference reader: the valid bundle gives {ans} under {anc[0]}")
    for why, args in later_ok:
        ans, out = read_bundle(*args)
        if ans != "Valid":
            bad.append(f"reference reader: {why} gives {ans} {out if isinstance(out, str) else ''}")
    caught = 0
    for why, args, (want, reason) in breaks:
        ans, out = read_bundle(*args)
        if ans != want or (reason is not None and out != reason):
            bad.append(f"deliberate break not caught: {why} gives {ans} {out if isinstance(out, str) else ''}")
        else:
            caught += 1
    # a spent commitment never returns, across bundles: a second recovery on the first
    rec, rec_v, rows, anchor, gp = later_ok[1][1]
    ans, p1 = read_bundle(rec, rec_v, rows, anchor, gp)
    if ans == "Valid":
        rows2 = dict(rows)
        h0 = next(h for h in p1["holders"] if p1["keys"][h] != gp["keys"][h])
        key = lambda n: {1: 7, 3: -70100, -1: bytes([n]) * 1984}
        rows2[bytes([0x19]) * 32] = ("key:record", h0, {"chain_verifies": True, "pq_custody": "removable_offline", "key": key(8)})
        rows2[bytes([0x1B]) * 32] = ("key:record", h0, {"key": key(60)})
        cites = [c for c in rec["refs"]["also"]["cites"] if c[1][1] not in (bytes([0x17]) * 32, bytes([0x18]) * 32)]
        cites += [[2, [-16, bytes([0x19]) * 32]], [2, [-16, bytes([0x1B]) * 32]]]
        cites = sorted(cites, key=cde)
        nxt = lambda com: dict(rec, version=3, refs={"prev": object_id(GENESIS_TYP, cde(rec)), "also": {"cites": cites}},
                               charter=dict(rec["charter"], recovery_commitments={**rec["charter"]["recovery_commitments"], h0: com}))
        v2 = [(("recovery", h0, key(60)), 1763078400)]
        a_ret, o_ret = read_bundle(nxt(recovery_commitment(key(50))), v2, rows2, anchor, p1)
        a_new, _ = read_bundle(nxt(recovery_commitment(key(70))), v2, rows2, anchor, p1)
        a_old, o_old = read_bundle(nxt(recovery_commitment(key(70))), [(("recovery", h0, key(50)), 1763078400)], rows2, anchor, p1)
        if (a_ret, o_ret) != ("nothing", "genesis_bundle_count_unmet:recovery_commitment_spent"):
            bad.append(f"deliberate break not caught: a second recovery naming the spent commitment gives {a_ret}")
        elif a_old == "Valid" or o_old == "genesis_bundle_count_unmet":
            bad.append("deliberate break not caught: a second recovery under the spent recovery key is Valid")
        elif a_new != "Valid":
            bad.append(f"reference reader: a second recovery with a fresh commitment gives {a_new}")
        else:
            caught += 2
    return (f"reference bundle reader: the valid bundle is Valid under both anchors, {len(later_ok)} later bundles are "
            f"Valid; {caught} broken bundles give their own answer"), bad


CDDL_JOBS = max(1, int(os.environ.get("CC_CDDL_JOBS", "6")))      # validator processes at once, over both checks


def validate_all(tool, jobs):
    """Run `cddl <schema> validate <sample>` for each (schema path, sample bytes), CDDL_JOBS at a time.
    Returns one (returncode, message) for each job, in the order given. Each sample has its own file."""
    from concurrent.futures import ThreadPoolExecutor

    def one(job):
        schema, blob = job
        fd, f = tempfile.mkstemp(suffix=".cbor", dir=os.path.dirname(schema))
        with os.fdopen(fd, "wb") as h:
            h.write(blob)
        try:
            r = subprocess.run([tool, schema, "validate", f], capture_output=True, text=True)
        finally:
            os.unlink(f)
        return r.returncode, (r.stderr or r.stdout).strip()[:300]
    with ThreadPoolExecutor(CDDL_JOBS) as ex:
        return list(ex.map(one, jobs))


def cddl_checks(text, later=True):
    """(lines, problems): parse the CDDL and validate the samples, with the `cddl` gem when present."""
    tool = find_tool("cddl")
    if not tool:
        return ["cddl not installed: manifests/signed_object_v2.cddl is not parsed here "
                "(gem install --user-install cddl)"], []
    lines, bad = [], []
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "signed_object_v2.cddl")
        open(src, "w", encoding="utf-8").write(text)
        r = subprocess.run([tool, src, "generate"], capture_output=True, text=True)
        if r.returncode:
            return lines, [f"manifests/signed_object_v2.cddl does not parse: {(r.stderr or r.stdout).strip()[:300]}"]
        lines.append("manifests/signed_object_v2.cddl parses")
        n = 0
        good_s, broken_s = list(sample_statement()), list(broken_samples())
        res = iter(validate_all(tool, [(src, blob) for _, blob in good_s] + [(src, blob) for _, blob in broken_s]))
        for name, blob in good_s:
            rc, msg = next(res)
            if rc:
                bad.append(f"schema sample {name} does not validate: {msg}")
            n += 1
        f = os.path.join(d, "broken.cbor")
        # deliberate breaks: each sample below differs from a valid one in one way the text refuses
        refused = 0
        for why, blob in broken_s:
            if next(res)[0] == 0:
                bad.append(f"deliberate break not caught: {why} validated")
            else:
                refused += 1
        lines.append(f"{n} schema samples validate (built here; no known-answer vector); "
                     f"{refused} broken samples are refused")
        # the genesis bundle's payload, checked against its own rule as the root: ceg-anything would
        # also admit a broken bundle as an attestation-envelope
        groot = os.path.join(d, "genesis.cddl")
        open(groot, "w", encoding="utf-8").write("genesis-root = ceg-genesis-bundle\n" + text)
        good, broken = genesis_samples()
        res = iter(validate_all(tool, [(groot, good)] + [(groot, blob) for _, blob in broken]))
        rc, msg = next(res)
        if rc:
            bad.append(f"genesis bundle sample does not validate: {msg}")
        grefused = 0
        for why, blob in broken:
            if next(res)[0] == 0:
                bad.append(f"deliberate break not caught: {why} validated")
            else:
                grefused += 1
        lines.append(f"1 genesis bundle sample validates; {grefused} broken bundles are refused")
        acc = {root: (ok, broken) for root, ok, broken in accord_samples()}
        for root, (ok, broken), what in (("key-record-members", key_record_samples(), "key record with its custody member"),
                                         *((("key-record-members", room_key_record_samples(), "record of a room key"),
                                            *room_binding_samples(), *leaf_and_group_samples()) if later else ()),
                                         ("recovery-commitment-input", recovery_samples(), "recovery commitment input"),
                                         ("accord-invocation", acc["accord-invocation"], "accord invocation payload"),
                                         ("accord-lifecycle", acc["accord-lifecycle"], "accord lifecycle payload"),
                                         ("transport-destination-binding", binding_samples(), "transport destination binding")):
            rp = os.path.join(d, root + ".cddl")
            if not os.path.exists(rp):
                open(rp, "w", encoding="utf-8").write(f"sample-root = {root}\n" + text)
            res = iter(validate_all(tool, [(rp, ok)] + [(rp, blob) for _, blob in broken]))
            rc, msg = next(res)
            if rc:
                bad.append(f"{what} sample does not validate: {msg}")
            n_ref = 0
            for why, blob in broken:
                if next(res)[0] == 0:
                    bad.append(f"deliberate break not caught: {why} validated")
                else:
                    n_ref += 1
            lines.append(f"1 {what} sample validates; {n_ref} broken ones are refused")
    return lines, bad


# ---------------------------------------------------------------- the Part block
def md_cell(s):
    return s.replace("|", "\\|")


def part_of(path):
    m = re.match(r"part_(\d+)_", os.path.basename(path))
    return m.group(1) if m else None


def cc_link(d, here):
    """A section link from the Part at `here`: same-file within that Part, the owning Part's file otherwise."""
    part = d.split(".")[0]
    if part == part_of(here):
        return f"[{d}](#{d})"
    hits = glob.glob(os.path.join(ROOT, "constitution", f"part_{part}_*.md"))
    return f"[{d}]({os.path.basename(hits[0])}#{d})" if hits else f"[{d}](#{d})"


def member_cell(r):
    m = r["member"]
    if r["rule"] == "-":
        return md_cell(m) if m != "-" else "—"
    return f"`{md_cell(m)}`"


def build_block(rows, here):
    L = [""]
    L.append("*This table is rendered from one data file and checked member for member against "
             "[`manifests/signed_object_v2.cddl`](../manifests/signed_object_v2.cddl), the schema, with the payload rules of "
             "[`manifests/family_payloads_v2.cddl`](../manifests/family_payloads_v2.cddl); the two never disagree.*")
    L.append("")
    L.append("**Placement vocabulary.** `statement`: a position of the `COSE_Sign1` array. "
             "`header:protected`: the protected header, covered by the signature. "
             "`header:cwt`: a CWT claim inside the protected header. "
             "`header:unprotected`: never signed, and read by no admission check. "
             "`payload`: covered by the signature and by the row id. "
             "`payload:refs`: inside `refs`, the one member that names rows. "
             "`payload:body`: inside `body`. "
             "`derived`: computed by a verifier, never carried as such. "
             "`object`: a member of a signed object that is not a row. "
             "`none`: a logical name with no member of its own.")
    L.append("")
    L.append("**Logical names.** The Parts name members by their logical names. "
             "The logical name of each member stands in the first column; a logical name with no member of its own "
             "stands in the last table, with what carries it.")
    L.append("")
    for obj, title in OBJECTS:
        subset = [r for r in rows if r["object"] == obj]
        if not subset:
            continue
        L.append(f"**{title}**")
        L.append("")
        L.append("| Logical name | CBOR member | Placement | Type | Required when | CC | Note |")
        L.append("|---|---|---|---|---|---|---|")
        for r in subset:
            cc = " ".join(cc_link(d, here) for d in r["cc_ref"].split()) or "—"
            L.append("| %s | %s | %s | %s | %s | %s | %s |" % (
                ", ".join(f"`{md_cell(n.strip())}`" for n in r["logical_name"].split(",")) if r["logical_name"] != "-" else "—",
                member_cell(r), r["placement"],
                f"`{md_cell(r['type'])}`" if r["type"] != "-" else "—",
                md_cell(r["required_when"]), cc, md_cell(r["note"]) if r["note"] != "-" else "—"))
        L.append("")
    return "\n".join(L)


def locate(text):
    """(start, end) line indexes of the block's body (exclusive of the marker lines or the heading), the
    form ('markers' or 'heading'), or None."""
    lines = text.split("\n")
    b = [i for i, l in enumerate(lines) if l.strip() == BEGIN]
    e = [i for i, l in enumerate(lines) if l.strip() == END]
    if b or e:
        if len(b) != 1 or len(e) != 1 or e[0] < b[0]:
            raise SystemExit(f"{NAME}: the marker lines must stand once each, BEGIN before END")
        return b[0] + 1, e[0], "markers"
    for i, l in enumerate(lines):
        if re.match(r"^#{2,6}\s+\d+(?:\.\d+)*\s+`" + re.escape(SLUG) + r"`", l):
            j = i + 1
            while j < len(lines) and not re.match(r"^#{2,6}\s+\d", lines[j]):
                j += 1
            return i + 1, j, "heading"
    return None


def target():
    hits = []
    for p in sorted(glob.glob(os.path.join(ROOT, "constitution", "part_*.md"))):
        t = open(p, encoding="utf-8").read()
        loc = locate(t)
        if loc:
            hits.append((p, t, loc))
    marked = [h for h in hits if h[2][2] == "markers"]
    hits = marked or hits
    if len(hits) > 1:
        raise SystemExit(f"{NAME}: the block stands in more than one Part: {[os.path.basename(h[0]) for h in hits]}")
    return hits[0] if hits else None


def render(path, text, loc, rows):
    lines = text.split("\n")
    s, e, _ = loc
    return "\n".join(lines[:s] + build_block(rows, path).split("\n") + lines[e:])


def main(argv):
    rows = load_rows()
    text = open(CDDL, encoding="utf-8").read()
    ftext = family_cddl_text(rows)
    fold = open(FAMILY_CDDL, encoding="utf-8").read() if os.path.exists(FAMILY_CDDL) else None
    bad = agreement_with_breaks(rows, text + "\n" + ftext)
    first = next(r for r in rows if r["object"] in FAMILY_OBJECTS)
    if family_cddl_text([r for r in rows if r is not first]) == ftext:
        bad.append("deliberate break not caught: a family row dropped leaves the emitted family schema unchanged")
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex:        # the schema's samples and the families', side by side; each runs CDDL_JOBS validators
        cfut, ffut = ex.submit(cddl_checks, text), ex.submit(family_cddl_checks, text, ftext)
        (lines, cbad), (flines, fbad2) = cfut.result(), ffut.result()
    bad += cbad
    rline, rbad = reader_checks()
    lines.append(rline)
    bad += rbad
    kline, kbad = key_iss_checks()
    lines.append(kline)
    bad += kbad
    lines += flines
    bad += fbad2
    pline, pbad = family_payload_rule_checks()
    lines.append(pline)
    bad += pbad
    aline, abad = admission_checks()
    lines.append(aline)
    bad += abad
    eline, ebad = election_id_checks()
    lines.append(eline)
    bad += ebad
    gline, gbad = group_id_checks()
    lines.append(gline)
    bad += gbad
    sline, sbad = second_row_checks()
    lines.append(sline)
    bad += sbad
    dline, dbad = decimal_checks()
    lines.append(dline)
    bad += dbad
    rline2, rbad2 = receipt_checks()
    lines.append(rline2)
    bad += rbad2
    sys.path.insert(0, HERE)
    bline, bbad = build_manifest_checks()
    lines.append(bline)
    bad += bbad
    fline, fbad = family_checks()
    lines.append(fline)
    bad += fbad
    n_members = sum(1 for r in rows if r["rule"] != "-")
    print(f"{NAME}: {len(rows)} rows ({n_members} members, {len(rows) - n_members} logical names); "
          f"table and CDDL agree on {len(members(text))} members; three deliberate breaks caught" if not bad else
          f"{NAME}: {len(bad)} problem(s)")
    for l in lines:
        print(l)
    for b in bad:
        print("  MISMATCH", b)
    if bad:
        return 1
    t = target()
    if t is None:
        print(f"{NAME}: no Part holds the marker lines or a `{SLUG}` heading; the table is not written")
        return 1
    path, txt, loc = t
    out = render(path, txt, loc, rows)
    rel = os.path.relpath(path, ROOT)
    frel = os.path.relpath(FAMILY_CDDL, ROOT)
    if "--check" in argv:
        if fold != ftext:
            print(f"{NAME}: {frel} is stale; run python3 tools/build_cc_signed_object_v2.py")
            return 1
        print(f"{NAME}: {frel} is current")
        if out != txt:
            print(f"{NAME}: {rel} is stale; run python3 tools/build_cc_signed_object_v2.py")
            return 1
        print(f"{NAME}: {rel} is current ({loc[2]})")
        return 0
    if out != txt:
        open(path, "w", encoding="utf-8").write(out)
    print(f"{NAME}: {rel} {'updated' if out != txt else 'unchanged'} ({loc[2]})")
    if fold != ftext:
        open(FAMILY_CDDL, "w", encoding="utf-8").write(ftext)
    print(f"{NAME}: {frel} {'written' if fold != ftext else 'unchanged'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
