#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q ALLDONE batch1d.status; do sleep 20; done
run(){ ./run.sh $1 $2; echo "$2: $(grep -E 'Invariant .* violated|No error has been found|Error' $2.log | head -1) | $(grep -E 'distinct states found' $2.log | tail -1)" >> batch2.status; }
for c in T1_dormant_noev T2_dormant_prophylactic T3_dormant_lateev T4_dormant_annul T5_bothrotated T6_active_first T7_active_annul T8_active_annul_noU T9_active_annulW T10_active_annulW_noU T11_passive_annul T12_passive_first T13_wit_recoverable T14_wit_recoverable_adaptive T15_wit_takeover_dormant; do run TK6 $c; done
run KS6f E2b_A4_fixed
run KS6f E2c_A5_fixed
echo ALLDONE >> batch2.status
