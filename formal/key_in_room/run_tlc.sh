#!/bin/bash
# Who a key is in a room, under TLC: one configuration that closes, and twelve twins that plant one departure each
# and must fail on the property it breaks. Needs Java and tla2tools.jar (v1.7.4, as the continuous build pins it).
#   bash formal/key_in_room/run_tlc.sh /path/to/tla2tools.jar [metadir]
# Prints one line per run and ok=N bad=M last; exits M.
JAR="$(realpath "${1:?tla2tools.jar}")"; META="${2:-${RUNNER_TEMP:-/tmp}/key-in-room-tlc}"
mkdir -p "$META"; META="$(realpath "$META")"
cd "$(dirname "$0")" || exit 1
ok=0; bad=0
tlc(){ java -Xmx2g -cp "$JAR" tlc2.TLC -workers 2 -metadir "$META/$1" -deadlock -config "$1.cfg" KeyInRoom.tla > "$META/$1.log" 2>&1; }
tlc KeyInRoom
if grep -q "No error has been found" "$META/KeyInRoom.log"; then ok=$((ok+1)); echo "closes: KeyInRoom ($(grep -o '[0-9]* distinct states found, 0 states left' "$META/KeyInRoom.log"))"
else bad=$((bad+1)); echo "XX does not close: KeyInRoom"; tail -20 "$META/KeyInRoom.log"; fi
while read -r c p; do
  tlc "$c"
  if grep -qE "(Invariant|Action property) $p is violated" "$META/$c.log"; then ok=$((ok+1)); echo "twin fails as it must: $c ($p)"
  else bad=$((bad+1)); echo "XX twin not caught: $c ($p)"; tail -20 "$META/$c.log"; fi
done <<'T'
KeyInRoom_list_voice Inv_MachineNoVoice
KeyInRoom_end_speaks Prop_EndGivesNoVoice
KeyInRoom_own_member Prop_MachineSeatMovesNoBase
KeyInRoom_leaves_for_lister Prop_MachineSeatMovesNoBase
KeyInRoom_owed_by_list Inv_NobodyElseOwed
KeyInRoom_owed_by_list_seat Inv_OwedBySeat
KeyInRoom_owed_after Inv_NothingAfterEnd
KeyInRoom_owed_after_end Prop_EndTakesItsOwn
KeyInRoom_unconsented Prop_UnconsentedChangesNothing
KeyInRoom_consent_by_list Prop_ListMovesNoSeat
KeyInRoom_person_leaves Prop_PersonLeavesMachineStays
KeyInRoom_set_unread Inv_FurtherKeyNoVoice
T
rm -rf "$META"
echo "ok=$ok bad=$bad"
exit $bad
