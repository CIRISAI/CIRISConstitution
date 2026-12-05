#!/bin/bash
# Rows with no placement under TLC: every configuration in runs.tsv, each
# checked against its expectation (a configuration that closes, or the one property TLC must report
# violated: an invariant, or a temporal property for a name starting Prop_). Needs Java and tla2tools.jar
# (v1.7.4, as the continuous build pins it).
#   bash formal/root_placement/run_tlc.sh /path/to/tla2tools.jar [metadir] [name-filter]
#   CITED=1 runs only the configurations RULE.md cites.
# Prints one line per run and ok=N bad=M last; exits M. On a shared box run it as
#   grace-sched run --owner CIRISConstitution -- bash formal/root_placement/run_tlc.sh <jar>
# Each configuration runs from its spec's own directory, since TLC resolves a module by name from the
# working directory first.
JAR="$(realpath "${1:?tla2tools.jar}")"; META="${2:-${RUNNER_TEMP:-/tmp}/root-placement-tlc}"; FILTER="${3:-}"
mkdir -p "$META"; META="$(realpath "$META")"
cd "$(dirname "$0")"
ok=0; bad=0
while IFS=$'\t' read -r spec cfg want _; do
  case "$spec" in ''|'#'*) continue ;; esac
  [ -n "$FILTER" ] && [[ "$cfg" != *"$FILTER"* ]] && continue
  [ -n "$CITED" ] && ! grep -qF "\`$cfg\`" RULE.md && continue
  log="$META/${cfg//\//_}.log"; t0=$SECONDS
  ( cd "$(dirname "$spec")" &&
    java -Xmx2g -XX:+UseParallelGC -cp "$JAR" tlc2.TLC -workers 2 -deadlock -metadir "$META/${cfg//\//_}" \
         -config "$(basename "$cfg").cfg" "$(basename "$spec").tla" ) > "$log" 2>&1
  rm -rf "$META/${cfg//\//_}"     # the state directory; the log stays
  states="$(grep -o '[0-9,]* states generated, [0-9,]* distinct states found' "$log" | tail -1), depth $(grep -o 'depth of the complete state graph search is [0-9]*' "$log" | grep -o '[0-9]*$' || echo '-'), $((SECONDS-t0)) s"
  if [ "$want" = closes ]; then
    if grep -q "No error has been found" "$log"; then ok=$((ok+1)); echo "closes: $cfg ($states)"
    else bad=$((bad+1)); echo "XX does not close: $cfg"; grep -E "violated|Error" "$log" | head -3; fi
  else
    case "$want" in
      Prop_*) pat="Temporal properties were violated" ;;
      *)      pat="(Invariant|Action property) $want is violated" ;;
    esac
    if grep -qE "$pat" "$log"; then
      ok=$((ok+1)); echo "fails as it must: $cfg ($want; $states)"
    else bad=$((bad+1)); echo "XX not caught: $cfg ($want)"; grep -E "violated|Error|No error" "$log" | head -3; fi
  fi
done < runs.tsv
echo "ok=$ok bad=$bad"
exit $bad
