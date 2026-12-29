#!/usr/bin/env python3
"""The cards under csd/cards/ cite the model as it is: no state, signer, policy or confirm that the model lacks.

A card is one Markdown file (csd/CSD.md, section 7.5). Its `csd:model` block cites the formal model and never retypes
it. This check holds every such block to the model of this repository, both ways:

  - `var` is a variable of formal/STATE_TABLE.tsv, and `states` is EXACTLY its states. A card that leaves a modelled
    state out draws a world the model does not have, and one that adds a state invents one.
  - `act` is `<family> <verb>` of manifests/transitions.json. `roles` (the signers), `policy` and `confirm`, when
    given, are the manifest's values. The card's "who signs" and "is it confirmed" are then the model's.
  - a key the grammar does not know fails, a block that does not parse fails, and a card that mentions a `csd:model`
    fence with none parsing fails. A parser that finds nothing where the construct plainly exists is a failure.
  - a `csd:shows` row that carries `member:` (csd/CSD.md, section 3.5) names a member CC types for a row of its
    family: one the envelope of every row carries (manifests/signed_object_v2.cddl, `attestation-envelope`), or one the
    family's own rule carries (the `body` cell of manifests/family_model.json). Its `ceg` is a registered family and
    never the `x_private:` prefix. A row with no `member:` is not read.

`code`, `code.<state>` and the other blocks of a card name an implementation. They are the implementation's to check,
and this check reads none of them.

With no card under csd/cards/ it passes and says so.

  python3 tools/check_csd_cards.py              # the cards of this repository
  python3 tools/check_csd_cards.py --self-test  # plant defects in a scratch directory; each must go red
"""
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / "csd" / "cards"
STATE_TABLE = ROOT / "formal" / "STATE_TABLE.tsv"
TRANSITIONS = ROOT / "manifests" / "transitions.json"
ENVELOPE = ROOT / "manifests" / "signed_object_v2.cddl"
FAMILY_MODEL = ROOT / "manifests" / "family_model.json"
SHOWS_RE = re.compile(r"^```yaml csd:shows[ \t]*\n(.*?)^```", re.S | re.M)
SHOWS_ITEM = re.compile(r"^(\s*)- ceg:\s*(.+?)\s*$")
SHOWS_MEMBER = re.compile(r"^\s+member:\s*(.+?)\s*$")

BLOCK_RE = re.compile(r"^```yaml csd:model[ \t]*\n(.*?)^```", re.S | re.M)
ENTRY = re.compile(r"^- (var|act):\s*(.+?)\s*$")
FIELD = re.compile(r"^  ([a-z_]+(?:\.[A-Za-z0-9_]+)?):\s*(.*?)\s*$")
VAR_KEYS = {"states", "code"}
ACT_KEYS = {"roles", "policy", "confirm"}


class CardError(Exception):
    pass


def unquote(v):
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return v[1:-1].replace("''", "'")
    if len(v) >= 2 and v[0] == v[-1] == '"':
        raise CardError(f"double-quoted value {v!r}: use single quotes")
    return v


def load_model():
    """(variables -> states, (family, verb) -> transition). A model that parses empty is a broken parser."""
    lines = STATE_TABLE.read_text(encoding="utf-8").splitlines()
    head = lines[0].split("\t")
    if "variable" not in head or "state" not in head:
        raise CardError("formal/STATE_TABLE.tsv has no variable and state columns; the table's shape moved")
    vi, si = head.index("variable"), head.index("state")
    states = {}
    for ln in lines[1:]:
        c = ln.split("\t")
        if len(c) > max(vi, si) and c[vi] and not ln.startswith("#"):
            states.setdefault(c[vi], [])
            if c[si] not in states[c[vi]]:
                states[c[vi]].append(c[si])
    acts = {}
    for fam in json.loads(TRANSITIONS.read_text(encoding="utf-8"))["rows"]:
        for t in fam.get("transitions", []):
            acts[(fam["family"], t["verb"])] = t
    if not states or not acts:
        raise CardError(f"the model parsed {len(states)} variables and {len(acts)} transitions: a broken parser, not an empty model")
    return states, acts


def load_members():
    """(the members every row's envelope carries, family -> the members its own rule carries)."""
    block = re.search(r"^attestation-envelope = \{\n(.*?)^\}", ENVELOPE.read_text(encoding="utf-8"), re.S | re.M)
    envelope = set(re.findall(r'^\s*\??\s*"([a-z_]+)":', block.group(1), re.M)) if block else set()
    own = {}
    for r in json.loads(FAMILY_MODEL.read_text(encoding="utf-8"))["rows"]:
        v = r["body"].get("value")
        own[r["family"]] = {m["member"] for m in v.get("members") or []} if isinstance(v, dict) else set()
    if len(envelope) < 5 or not any(own.values()):
        raise CardError(f"the members parsed to {len(envelope)} of the envelope and {sum(bool(v) for v in own.values())} families with their own: a broken parser")
    return envelope, own


