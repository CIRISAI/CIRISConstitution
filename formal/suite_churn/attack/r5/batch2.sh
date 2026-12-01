#!/bin/bash
cd "$(dirname "$0")"
for c in C5_chain_voidkills C2_chain_w1 C4_chain_e1_nodeliver_check C3_chain_w1e1_safe; do
  ./run.sh Chain $c; echo "$c: $(grep -E 'Invariant .* violated|No error has been found|Error' $c.log | head -1) | $(grep -E 'distinct states found' $c.log | tail -1)" >> batch2.status
done
echo ALLDONE >> batch2.status
