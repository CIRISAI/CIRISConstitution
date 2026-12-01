#!/bin/bash
cd "$(dirname "$0")"
for c in CF_n3_w1e1 CF_n3_w1e1_nodeliver CF_n5q3_w1e1 CF_n5q3_w1e2_kept CF_n5q3_w1e2_safe CF_n5q3_w2e1_safe CF_n5q3_w2e1_nodeliver CF_n4q2_w2 CF_n4q2_w2_safe CF_n4q3_w1 CF_n3_thief CF_n5q3_nonatomic_w1e1 CF_n5q3_nonatomic CF_n5q3_allrows_w1 CF_n3_allrows_w1e1; do
  ./run.sh KeyStand $c; echo "$c done $(date +%T)" >> batch1.status
done
echo ALLDONE >> batch1.status
