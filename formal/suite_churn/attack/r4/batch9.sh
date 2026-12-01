#!/bin/bash
cd "$(dirname "$0")"
for c in RC_n3_w1e1_backdate RC_n5q3_w1e2_backdate RC_n5q3_w1e2_kept RC_n3_e2 RC_n3_e2_backdate ND_n3_e1 ND_n5q3_w1e1 ND_n5q3_e2 LATE_n3 NA_n5q3_w2 NA_n3_w1e1_rc; do
  ./run.sh KeyStand2 $c; echo "$c done $(date +%T)" >> batch9.status
done
echo ALLDONE >> batch9.status
