#!/bin/bash
# What a row that went whole leaves behind (CC 2.7.3, CC 2.7.10), under TLC: one configuration that closes, and four twins
# that plant one departure each and must fail on the property it breaks. Needs Java and tla2tools.jar (v1.7.4).
#   bash formal/withdraws_admission/run_gone_rows.sh /path/to/tla2tools.jar [metadir]
# Prints one line per run and ok=N bad=M last; exits M.
JAR="$(realpath "${1:?tla2tools.jar}")"; META="${2:-${RUNNER_TEMP:-/tmp}/gone-rows-tlc}"
mkdir -p "$META"; META="$(realpath "$META")"
cd "$(dirname "$0")" || exit 1
ok=0; bad=0
tlc(){ java -Xmx3g -cp "$JAR" tlc2.TLC -workers 2 -metadir "$META/$1" -deadlock -config "$1.cfg" GoneRows.tla > "$META/$1.log" 2>&1; }
tlc GoneRows
if grep -q "No error has been found" "$META/GoneRows.log"; then ok=$((ok+1)); echo "closes: GoneRows ($(grep -o '[0-9]* distinct states found, 0 states left' "$META/GoneRows.log"))"
else bad=$((bad+1)); echo "XX does not close: GoneRows"; tail -20 "$META/GoneRows.log"; fi
while read -r c p; do
  tlc "$c"
  if grep -qE "(Invariant|Action property) $p is violated" "$META/$c.log"; then ok=$((ok+1)); echo "twin fails as it must: $c ($p)"
  else bad=$((bad+1)); echo "XX twin not caught: $c ($p)"; tail -20 "$META/$c.log"; fi
done <<'T'
GoneRows_waits Inv_EverybodyReads
GoneRows_holder_carries Inv_SamePast
GoneRows_until_withdrawn Prop_Settled
GoneRows_in_no_past Inv_StillReached
T
rm -rf "$META"
echo "ok=$ok bad=$bad"
exit $bad
