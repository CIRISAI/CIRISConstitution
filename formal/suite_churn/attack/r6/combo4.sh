#!/bin/bash
cd "$(dirname "$0")"
JAR=/tmp/claude-1000/-home-emoore-CIRISConstitution/84ec37d1-af4d-4694-b659-fd912fbff316/scratchpad/opus/tools-bin/tla2tools.jar
run(){ timeout 300 java -Xmx3g -XX:+UseParallelGC -cp $JAR tlc2.TLC -workers 2 -deadlock -metadir /tmp/tlcmeta6-$2 -config $2.cfg $1.tla > $2.log 2>&1; rm -rf /tmp/tlcmeta6-$2
 echo "$2: $(grep -E 'Invariant .* violated|No error has been found|Error' $2.log | head -1) | $(grep -E 'distinct states found' $2.log | tail -1)" >> combo4.status; }
for c in T16_active_annul_recovery T17_active_first_recovery; do run TK6 $c; done
echo ALLDONE >> combo4.status
