#!/usr/bin/env bash
# Compiles standalone Lean files one at a time, each from its own directory with `lean -M 6000 -T 200000`, and
# reads the `#print axioms` reports each file carries. A file fails on a compile error, a `sorry` in its source,
# a `declaration uses 'sorry'` warning, an axiom beyond the three of core Lean (propext, Quot.sound,
# Classical.choice), or no axiom report at all. Prints one line per file and exits 1 if any file fails.
# Then plants two breaks in a copy of one small file (a theorem proved by `sorry`; a theorem resting on a new
# `axiom`) and exits 1 unless each is caught.
#
# Usage: bash formal/lean_axioms.sh [file.lean ...]   (paths absolute, or relative to the current directory or to
# formal/; with none, the default list below). Run from anywhere.
#
# A file that imports a module compiles that module first, into a temporary directory on LEAN_PATH; the module is
# looked for beside the importing file, then in formal/causal_order (vendor/kernel/Admission.lean imports Consent),
# then in formal/vendor/kernel (kernel_lib/KeyOfIssuerEvict.lean and TipsFoldBounds.lean import the vendored files).
set -u
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/.." && pwd)"
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT

defaults=(
  vendor/kernel/Admission.lean vendor/kernel/DerivedCircle.lean vendor/kernel/KeyOfIssuer.lean
  vendor/kernel/MinorVoid.lean vendor/kernel/TipsFold.lean
  age_assurance/AgeBand.lean alm/Alm.lean affiliation/Affiliation.lean transport_tiers/Tiers.lean
  two_path/PolicyCorridor.lean guarantees/Guarantees.lean onion_layers/OnionLayersCount.lean contact/Contact.lean
  reciprocity/Cascade.lean family_model/FamilyModel.lean trust_set/TrustSet.lean standing/Standing.lean
  moderator_election/Election.lean anonymous/Anonymous.lean census_ballot/CensusBallotCount.lean
  event_lifecycle/EventLifecycle.lean accord_roster/AccordRoster.lean reciprocity/Reciprocity.lean
  audience_view/AudienceView.lean guardianship/GuardianSeat.lean kernel_lib/KeyOfIssuerEvict.lean
  kernel_lib/TipsFoldBounds.lean
)
search=("$here/causal_order" "$here/vendor/kernel")

# build_deps <file>: compiles every module the file imports (found beside it or in $search) into $out
build_deps() {
  local src="$1" dir mod rel cand found d
  dir="$(dirname "$src")"
  for mod in $(sed -nE 's/^import[[:space:]]+([A-Za-z0-9_.]+).*/\1/p' "$src"); do
    rel="${mod//.//}.lean"; found=""
    [ -f "$out/olean/${rel%.lean}.olean" ] && continue # built for an earlier file
    for d in "$dir" "${search[@]}"; do
      cand="$d/$rel"; [ -f "$cand" ] && { found="$cand"; break; }
    done
    [ -z "$found" ] && continue # a module of the toolchain (Init, Std, Lean)
    build_deps "$found" || return 1
    local base="${found%"/$rel"}"
    mkdir -p "$(dirname "$out/olean/$rel")"
    if ! LEAN_PATH="$out/olean" lean -M 6000 -T 200000 --root="$base" -o "$out/olean/${rel%.lean}.olean" "$found" \
         > "$out/dep-$mod.log" 2>&1; then
      echo "dependency $mod ($found) does not compile"; grep -m5 "error" "$out/dep-$mod.log"; return 1
    fi
  done
  return 0
}

# scan <file> <label>: prints "<label>  <n> axiom reports  ok" or "... FAIL: <why>"; returns 1 on a failure
scan() {
  local src="$1" label="$2" log="$out/scan.log" why="" n bad
  mkdir -p "$out/olean"
  if ! why=$(build_deps "$src"); then echo "$label  0 axiom reports  FAIL: $why"; return 1; fi
  ( cd "$(dirname "$src")" && LEAN_PATH="$out/olean" lean -M 6000 -T 200000 "$(basename "$src")" ) > "$log" 2>&1
  local rc=$?
  n=$(grep -oE "depends on axioms|does not depend on any axioms" "$log" | wc -l)
  # the axioms named in each report, a report's list joined across wrapped lines, less the three of core
  bad=$(awk '/depends on axioms/ { b=$0; while (index(b, "]") == 0 && (getline l) > 0) b = b " " l;
             sub(/.*depends on axioms:[[:space:]]*\[/, "", b); sub(/\].*/, "", b); k = split(b, a, /[[:space:],]+/);
             for (i = 1; i <= k; i++) if (a[i] != "" && a[i] != "propext" && a[i] != "Quot.sound" && a[i] != "Classical.choice") print a[i] }' \
        "$log" | sort -u | tr '\n' ' ')
  if [ "$rc" -ne 0 ]; then why="does not compile (exit $rc): $(grep -m3 "error" "$log" | tr '\n' ' ')"
  elif grep -nE '(:=|by)[[:space:]]*sorry' "$src" > /dev/null; then why="a sorry in the source: $(grep -nE '(:=|by)[[:space:]]*sorry' "$src" | head -3 | tr '\n' ' ')"
  elif grep -q "declaration uses 'sorry'" "$log"; then why="declaration uses 'sorry': $(grep -m3 "declaration uses 'sorry'" "$log" | tr '\n' ' ')"
  elif [ -n "$bad" ]; then why="an axiom beyond the three of core: $bad"
  elif [ "$n" -eq 0 ]; then why="no axiom report (the file carries no #print axioms)"
  fi
  if [ -n "$why" ]; then echo "$label  $n axiom reports  FAIL: $why"; return 1; fi
  echo "$label  $n axiom reports  ok"
  return 0
}

files=("$@"); [ ${#files[@]} -eq 0 ] && files=("${defaults[@]}")
rc=0
for f in "${files[@]}"; do
  if [ -f "$f" ]; then p="$(cd "$(dirname "$f")" && pwd)/$(basename "$f")"
  elif [ -f "$here/$f" ]; then p="$here/$f"
  else echo "$f  0 axiom reports  FAIL: no such file"; rc=1; continue; fi
  scan "$p" "${p#"$root"/}" || rc=1
done

# planted breaks, on a copy of a small file that imports nothing; each must be caught for its planted reason
small="$here/vendor/kernel/TipsFold.lean"
mkdir -p "$out/plant1" "$out/plant2"
{ cat "$small"; printf '\ntheorem planted_sorry : False := sorry\n#print axioms planted_sorry\n'; } > "$out/plant1/TipsFold.lean"
r=$(scan "$out/plant1/TipsFold.lean" "plant: sorry")
if [ $? -ne 0 ] && echo "$r" | grep -q "sorry"; then echo "planted break caught: a theorem proved by sorry ($r)"
else echo "planted break NOT caught: a theorem proved by sorry ($r)"; rc=1; fi
{ cat "$small"; printf '\naxiom planted_axiom : False\ntheorem planted_ax : False := planted_axiom\n#print axioms planted_ax\n'; } > "$out/plant2/TipsFold.lean"
r=$(scan "$out/plant2/TipsFold.lean" "plant: axiom")
if [ $? -ne 0 ] && echo "$r" | grep -q "planted_axiom"; then echo "planted break caught: a theorem resting on a new axiom ($r)"
else echo "planted break NOT caught: a theorem resting on a new axiom ($r)"; rc=1; fi

echo "lean_axioms: ${#files[@]} files, rc=$rc"
exit $rc
