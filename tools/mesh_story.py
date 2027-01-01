#!/usr/bin/env python3
"""The mesh story, end to end and executable: one scripted life of a mesh, run as a sequence of
(view, standing) -> queue -> chosen item -> row -> next view steps over the derived data of this
repository, and checked at every step against the rule of CC 4.5.13 and formal/event_lifecycle:
the queue is the door run forwards.

Inputs (all generated artefacts of this repo):
  manifests/transitions.json      the transitions of every family (from the family model)
  manifests/governance_policy.json the five numbers per door
  manifests/topology_vocabulary.json the atoms a view carries
  formal/derivation/lock_reach.tsv what a community with no duty holder does to a row of each family
A family whose signer the text gives per stage or leaf (manifests/transitions.json, `stages`) is
served by the stage the object's view names in its `stage` atom.
Output:
  manifests/mesh_story_trace.json  the trace a renderer (CEWPOS's scene) replays: per step the
                                    view (object, state, atoms), the actor's standing, the queue
                                    served, the item chosen, the row written, the next view.

  python3 tools/mesh_story.py           # writes the trace and prints the story
  python3 tools/mesh_story.py --check   # exit 1 if the committed trace is stale or a step breaks the rule
"""
import json, sys, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TR = json.loads((ROOT / "manifests" / "transitions.json").read_text())
GP = json.loads((ROOT / "manifests" / "governance_policy.json").read_text())
OUT = ROOT / "manifests" / "mesh_story_trace.json"

FAM = {r["family"]: r for r in TR["rows"]}
LOCK = {}
for _l in (ROOT / "formal" / "derivation" / "lock_reach.tsv").read_text().split("\n"):
    if _l and not _l.startswith("#") and not _l.startswith("family\t"):
        _c = _l.split("\t"); LOCK[_c[0]] = (_c[1], _c[2])
ACT_LABEL = {"acceptance": "acceptance of an admission"}

def lock_answer(family, verb, roles, act):
    """What the lock does to this act (CC 4.5.13). A person's withdrawal of their own row is never stopped."""
    if verb in ("withdraw", "recant") and "author" in roles:
        return "exempt"
    answer, basis = LOCK[family]
    if answer != "by_act":
        return answer
    acts = dict(part.split("=", 1) for part in basis.split("; "))
    return acts[ACT_LABEL.get(act, act)] if ACT_LABEL.get(act, act) in acts else acts["any other label"]

def transitions(family):
    return FAM[family]["transitions"] if family in FAM else []

def stage_of(cell, atoms):
    """A cell that carries `stages` answers a view that knows its stage from the stage; else from its value."""
    stages = cell.get("stages") or {}
    return stages.get((atoms or {}).get("stage"), cell["value"])

def enabled(family, state, roles, atoms=None):
    out = []
    for t in transitions(family):
        if t["from"] != state:
            continue
        need = stage_of(t["roles"], atoms)
        if not need:
            continue  # a gap, a held-shut family or a stage closed to everyone
        if "not_subject" in t["roles"].get("conditions", []) and "subject" in roles:
            continue  # the signer rule's condition: never the row's own subject
        if any(r in need for r in roles) or ("registered" in need and roles):
            out.append(t)
    return out

def item(t, obj):
    return {"kind": "choice", "verb": t["verb"], "writes": {"family": obj["family"], "verb": t["verb"], "to": t["to"]},
            "policy": stage_of(t["policy"], obj["atoms"]), "confirm": bool(stage_of(t["confirm"], obj["atoms"]))}

