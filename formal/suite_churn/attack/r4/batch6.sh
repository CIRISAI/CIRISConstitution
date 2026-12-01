#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q ALLDONE batch5.status 2>/dev/null; do sleep 5; done
for c in RC_n3_w1e1_backdate RC_n5q3_w1e2_backdate RC_n3_w1e1 RC_n3_w1e1_nodeliver RC_n5q3_w1e1 RC_n5q3_w1e2_both RC_n5q3_w2e1_safe RC_n5q3_w2e1_kept RC_n5q3_w2e1_nodeliver RC_n3_thief RC_n4q2_w2 RC_n3_allrows_w1e1 RC_n5q3_void_w1; do
  ./run.sh KeyStand2 $c; echo "$c done" >> batch6.status
done
echo ALLDONE >> batch6.status
