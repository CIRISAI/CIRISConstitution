#!/usr/bin/env python3
"""
CC: the divergence manifest holds as a list of test expectations (manifests/divergences.json, built by
tools/build_divergences.py).

  coverage   every text_conflicts row with still_there = yes and an implementer carrier is a source of an entry
  quote      every entry's quote stands verbatim in the section it cites
  differ     every runnable entry, re-run from the manifest's own rows (the form an implementer reads), gives the
             recorded expect_kernel under the text's parameter and the recorded expect_shipped under the shipped one,
             and the two differ
  orders     the kernel's verdict is one in every arrival order the build ran
  vectors    every vector of manifests/divergences/<implementer>.json, re-run, gives its expect_kernel
  returns    an entry disputed by an open return (formal/derivation/divergence_returns.tsv) has a text_conflicts row
             whose carrier names this repository and whose witness is the entry id; a return whose outcome is
             theirs stands names the section or model file that changed, and the entry, while it stands, asserts their
             verdict
  sources    every runnable entry whose shipped value is not a census cell records the file it was read from and a
             hash of the family's part of it; `build_divergences.py --check` names the entry when that hash moves
  stated     the count of `stated` entries may only fall (MAX_STATED); the total is reported and not held

Plants, run every time, each must be caught: an entry whose shipped parameter is the text's (equal verdicts); a
standing conflict row with an implementer carrier and no entry; a quote that is not in its section; a recorded
expect_kernel the kernel does not give; a disputed entry with no conflict row; a return that theirs stands
whose entry still asserts the old verdict; one whose `changed` names nothing; a shipped source whose hash moved; and
for each token that reads a signed instant, a cycle or a proposal's end (count_at, seat_at, acyclic, held_before_end
with signed_before_end, the gate_fails refusal), the entry that uses it with the one row that tells the two sides
apart moved so that they agree, which must read as equal verdicts.

Run: python3 tools/check_divergences.py
"""
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
_dwb, sys.dont_write_bytecode = sys.dont_write_bytecode, True
import divergence_oracle as O     # noqa: E402
import build_divergences as B     # noqa: E402
from build_family_model import section_span  # noqa: E402
sys.dont_write_bytecode = _dwb

MAX_STATED = 41     # shrink-only: an entry leaves `stated` when the kernel model can run it. Raised to 19 for C580 to C585,
                    # which read a key end, a node's clock, an address, an undecided owner or a receipt of bytes: the row form carries none.
                    # 15 after five closed and C586 was listed; 18 for C587 to C589, which read an age row placed at self, a node's clock and a node's own serve path;
                    # 23 for C590 to C594, which read a node's serve path, a door's payload rule, the verifier's step 8, a row's placement
                    # and a row's author and class: the row form carries none of them;
                    # 24 for C595, which reads the order in which a node received its halts;
                    # 25 for C596, which reads the ends of a leaf that a reader holds;
                    # 26 for C597, which reads which halt row a node received first;
                    # 27 for C598, which reads a key's end against a Commit's own past;
                    # 25 after C592 and C595 closed with the reference verifier's 27.4.0;
                    # 28 for C599 to C601, which read a root's bundles: the holders at two tips, a holder's say and a rotation;
                    # 30 for C602 and C603, which read the verifier's own fold of those bundles and the store's readings through it;
                    # 31 for C604, a takedown carried out by digest alone;
                    # 32 for C605 and C606 on a person's device list, less C594, which the store's release closed;
                    # 33 for C607, a holder's ballot that resolves a moderation window;
                    # 34 for C608, a last holder's leaving with no word of the lock in the reference client
                    # 33 after the transport's link handshake left the list: its release 47.0.0 runs the text's handshake (CC 5.3.3.10)
                    # 31 after six closed with the store's 63.9.0 and the kernel's 0.16.2, and C609 to C612 were listed, which read a
                    # bundle that arrives between two rows, a locked room's door, a reporter's seat and a row's placement
                    # 34 for C614 to C616, which read what an agent loads, what an app shows and a payload's members
                    # 37 for C617 to C619, which read a row every holder dropped, a missing location proof and what one node gives another
                    # 38 for C620, which reads what a holder drops
                    # 37 after C598 and C611 closed with the store's 63.11.0, and C621 was listed, which reads what a holder's door refuses
                    # 41 for C622 to C625, four limits the reference kernel's 0.19.0 states, which the vendored model has too or has no row for


