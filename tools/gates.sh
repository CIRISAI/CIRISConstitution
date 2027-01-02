#!/bin/bash
# The gate a commit passes: every regenerator, then every check, under one fail flag.
# A step fails when it exits non-zero or prints FAIL; its last lines are shown. Prints fail=N last
# and exits N. It regenerates the generated outputs in place and checks that the committed ietf/ draft is current.
# Scratch files go to $GATES_TMP (default /tmp/cc-gates); check_claims.out keeps the claims report.
#   bash tools/gates.sh
cd "$(git rev-parse --show-toplevel)"
S="${GATES_TMP:-/tmp/cc-gates}"; mkdir -p "$S"
fail=0
run(){ "$@" > "$S/gate.out" 2>&1; rc=$?; if [ $rc -ne 0 ] || grep -q "FAIL" "$S/gate.out"; then fail=1; echo "XX rc=$rc: $*"; tail -12 "$S/gate.out"; else echo "ok: $*"; fi; }
run python3 tools/build_cc_namespace.py
run python3 tools/cc_namespace_match.py --write-vectors
run python3 tools/build_cc_signed_object.py
run python3 tools/build_cc_signed_object_v2.py
run python3 tools/build_governance_policy.py
run python3 tools/check_policy_acts.py
run python3 tools/check_mesh_config_keys.py
run python3 tools/build_csd4_chain.py
run python3 tools/topology_to_cfg.py --all
run python3 tools/build_promise_status.py
run python3 build_pdf.py --write-toc-volumes
run python3 tools/build_family_model.py
run python3 tools/build_refusal_tokens.py
run python3 tools/build_ietf_draft.py --check
run python3 tools/check_claims.py
run python3 tools/claims_audit.py --self-test
run python3 tools/claims_audit.py
cp "$S/gate.out" "$S/check_claims.out"
run python3 tools/check_links.py
run python3 tools/check_stale_refs.py
# The checks CI's consistency job runs beside the ones above. The two companion-draft checks
# (tools/build_ietf_companion.py ... --check) stay in CI only. They rebuild a submitted draft, and once another
# author's draft it cites is revised, the text comparison fails where that reference entry crosses a page break.
run python3 tools/build_refusal_tokens.py --check
run python3 tools/build_refusal_tokens.py --self-test
run python3 tools/vendor_models.py --check
run python3 tools/check_ietf_suite.py
run python3 tools/check_scitt_names.py
run python3 tools/check_binary_manifest_vectors.py --self-test
run python3 tools/check_uri_vectors.py --self-test
run python3 -I formal/ceremony/check_trace.py genesis/humanity-accord-v1/package/trace.json
run python3 tools/family_text_coverage.py --check
run python3 tools/cc_namespace_match.py --self-test
run python3 tools/build_cc_signed_object.py --self-test
run python3 tools/build_governance_policy.py --self-test
run python3 tools/catalogue_coverage.py
run python3 tools/check_formal_counts.py
run python3 tools/recut_sections.py --evidence-rows --check
run python3 tools/check_formal_tables.py
run python3 tools/lean_statement_hash.py
run python3 tools/span_of.py --self-test
run python3 tools/check_lifecycle_coverage.py
run python3 tools/check_family_kinds.py --check
run python3 tools/build_family_model.py --check
run python3 tools/build_adopter_files.py --check
run python3 tools/cc_family_select.py --self-test
run python3 tools/cc_family_select.py --check
run python3 tools/guard_grammar.py
run python3 tools/change_grammar.py
run python3 tools/fold_grammar.py
run python3 tools/build_transitions.py --check
run python3 tools/build_reactions.py --check
run python3 tools/family_card.py --check
run python3 -I tools/mesh_story.py --check
run python3 -I tools/check_fold_order.py
run python3 tools/check_transition_roles.py
run python3 tools/check_signer_gate.py
run python3 tools/build_divergences.py --check
run python3 tools/check_divergences.py
run python3 formal/takedown/takedown_model.py --check
run python3 formal/deletion/deletion_model.py --check
run python3 formal/owner_binding/owner_binding_model.py --check
run python3 formal/key_plane/key_plane_model.py --check
run python3 tools/build_key_roles.py --check
run python3 formal/key_roles/key_roles_model.py --check
run python3 formal/guardianship/guardianship_model.py --check
run python3 formal/ranked_choice/ranked_choice_model.py --check
run python3 formal/set_item/set_item_model.py --check
run python3 -I formal/kernel_lib/kernel_lib_check.py --check
run python3 -I formal/causal_kernel/check.py --bound 5
run python3 -I formal/causal_kernel/check_cut.py
run python3 -I formal/causal_kernel/check_lock.py
run python3 -I formal/causal_kernel/check_attacks.py
run python3 -I formal/causal_kernel/check_roomkey.py
run python3 -I formal/leaf_vouch/check_leaf_vouch.py
run python3 -I formal/binding_carriage/check_binding_carriage.py
run python3 -I formal/join_audience/check_join_audience.py
run python3 -I formal/causal_kernel/kernel_path.py check_rosters
run python3 -I formal/causal_kernel/check_door.py
run python3 -I formal/causal_kernel/check_time.py
run python3 -I formal/causal_kernel/check_shapes.py
run python3 -I formal/causal_kernel/check_key_end.py
run python3 -I formal/causal_kernel/check_purge.py
run python3 -I formal/ceremony/check_ceremony.py
run python3 -I formal/admission/check_admission.py
run bash formal/causal_order/build.sh
run bash formal/audience_view/build.sh
run python3 -B tools/kx_check.py --check
run python3 -I formal/roster_fork/fork_check.py --check
run python3 -I formal/self_roster/heads.py --check
run python3 -I formal/persons_devices/persons_devices.py
run python3 -I formal/age_assurance/age_band.py
run python3 -I formal/ts_handover/ts_handover.py
run python3 -I formal/mls_commit/ended_leaf.py
run python3 formal/public_room/vouch_model.py --check
run python3 -I formal/public_room/flood_model.py --check
run python3 -I formal/public_room/canonical_flood.py --check
run python3 -I formal/family_recovery/family_recovery.py --check
run python3 -I formal/report_fallback/report_fallback.py --check
run python3 -I formal/moderator_election/election_rows.py --check
run python3 -I tools/check_lock_reach.py
run python3 tools/ui_closure.py --check
run python3 tools/check_termination.py
run python3 tools/kernel_closure.py --check
run python3 tools/kernel_requirements.py --check
run python3 tools/family_need.py --check
run python3 -I formal/transport_tiers/frame_ab.py --check
run python3 tools/check_compliance_wire_forms.py
run python3 tools/check_rule_entries.py
run python3 tools/check_restatements.py
run python3 tools/check_text_lints.py
run python3 tools/check_ui_primitives.py
run python3 tools/check_csd_cards.py
run python3 tools/check_csd_cards.py --self-test
run python3 -I formal/screen/check_screen.py
run python3 tools/check_gate_in_ci.py --self-test
run python3 tools/check_gate_in_ci.py
echo "fail=$fail"
exit $fail
