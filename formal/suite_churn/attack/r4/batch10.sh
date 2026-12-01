#!/bin/bash
cd "$(dirname "$0")"
while ! grep -q ALLDONE batch9.status 2>/dev/null; do sleep 5; done
for c in HV_n3_clean HV_n3_clean_takeover; do ./run.sh KeyStand3 $c; echo "$c done" >> batch10.status; done
echo ALLDONE >> batch10.status
