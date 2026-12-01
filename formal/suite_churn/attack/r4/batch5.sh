#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q ALLDONE batch4.status; do sleep 5; done
for c in K2_ok K2_single K2_single_b1 K2_public_nopop K2_public_pop K2_public_pop_nofork K2_end K2_dig1 K2_dig2 K2_dig2_both K2_maxbrk3; do
  ./run.sh KeyCommit2 $c; echo "$c done" >> batch5.status
done
echo ALLDONE >> batch5.status
