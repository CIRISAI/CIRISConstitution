#!/usr/bin/env bash
# Run every configuration of formal/benefit_capacity and check each verdict against its
# expectation: the reading closes, each planted break and each lying-giver configuration fails on
# the property named beside it, each witness is reached. Writes runs.tsv.
# Usage: grace-sched run --owner CIRISConstitution -- bash formal/benefit_capacity/run_tlc.sh [jar]
# Options: ONLY="cfg cfg" (names without .cfg); TLC_XMX, TLC_WORKERS.
set -u
cd "$(dirname "$0")"
J="${1:-${TLA2TOOLS:-/home/emoore/.cache/ciris-kernel/tla2tools-1.7.4.jar}}"
declare -A expect=(
  [BenefitCapacity]=ok [BenefitCapacity_lies]=ok
  [BenefitCapacity_lies_distinct]=Inv_DistinctRequested [BenefitCapacity_lies_self]=Inv_NoSelfRequested
  [BenefitCapacity_W_HiddenAck]=Wit_HiddenAck [BenefitCapacity_W_OneTotal]=Wit_OneTotal
  [BenefitCapacity_W_NoRefresh]=Wit_NoRefresh
)
while IFS=$'\t' read -r pl inv _; do [ "$pl" = plant ] && continue; expect[BenefitCapacity_plant_$pl]=$inv; done < plants.tsv
names="${ONLY:-$(printf '%s\n' "${!expect[@]}" | sort)}"
fail=0
out=runs.tsv; [ -n "${ONLY:-}" ] && out=runs_only.tsv
printf 'config\texpected\tresult\tdistinct_states\tseconds\tverdict\n' > "$out"
for c in $names; do
  META="$(mktemp -d)"; log="$(mktemp)"; t0=$(date +%s)
  java -Xmx"${TLC_XMX:-3000m}" -XX:+UseParallelGC -cp "$J" tlc2.TLC -workers "${TLC_WORKERS:-8}" \
       -deadlock -metadir "$META" -config "$c.cfg" BenefitCapacity.tla > "$log" 2>&1
  t1=$(date +%s); rm -rf "$META"
  if grep -q "No error has been found" "$log"; then res=ok
  else res=$(grep -oE "(Invariant|Action property|Temporal properties) [A-Za-z0-9_]+ (is|were) violated" "$log" | head -1 | awk '{print $(NF-2)}')
       [ -z "$res" ] && res="error:$(grep -m1 -E 'Error|Exception' "$log" | tr '\t' ' ')"; fi
  ds=$(grep -oE "[0-9,]+ distinct states found" "$log" | tail -1 | awk '{print $1}')
  v=PASS; [ "$res" = "${expect[$c]}" ] || { v=FAIL; fail=1; cp "$log" "/tmp/bc_$c.log"; }
  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$c" "${expect[$c]}" "$res" "$ds" "$((t1-t0))" "$v" | tee -a "$out"
  rm -f "$log"
done
exit $fail
