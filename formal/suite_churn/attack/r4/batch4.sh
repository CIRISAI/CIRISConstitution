#!/bin/bash
cd "$(dirname "$0")"
./run.sh KeyStand CF_n3_allrows_w1e1; echo "CF_n3_allrows_w1e1 done" >> batch4.status
./run.sh KeyStand CF_n5q3_void_w1; echo "CF_n5q3_void_w1 done" >> batch4.status
./batch2.sh; ./batch3.sh
echo ALLDONE >> batch4.status
