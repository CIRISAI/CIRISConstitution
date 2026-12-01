#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q ALLDONE batch7.status 2>/dev/null; do sleep 5; done
./run.sh LineChurn LB3_s2b; echo "LB3_s2b done" >> batch8.status
echo ALLDONE >> batch8.status
