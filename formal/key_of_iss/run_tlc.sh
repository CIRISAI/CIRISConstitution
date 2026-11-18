#!/bin/bash
# Step 8 of the verification order (a statement's key is a key of its iss) under TLC: two configurations (the
# chain world and the occurrence world) that close, one twin per planted break that must fail on its own
# invariant, and ten reachability witnesses that must fail. Needs Java and tla2tools.jar (v1.7.4, as the continuous build pins it).
#   bash formal/key_of_iss/run_tlc.sh /path/to/tla2tools.jar [metadir]
# Prints one line per run and ok=N bad=M last; exits M.
cd "$(dirname "$0")"
JAR="${1:?tla2tools.jar}"; META="${2:-${RUNNER_TEMP:-/tmp}/key-of-iss-tlc}"
ok=0; bad=0
tlc(){ java -Xmx1g -cp "$JAR" tlc2.TLC -workers 2 -metadir "$META/$1" -deadlock -config "$1.cfg" KeyOfIss.tla > "$META.$1.log" 2>&1; }
mkdir -p "$META"
for c in KeyOfIss KeyOfIss_occ; do
  tlc $c; if grep -q "No error has been found" "$META.$c.log"; then ok=$((ok+1)); echo "closes: $c $(grep -o '[0-9]* distinct states found, 0 states left' "$META.$c.log")"; else bad=$((bad+1)); echo "XX does not close: $c"; tail -30 "$META.$c.log"; fi
done
while read -r c inv; do
  tlc $c; if grep -q "Invariant $inv is violated" "$META.$c.log"; then ok=$((ok+1)); echo "twin fails as it must: $c ($inv)"; else bad=$((bad+1)); echo "XX twin not caught: $c ($inv)"; tail -30 "$META.$c.log"; fi
done <<'T'
KeyOfIss_nopossession NoForeignKey
KeyOfIss_rivalunchecked StrangerMonotone
KeyOfIss_onekeybinding PlacedKeyBinds
KeyOfIss_no_c PlacedKeyBinds
KeyOfIss_noseatend SeatEnds
KeyOfIss_eagerno NoIsFinal
KeyOfIss_noguard NoMachineAsPerson
KeyOfIss_noevict EvictionEnds
KeyOfIss_reach_NotRotatedTwice NotRotatedTwice
KeyOfIss_reach_NotRecovered NotRecovered
KeyOfIss_reach_NotSeatEnded NotSeatEnded
KeyOfIss_reach_NotForked NotForked
KeyOfIss_reach_NotBoundary NotBoundary
KeyOfIss_reach_NotVoiceWait NotVoiceWait
KeyOfIss_reach_NotWaiting NotWaiting
KeyOfIss_reach_NotOccurrence NotOccurrence
KeyOfIss_reach_NotEvicted NotEvicted
KeyOfIss_reach_NotThiefBinds NotThiefBinds
T
rm -rf "$META" "$META".*.log
echo "ok=$ok bad=$bad"
exit $bad
