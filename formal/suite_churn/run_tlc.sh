#!/bin/bash
# Suite churn under TLC: every configuration in runs.tsv, each checked against its expectation
# (a configuration that closes, or the one property TLC must report violated). Needs Java and
# tla2tools.jar (v1.7.4, as the continuous build pins it).
#   bash formal/suite_churn/run_tlc.sh /path/to/tla2tools.jar [metadir] [name-filter]
#   SKIP_SIG=1 skips the SigChurn rows (about 75 minutes).
#   CITED=1 runs only the configurations RULE.md cites.
# Prints one line per run and ok=N bad=M last; exits M.
# Each configuration runs from its spec's own directory: attack/ holds specs whose module names
# (KeyStand, LineChurn) are also top-level specs here, and TLC resolves a module by name from the
# working directory first.
JAR="$(realpath "${1:?tla2tools.jar}")"; META="${2:-${RUNNER_TEMP:-/tmp}/suite-churn-tlc}"; FILTER="${3:-}"
mkdir -p "$META"; META="$(realpath "$META")"
cd "$(dirname "$0")"
ok=0; bad=0
while IFS=$'\t' read -r spec cfg want; do
  case "$spec" in ''|'#'*) continue ;; esac
  [ -n "$FILTER" ] && [[ "$cfg" != *"$FILTER"* ]] && continue
  [ -n "$SKIP_SIG" ] && [ "$spec" = SigChurn ] && continue
  [ -n "$CITED" ] && ! grep -qF "\`$cfg\`" RULE.md && continue
  log="$META/${cfg//\//_}.log"; t0=$SECONDS
  ( cd "$(dirname "$spec")" &&
    java -Xmx3g -XX:+UseParallelGC -cp "$JAR" tlc2.TLC -workers 2 -deadlock -metadir "$META/${cfg//\//_}" \
         -config "$(basename "$cfg").cfg" "$(basename "$spec").tla" ) > "$log" 2>&1
  rm -rf "$META/${cfg//\//_}"     # the state directory; the log stays
  states="$(grep -o '[0-9,]* distinct states found' "$log" | tail -1), $((SECONDS-t0)) s"
  if [ "$want" = closes ]; then
    if grep -q "No error has been found" "$log"; then ok=$((ok+1)); echo "closes: $cfg ($states)"
    else bad=$((bad+1)); echo "XX does not close: $cfg"; grep -E "violated|Error" "$log" | head -3; fi
  else
    if grep -qE "(Invariant|Action property) $want is violated" "$log"; then
      ok=$((ok+1)); echo "fails as it must: $cfg ($want; $states)"
    else bad=$((bad+1)); echo "XX not caught: $cfg ($want)"; grep -E "violated|Error|No error" "$log" | head -3; fi
  fi
done < runs.tsv
echo "ok=$ok bad=$bad"
exit $bad
