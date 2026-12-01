#!/bin/bash
cd "$(dirname "$0")"
for c in NDNA_n3_e1 NDNA_n5q3_e1 NDNA_n5q3_e1_delivered NDNA_n5q4_e1; do ./run.sh KeyStand2 $c; echo "$c done" >> batch11.status; done
echo ALLDONE >> batch11.status
