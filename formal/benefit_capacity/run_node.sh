#!/usr/bin/env bash
# The node's people count under TLC: every configuration here, each checked against its expectation.
#   bash formal/benefit_capacity/run_node.sh /path/to/tla2tools.jar [metadir]     ONLY="name name" runs those only.
set -u
JAR="$(realpath "${1:?tla2tools.jar}")"; META="${2:-${RUNNER_TEMP:-/tmp}/node-benefit-tlc}"
mkdir -p "$META"; META="$(realpath "$META")"
cd "$(dirname "$0")"
declare -A expect=()
while IFS=$'\t' read -r c e; do expect[$c]=$e; done < node_expect.tsv
names="${ONLY:-$(printf '%s\n' "${!expect[@]}" | sort)}"
out=node_runs.tsv; [ -n "${ONLY:-}" ] && out=node_runs_only.tsv
printf 'config\texpected\tresult\tdistinct_states\tdepth\tseconds\tverdict\n' > "$out"
fail=0
for c in $names; do
  log="$META/$c.log"; t0=$SECONDS
  java -Xmx"${TLC_XMX:-2g}" -XX:+UseParallelGC -cp "$JAR" tlc2.TLC -workers "${TLC_WORKERS:-2}" -deadlock \
       -metadir "$META/$c" -config "$c.cfg" NodeBenefit.tla > "$log" 2>&1
  rm -rf "$META/$c"
  if grep -q "No error has been found" "$log"; then res=closes
  else res=$(grep -oE "(Invariant|Action property|Temporal properties) [A-Za-z0-9_]+ (is|were) violated" "$log" | head -1 | awk '{print $(NF-2)}')
       [ -z "$res" ] && res="error"; fi
  ds=$(grep -oE "[0-9,]+ distinct states found" "$log" | tail -1 | awk '{print $1}')
  dp=$(grep -oE "depth of the complete state graph search is [0-9]+" "$log" | grep -oE "[0-9]+$" || true)
  v=PASS; [ "$res" = "${expect[$c]}" ] || { v=FAIL; fail=1; }
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$c" "${expect[$c]}" "$res" "${ds:--}" "${dp:--}" "$((SECONDS-t0))" "$v" | tee -a "$out"
done
exit $fail