def shows_members(text, name):
    """The `csd:shows` rows of a card that carry `member:`, as (ceg, member)."""
    out = []
    for body in SHOWS_RE.findall(text):
        cur = None
        for line in body.splitlines():
            m = SHOWS_ITEM.match(line)
            if m:
                cur = unquote(m.group(2).strip('"'))
                continue
            f = SHOWS_MEMBER.match(line)
            if f:
                if cur is None:
                    raise CardError(f"{name}: a member: with no ceg: before it in csd:shows")
                out.append((cur, unquote(f.group(1).strip('"'))))
    return out


def check_members(name, text, envelope, own):
    problems = []
    for ceg, member in shows_members(text, name):
        if ceg.startswith("x_private:"):
            problems.append(f"{name}: member {member!r} beside {ceg!r}: a member is of a registered family, never of the private-use prefix")
        elif member not in envelope and member not in own.get(ceg, ()):
            problems.append(f"{name}: {ceg!r} carries no member {member!r}: not in the envelope, and not in the family's own rule")
    return problems


def parse_card(text, name):
    """The entries of a card's `csd:model` blocks. Malformed is an error, never 'no entries'."""
    out = []
    blocks = BLOCK_RE.findall(text)
    if "csd:model" in text and not blocks:
        raise CardError(f"{name}: mentions a csd:model fence but none parses")
    for body in blocks:
        found = 0
        cur = None
        for ln, line in enumerate(body.splitlines(), 1):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            m = ENTRY.match(line)
            if m:
                cur = {"_kind": m.group(1), "_id": unquote(m.group(2))}
                out.append(cur)
                found += 1
                continue
            f = FIELD.match(line)
            if not f or cur is None:
                raise CardError(f"{name}: csd:model line {ln} is not `- var|act: ...` or `  key: value`: {line!r}")
            k = f.group(1)
            allowed = VAR_KEYS if cur["_kind"] == "var" else ACT_KEYS
            if k not in allowed and not (cur["_kind"] == "var" and k.startswith("code.")):
                raise CardError(f"{name}: {cur['_kind']} {cur['_id']!r}: unknown key {k!r}")
            if k in cur:
                raise CardError(f"{name}: {cur['_kind']} {cur['_id']!r}: {k} twice")
            cur[k] = unquote(f.group(2))
        if not found:
            raise CardError(f"{name}: an empty csd:model block; delete it, or cite the model")
    return out


def check_card(name, text, states, acts):
    problems = []
    for e in parse_card(text, name):
        if e["_kind"] == "var":
            v = e["_id"]
            if v not in states:
                problems.append(f"{name}: var {v!r} is not in the model's STATE_TABLE")
                continue
            want, have = states[v], e.get("states", "").split()
            if set(have) != set(want):
                miss, extra = [s for s in want if s not in have], [s for s in have if s not in want]
                problems.append(f"{name}: {v} draws {have}; the model's states are {want}"
                                + (f"; missing {miss}" if miss else "") + (f"; not in the model {extra}" if extra else ""))
        else:
            parts = e["_id"].rsplit(" ", 1)
            if len(parts) != 2 or tuple(parts) not in acts:
                problems.append(f"{name}: act {e['_id']!r} is not a (family, verb) of the model's transitions")
                continue
            t = acts[tuple(parts)]
            if "roles" in e and set(e["roles"].split()) != set(t["roles"]["value"]):
                problems.append(f"{name}: act {e['_id']!r} says signers {sorted(e['roles'].split())}; the model says {sorted(t['roles']['value'])}")
            if "policy" in e and e["policy"] != t["policy"]["value"]["policy"]:
                problems.append(f"{name}: act {e['_id']!r} says policy {e['policy']!r}; the model says {t['policy']['value']['policy']!r}")
            if "confirm" in e and e["confirm"] not in ("true", "false"):
                problems.append(f"{name}: act {e['_id']!r} says confirm {e['confirm']!r}, which is not true or false")
            elif "confirm" in e and (e["confirm"] == "true") != bool(t["confirm"]["value"]):
                problems.append(f"{name}: act {e['_id']!r} says confirm {e['confirm']}; the model says {t['confirm']['value']}")
    return problems