class Story:
    def __init__(self):
        self.steps = []; self.objects = {}; self.rows = []
        self.holders = None; self.locked = False   # the duty holders of the room the lock walk is told in

    def new(self, oid, family, state="none", atoms=None):
        self.objects[oid] = {"id": oid, "family": family, "state": state, "atoms": atoms or {}}
        return self.objects[oid]

    def step(self, who, roles, oid, verb, note):
        obj = self.objects[oid]
        q = [item(t, obj) for t in enabled(obj["family"], obj["state"], roles, obj["atoms"])]
        lock = None; was_locked = self.locked
        if self.locked:
            act = obj["atoms"].get("act") or obj["atoms"].get("stage")
            lock = {"answer": lock_answer(obj["family"], verb, roles, act)}
            if lock["answer"] in ("door", "stopped"):
                lock["reason"] = "community_locked"
            q = [i for i in q if lock_answer(obj["family"], i["verb"], roles, act) not in ("door", "stopped")]   # the queue of a locked room offers only what goes on
        chosen = next((i for i in q if i["verb"] == verb), None)
        refused = chosen is None
        row = None
        if not refused:
            row = {"id": f"row{len(self.rows)+1}", "family": obj["family"], "verb": verb, "signer": who, "object": oid}
            self.rows.append(row)
            obj["state"] = chosen["writes"]["to"]
            obj["atoms"][f"last_{verb}_by"] = who
        self.steps.append({"n": len(self.steps)+1, "note": note, "actor": who, "standing": roles,
                           "view": {"object": oid, "family": obj["family"], "state_before": self.steps[-1]["view"]["state_after"] if self.steps and self.steps[-1]["view"]["object"] == oid else None,
                                    "state_after": obj["state"], "atoms": dict(obj["atoms"], **({"locked": True} if was_locked else {}))},
                           "queue": [i["verb"] for i in q], "chosen": verb if not refused else None,
                           "refused": refused, "row": row})
        if lock: self.steps[-1]["lock"] = lock
        if row and self.holders is not None:
            if obj["atoms"].get("stage") == "resignation" and who in self.holders:
                self.holders.discard(who); self.locked = not self.holders
            if obj["family"] == "ballot:moderator_acceptance":
                self.holders.add(who); self.locked = False
        return not refused

def run():
    s = Story()
    # 1. genesis: a founder authorizes the trust root's charter; the other two cosign under the accord's quorum
    s.new("root", "trust:{job}:{version}")
    s.step("alice", ["self", "holder", "founder"], "root", "authorize", "Three people sit down: a founder authorizes the trust root's charter; the other two cosign under the accord's quorum")
    # 2. a person makes a key and announces a device
    s.new("key:bob", "key:record"); s.step("bob", ["self"], "key:bob", "attest", "Bob makes a key: the key record is his own")
    s.new("bind:bob", "identity:occurrence"); s.step("bob", ["self", "registered"], "bind:bob", "attest", "Bob announces a device: his binding at federation scope")
    # 3. a stranger reaches bob: a contact request he accepts
    s.new("contact:carol-bob", "consent:{kind}"); s.step("carol", ["self", "registered"], "contact:carol-bob", "attest", "Carol asks to be a contact; her request is her own row")
    # 4. a room is founded and grows by proposal and acceptance
    s.new("room:1", "group:roster"); s.step("bob", ["founder", "member"], "room:1", "attest", "Bob founds a room: the roster's first version")
    s.new("invite:dave", "membership:{stage}"); s.step("bob", ["member", "founder"], "invite:dave", "attest", "Bob proposes Dave; the second voice is Dave's own acceptance")
    # 5. a post, a stranger's attempt, a recant, a moderator's withhold, the room's objection
    s.new("post:1", "chat:*"); s.step("dave", ["member", "registered"], "post:1", "attest", "Dave posts in the room")
    s.step("erin", [], "post:1", "withdraw", "A stranger tries to withdraw Dave's post: no standing, no item, refused")
    s.new("post:2", "chat:*"); s.step("dave", ["member", "registered"], "post:2", "attest", "Dave posts again")
    s.new("flag:post2", "moderation:{allegation_type}"); s.step("frank", ["moderate", "member"], "flag:post2", "attest", "Frank, the room's moderator, withholds the second post: one signature, the window decides")
    s.new("obj:flag", "objection:{state}"); s.step("carol", ["member", "registered"], "obj:flag", "attest", "Carol objects to the withhold: a vote row under the two-path policy")
    s.step("dave", ["author", "member"], "post:1", "recant", "Dave recants his first post: one step, no window")
    # 6. an agent's own row, signed by the agent
    s.new("trace:1", "trace:{form}:{version}"); s.step("agent:bob", ["self"], "trace:1", "attest", "Bob's agent signs its own trace")
    # 7. the author withdraws a consent: forward only
    s.step("carol", ["author"], "contact:carol-bob", "withdraw", "Carol withdraws her contact consent: her own forward-only act")
    more(s)
    return s

