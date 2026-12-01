#!/bin/bash
cd "$(dirname "$0")"
JAR=/tmp/claude-1000/-home-emoore-CIRISConstitution/84ec37d1-af4d-4694-b659-fd912fbff316/scratchpad/opus/tools-bin/tla2tools.jar
run(){ java -Xmx3g -XX:+UseParallelGC -cp $JAR tlc2.TLC -workers 2 -deadlock -metadir /tmp/tlcmeta6-$2 -config $2.cfg $1.tla > $2.log 2>&1; rm -rf /tmp/tlcmeta6-$2
 echo "$2: $(grep -E 'Invariant .* violated|No error has been found|Error' $2.log | head -1) | $(grep -E 'distinct states found' $2.log | tail -1)" >> combo.status; }
for c in T1_dormant_noev T2_dormant_prophylactic T3_dormant_lateev T4_dormant_annul T5_bothrotated T6_active_first T7_active_annul T8_active_annul_noU T9_active_annulW T10_active_annulW_noU T11_passive_annul T12_passive_first T13_wit_recoverable T14_wit_recoverable_adaptive T15_wit_takeover_dormant; do run TK6 $c; done
for c in Z1_anch_failclosed Z1b_anch_failclosed_kill Z1c_anch_failclosed_fg Z2_anch_s20a_revival Z2b_anch_s20a_kill Z3_anch_s20b_withdraw Z3b_anch_s20a_withdraw Z4_reatt_s20a Z5_dormant_dies; do run Tomb $c; done
run KS6f E2b_A4_fixed
run KS6f E2c_A5_fixed
for c in G3_chain_n4q3R3_clean G1_chain_n4q3R3_e1_safety G2_chain_n4q3R3_e2_safety; do run Chain6 $c; done
run KS6f E4c_rev_n4q3R3_e1_safety
run KS6f E4d_rev_n4q3R3_e2_safety
echo ALLDONE >> combo.status
