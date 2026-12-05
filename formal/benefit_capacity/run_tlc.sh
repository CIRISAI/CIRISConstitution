#!/usr/bin/env bash
# The people count under TLC: every configuration of formal/benefit_capacity, each checked against
# its expectation (the rule closes; each planted break, each lying-agent configuration and each
# witness fails on the property named). Writes runs.tsv; exits 1 on any verdict that differs.
#   bash formal/benefit_capacity/run_tlc.sh /path/to/tla2tools.jar [metadir]
# On a shared box run it as
#   grace-sched run --owner CIRISConstitution -- bash formal/benefit_capacity/run_tlc.sh <jar>
# ONLY="name name" (configuration names without .cfg) runs those only and writes runs_only.tsv.
# TLC_XMX and TLC_WORKERS size the JVM.
set -u
JAR="$(realpath "${1:?tla2tools.jar}")"; META="${2:-${RUNNER_TEMP:-/tmp}/benefit-capacity-tlc}"
mkdir -p "$META"; META="$(realpath "$META")"
cd "$(dirname "$0")"
declare -A expect=(
  [BenefitCapacity]=closes [BenefitCapacity_lies]=closes
  [BenefitCapacity_lies_self]=Inv_NoSelf [BenefitCapacity_lies_persons]=Inv_DistinctPersons
  [BenefitCapacity_W_OncePerAgent]=Wit_OncePerAgent [BenefitCapacity_W_TwiceCountsOnce]=Wit_TwiceCountsOnce
  [BenefitCapacity_W_HandoverSplits]=Wit_HandoverSplits
)
while IFS=$'\t' read -r pl prop _; do [ "$pl" = plant ] && continue; expect[BenefitCapacity_plant_$pl]=$prop; done < plants.tsv
names="${ONLY:-$(printf '%s\n' "${!expect[@]}" | sort)}"
out=runs.tsv; [ -n "${ONLY:-}" ] && out=runs_only.tsv
printf 'config\texpected\tresult\tdistinct_states\tdepth\tseconds\tverdict\n' > "$out"
fail=0
for c in $names; do
  log="$META/$c.log"; t0=$SECONDS
  java -Xmx"${TLC_XMX:-2g}" -XX:+UseParallelGC -cp "$JAR" tlc2.TLC -workers "${TLC_WORKERS:-2}" -deadlock \
       -metadir "$META/$c" -config "$c.cfg" BenefitCapacity.tla > "$log" 2>&1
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
