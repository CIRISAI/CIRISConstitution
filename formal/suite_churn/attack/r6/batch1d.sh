#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q ALLDONE batch1c.status; do sleep 15; done
run(){ ./run.sh $1 $2; echo "$2: $(grep -E 'Invariant .* violated|No error has been found|Error' $2.log | head -1) | $(grep -E 'distinct states found' $2.log | tail -1)" >> batch1d.status; }
for c in G3_chain_n4q3R3_clean G1_chain_n4q3R3_e1_safety G2_chain_n4q3R3_e2_safety G4_chain_n4q3R4_e1_na; do run Chain6 $c; done
echo ALLDONE >> batch1d.status
