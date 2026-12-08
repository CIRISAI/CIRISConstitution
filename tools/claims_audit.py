#!/usr/bin/env python3
"""Claims audit: every formal claim of the Covenant's headline documents has a row, and every row says what Lean holds.

The ledger is formal/CLAIMS.tsv. One row per formal claim of README.md, VISION.md,
constitution/EXECUTIVE_SUMMARY.md, constitution/SCOPE_AND_DISCLAIMERS.md, the digest of kept promises,
formal/README.md, formal/KERNEL.md, the model READMEs, the Lean docstrings and the lines of the Parts that
say proved. The method is FormalGen's source review (Marom and Buehler, arXiv 2611.41809), applied by hand
and frozen into a gate: the statement of a claim is compared with the statement of the theorem that backs
it, and a claim is PROVED only where the theorem says what the claim says. The gate is CIRISHolon's
Audit/claims_audit.py, adapted to this repository's layout, with a ninth check (the axiom reports).

Columns (tab-separated; lines starting with '#' are comments):
  id       a short unique id
  source   file:line of the claim (the line is a hint; the anchor fixes the place)
  anchor   an exact substring of that source line, so the row follows the text when lines move
  claim    the claim in a few words
  kind     forced | derived | run | owed
  lean     the backing Lean names (File.decl, comma-separated), or '-' (a RUN row puts its record path here)
  status   PROVED | NARROWER | ABSENT | RUN | OWED
  note     for NARROWER: what is missing; for ABSENT: the candidate; for OWED: the open item.
           `candidate: a, b` names the theorems that would close the row.
  finding  the review's finding number (F1..F19), or F0 for none

Allow list, in comment lines of the ledger:   # allow: <row id> F<n> <why>
An allowed row may keep "proved" wording at its source until its theorem lands or the wording changes;
remove the entry then. A stale entry (unknown row, or a row no longer NARROWER/ABSENT) fails the gate.

Checks (exit 1 on any failure):
  1. every name in a row's `lean` column resolves in a .lean file under formal/ (File.decl: the
     declaration must be in the file named);
  2. every Lean-looking name cited in backticks in the headline sources (README.md, VISION.md,
     constitution/EXECUTIVE_SUMMARY.md, constitution/SCOPE_AND_DISCLAIMERS.md, the digest of kept
     promises, formal/README.md) resolves and appears in some row's `lean` column. TLA+ names
     (Inv_, Prop_, Wit_, Law_), file and directory names, and the `# notlean:` tokens (names of TLA+ operators,
     Python predicates and other repositories' models) are not Lean;
  3. a PROVED row cites at least one theorem;
  4. no source sentence holding a row's anchor says "proved", "proves", "proven" or "machine-checked"
     when the row is NARROWER or ABSENT, unless allowed;
  5. every RUN row names a file that exists;
  6. every anchor occurs in its source file;
  7. every theorem named in a non-RUN row's `lean` column carries a `#print axioms` line in its file,
     so the Lean run reports its axioms (formal/lean_axioms.sh and formal/causal_order/build.sh read
     the reports and fail on any axiom beyond core).

  python3 tools/claims_audit.py              the gate
  python3 tools/claims_audit.py --report     the NARROWER and ABSENT rows: the to-do list
  python3 tools/claims_audit.py --self-test  plant faults and require each to be convicted
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEDGER = ROOT / "formal" / "CLAIMS.tsv"
LEAN = ROOT / "formal"
STATUSES = {"PROVED", "NARROWER", "ABSENT", "RUN", "OWED"}
KINDS = {"forced", "derived", "run", "owed"}
COLS = ["id", "source", "anchor", "claim", "kind", "lean", "status", "note", "finding"]
HEADLINE = ["README.md", "VISION.md", "constitution/EXECUTIVE_SUMMARY.md",
            "constitution/SCOPE_AND_DISCLAIMERS.md", "constitution/digest/00_kept_promises.md",
            "formal/README.md"]

DECL = re.compile(r"\b(?:theorem|lemma|def|abbrev|structure|inductive|class|instance)\s+([^\s:({\[]+)")
THM = re.compile(r"^\s*(?:@\[[^\]]*\]\s*)?(?:private\s+)?(?:theorem|lemma)\s+([^\s:({\[]+)", re.M)
PRINT = re.compile(r"^#print\s+axioms\s+(\S+)", re.M)
PROVED_WORD = re.compile(r"\bprov(?:ed|en|es)\b|\bmachine-checked\b", re.I)
FILE_EXT = {"lean", "tla", "cfg", "md", "tsv", "py", "json", "sh", "rs", "toml"}
TLA = re.compile(r"^(?:Inv|Prop|Wit|Law|Spec|Next|Init)_")


def lean_files(lean_dir):
    return [f for f in sorted(lean_dir.rglob("*.lean")) if ".lake" not in f.parts]


def lean_index(lean_dir=LEAN):
    """last name component -> set of file stems that declare it; theorems -> stems; prints -> stem -> names"""
    idx, thm, prints = {}, {}, {}
    for f in lean_files(lean_dir):
        text = f.read_text()
        for m in DECL.finditer(text):
            idx.setdefault(m.group(1).split(".")[-1], set()).add(f.stem)
        for m in THM.finditer(text):
            thm.setdefault(m.group(1).split(".")[-1], set()).add(f.stem)
        prints[f.stem] = {m.group(1).split(".")[-1] for m in PRINT.finditer(text)}
    return idx, thm, prints


def modules(lean_dir):
    return {p.stem for p in lean_files(lean_dir)}


def resolves(name, idx, mods):
    """Last component resolves anywhere; a qualifier that names a module must hold it."""
    parts = name.split(".")
    files = idx.get(parts[-1])
    if not files:
        return False
    if len(parts) > 1 and parts[0] in mods and parts[0] not in files:
        return False
    return True


# --- citations in the headline sources -------------------------------------------------------
BACKTICK = re.compile(r"`([^`\n]+)`")
NAME = re.compile(r"^(?:[A-Z][A-Za-z0-9]*\.)*[A-Za-z][A-Za-z0-9_']*$")


def looks_like_lean(tok, notlean, mods, root):
    """A theorem-shaped token: an identifier with an underscore, or qualified by a module name."""
    if tok in notlean or not NAME.match(tok) or TLA.match(tok):
        return False
    if tok.rsplit(".", 1)[-1] in FILE_EXT:
        return False
    if (root / "formal" / tok).exists():
        return False
    parts = tok.split(".")
    if len(parts) > 1:
        return parts[0] in mods
    return "_" in tok


def citations(paths, notlean, mods, root=ROOT):
    """(relpath, line, name) for every Lean-looking name cited in the sources."""
    found = []
    for p in paths:
        if not p.exists():
            continue
        rel = p.relative_to(root).as_posix() if p.is_relative_to(root) else p.as_posix()
        for i, line in enumerate(p.read_text().splitlines(), 1):
            for t in BACKTICK.findall(line):
                for x in re.split(r"[,\s]+", t):
                    x = x.strip().rstrip(".,;:")
                    if x and looks_like_lean(x, notlean, mods, root):
                        found.append((rel, i, x))
    return found


# --- the ledger ------------------------------------------------------------------------------
def load(path=LEDGER):
    rows, allow, notlean, errs = [], {}, set(), []
    for n, raw in enumerate(path.read_text().splitlines(), 1):
        if not raw.strip():
            continue
        if raw.startswith("#"):
            m = re.match(r"#\s*allow:\s*(\S+)\s+(F\d+)\s*(.*)", raw)
            if m:
                allow[m.group(1)] = (m.group(2), m.group(3))
            m = re.match(r"#\s*notlean:\s*(.*)", raw)
            if m:
                notlean |= {t for t in re.split(r"[,\s]+", m.group(1)) if t}
            continue
        f = raw.split("\t")
        if f[0] == "id":
            continue
        if len(f) != len(COLS):
            errs.append(f"ledger line {n}: {len(f)} columns, want {len(COLS)}")
            continue
        r = dict(zip(COLS, f))
        r["_line"] = n
        rows.append(r)
    return rows, allow, notlean, errs


def lean_names(r):
    if r["lean"] in ("-", ""):
        return []
    return [x.strip() for x in r["lean"].split(",") if x.strip()]


def sentences_with(text_line, anchor):
    """The sentences of a source line that hold the anchor."""
    parts = re.split(r"(?<=[.;])\s+(?=[A-Z\\(*])", text_line)
    hit = [s for s in parts if anchor in s]
    return hit or [text_line]


def candidates(note):
    m = re.search(r"candidate:\s*([^;]+)", note)
    return [x.strip().rstrip(".") for x in m.group(1).split(",")] if m else []


def audit(root=ROOT, ledger=None, srcs=None, lean_dir=None):
    """Returns (errors, notes, rows)."""
    lean_dir = lean_dir or LEAN
    rows, allow, notlean, errs = load(ledger or LEDGER)
    idx, thm, prints = lean_index(lean_dir)
    mods = modules(lean_dir)
    notes = []
    ids = set()
    for r in rows:
        where = f"row {r['id']}"
        if r["id"] in ids:
            errs.append(f"{where}: duplicate id")
        ids.add(r["id"])
        if r["status"] not in STATUSES:
            errs.append(f"{where}: status {r['status']!r} is not one of {sorted(STATUSES)}")
        if r["kind"] not in KINDS:
            errs.append(f"{where}: kind {r['kind']!r} is not one of {sorted(KINDS)}")
        names = lean_names(r)
        if r["status"] == "RUN":
            if not names:
                errs.append(f"{where}: RUN row names no record")
            for p in names:
                if not (root / p.split(":")[0]).exists():
                    errs.append(f"{where}: run record {p} does not exist")
        else:
            for nm in names:
                if not resolves(nm, idx, mods):
                    errs.append(f"{where}: Lean name {nm} does not resolve under formal/")
                    continue
                # check 7: a theorem cited here prints its axioms in its file
                last = nm.split(".")[-1]
                stems = thm.get(last, set())
                if stems:
                    home = [nm.split(".")[0]] if nm.split(".")[0] in stems else sorted(stems)
                    if not any(last in prints.get(s, set()) for s in home):
                        errs.append(f"{where}: theorem {nm} has no `#print axioms` line in its file")
        if r["status"] == "PROVED" and not any(n.split(".")[-1] in thm for n in names):
            errs.append(f"{where}: PROVED with no theorem cited")
        src = r["source"].rsplit(":", 1)[0]
        sp = root / src
        if not sp.exists():
            errs.append(f"{where}: source {src} does not exist")
            continue
        lines = sp.read_text().splitlines()
        if r["anchor"] in ("-", ""):
            errs.append(f"{where}: no anchor")
            continue
        at = [i for i, l in enumerate(lines, 1) if r["anchor"] in l]
        if not at:
            errs.append(f"{where}: anchor {r['anchor']!r} not found in {src}")
            continue
        hint = int(r["source"].rsplit(":", 1)[1]) if ":" in r["source"] else 0
        if hint not in at:
            notes.append(f"{where}: anchor moved, {src}:{hint} -> {src}:{at[0]}")
        if r["status"] in ("NARROWER", "ABSENT"):
            for i in at:
                for s in sentences_with(lines[i - 1], r["anchor"]):
                    if PROVED_WORD.search(s):
                        if r["id"] in allow:
                            notes.append(f"{where}: allowed ({allow[r['id']][0]}) 'proved' at {src}:{i}")
                        else:
                            errs.append(f"{where}: {src}:{i} says proved; the row is {r['status']}")
            for c in candidates(r["note"]):
                if resolves(c, idx, mods):
                    notes.append(f"{where}: candidate {c} now resolves; move it to `lean`, "
                                 f"re-read the claim, drop the allow entry")
    for a, (fid, _) in allow.items():
        hit = [r for r in rows if r["id"] == a]
        if not hit:
            errs.append(f"allow: {a} is not a row")
        elif hit[0]["status"] not in ("NARROWER", "ABSENT"):
            errs.append(f"allow: {a} is {hit[0]['status']}; remove the entry")
    cited_in_rows = {n.split(".")[-1] for r in rows if r["status"] != "RUN" for n in lean_names(r)}
    paths = srcs if srcs is not None else [root / h for h in HEADLINE]
    for rel, i, t in citations(paths, notlean, mods, root):
        last = t.split(".")[-1]
        if not resolves(t, idx, mods):
            errs.append(f"{rel}:{i}: cites {t}, which does not resolve under formal/")
        elif last not in cited_in_rows:
            errs.append(f"{rel}:{i}: cites {t}, which has no ledger row")
    return errs, notes, rows


def counts(rows):
    c = {s: 0 for s in ["PROVED", "NARROWER", "ABSENT", "RUN", "OWED"]}
    for r in rows:
        c[r["status"]] = c.get(r["status"], 0) + 1
    return c


def report(rows):
    for st in ("NARROWER", "ABSENT"):
        sel = [r for r in rows if r["status"] == st]
        print(f"== {st} ({len(sel)})")
        for r in sel:
            f = "" if r["finding"] in ("-", "F0") else f" [{r['finding']}]"
            print(f"  {r['id']}{f}  {r['source']}  {r['claim']}")
            print(f"      lean: {r['lean']}")
            print(f"      {r['note']}")


# --- plants ----------------------------------------------------------------------------------
def self_test():
    import tempfile
    tmp = pathlib.Path(tempfile.mkdtemp())
    (tmp / "formal" / "toy").mkdir(parents=True)
    (tmp / "formal" / "toy" / "Toy.lean").write_text(
        "theorem toy_bound : True := trivial\ntheorem toy_exact : True := trivial\n"
        "theorem toy_quiet : True := trivial\n"
        "#print axioms toy_bound\n#print axioms toy_exact\n")
    (tmp / "rec.md").write_text("run record\n")
    (tmp / "p.md").write_text(
        "The bound holds, proved in Lean (`toy_bound`).\n"
        "The exact form is proved for every k (`toy_exact`).\n"
        "A ghost lemma is cited here (`toy_ghost`).\n"
        "The number 0.5 was computed.\n")
    head = "\t".join(COLS)
    good = [
        ["B", "p.md:1", "The bound holds", "the bound", "forced", "Toy.toy_bound", "PROVED", "-", "F0"],
        ["E", "p.md:2", "The exact form", "exact for every k", "forced", "Toy.toy_exact", "NARROWER",
         "only k = 0; candidate: toy_all", "F99"],
        ["N", "p.md:4", "The number 0.5", "the number", "run", "rec.md", "RUN", "-", "F0"],
    ]

    def run(rows_, extra="", srcs_lines=(1, 2, 4)):
        led = tmp / "CLAIMS.tsv"
        led.write_text(extra + head + "\n" + "\n".join("\t".join(r) for r in rows_) + "\n")
        src = tmp / "p_cut.md"
        all_lines = (tmp / "p.md").read_text().splitlines()
        src.write_text("\n".join(all_lines[i - 1] for i in srcs_lines) + "\n")
        return audit(root=tmp, ledger=led, srcs=[src], lean_dir=tmp / "formal")[0]

    allow = "# allow: E F99 until toy_all lands\n"
    cases = []
    base = run(good, allow)
    cases.append(("control: the clean ledger with its allow entry passes", base == [], base))
    e = run(good, allow, srcs_lines=(1, 2, 3, 4))
    cases.append(("plant 1: a cited name that does not resolve",
                  any("toy_ghost" in x and "does not resolve" in x for x in e), e))
    e = run(good, "")
    cases.append(("plant 2: 'proved' at the source of a NARROWER row, no allow entry",
                  any("says proved" in x for x in e), e))
    bad = [r[:] for r in good]
    bad[0][5] = "-"
    e = run(bad, allow)
    cases.append(("plant 3: a PROVED row with no theorem", any("PROVED with no theorem" in x for x in e), e))
    bad = [r[:] for r in good]
    bad[2][5] = "missing.md"
    e = run(bad, allow)
    cases.append(("plant 4: a RUN row whose record does not exist", any("does not exist" in x for x in e), e))
    bad = [r[:] for r in good]
    bad[0][5] = "Toy.toy_gone"
    e = run(bad, allow)
    cases.append(("plant 5: a ledger Lean name that does not resolve",
                  any("toy_gone does not resolve" in x for x in e), e))
    e = run(good[1:], allow)
    cases.append(("plant 6: a cited name with no ledger row", any("has no ledger row" in x for x in e), e))
    bad = [r[:] for r in good]
    bad[2][6] = "PROVED"
    bad[2][5] = "Toy.toy_bound"
    e = run(bad, allow + "# allow: N F98 stale\n")
    cases.append(("plant 7: a stale allow entry", any("allow: N is PROVED" in x for x in e), e))
    bad = [r[:] for r in good]
    bad[0][2] = "The bound fails"
    e = run(bad, allow)
    cases.append(("plant 8: an anchor that left its source", any("not found" in x for x in e), e))
    bad = [r[:] for r in good]
    bad[0][5] = "Toy.toy_quiet"
    e = run(bad, allow)
    cases.append(("plant 9: a cited theorem with no `#print axioms` line",
                  any("toy_quiet has no `#print axioms`" in x for x in e), e))
    ok = True
    for label, passed, e in cases:
        tag = ("OK      " if passed else "BROKEN  ") if label.startswith("control") else \
            ("CAUGHT  " if passed else "MISSED  ")
        print(tag + label)
        if not passed:
            ok = False
            for x in e:
                print("    " + x)
    print(f"self-test: {sum(p for _, p, _ in cases)} of {len(cases)}")
    return 0 if ok else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    errs, notes, rows = audit()
    if "--report" in argv:
        report(rows)
        return 0
    c = counts(rows)
    print("claims ledger: " + ", ".join(f"{k} {v}" for k, v in c.items()) + f", rows {len(rows)}")
    for n in notes:
        print("note: " + n)
    for e in errs:
        print("FAIL: " + e)
    print("claims audit: " + ("REFUSED" if errs else "ADMITTED") + f" ({len(errs)} failures)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