# token -> (entry, row, change): the change makes the shipped reading agree with the text's, so the verdicts must be equal
ATOM_PLANTS = {
    "count_at: the removal signed before the act": ("persist/membership:{stage}/roster event signers", "u", {"at": 1}),
    "seat_at: the withdrawal signed before the issuance": ("persist/licensure:{authority_id}/authority at issuance", "w", {"at": 1}),
    "acyclic and gate_fails: no closing edge": ("persist/self:delegates_to/admission refusal", "e1", {"delegate": "C"}),
    "held_before_end / signed_before_end: the widening signed at the end": ("persist/membership:{stage}/invitation expiry", "w", {"at": 10}),
}


def coverage(doc, standing):
    mapped = {s for r in doc["entries"] for s in r["sources"]}
    return ["%s: standing with carrier %r and no entry" % (c["id"], c["carrier"]) for c in standing if c["id"] not in mapped]


def quotes(doc):
    return ["%s: quote not verbatim in %s" % (r["id"], r["text"]["cc_ref"]) for r in doc["entries"]
            if r["text"]["quote"] not in (section_span(r["text"]["cc_ref"]) or "")]


def differ(doc):
    errs = []
    for r in doc["entries"]:
        if "case" not in r: continue
        rows, ask = r["case"]["rows"], r["case"]["ask"]
        k = O.run_set(rows, r["text"]["param"], ask)
        s = O.run_set(rows, r["shipped"]["param"], ask)
        if k != r["expect_kernel"]: errs.append("%s: kernel gives %r, recorded %r" % (r["id"], k, r["expect_kernel"]))
        if s != r["expect_shipped"]: errs.append("%s: shipped gives %r, recorded %r" % (r["id"], s, r["expect_shipped"]))
        if k == s: errs.append("%s: the two verdicts are equal (%r): not a behavioural divergence" % (r["id"], k))
        for c in r.get("controls", ()):
            ck, cs = O.run_set(c["rows"], r["text"]["param"], c["ask"]), O.run_set(c["rows"], r["shipped"]["param"], c["ask"])
            if ck != cs or ck != c["expect_kernel"]: errs.append("%s: control %r gives %r and %r" % (r["id"], c["note"], ck, cs))
    return errs


def orders(doc):
    errs = []
    for r in doc["entries"]:
        if "case" in r and r["orders"]["kernel"] != [r["expect_kernel"]]:
            errs.append("%s: kernel verdicts over arrival orders %s" % (r["id"], r["orders"]["kernel"]))
    return errs


def returns_check(doc, conflicts, returns):
    """An open return needs its conflict row; a return whose outcome is theirs stands names what changed, and the
    entry, while it stands, gives their verdict."""
    errs = []
    by = {r["id"]: r for r in doc["entries"]}
    for r in doc["entries"]:
        if r["status"] != "disputed": continue
        if not any("this repository" in c["carrier"] and c.get("witness", "").strip() == r["id"] for c in conflicts):
            errs.append("%s: disputed and no text_conflicts row with carrier this repository and witness the entry id" % r["id"])
    for ret in returns:
        if ret["outcome"] != "theirs stands": continue
        ch = (ret.get("changed") or "").strip()
        ok = bool(section_span(ch)) if ch.startswith("CC ") else bool(ch) and os.path.exists(os.path.join(B.ROOT, ch))
        if not ok: errs.append("return %s: theirs stands and `changed` (%r) names no section and no file" % (ret["id"], ch))
        e = by.get(ret["id"])
        if e is not None and e.get("expect_kernel") != ret["their_verdict"]:
            errs.append("return %s: theirs stands and the entry still asserts %r, not %r" % (ret["id"], e.get("expect_kernel"), ret["their_verdict"]))
    return errs


def vectors():
    errs, n = [], 0
    d = B.OUT_DIR
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.endswith(".json"): continue
        v = json.load(open(os.path.join(d, f), encoding="utf-8"))
        for x in v["vectors"]:
            n += 1
            got = O.run_set(x["case"]["rows"], x["kernel_parameter"], x["case"]["ask"])
            if got != x["expect_kernel"]: errs.append("%s %s: gives %r" % (f, x["id"], got))
    return errs, n


