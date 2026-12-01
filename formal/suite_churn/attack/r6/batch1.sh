#!/bin/bash
cd "$(dirname "$0")"
run(){ ./run.sh $1 $2; echo "$2: $(grep -E 'Invariant .* violated|No error has been found|Error' $2.log | head -1) | $(grep -E 'distinct states found' $2.log | tail -1)" >> batch1.status; }
run KS6f E1_thief_newvoid_fixed
run KS6f E2_A4_replay_fixed
run KS6f E3_rev_n5q3R4_e1
run KS6f E3_rev_n5q3R4_e2
for c in F1_chain_n4q3R3_e1_na F2_chain_n4q3R3_e2_na F3_chain_n4q3R3_clean_na; do run Chain6 $c; done
echo ALLDONE >> batch1.status
