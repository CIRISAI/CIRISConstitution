#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q ALLDONE batch1.status; do sleep 15; done
run(){ ./run.sh $1 $2; echo "$2: $(grep -E 'Invariant .* violated|No error has been found|Error' $2.log | head -1) | $(grep -E 'distinct states found' $2.log | tail -1)" >> batch1c.status; }
for c in E4a_rev_n4q3R4_e1 E4e_rev_n4q3R3_e0 E4c_rev_n4q3R3_e1_safety E4d_rev_n4q3R3_e2_safety; do run KS6f $c; done
echo ALLDONE >> batch1c.status