def main():
    doc = json.load(open(B.OUT_JSON, encoding="utf-8"))
    standing = B.standing_rows()
    conflicts = B.tsv(B.CONFLICTS)
    returns, rerrs = B.read_returns()
    errs = rerrs + coverage(doc, standing) + quotes(doc) + differ(doc) + orders(doc) + returns_check(doc, conflicts, returns)
    verrs, nvec = vectors()
    errs += verrs
    nofile = [r["id"] for r in doc["entries"] if r["status"] in ("runnable", "disputed") and not r["shipped"].get("census_cell")
              and not r["shipped"].get("file_sha256")]
    errs += ["%s: runnable, not a census cell, and no hashed shipped source" % i for i in nofile]
    stated = sum(1 for r in doc["entries"] if r["status"] == "stated")
    if stated > MAX_STATED: errs.append("stated entries %d above the held maximum %d" % (stated, MAX_STATED))

    # plants: each must be caught
    caught = []
    run = [r for r in doc["entries"] if r["status"] == "runnable"]
    p = copy.deepcopy(doc); x = next(r for r in p["entries"] if r["status"] == "runnable")
    x["shipped"]["param"] = copy.deepcopy(x["text"]["param"]); x["expect_shipped"] = x["expect_kernel"]
    caught.append(("equal verdicts", any("are equal" in e for e in differ(p))))
    fake = dict(standing[0], id="C999", carrier="CIRISPersist")
    caught.append(("conflict row with no entry", bool(coverage(doc, standing + [fake]))))
    p = copy.deepcopy(doc); p["entries"][0]["text"]["quote"] += " (planted)"
    caught.append(("quote not in its section", bool(quotes(p))))
    p = copy.deepcopy(doc); x = next(r for r in p["entries"] if r["status"] == "runnable"); x["expect_kernel"] = "planted"
    caught.append(("wrong expect_kernel", any("recorded 'planted'" in e for e in differ(p))))
    p = copy.deepcopy(doc); x = next(r for r in p["entries"] if "case" in r); x["status"] = "disputed"
    caught.append(("open return with no conflict row", any("disputed and no" in e for e in returns_check(p, conflicts, returns))))
    x = next(r for r in doc["entries"] if "case" in r)
    ret = {"id": x["id"], "outcome": "theirs stands", "changed": x["text"]["cc_ref"], "their_verdict": x["expect_shipped"]}
    caught.append(("theirs stands, entry not moved", any("still asserts" in e for e in returns_check(doc, conflicts, [ret]))))
    ret = dict(ret, changed="formal/no_such_model.py", their_verdict=x["expect_kernel"])
    caught.append(("theirs stands, nothing changed", any("names no section" in e for e in returns_check(doc, conflicts, [ret]))))
    p = copy.deepcopy(doc); x = next(r for r in p["entries"] if r["shipped"].get("file_sha256"))
    x["shipped"]["file_sha256"] = "0" * 64
    caught.append(("a shipped source whose hash moved", bool(B.moved_sources(p, doc))))
    for name, (eid, rid, change) in ATOM_PLANTS.items():
        p = copy.deepcopy(doc); x = next((r for r in p["entries"] if r["id"] == eid and "case" in r), None)
        if x is not None:
            row = next(q for q in x["case"]["rows"] if q["id"] == rid)
            if change is None: x["case"]["rows"].remove(row)
            else: row.update(change)
        caught.append((name, x is not None and any(e.startswith(eid + ":") and "are equal" in e for e in differ(p))))
    for name, ok in caught:
        if not ok: errs.append("plant not caught: " + name)

    # The executive summary states the list's size; it follows the list.
    es = open(os.path.join(ROOT, "constitution/EXECUTIVE_SUMMARY.md"), encoding="utf-8").read()
    for n in re.findall(r"a published list of (\d+) cases", es):
        if int(n) != len(doc["entries"]):
            errs.append("EXECUTIVE_SUMMARY.md says the list has %s cases; manifests/divergences.json has %d" % (n, len(doc["entries"])))
    for e in errs: print("divergences check: error: " + e)
    m = doc["_meta"]
    print("divergences check: %d entries (total, not held): %d runnable, %d disputed, %d stated (max %d), %d wording only; "
          "%d returns; %d vectors re-run; %d of %d standing conflict rows with an implementer carrier mapped; plants caught %d of %d"
          % (len(doc["entries"]), len(run), sum(r["status"] == "disputed" for r in doc["entries"]), stated, MAX_STATED, sum(r["status"] == "wording-only" for r in doc["entries"]),
             len(returns), nvec, len(standing) - len(coverage(doc, standing)), len(standing), sum(ok for _, ok in caught), len(caught)))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
