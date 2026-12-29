#!/usr/bin/env bash
# Run every configuration of formal/trust_root and check each verdict against its expectation:
# the closing configurations close, each planted fault is caught by the invariant named beside it,
# and every reachability witness in TrustRootWitness.tla is reached under the configuration named
# beside it.
# Usage: TLA2TOOLS=/path/to/tla2tools.jar ./run.sh   (exit 1 on any mismatch)
# Options: ONLY="name name" runs those configurations only; NOWIT=1 skips the witnesses and
# NOCFG=1 the configurations;
# LOGDIR=dir keeps each configuration's TLC output; TLC_XMX and TLC_WORKERS size the JVM.
set -u
cd "$(dirname "$0")"
J="${TLA2TOOLS:-tla2tools.jar}"
META="$(mktemp -d)"
TLC=(java -Xmx"${TLC_XMX:-3g}" -XX:+UseParallelGC -cp "$J" tlc2.TLC -workers "${TLC_WORKERS:-auto}" -deadlock)
fail=0
# config : expectation ("ok" = closes; otherwise the invariant or property TLC must report)
expect=(
  "named:ok" "revoked:ok" "anchored:ok" "deep:ok" "lined:ok"
  "plant_seat_counts:Inv_i"
  "plant_aging_detaches:Prop_T4"
  "plant_revocation_reaches_behind:Inv_iii"
  "plant_fresh_by_clock:Prop_iv"
  "plant_attach_under_quorum:Prop_iv"
  "plant_halt_folds:Inv_v"
  "plant_end_by_instant:Inv_EndNoInstant"
  "plant_first_seen_wins:Inv_vii"
  "plant_equivocation_freezes:Inv_vii"
  "plant_unmade_head_stays:Inv_viii"
  "plant_bound_unmakes_first:Inv_FirstBundleStands"
  "plant_founder_margin:Inv_T7"
  "plant_own_charter:Prop_PredecessorSet"
  "plant_later_needs_receipt:Inv_InForceByCount"
  "plant_receipt_picks_tip:Inv_ReceiptsMoveNoHead"
  "plant_behind_line_moves:Inv_AckClosesBehind"
  "plant_self_fork_stands:Inv_SelfForkVoid"
  "plant_tie_voids:Inv_InForceByCount"
  "plant_double_signer_counts:Inv_OneSay"
  "plant_unnamed_receipts_count:Inv_NoServicesNoReceipt"
  "plant_revoked_in_base:Inv_R1_LiveBase"
  "plant_foreign_shrinks_base:Inv_R2_OwnRow"
  "plant_one_voice_concludes:Inv_WornDown"
)
# witness : the closing configuration it is reached under
witness=(
  "Wit_Rooted:named" "Wit_Stalled:named" "Wit_RecoveredRooted:named" "Wit_Adopted:named"
  "Wit_AdoptedUnreceipted:named" "Wit_FellBack:named" "Wit_SignerRevoked:named"
  "Wit_EquivocationFolded:named" "Wit_ForkAttemptFolded:named" "Wit_TipsRecovered:named"
  "Wit_StaleStillRooted:named" "Wit_StalledAtEdge:named"
  "Wit_UnreceiptedStillRooted:revoked" "Wit_Rooted:revoked"
  "Wit_Rooted:anchored" "Wit_Stalled:anchored" "Wit_TipsFold:anchored"
  "Wit_ReceiptsHeldUnnamed:anchored" "Wit_ThirdVersion:anchored"
  "Wit_ThirdVersion:deep" "Wit_RecoveredRooted:deep"
  "Wit_BehindVoid:lined" "Wit_SiblingBesideLater:lined" "Wit_BehindThenTip:lined"
  "Wit_LineSparesRecovery:lined"
  "Wit_SelfForkVoid:anchored" "Wit_SelfForkTie:anchored"
  "Wit_RecoveryNoSay:named" "Wit_NoSayBothOut:named" "Wit_BoundFreesRecovery:named"
  "Wit_WornDownHeld:named" "Wit_ForeignVoiceCounts:named" "Wit_RecoveredFromUnbounded:named"
)
cfg_of() { [ "$1" = named ] && echo TrustRootVerdict.cfg || echo "TrustRootVerdict_$1.cfg"; }
for e in "${expect[@]}"; do
  c="${e%%:*}"; want="${e#*:}"
  [ -n "${NOCFG:-}" ] && continue
  if [ -n "${ONLY:-}" ] && ! echo " $ONLY " | grep -q " $c "; then continue; fi
  out="$("${TLC[@]}" -metadir "$META/$c" -config "$(cfg_of "$c")" TrustRootVerdict.tla 2>&1)"
  if [ "$want" = ok ]; then
    echo "$out" | grep -q 'No error has been found' && r=PASS || r=FAIL
  else
    # a property over constants alone (the named count cases) is reported as "equal to FALSE"
    echo "$out" | grep -qE "(Invariant|Action property) $want is violated|The invariant of $want is equal to FALSE" && r=PASS || r=FAIL
  fi
  [ -n "${LOGDIR:-}" ] && echo "$out" > "$LOGDIR/$c.log"
  [ $r = FAIL ] && { fail=1; echo "$out" | tail -25; }
  echo "$r  $c  (expected: $want; $(echo "$out" | grep -oE '[0-9]+ distinct states found' | tail -1); depth $(echo "$out" | grep -oE 'search is [0-9]+' | grep -oE '[0-9]+' | tail -1); $(echo "$out" | grep -oE 'Finished in [0-9a-z ]+s' | tail -1))"
done
if [ -z "${NOWIT:-}" ]; then
  for e in "${witness[@]}"; do
    w="${e%%:*}"; c="${e#*:}"
    if [ -n "${ONLY:-}" ] && ! echo " $ONLY " | grep -q " $c "; then continue; fi
    sed -e '/^INVARIANTS/,$d' -e '/^SYMMETRY/d' "$(cfg_of "$c")" > "$META/wit.cfg"
    echo "INVARIANT $w" >> "$META/wit.cfg"
    out="$("${TLC[@]}" -metadir "$META/wit_${w}_$c" -config "$META/wit.cfg" TrustRootWitness.tla 2>&1)"
    echo "$out" | grep -q "Invariant $w is violated" && r=PASS || { r=FAIL; fail=1; echo "$out" | tail -8; }
    echo "$r  witness $w reached under $c"
  done
fi
rm -rf "$META"
exit $fail