def more(s):
    """The families whose signer the text names: each one admitted from the standing the text gives,
    and refused from a standing it does not."""
    def one(oid, family, who, roles, note, verb="attest", stage=None, act=None):
        if oid not in s.objects: s.new(oid, family, atoms={k: v for k, v in (("stage", stage), ("act", act)) if v} or None)
        return s.step(who, roles, oid, verb, note)
    # 8. what a device's edge says of itself is the edge's to say
    one("own:edge-bob", "ownership:{relation}:{target_kind}:{version}", "erin", [], "A stranger tries to bind Bob's device as its owner: no standing, refused", verb="authorize")
    one("own:edge-bob", "ownership:{relation}:{target_kind}:{version}", "bob", ["owner"], "Bob binds his device as its owner, the device's own key signing too: the binding confers the duty to report", verb="authorize")
    one("link:bob", "transport:{kind}", "bob", ["self", "registered"], "Bob tries to sign a transport report for his own device: refused, the report is the edge's own")
    one("link:bob", "transport:{kind}", "edge:bob", ["infra:attest"], "The edge on Bob's device reports its own link, under the duty its owner conferred")
    one("deliver:bob", "delivery:{class}", "edge:bob", ["infra:attest"], "The edge reports what it delivered")
    one("reach:bob", "peer_reachability:{network}", "edge:bob", ["infra:attest"], "The edge reports which peers it can reach")
    one("boundary:bob", "key_boundary:{scope}", "edge:bob", ["infra:attest"], "The edge reports where its keys stop")
    one("label:bob", "device:label", "dave", ["member", "registered"], "Dave tries to name Bob's phone: refused, a device's name is its owner's")
    one("label:bob", "device:label", "bob", ["owner"], "Bob names his phone: the owner's row, and it stays in his own circle")
    # 9. a person's own rows: a file, a folder, a route, an observation, an ack
    one("file:1", "file:{version}", "dave", ["self"], "Dave saves a file: its author's row")
    one("folder:1", "collection:{kind}", "dave", ["self"], "Dave makes a folder: its creator's row")
    one("ack:1", "delivery_ack:{stream_id}", "erin", [], "A stranger tries to acknowledge a chunk of the room's stream: refused, an ack is a member's")
    one("ack:1", "delivery_ack:{stream_id}", "dave", ["member"], "Dave acknowledges a chunk of the room's stream: a current member's ack")
    one("grant:key", "key_grant:{axis}", "erin", [], "A stranger tries to wrap the room's key to herself: refused, a wrap is the sealer's")
    one("grant:key", "key_grant:{axis}", "bob", ["member", "owner"], "Bob wraps the room's key to Dave: the sealer's row")
    one("route:1", "rendezvous:route", "rendezvous:carol", ["self"], "A fresh rendezvous key publishes its own route: attester and subject are the one key")
    one("probe:1", "observation:reachability", "monitor", ["self"], "A monitoring node records what it saw from where it stands")
    one("probe:3", "observation:result:{kind}", "monitor", ["self"], "A node records what its adapter was answered by a service outside the mesh")
    one("probe:2", "observation:access_assumption", "monitor", ["self"], "The monitoring node records what its probe assumes about access")
    one("build:1", "provenance:build_manifest:{target}", "pipeline", ["registered"], "A build pipeline signs the manifest of what it built; the reader judges its standing")
    one("build:2", "provenance:build_manifest:{target}:locale:{lang_code}", "pipeline", ["registered"], "The pipeline signs the manifest of one language's build")
    one("build:3", "provenance:file_manifest:{target}", "pipeline", ["registered"], "The pipeline signs the file-tree manifest of a tree it built; the reader judges its standing")
    one("vouch:dave", "mls:leaf_vouch", "dave", ["self"], "Dave's phone vouches for the MLS leaf key it holds for the room: the member's own row, under his own key on that device")
    one("view:dave", "view_consent:{class}", "dave", ["self"], "Dave chooses to view a reported item behind the interstitial: his own row naming it")
    one("kp:dave", "mls:key_package", "dave", ["self"], "Dave's phone publishes a KeyPackage for its vouched leaf at the room's scope: the member's own row")
    one("commit:1", "mls:commit", "bob", ["self"], "Bob's phone commits the roster head the room's count reached, spending Dave's KeyPackage: one member's row, never counted")
    one("welcome:1", "mls:welcome", "bob", ["member"], "Bob's phone sends Dave the Welcome that follows its Commit, placed at self with Dave named: the committer's row, never the joiner's")
    one("stake:1", "holon:stake", "dave", ["registered"], "Dave signs that a stake statement's checks held over the digests he cites, before any claim that follows it")
    one("holon:1", "holon:claim", "dave", ["registered"], "Dave signs a claim that a holon declaration's checks held over the digests he cites; the reader's trust set weighs it")
    one("study:1", "study:statement", "dave", ["registered"], "Dave signs that the checks held for one statement of a study over the digests he cites; the reader's trust set weighs it")
    one("study:2", "study:comparison", "dave", ["registered"], "Dave signs that the checks held for one comparison of a study over the digests he cites; the reader's trust set weighs it")
    one("study:3", "study:link", "dave", ["registered"], "Dave signs that the checks held for one link of a study over the digests he cites; the reader's trust set weighs it")
    one("study:4", "study:use", "dave", ["registered"], "Dave signs that the checks held for one use of a study over the digests he cites; the reader's trust set weighs it")
    one("regard:1", "regard:{subject_kind}", "carol", ["registered"], "Carol vouches for the room by her regard for its listing, placed in public; it is her own word and no count")
    # 10. a deferral, and the seat that answers it
    one("defer:1", "deferral:request", "agent:bob", ["self"], "Bob's agent defers a question it should not decide alone")
    one("seat:grace", "trust:{job}:{version}", "bob", ["self", "steward"], "Bob, the agent's steward, seats Grace over the agent's deferrals: his own delegation, bearing the answering as its scope", verb="authorize")
    one("answer:1", "deferral:response:{outcome}", "agent:bob", ["self"], "The agent tries to answer its own deferral: refused, no seat is the agent's to hold over itself")
    one("answer:1", "deferral:response:{outcome}", "dave", ["member", "registered"], "Dave, whom nobody seated, tries to answer: refused as unseated")
    one("answer:1", "deferral:response:{outcome}", "grace", ["wa"], "Grace answers from the seat Bob conferred")
    one("defer:2", "deferral:request", "agent:bob", ["self"], "The agent defers again")
    one("answer:2", "deferral:response:{outcome}", "bob", ["steward"], "Bob answers this one himself: the conferrer keeps the duty he delegates")
    # 11. consent between a person and an agent
    one("partner:grant", "consent:partnership_grant", "dave", ["member", "registered"], "Dave tries to grant Carol's partnership for her: refused, the grant is her own")
    one("partner:grant", "consent:partnership_grant", "carol", ["self"], "Carol offers Bob's agent a partnership: her own grant")
    one("partner:accept", "consent:partnership_accept", "carol", ["registered"], "Carol tries to accept for the agent: refused, the acceptance is the other side's")
    one("partner:accept", "consent:partnership_accept", "agent:bob", ["self"], "The agent accepts: the producer's own row")
    one("scope:carol", "consent:scope:{kind}", "carol", ["self"], "Carol says what the partnership may be used for")
    one("stream:carol", "consent:stream:{kind}", "carol", ["self"], "Carol grants a bundle of her streams")
    one("sla:agent", "consent:deletion_sla:{days}", "agent:bob", ["self"], "The agent commits to how fast it deletes")
    one("partner:grant", "consent:partnership_grant", "carol", ["author"], "Carol withdraws the partnership: forward only", verb="withdraw")
    one("decay:agent", "consent:decay:{stage}", "agent:bob", ["self"], "The agent reports the decay of what it held, stage by stage")
    one("deleted:agent", "consent:deletion_complete", "carol", ["subject", "registered"], "Carol tries to sign that the deletion is done: refused, that report is the producer's")
    one("deleted:agent", "consent:deletion_complete", "agent:bob", ["self"], "The agent reports the deletion complete")
    one("trust:node", "consent:{kind}", "dave", ["self", "registered"], "Dave tries to grant the capture of Bob's node's traces: refused, that grant is the node owner's", stage="community_trust")
    one("trust:node", "consent:{kind}", "bob", ["owner"], "Bob grants it for the node he owns", stage="community_trust")
    one("summary:1", "trace_summary:{kind}", "agent:bob", ["self"], "The agent signs a summary of its own trace")
    # 12. a count nobody can read alone
    one("census:return", "census:share:{class}", "node:bob", ["self"], "Bob's node returns its share of the census to a serve seat")
    one("head:1", "stream:head", "dave", ["self"], "Dave's stream publishes its signed head")
    one("actack:1", "act:ack", "carol", ["member", "registered"], "Carol, a member of the room, acknowledges an act done there")
    one("ageband:1", "age_self_declared:band:{band}:{version}", "dave", ["self"], "Dave declares his own age band")
    one("ageband:2", "age_assurance:{level}:{band}:{version}", "dave", ["self", "registered"], "Dave tries to attest his own band at the provider rung: refused, an assessor's entry is never the subject's own word")
    one("ageband:2", "age_assurance:{level}:{band}:{version}", "assessor", ["attest"], "An age assessor that holds assure:age under the root attests Dave's band: a witness's entry, which outranks his own")
    one("hwcustody:1", "hardware_custody:{platform}", "dave", ["self"], "Dave's key reports where its seed lives")
    one("selfverify:1", "attestation:self_verify", "node:bob", ["self"], "Bob's node attests the verifier it runs")
    one("evidencerow:1", "evidence:{suite}:{kind}:{cell}:{prefix}", "node:bob", ["infra:attest"], "Bob's node, holding infra:attest, publishes an evidence row")
    one("hardcase:1", "hard_case:{kind}", "bob", ["self", "registered"], "Bob tries to sign a hard case himself: refused, the record is the admitting node's")
    one("hardcase:1", "hard_case:{kind}", "node:bob", ["infra:attest"], "Bob's node, which admitted the row, records a hard case under infra:attest")
    one("sysrow:1", "system:*", "node:bob", ["infra:attest"], "Bob's node reports on itself")
    one("auditrow:1", "audit_chain:hash_continuity", "node:bob", ["infra:attest"], "Bob's node reports the continuity of its audit chain")
    one("corpusrow:1", "corpus_health:n_eff_measurable", "node:bob", ["infra:attest"], "Bob's node reports whether its corpus has a measurable effective count")
    one("lagrow:1", "federation_directory:replication_lag", "node:bob", ["infra:attest"], "Bob's node reports its replication lag")
    one("anchorrow:1", "identity_continuity:relational_anchor", "node:bob", ["infra:attest"], "Bob's node reports its relational anchor")
    one("detect:1", "detection:{detector}", "node:bob", ["infra:attest"], "Bob's node tries to sign a detection: refused, a detection is a detector's, under infra:detect")
    one("detect:1", "detection:{detector}", "detector:r", ["infra:detect"], "A detector the root seated signs a detection under infra:detect")
    one("detect:2", "detection:correlated_action:{axis}", "detector:r", ["infra:detect"], "The detector reports correlated action")
    one("detect:3", "detection:distributive:access:{resource_type}", "detector:r", ["infra:detect"], "The detector reports a concentration of access")
    one("detect:4", "detection:hash_chain_integrity", "detector:r", ["infra:detect"], "The detector reports a break in a hash chain")
    one("detect:5", "detection:intra_agent_consistency", "detector:r", ["infra:detect"], "The detector reports an agent's acts against its stated reasons")
    one("slashrow:1", "slashing:{outcome}", "frank", ["slash", "member"], "Frank, holding the slash duty, signs a slashing verdict")
    one("watchrow:1", "watchlist:{id}", "frank", ["moderate", "member"], "Frank, the room's moderator, enables a watchlist for the room")
    one("contrib:1", "contribution:{subject_kind}", "node:bob", ["self"], "Bob's node files a Contribution for a vote to name")
    one("census:sum", "census:partial:{class}", "bob", ["self", "registered"], "Bob tries to publish a seat's sum: refused, a sum is a serve seat's")
    one("census:sum", "census:partial:{class}", "seat:1", ["serve"], "A serve seat publishes the sum of the shares it accepted")
    one("census:total", "census:composite:{class}", "seat:1", ["serve"], "The seat publishes the count the two sums make")
    one("cell:dave", "census:member:share", "dave", ["member"], "Dave sends his community cell to a tally member, as every member does every period")
    one("room:sum", "census:member:partial", "dave", ["member"], "Dave tries to publish a tally member's sum: refused, he was not drawn")
    one("room:sum", "census:member:partial", "carol", ["member", "tally"], "Carol, drawn as a tally member, publishes her sum into the room")
    one("room:active", "census:expected_active", "carol", ["member", "tally"], "Carol publishes how many members the room expects to be active")
    one("poll:1", "ballot:tally:{poll_id}", "carol", ["member", "tally"], "Carol publishes a poll's tally")
    # 13. the room elects its moderator
    one("vote:dave", "ballot:moderator", "erin", [], "A stranger tries to cast a ballot for moderator: refused, a ballot is a live member's")
    one("vote:dave", "ballot:moderator", "dave", ["member"], "Dave ranks his choices for moderator")
    one("vote:carol", "ballot:moderator", "carol", ["member"], "Carol casts her ballot")
    one("vote:carol", "ballot:moderator", "carol", ["author"], "Carol withdraws her ballot: her own act, counted as withdrawn", verb="withdraw")
    one("act:carol", "ballot:moderation_action", "erin", [], "A stranger tries to vote on a moderation action: refused, a ballot is a live member's")
    one("act:carol", "ballot:moderation_action", "carol", ["member"], "Carol votes against a moderation action no moderator took")
    one("recall:frank", "duty_seat:end", "erin", [], "A stranger tries to sign the recall of a moderator: refused, its voices are the room's members")
    one("recall:frank", "duty_seat:end", "carol", ["member"], "Carol signs the row that ends a moderator's seat, one of the voices of the members' recall")
    one("decline:carol", "ballot:moderator_decline", "erin", [], "A stranger tries to decline the seat: refused, a decline is a member's")
    one("decline:carol", "ballot:moderator_decline", "carol", ["member"], "Carol declines the seat for this election: she is no candidate of it, and her ballot still counts")
    one("seat:moderator", "ballot:moderator_acceptance", "dave", ["member"], "Dave tries to accept the seat: refused, the count did not yield him")
    one("seat:moderator", "ballot:moderator_acceptance", "frank", ["member", "winner"], "Frank, whom the count yields, accepts and binds the ballots he was seated on")
    one("listing:1", "community:listing", "dave", ["member"], "Dave tries to list the room: refused, a listing is signed by a holder of the room's moderate duty")
    one("listing:1", "community:listing", "frank", ["member", "moderate"], "Frank, who holds the moderate duty, lists the room")
    # 16. a key is revoked by itself
    one("revoke:dave", "key:revocation", "frank", ["moderate", "member"], "Frank tries to revoke Dave's key: refused, the key is not his", stage="self")
    one("revoke:dave", "key:revocation", "dave", ["self"], "Dave retires an old key under that key's own signature: recognised because the revoker is the key")
    # 17. an agent is retired, and its record handed over
    one("retire:decided", "retirement:{state}", "bob", ["steward"], "Bob tries to sign the agent's retirement row: refused, up to retired the row is the agent's own", stage="until_retired")
    one("retire:decided", "retirement:{state}", "agent:bob", ["self"], "The agent signs its own retirement row", stage="until_retired")
    one("preserve:ask", "preserve_request", "agent:bob", ["self"], "The agent signs the request to preserve its record, naming the operator and the period", stage="until_retired")
    one("preserve:answer", "preserve_response", "agent:bob", ["self"], "The agent tries to answer its own request: refused, the answer is the operator's")
    one("preserve:answer", "preserve_response", "heidi", ["operator"], "Heidi, the operator the request names, accepts")
    one("custody:1", "retirement:{state}", "agent:bob", ["self"], "After retired, the agent's key tries a custody row: refused, those are the listed custodian's", stage="after_retired")
    one("custody:1", "retirement:{state}", "ivan", ["custodian"], "Ivan, the custodian the retired row lists, signs the custody row", stage="after_retired")
    one("preserve:revised", "preserve_request", "ivan", ["custodian"], "Ivan revises the request: after retired, revisions are the custodian's", stage="after_retired")
    one("custody:2", "retirement:{state}", "ivan", ["custodian"], "Ivan tries to name his own successor: refused, a replacement is the operator's and the Wise Authority's", stage="custodian_replace")
    one("custody:2", "retirement:{state}", "heidi", ["operator"], "Heidi and Grace name a successor in one cosigned row", stage="custodian_replace")
    one("seal:open", "archive_release:{basis}", "heidi", ["operator"], "Heidi tries to open the seal: refused, only a Wise Authority's row opens it")
    one("seal:open", "archive_release:{basis}", "grace", ["wa"], "Grace opens the seal for one person's request")
    one("order:1", "lawful_order:release", "grace", ["wa"], "Grace tries to record a lawful order to release: refused, that record is the steward's")
    one("order:1", "lawful_order:release", "bob", ["steward"], "Bob records the order under his own name")
    # 18. what the text does not yet say stays shut
    one("duty:1", "duty:{kind}", "bob", ["self", "registered"], "Bob tries to state a duty: refused, the family names no signer, so the transition is shut to everyone")
    # 19. revoking an occurrence: a person's by the count of the person's own roster, a node's by its key or its owner
    one("unbind:1", "identity:occurrence_revocation", "bob", ["self", "owner"], "Bob tries to carry alone a framed revocation of his old phone: refused, a person's occurrence is revoked by a strict majority of the person's own roster", stage="user_self")
    one("unbind:1", "identity:occurrence_revocation", "bob", ["member"], "Bob's own roster carries the revocation of his old phone: a strict majority of his live keys", stage="user_self")
    one("unbind:2", "identity:occurrence_revocation", "bob", ["owner"], "Bob revokes the occurrence of his node: its owner", stage="node_or_agent")
    one("window:1", "window:{state}", "bob", ["member"], "One key of Bob's roster says it holds his proposal to evict a lost phone, and a day later the same key lands it")
    # 20. the accord holders re-bind a seated serve node's transport destination
    one("rebind:1", "transport:canonical_rebind", "bob", ["owner", "registered"], "Bob tries to re-bind his serve node's transport destination: refused, a re-bind is the accord holders' act")
    one("rebind:1", "transport:canonical_rebind", "alice", ["holder"], "The accord holders re-bind the serve node's transport destination, cosigned at the charter's threshold")
    one("rebind:1", "transport:canonical_rebind", "alice", ["holder"], "A later re-bind by the holders supersedes the first: again their cosigned act, never one holder's", verb="supersede")
    # 20a. a setting of the whole mesh is signed by a holder of the bundle it names (CC 4.2.1)
    one("config:1", "mesh_config:{key}", "bob", ["owner", "registered"], "Bob tries to set a limit for the whole mesh: refused, a setting is signed by a holder of the bundle it names")
    one("config:1", "mesh_config:{key}", "alice", ["holder"], "A holder of the accord's bundle signs the setting: one voice of its count, and durable once the holders' count is met")
    # 21. a rough location is the subject's own row; a pipeline's grant is the root holders' counted act
    one("loc:dave", "location_proof:{version}", "erin", [], "A stranger tries to publish Dave's rough location: refused, only the subject signs it")
    one("loc:dave", "location_proof:{version}", "dave", ["self"], "Dave publishes his own rough location to join a geographic community: the subject's own row")
    one("grant:ci", "trust:{job}:{version}", "bob", ["owner", "registered"], "Bob tries to grant his build pipeline's key the root's infra:attest: refused, a grant from the root is its holders' act", verb="authorize")
    one("grant:ci", "trust:{job}:{version}", "alice", ["self", "holder"], "The accord holders grant the pipeline's key infra:attest: a trust:confers row counted at a strict majority of the holders of the bundle in force", verb="authorize")
    # 22. a unit runs only by a row naming its digest: one person's for computing, a group's count for an effect
    one("unit:1", "admission:unit", "erin", ["registered"], "Erin, no member of the reviewing group, tries to add her voice to its admission of a unit: refused")
    one("unit:2", "admission:unit", "bob", ["author"], "Bob admits a unit that only computes, for one day, under his own key")
    # 23. a join between two people whose devices are both unannounced (CC 3.1.3.2, how an invitation and its answer travel)
    one("invite:judy", "membership:{stage}", "erin", [], "A stranger tries to invite Judy to Ken's family: refused, an invitation is a member's", stage="proposal")
    one("invite:judy", "membership:{stage}", "ken", ["member"], "Ken, whose device is unannounced, invites Judy, a contact whose device is unannounced too: his proposal, sealed to the occurrence key he holds from their contact", stage="proposal")
    one("accept:judy", "membership:{stage}", "ken", ["member"], "Ken tries to accept for Judy: refused, the acceptance is the joiner's own", stage="acceptance")
    one("accept:judy", "membership:{stage}", "judy", ["self"], "Judy accepts: her own row, the first of her sealed answer", stage="acceptance")
    one("own:node-judy", "ownership:{relation}:{target_kind}:{version}", "ken", ["member"], "Ken tries to sign the binding of Judy's device at the family's scope: refused, the owner alone signs the placed row", verb="authorize")
    one("own:node-judy", "ownership:{relation}:{target_kind}:{version}", "judy", ["owner"], "Judy re-signs her device's binding at the family's scope, and it rides in her answer", verb="authorize")
    one("widen:judy", "membership:{stage}", "judy", ["self"], "Judy tries to sign the widening that seats her: refused, a widening is the members' counted row", stage="widening")
    one("widen:judy", "membership:{stage}", "ken", ["member"], "Ken signs the widening that seats Judy, citing her acceptance", stage="widening")
    one("deliver:judy", "delivery:{class}", "edge:ken", ["infra:attest"], "The edge on Ken's device serves a row of the family to Judy's node and reports the delivery")
    # 24. the room loses its only moderator and locks, and the members elect (CC 4.5.13, what the lock reaches)
    s.holders = {"frank"}
    one("resign:frank", "membership:{stage}", "frank", ["self", "member"], "Frank, the room's only moderator, resigns from the room: his own answer about himself, and the room locks", stage="resignation")
    one("post:3", "chat:*", "dave", ["member", "registered"], "Dave tries to post in the locked room: refused at the door, community_locked")
    one("report:post2", "content_class:{class}", "dave", ["member", "registered"], "Dave reports an item in the locked room: a signal of harm is never stopped", act="reported")
    one("act:dave", "ballot:moderation_action", "dave", ["member"], "Dave votes on the report: the members' vote takes effect while the room is locked")
    one("invite:erin", "membership:{stage}", "bob", ["member", "founder"], "Bob tries to propose Erin to the locked room: refused, nobody is admitted until a moderator is seated", stage="proposal")
    one("watchrow:2", "watchlist:{id}", "frank", ["moderate", "member"], "Frank tries to act under the duty he held: refused, nobody holds a duty in a locked room")
    s.step("dave", ["author", "member"], "post:2", "withdraw", "Dave withdraws his own second post: a lock stops no withdrawal of a person's own row")
    one("vote2:dave", "ballot:moderator", "dave", ["member"], "Dave casts a ballot in the election of the locked room")
    one("vote2:bob", "ballot:moderator", "bob", ["member"], "Bob casts his")
    one("seat:moderator2", "ballot:moderator_acceptance", "dave", ["member", "winner"], "Dave, whom the count yields, accepts: a moderator is seated and the lock lifts")
    one("post:3", "chat:*", "dave", ["member", "registered"], "Dave posts: the room takes posts again")
    # 25. a chat of two whose only moderator has left is found again as a new room of two (CC 3.3)
    one("room:pair2", "group:roster", "carol", ["founder", "member"], "Carol opens her chat with Bob to write, its only moderator gone: she founds a new room of two, and the old one stays readable")

