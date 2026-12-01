#!/bin/bash
# usage: run.sh Spec cfg [workers]
cd "$(dirname "$0")"
/home/emoore/.local/bin/grace-sched run --owner CIRISKernel --kind "suite churn round 4: $2" --peak 3 --priority normal --   bash -c "java -Xmx3g -XX:+UseParallelGC -cp /tmp/claude-1000/-home-emoore-CIRISConstitution/84ec37d1-af4d-4694-b659-fd912fbff316/scratchpad/opus/tools-bin/tla2tools.jar tlc2.TLC -workers 2 -deadlock -metadir /tmp/tlcmeta-$2 -config $2.cfg $1.tla > $2.log 2>&1; rm -rf /tmp/tlcmeta-$2"
