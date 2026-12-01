#!/bin/bash
cd "$(dirname "$0")"
for c in A1_forgedvoid_kept A2_rev_whatever A3_rev_precedes A6_rev_precedes_nonatomic B1_R3_n5q3_e1 B2_R4_n5q3_e1 B3_R4_n5q3_e2 B4_R4_n5q3_e2_live B5_R5_n5q3_e2 B6_Q4_n5_e1 B7_Q4_n5_e1_w1live B8_wait_n5q3 A4_new_all_w1 A5_new_all_w1e1_safe; do
  ./run.sh KS6 $c; echo "$c: $(grep -E 'Invariant .* violated|No error has been found' $c.log | head -1) | $(grep -E 'distinct states found' $c.log | tail -1)" >> batch1.status
done
echo ALLDONE >> batch1.status