def check(cards_dir):
    """(problems, cards read, citations and members read)."""
    states, acts = load_model()
    envelope, own = load_members()
    problems, n_cards, n = [], 0, 0
    for f in sorted(cards_dir.glob("*.md")) if cards_dir.is_dir() else []:
        text = f.read_text(encoding="utf-8")
        n_cards += 1
        n += len(parse_card(text, f.name)) + len(shows_members(text, f.name))
        problems += check_card(f.name, text, states, acts)
        problems += check_members(f.name, text, envelope, own)
    return problems, n_cards, n


def self_test():
    states, acts = load_model()
    var = next(v for v, ss in states.items() if len(ss) >= 2)
    fam, verb = next(k for k in sorted(acts) if acts[k]["roles"]["value"] and acts[k]["policy"]["value"].get("policy"))
    t = acts[(fam, verb)]
    roles, policy, confirm = " ".join(t["roles"]["value"]), t["policy"]["value"]["policy"], str(bool(t["confirm"]["value"])).lower()
    flip = "false" if confirm == "true" else "true"
    good_var = f"- var: {var}\n  states: '{' '.join(states[var])}'\n"
    good_act = f"- act: '{fam} {verb}'\n  roles: '{roles}'\n  policy: '{policy}'\n  confirm: '{confirm}'\n"

    def card(body, fence="yaml csd:model"):
        return f"# A card\n\n```{fence}\n{body}```\n"

    envelope, own = load_members()
    fam_m = next(f for f in sorted(own) if own[f] - envelope)
    its_own = sorted(own[fam_m] - envelope)[0]

    def shows(ceg, member):
        return card(f"registry_sha256: 00\nfields:\n  - ceg: \"{ceg}\"\n    member: {member}\n    use: display-only\n", fence="yaml csd:shows")
    plants = {
        "a card that leaves a modelled state out": card(f"- var: {var}\n  states: '{' '.join(states[var][1:])}'\n"),
        "a card that invents a state": card(good_var.replace("'\n", " invented_state'\n")),
        "a variable the model lacks": card("- var: no.such_variable\n  states: 'a'\n"),
        "an act the model lacks": card(f"- act: '{fam} no_such_verb'\n"),
        "a signer the model does not have": card(good_act.replace(f"roles: '{roles}'", "roles: 'no_such_signer'")),
        "a policy the model does not have": card(good_act.replace(f"policy: '{policy}'", "policy: 'no_such_policy'")),
        "a confirm the model does not say": card(good_act.replace(f"confirm: '{confirm}'", f"confirm: '{flip}'")),
        "a key the grammar does not know": card(good_act + "  note: 'x'\n"),
        "a csd:model fence that does not parse": card(good_act, fence="yaml csd:modle").replace("csd:modle", "csd:model ?"),
        "an empty csd:model block": card("# nothing\n"),
        "a member its family does not carry": shows(fam_m, "no_such_member"),
        "a member beside the private-use prefix": shows("x_private:thing", "cohort_scope"),
    }
    stays_green = {
        "a card that cites the model as it is": card(good_var + good_act),
        "a card with no csd:model block": "# A card\n\nNothing to cite.\n",
        "a member every row's envelope carries": shows(fam_m, "cohort_scope"),
        "a member the family's own rule carries": shows(fam_m, its_own),
    }
    bad = 0
    for what, text in plants.items():
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "CSD-999-x.md").write_text(text)
            try:
                got, _, _ = check(Path(d))
            except CardError as err:
                got = [str(err)]
        bad += 0 if got else 1
        print(f"[{'red' if got else 'STAYED GREEN'}] {what}" + (f": {got[0][:120]}" if got else ""))
    for what, text in stays_green.items():
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "CSD-999-x.md").write_text(text)
            got, _, _ = check(Path(d))
        bad += 1 if got else 0
        print(f"[{'green' if not got else 'WENT RED'}] {what}" + (f": {got[0][:120]}" if got else ""))
    with tempfile.TemporaryDirectory() as d:
        got, n_cards, _ = check(Path(d))
    bad += 0 if (not got and n_cards == 0) else 1
    print(f"[{'green' if not got and n_cards == 0 else 'WENT RED'}] a directory with no card")
    print(f"csd cards self-test: {len(plants)} planted defects, {'every one went red' if not bad else str(bad) + ' not as expected'}")
    return 1 if bad else 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    try:
        problems, n_cards, n = check(CARDS)
    except CardError as err:
        print(f"csd cards: BREACH {err}")
        return 1
    for p in problems:
        print(f"  {p}")
    if problems:
        print(f"csd cards: BREACH {len(problems)} citation(s) the model does not bear out")
        return 1
    print(f"csd cards: {n} citation(s) and member(s) on {n_cards} card(s) under csd/cards/ agree with the model"
          + ("" if n_cards else " (no card yet; nothing to check)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
