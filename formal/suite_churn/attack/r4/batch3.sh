#!/bin/bash
cd "$(dirname "$0")"
for c in LB3_w_mixed LB3_noeo LB3_s1 LB3_s1_noreceipt LB3_s2; do
  ./run.sh LineChurn $c; echo "$c done $(date +%T)" >> batch3.status
done
echo ALLDONE >> batch3.status
