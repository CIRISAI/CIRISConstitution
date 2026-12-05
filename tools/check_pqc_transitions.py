#!/usr/bin/env python3
"""The plan for every move to post-quantum cryptography: one row per cryptographic operation (CC 2.6.1.13).

formal/suite_churn/transitions.tsv holds one row for each distinct cryptographic operation the design uses.
Each row answers two questions in its own cells: how the operation would move (`handle`, with what a move
strands in `stranded`), and why its present state is defensible until it does (`defence`: what a break gives,
to whom, for how long, and what bounds it). It also states the algorithm today, where the wire names it, who
owns it, whether the handle is the suites reading (`depends_on`), the model and property that check the move,
the sections that state it, the reason the text gives for an exception, and the action: `move_scheduled`,
`move_now`, `planned`, `contained`, `external`, `remove` or `gap`. A `move_now` row lists the candidate ways
to move it, with their costs, and chooses none.

The check fails on

  1. a header that is not the table's, a repeated or malformed id, or a row of the wrong width;
  2. an empty cell (`unknown` is a value: it is counted and printed, never silently passed);
  3. a value outside a column's vocabulary (wire_name and owner may join several values with `+`);
  4. a `model` cell naming a file under formal/suite_churn that does not exist, or a property that file
     does not define (`pending:kernel` and `none` are values);
  5. a `text` cell, or the section of an exception's quote, citing a section that is no heading of the Parts
     (`pending:<section>` cites a section whose sentence is not yet merged; `pending` alone, one whose
     section is not yet known);
  6. an exception quote that does not stand in the section it cites (fragments joined by ` … ` stand in
     order; emphasis and code marks are ignored);
  7. a rule of the plan broken by a row:
     - a `move_now` row is a classical-only signature and lists its candidates; any other row lists none;
     - a classical-only signature is move_scheduled, move_now, contained, external or remove;
     - a `contained` row is a classical-only signature that lives a session;
     - a row with no handle is a `gap` or `external`; a `gap` row has no handle, and its stranded cell
       gives the one sentence of text that would close it;
     - `depends_on` is `suites_reading` exactly where the handle is `suite_in_bundle`;
     - no cell but a quote asks for something to be built (`must`, `unbuilt`).

  python3 tools/check_pqc_transitions.py
"""
import csv, glob, os, re, sys
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TABLE = os.path.join(ROOT, "formal", "suite_churn", "transitions.tsv")
MODELS = os.path.join(ROOT, "formal", "suite_churn")
PARTS = sorted(glob.glob(os.path.join(ROOT, "constitution", "part_*.md")))

HEADER = ["id", "operation", "kind", "algorithm", "pq_status", "wire_name", "owner", "handle", "depends_on", "stranded",
          "break_gives", "horizon", "defence", "model", "text", "exception", "action", "candidates", "source"]
VOCAB = {
    "kind": {"signature", "key_exchange", "digest", "keyed_digest", "aead", "kdf", "commitment", "tree", "external"},
    "pq_status": {"composite", "hybrid_kem", "classical_only", "symmetric", "hash_only", "external"},
    "wire_name": {"alg_id", "form_string", "version_byte", "label", "member_name", "length", "nowhere"},
    "owner": {"verifier", "store", "transport", "kernel", "client", "engine", "text"},
    "handle": {"suite_in_bundle", "family_version", "label_or_version", "form_string", "ephemeral",
               "new_edition", "none"},
    "horizon": {"session", "stored_secret", "identity", "history", "none"},
    "action": {"move_scheduled", "move_now", "planned", "contained", "external", "remove", "gap"},
    "depends_on": {"suites_reading", "-"},
}
JOINED = {"wire_name", "owner"}            # several values joined by `+`
NO_UNKNOWN = {"id", "operation", "kind", "model", "exception", "action", "candidates", "source"}
NO_CANDIDATES = "-"
NONE_ON_RECORD = "none on record"
CLOSES = "one sentence would close it"   # a gap's stranded cell carries the sentence of text that would close it
CLASSICAL_SIG_ACTIONS = ("move_scheduled", "move_now", "contained", "external", "remove")


def norm(s):
    s = s.replace("**", "").replace("`", "").replace("*", "")
    return re.sub(r"\s+", " ", s).strip()


def sections():
    """Section number -> its body (to the next heading at the same depth or shallower), normalised."""
    out = {}
    for path in PARTS:
        lines = open(path, encoding="utf-8").read().split("\n")
        heads = []
        for i, line in enumerate(lines):
            m = re.match(r"^(#{1,6}) (\d+(?:\.\d+)*)\b", line)
            if m:
                heads.append((i, len(m.group(1)), m.group(2)))
        for k, (i, depth, num) in enumerate(heads):
            end = next((j for j, d, _ in heads[k + 1:] if d <= depth), len(lines))
            out.setdefault(num, norm("\n".join(lines[i:end])))
    return out


def model_ok(cell, errs, rid):
    if cell in ("none", "pending:kernel"):
        return
    for ref in cell.split():
        path, _, prop = ref.partition(":")
        full = os.path.join(MODELS, path)
        if not path.endswith(".tla") or not prop:
            errs.append(f"{rid}: model {ref!r} is not <file>.tla:<property>")
        elif not os.path.isfile(full):
            errs.append(f"{rid}: model file formal/suite_churn/{path} does not exist")
        elif not re.search(rf"^{re.escape(prop)}\b[^=\n]*==", open(full, encoding="utf-8").read(), re.M):
            errs.append(f"{rid}: {path} defines no property {prop}")