def check(s):
    errs = []
    for st in s.steps:
        if st["chosen"] and st["chosen"] not in st["queue"]:
            errs.append(f"step {st['n']}: chosen item not in queue")
        if st["refused"] and st["note"].lower().find("refused") < 0 and st["note"].lower().find("tries") < 0:
            errs.append(f"step {st['n']}: refused but the story expected admission: {st['note']}")
        if not st["standing"] and st["queue"]:
            errs.append(f"step {st['n']}: a stranger was served a queue")
        lk = st.get("lock")
        if lk and lk["answer"] in ("door", "stopped") and not st["refused"]:
            errs.append(f"step {st['n']}: the lock stops this act and the story admitted it")
        if lk and lk["answer"] in ("free", "exempt") and st["refused"]:
            errs.append(f"step {st['n']}: the lock does not reach this act and the story refused it")
    if s.locked:
        errs.append("the story ends with the room locked")
    if not {"door", "stopped", "exempt"} <= {st["lock"]["answer"] for st in s.steps if st.get("lock")}:
        errs.append("the lock walk does not show a refused post, a stopped act and an act that goes on")
    # every family whose signer or cell the text states is admitted at least once in the story
    told = set()
    for name in ("signer_rule_text.tsv", "transition_text.tsv"):
        for l in (ROOT / "formal" / "derivation" / name).read_text().split("\n"):
            if l and not l.startswith("#") and not l.startswith("family\t") and l.split("\t")[2:3] != ["undo"] \
                    and not l.split("\t")[1].startswith("nobody "):   # a family nobody may sign is admitted by no step
                told.add(l.split("\t")[0])   # an undo row states a way back, not a signer
    for fam in sorted(told - {r["family"] for r in s.rows}):
        errs.append(f"{fam}: the text names its signer and no step of the story signs it")
    return errs

def main():
    s = run(); errs = check(s)
    out = {"_meta": {"rule": TR["_meta"]["rule"], "transitions_sha256": hashlib.sha256((ROOT/"manifests"/"transitions.json").read_bytes()).hexdigest(),
                     "policy_sha256": GP["_meta"]["policy_sha256"], "steps": len(s.steps), "rows": len(s.rows), "errors": errs},
           "steps": s.steps}
    js = json.dumps(out, indent=1, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        ok = not errs and OUT.exists() and OUT.read_text() == js
        print("mesh story: current and every step keeps the rule" if ok else f"mesh story: stale or broken ({errs})")
        sys.exit(0 if ok else 1)
    OUT.write_text(js)
    for st in s.steps:
        print(f"{st['n']:2d} {'REFUSED' if st['refused'] else 'ok     '} {st['actor']:10s} {st['view']['family'][:24]:24s} queue={st['queue']}  {st['note']}")
    if errs: print("ERRORS:", errs); sys.exit(1)
    print(f"mesh story: {len(s.steps)} steps, {len(s.rows)} rows, no step breaks the rule")

if __name__ == "__main__":
    main()
