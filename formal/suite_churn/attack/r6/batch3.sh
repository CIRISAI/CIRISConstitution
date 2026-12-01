#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q ALLDONE batch2.status 2>/dev/null; do sleep 20; done
run(){ ./run.sh $1 $2; echo "$2: $(grep -E 'Invariant .* violated|No error has been found|Error' $2.log | head -1) | $(grep -E 'distinct states found' $2.log | tail -1)" >> batch3.status; }
for c in Z1_anch_failclosed Z1b_anch_failclosed_kill Z1c_anch_failclosed_fg Z2_anch_s20a_revival Z2b_anch_s20a_kill Z3_anch_s20b_withdraw Z3b_anch_s20a_withdraw Z4_reatt_s20a Z5_dormant_dies; do run Tomb $c; done
echo ALLDONE >> batch3.status