def quote_ok(cell, secs, errs, rid):
    if cell == NONE_ON_RECORD:
        return
    m = re.fullmatch(r'CC (\d+(?:\.\d+)*): "(.+)"', cell)
    if not m:
        errs.append(f"{rid}: exception is neither {NONE_ON_RECORD!r} nor CC <section>: \"<quote>\"")
        return
    sec, quote = m.groups()
    if sec not in secs:
        errs.append(f"{rid}: exception cites {sec}, which is no heading of the Parts")
        return
    body, at = secs[sec], 0
    for frag in (norm(f) for f in quote.split(" … ")):
        at = body.find(frag, at)
        if at < 0:
            errs.append(f"{rid}: the quote {frag!r} does not stand in CC {sec}")
            return
        at += len(frag)


def main():
    secs = sections()
    errs, unknown = [], Counter()
    with open(TABLE, encoding="utf-8", newline="") as fh:
        body = [l for l in fh if not l.startswith("#")]
    rows = list(csv.reader(body, delimiter="\t", quoting=csv.QUOTE_NONE))
    if not rows or rows[0] != HEADER:
        print("pqc transitions: FAIL\n  the header is not: " + " ".join(HEADER))
        return 1
    seen = set()
    recs = []
    for n, raw in enumerate(rows[1:], start=2):
        if len(raw) != len(HEADER):
            errs.append(f"line {n}: {len(raw)} cells, not {len(HEADER)}")
            continue
        r = dict(zip(HEADER, (c.strip() for c in raw)))
        rid = r["id"]
        if not re.fullmatch(r"[A-Z]\d\d", rid) or rid in seen:
            errs.append(f"line {n}: id {rid!r} is malformed or repeated")
        seen.add(rid)
        for col in HEADER:
            v = r[col]
            if not v:
                errs.append(f"{rid}: {col} is empty")
                continue
            if v == "unknown":
                if col in NO_UNKNOWN:
                    errs.append(f"{rid}: {col} may not be unknown")
                else:
                    unknown[col] += 1
                continue
            if col in VOCAB:
                vals = v.split("+") if col in JOINED else [v]
                for x in vals:
                    if x not in VOCAB[col]:
                        errs.append(f"{rid}: {col} {x!r} is not one of {' '.join(sorted(VOCAB[col]))}")
        model_ok(r["model"], errs, rid)
        if r["text"] not in ("none", "unknown"):
            for s in r["text"].split():
                if s == "pending":
                    continue
                s = s[len("pending:"):] if s.startswith("pending:") else s
                if s not in secs:
                    errs.append(f"{rid}: text cites {s}, which is no heading of the Parts")
        quote_ok(r["exception"], secs, errs, rid)
        act, cand = r["action"], r["candidates"]
        if act == "move_now":
            if r["kind"] != "signature" or r["pq_status"] != "classical_only":
                errs.append(f"{rid}: move_now is for a classical-only signature")
            if cand == NO_CANDIDATES:
                errs.append(f"{rid}: a move_now row lists its candidates")
        elif cand != NO_CANDIDATES:
            errs.append(f"{rid}: only a move_now row lists candidates ({act})")
        if r["kind"] == "signature" and r["pq_status"] == "classical_only" and act not in CLASSICAL_SIG_ACTIONS:
            errs.append(f"{rid}: a classical-only signature is {' or '.join(CLASSICAL_SIG_ACTIONS)}, not {act}")
        if act == "contained" and (r["kind"], r["pq_status"], r["horizon"]) != ("signature", "classical_only", "session"):
            errs.append(f"{rid}: contained is for a classical-only signature that lives a session")
        if r["handle"] == "none" and act not in ("gap", "external"):
            errs.append(f"{rid}: with no handle a row is gap or external, not {act}")
        if act == "gap" and (r["handle"] != "none" or CLOSES not in r["stranded"]):
            errs.append(f"{rid}: a gap row has no handle and its stranded cell gives the sentence that would close it")
        if (r["handle"] == "suite_in_bundle") != (r["depends_on"] == "suites_reading"):
            errs.append(f"{rid}: depends_on is suites_reading exactly where the handle is suite_in_bundle")
        for col in HEADER:
            if col != "exception" and re.search(r"\b(must|MUST|unbuilt)\b", r[col]):
                errs.append(f"{rid}: {col} asks for something to be built; say what the move would take")
        recs.append(r)
    if errs:
        print("pqc transitions: FAIL")
        for e in errs:
            print("  " + e)
        return 1
    acts = Counter(r["action"] for r in recs)
    later = [r["id"] for r in recs if r["model"] == "none" and r["action"] in ("move_scheduled", "move_now", "planned")]
    print(f"pqc transitions: {len(recs)} operations; "
          + ", ".join(f"{a} {acts[a]}" for a in ("move_scheduled", "move_now", "planned", "contained", "external", "remove", "gap"))
          + f"; {len(later)} moves a later model lane would check ({' '.join(later)}); "
          + (f"{sum(unknown.values())} cells unknown ({', '.join(f'{c} {k}' for c, k in sorted(unknown.items()))})"
             if unknown else "no cell unknown"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
