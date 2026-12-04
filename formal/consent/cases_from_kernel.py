#!/usr/bin/env python3
"""
Write formal/consent/ConsentCases.tla from the causal kernel's consent fixture.

The fixture is the kernel's case table for the per-party consent fold (models/causal_kernel/check_consent_state.py
writes it as crates/ciris-kernel/tests/fixtures/consent_state.json). Each case becomes a TLA+ record that
Consent.tla's Inv_KernelCases evaluates with the model's own fold, so the model and the kernel agree case for case.

    python3 formal/consent/cases_from_kernel.py <consent_state.json>   # writes ConsentCases.tla beside this file

A row's `past` is the transitive closure of the ids it names, inside its case. A stance other than granted or revoked
becomes kind "other" (not read). An instant the row does not state becomes -1 (NoAt in Consent.tla). A scope token is
split on ":" into a sequence of segments.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def s(x):
    return '"%s"' % str(x).replace("\\", "\\\\").replace('"', '\\"')


def tok(t):
    return "<<" + ", ".join(s(p) for p in t.split(":")) + ">>"


def sset(xs):
    return "{" + ", ".join(xs) + "}"


def closure(rows):
    by = {r["id"]: r for r in rows}
    memo = {}

    def up(i):
        if i not in memo:
            memo[i] = set()
            for n in by[i]["names"]:
                if n in by:
                    memo[i] |= {n} | up(n)
        return memo[i]
    return {r["id"]: up(r["id"]) for r in rows}


def kind(st):
    return {"granted": "grant", "revoked": "revoke"}.get(st, "other")


def row(r, past, signer, person, phead):
    at = -1 if r["at"] is None else r["at"]
    return ("[id |-> %s, signer |-> %s, person |-> %s, phead |-> %s, kind |-> %s, at |-> %d, names |-> %s, "
            "past |-> %s, scope |-> %s, dead |-> %s, head |-> 0, fk |-> \"-\"]"
            % (s(r["id"]), s(signer), s(person), s(phead), s(kind(r["stance"])), at,
               sset(s(n) for n in sorted(r["names"])), sset(s(n) for n in sorted(past[r["id"]])),
               sset(tok(t) for t in sorted(r["scope"])), "TRUE" if r.get("expired") else "FALSE"))


def rows_of(rs, f):
    past = closure(rs)
    return "{" + ",\n        ".join(row(r, past, *f(r)) for r in rs) + "}"


def main():
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    out = ["---------------------------- MODULE ConsentCases ----------------------------",
           "(* Written by cases_from_kernel.py from the causal kernel's consent fixture (%s); do not edit." % d["source"],
           "   KCases: one party's fold.  KJoint: the joint reading of an agent key K and its owner O (an owner's row",
           "   selected only where its for_key_id names K, as the kernel's harness selects it).  KRead: the consent read,",
           "   the party read at the row.  KScopes: the scope rule. *)", "EXTENDS Integers", ""]
    cs = []
    for c in d["cases"]:
        st = c["want"]
        v, sc = (st.split(" ", 1) + [""])[:2] if st.startswith("granted") else (st, "")
        basis = sset("<<%s, %s>>" % (s(i), sset(tok(t) for t in sorted(scp))) for i, scp in c["basis"])
        cs.append("  [name |-> %s, whose |-> %s, ends |-> %s,\n   rows |-> %s,\n   v |-> %s, sc |-> %s, basis |-> %s]"
                  % (s(c["name"]), s(c["whose"]), sset(s(e) for e in c["target_end"]),
                     rows_of(c["rows"], lambda r: (r["party"], r["party"], r["party"])), s(v),
                     sset(tok(t) for t in sc.split(",") if t), basis))
    out.append("KCases == <<\n" + ",\n".join(cs) + ">>\n")
    js = []
    for c in d["joint"]:
        sel = [r for r in c["rows"] if r["party"] == "K" or (r["party"] == "O" and r["for_key_id"] == "K")]
        js.append("  [name |-> %s, need |-> %s,\n   rows |-> %s,\n   ev |-> %s, ok |-> %s]"
                  % (s(c["name"]), tok(c["want_scope"]), rows_of(sel, lambda r: (r["party"], r["party"], r["party"])),
                     sset(s(i) for i in (c["want"] or [])), "TRUE" if c["want"] else "FALSE"))
    out.append("KJoint == <<\n" + ",\n".join(js) + ">>\n")
    rd = []
    for c in d["read"]:
        nn = lambda p: "none" if p is None else p
        rd.append("  [name |-> %s, principals |-> %s, need |-> %s, ends |-> %s,\n   rows |-> %s,\n   why |-> %s, ids |-> %s]"
                  % (s(c["name"]), sset(s(p) for p in c["principals"]), tok(c["want_scope"]),
                     sset(s(e) for e in c["target_end"]),
                     rows_of(c["rows"], lambda r: (r["signer"], nn(r["person"]), nn(r["person_at_head"]))),
                     s(c["why"]["reason"]), sset(s(i) for i in (c["why"]["rows"] or []))))
    out.append("KRead == <<\n" + ",\n".join(rd) + ">>\n")
    out.append("KScopes == <<\n" + ",\n".join("  [have |-> %s, need |-> %s, covers |-> %s]"
                                               % (tok(x["have"]), tok(x["want"]), "TRUE" if x["covers"] else "FALSE")
                                               for x in d["scopes"]) + ">>\n")
    out.append("=" * 78)
    open(os.path.join(HERE, "ConsentCases.tla"), "w", encoding="utf-8").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
