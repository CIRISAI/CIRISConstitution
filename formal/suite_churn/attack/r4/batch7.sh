#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q ALLDONE batch6.status 2>/dev/null; do sleep 5; done
./run.sh LineChurn LB3_coerce1; echo "LB3_coerce1 done" >> batch7.status

