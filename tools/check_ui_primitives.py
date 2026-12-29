#!/usr/bin/env python3
"""manifests/ui_primitives.json (CSD/5) agrees with the manifests it is built on.

The screen standard names a context, verbs, read outcomes, states, laws and primitives. Each
of those is either closed inside the file or is another manifest's vocabulary. This check fails when

  1. the circles of `context` are not the circles of manifests/choice_item.cddl, or are not each a scope; a row's
     scope in manifests/view.cddl or manifests/choice_item.cddl is not typed `cohort-scope`, or `cohort-scope` there
     is not the seven values of `cohort_scope` that the signed object's envelope carries (CC 2.1);
  2. `write_verbs` is not the set of verbs manifests/transitions.json carries;
  3. the `confirm` cell of manifests/transitions.json is not one value for each family, verb and
     stage, or its `when` is not one L6 reads, so that a card's copy could not be checked by lookup (L6);
  4. a tag prefix has two owners, among primitives and the shell (L1);
  5. a state names a read outcome the file does not list, or a primitive a law it does not state;
  6. `@states` is a slot of a primitive that is bound to no read;
  7. a law cites a CC section, a manifest, a member of one, or a theorem of
     formal/event_lifecycle that is not there;
  8. `write_outcomes` is not `pending`, `failed` and `done`, its `pending` and `failed` are not
     outcomes a read has too, or no primitive carries the law of a write in flight's Stop;
  9. `model.breaks` names a break formal/screen does not plant and catch (formal/screen/screen_expected.tsv),
     or leaves out a break of a write in flight, of a write that signs no row, of where a write is entered, of what
     a pill draws, of a read asked again or of a refusal's entry (properties 7 to 12 there);
 10. `model.breaks` leaves out a break of a write that signs no row or of a stop (`rowless_irreversible_unconfirmed`,
     `rowless_undoable_confirmed`, `landing_stop_unconfirmed`, `navigated_stop_confirmed`,
     `harmful_delay_stop_confirmed`, `stop_confirm_asks_more`), or the registry still names a ruled write.

  python3 tools/check_ui_primitives.py
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / "manifests"


def enum_after(text, member):
    """The quoted alternatives of the first `member: "a" / "b" ...` in a CDDL file."""
    m = re.search(rf"\b{member}:\s*((?:\"[a-z_]+\"\s*/\s*)*\"[a-z_]+\")", text)
    return re.findall(r"\"([a-z_]+)\"", m.group(1)) if m else []


def main():
    ui = json.loads((M / "ui_primitives.json").read_text())
    errs = []

    view, item = (M / "view.cddl").read_text(), (M / "choice_item.cddl").read_text()
    circles = ui["context"]["circle"]
    if enum_after(item, "circle") != circles:
        errs.append(f"context.circle {circles} is not choice_item.cddl circle {enum_after(item, 'circle')}")
    envelope = re.search(r'"cohort_scope":\s*((?:"[a-z_]+"\s*/\s*)*"[a-z_]+")', (M / "signed_object_v2.cddl").read_text())
    seven = re.findall(r'"([a-z_]+)"', envelope.group(1)) if envelope else []
    if len(seven) != 7:
        errs.append(f"the envelope of signed_object_v2.cddl does not type cohort_scope with seven values: {seven}")
    for c in circles:
        if c not in seven:
            errs.append(f"the circle {c} is no value of cohort_scope")
    for name, text, members in (("view.cddl", view, 2), ("choice_item.cddl", item, 1)):
        typed = re.findall(r"\bscope:\s*([^,}\n]+)", text)
        if len(typed) != members or any(t.strip() != "cohort-scope" for t in typed):
            errs.append(f"{name}: a row's scope is not typed cohort-scope in each of its {members} places: {typed}")
        rule = re.search(r'^cohort-scope\s*=\s*(.+)$', text, re.M)
        got = re.findall(r'"([a-z_]+)"', rule.group(1)) if rule else []
        if got != seven:
            errs.append(f"{name}: cohort-scope {got} is not the seven values of cohort_scope {seven}")

    rows = json.loads((M / "transitions.json").read_text())["rows"]
    verbs, cell = set(), {}
    for r in rows:
        for t in r["transitions"]:
            verbs.add(t["verb"])
            c = t["confirm"]
            cell.setdefault((r["family"], t["verb"], ""), set()).add((c["value"], c.get("when")))
            for stg, v in (c.get("stages") or {}).items():
                cell.setdefault((r["family"], t["verb"], stg), set()).add((v, None))
            if c.get("when") not in (None, "always", "if_widens"):
                errs.append(f"confirm of {r['family']} {t['verb']} has a `when` L6 does not read: {c['when']}")
    if sorted(verbs) != sorted(ui["write_verbs"]):
        errs.append(f"write_verbs {sorted(ui['write_verbs'])} is not the transitions' verbs {sorted(verbs)}")
    item_verbs = enum_after(item, "verb")
    if sorted(item_verbs) != sorted(verbs):
        errs.append(f"choice_item.cddl write.verb {sorted(item_verbs)} is not the transitions' verbs {sorted(verbs)}")
    for pair, vals in sorted(cell.items()):
        if len(vals) != 1:
            errs.append(f"confirm is not one value for {pair[0]} {pair[1]}" + (f" at {pair[2]}" if pair[2] else ""))

    owner = {p: "the shell" for p in ui["shell_prefixes"]}
    for name, prim in ui["primitives"].items():
        for p in prim["prefixes"]:
            if not re.fullmatch(r"[a-z]+", p):
                errs.append(f"{name}: prefix {p!r} is not one lower-case word")
            if p in owner:
                errs.append(f"prefix {p!r} is owned by {owner[p]} and by {name}")
            owner[p] = name
        for law in prim.get("laws", ()):
            if law not in ui["laws"]:
                errs.append(f"{name}: law {law} is not stated")
        if "@states" in prim.get("slots", ()) and prim.get("binds") != "read":
            errs.append(f"{name}: carries the states and is bound to no read")
    for name, st in ui["states"].items():
        if st["outcome"] not in ui["read_outcomes"]:
            errs.append(f"state {name}: outcome {st['outcome']!r} is not a read outcome")
    for brk in ("rowless_irreversible_unconfirmed", "rowless_undoable_confirmed", "landing_stop_unconfirmed",
                "navigated_stop_confirmed", "harmful_delay_stop_confirmed", "stop_confirm_asks_more"):
        if brk not in ui["model"].get("breaks", {}):
            errs.append(f"model.breaks does not list {brk}, a break of a write that signs no row or of a stop")
    if "rowless_confirm_allowed" in ui:
        errs.append("rowless_confirm_allowed is in the registry: a stop is confirmed as CC 4.5.13 places it, and no write is ruled by name")
    wo = ui.get("write_outcomes", {})
    if sorted(wo) != ["done", "failed", "pending"]:
        errs.append(f"write_outcomes {sorted(wo)} is not done, failed and pending")
    for o in ("pending", "failed"):
        if o not in ui["read_outcomes"]:
            errs.append(f"write outcome {o!r} is not an outcome a read has too")
    stop = [law for law, text in ui["laws"].items() if text.startswith("Stop is an exit.")]
    if len(stop) != 1 or not any(stop[0] in prim.get("laws", ()) for prim in ui["primitives"].values()):
        errs.append("no primitive carries the one law of a write in flight's Stop")
    planted = [l.split("\t") for l in (ROOT / "formal/screen/screen_expected.tsv").read_text().splitlines()[1:] if not l.startswith("#")]
    listed = set(ui["model"].get("breaks", {}))
    for b in sorted(listed - {b for _, b, v in planted if v == "caught"}):
        errs.append(f"model.breaks: {b} is not a break formal/screen plants and catches")
    for b in sorted({b for p, b, _ in planted if p in ("7", "8", "9", "10", "11", "12")} - listed):
        errs.append(f"model.breaks: the break {b} of formal/screen (properties 7 to 12: a write in flight, a write that signs no row, where a write is entered, what a pill draws, a read asked again, a refusal's entry) is not listed")

    headings = set()
    for part in (ROOT / "constitution").glob("part_*.md"):
        headings |= set(re.findall(r"^#+ (\d+(?:\.\d+)+) ", part.read_text(), re.M))
    lean = (ROOT / "formal/event_lifecycle/EventLifecycle.lean").read_text()
    theorems = set(re.findall(r"^theorem (\w+)", lean, re.M))
    cited = 0
    for law, text in ui["laws"].items():
        for sec in re.findall(r"CC (\d+(?:\.\d+)+)", text):
            cited += 1
            if sec not in headings:
                errs.append(f"{law}: cites CC {sec}, which no Part heads")
        for path in re.findall(r"manifests/[a-z_0-9]+\.[a-z]+", text):
            cited += 1
            if not (ROOT / path).exists():
                errs.append(f"{law}: cites {path}, which is not there")
        for path, member in re.findall(r"(manifests/[a-z_0-9]+\.cddl): an answer's `(\w+)`", text):
            if member not in (ROOT / path).read_text():
                errs.append(f"{law}: cites `{member}` of {path}, which is not there")
        for group in re.findall(r"formal/event_lifecycle:? ([a-z_, ]+)\.?\)", text):
            for th in re.findall(r"[a-z]+(?:_[a-z]+)+", group):
                cited += 1
                if th not in theorems:
                    errs.append(f"{law}: cites {th}, which formal/event_lifecycle does not prove")
    for key, text in ui["_meta"]["builds_on"].items():
        for path in re.findall(r"(?:manifests|formal)/[a-z_0-9]+(?:\.[a-z]+)?", text):
            if not (ROOT / path).exists():
                errs.append(f"builds_on.{key}: {path} is not there")

    print(f"ui primitives: CSD/5 draft {ui['_meta']['draft']}: {len(ui['primitives'])} primitives, "
          f"{len(owner)} prefixes each with one owner, {len(ui['states'])} states, {len(ui.get('write_outcomes', {}))} write outcomes, {len(ui['laws'])} laws, {len(listed)} breaks planted, "
          f"{cited} citations resolve, confirm is one value on each of {sum(not k[2] for k in cell)} family-verb pairs "
          f"and {sum(bool(k[2]) for k in cell)} stage arms")
    if errs:
        print("ui primitives: FAIL"); [print("  " + e) for e in errs]
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
