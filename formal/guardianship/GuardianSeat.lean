/-
  formal/guardianship/GuardianSeat.lean — no one is made a guardian or a steward by someone else's
  signature alone

  VISION.md:55: "No one can be made a member, a moderator, a guardian or a steward by someone
  else's signature alone." Membership is `RosterHead.member_by_own_act` and the moderator's seat
  `Seat.no_acceptance_no_seat` (formal/causal_order). This file states the Covenant's three rules
  that make a guardian or a steward and proves each needs a row the holder signs.

  The rules, as the text states them:

  * The steward of a `node` or `agent` key, its owner (CC 3.2 "Who owns a key"): the row is a
    `delegates_to(owner → K)` with `delegation_purpose: owner_binding`; "Who signs it: the owner:
    `attesting_key_id` is the owner's key, and the signature is the claim of ownership"; "An owner
    MUST be an adult ... A binding whose owner a row on record places in a minor band counts for
    nothing"; "an owner-binding counts toward ownership only when the node's own key cosigned it,
    or the node's genesis record carries it" (The first binding); a binding withdrawn by its
    signer is not live (CC 2.4.1.1).
  * The guardian of a minor (CC 3.2 `admit_user_steward_binding`): `delegation_purpose ==
    owner_binding`, `T` a `user` in the `minor` band, `S` a `user` in the `adult` band, and
    "require S == delegates_to.attesting_key_id // steward signed it = agreement-to-stewardship".
  * The steward of an adult under incapacity (CC 3.4.12 `admit_adult_incapacity_binding` and "The
    adjudicated basis"): `T` and `S` adult `user`s; a petitioner and a ward's-champion named in the
    row, the champion distinct from `S`, the assessor and the petitioner; a live
    `capacity_assurance:*:incapacitated` row about `T` whose signer is not `S`, not the
    petitioner, and not `T` ("The subject MUST NOT sign it, and the proposed steward MUST NOT sign
    it"); `binding_legitimacy_source == court_order`, where "The order is attested by the people it
    binds, under their own keys, as CC 3.2 requires for a minor: the steward it names and the
    ward's-champion." The predicate as written has no `S == attesting_key_id` leg; this model
    states it without one.

  The legs that only narrow further (identity types beyond `user`, `not itself steward-bound`,
  scope, `valid_until`, the reversible-cause companion, the single-owner count) are left out:
  each only removes seats, so every theorem below holds with them added.

  A signer is read as the identity whose roster seats its key: "Any live key of the owner's roster
  signs as the owner" (CC 3.3.6.4).

  Core Lean 4.14, no Mathlib, no `sorry`, no axioms beyond core.
-/

namespace GuardianSeat

abbrev Key := Nat
abbrev RowId := Nat

inductive Role | user | node | agent
  deriving DecidableEq, Repr

inductive Band | minor | adult | none
  deriving DecidableEq, Repr

inductive Body
  /-- `delegates_to(S → T)`: `owner` is `delegation_purpose: owner_binding`, `incap` the
      incapacity basis, `petitioner` and `champion` the keys an incapacity row names -/
  | bind (S T : Key) (owner incap : Bool) (petitioner champion : Key)
  /-- a further statement over binding `r`'s payload: the owned key's cosignature -/
  | cosign (r : RowId)
  /-- an attestation of the court's order the incapacity binding `r` rests on -/
  | attestOrder (r : RowId)
  /-- a `capacity_assurance:*:incapacitated` row about a key -/
  | incapacitated (T : Key)
  /-- a `withdraws` naming row `r` -/
  | withdraws (r : RowId)
  deriving DecidableEq, Repr

structure Row where
  id : RowId
  signer : Key
  body : Body
  deriving DecidableEq, Repr

structure World where
  rows : List Row
  role : Key → Role
  band : Key → Band
  /-- the bindings a node's genesis record carries -/
  genesis : Key → List RowId

/-- withdrawn by its own signer (CC 2.4.1.1) -/
def withdrawn (w : World) (r : Row) : Bool :=
  w.rows.any (fun x => x.signer == r.signer && x.body == .withdraws r.id)

/-- CC 3.2 "Who owns a key": `r` is a counted owner-binding making `S` the steward of `T` -/
def ownerCounts (w : World) (r : Row) (S T : Key) : Bool :=
  match r.body with
  | .bind S' T' owner _ _ _ =>
      S' == S && T' == T && owner && (w.role T == .node || w.role T == .agent) &&
      w.role S == .user && w.band S != .minor && r.signer == S &&
      (w.rows.any (fun c => c.signer == T && c.body == .cosign r.id) || (w.genesis T).contains r.id) &&
      !withdrawn w r
  | _ => false

/-- CC 3.2 `admit_user_steward_binding`: `r` makes `S` the guardian of the minor `T` -/
def guardianCounts (w : World) (r : Row) (S T : Key) : Bool :=
  match r.body with
  | .bind S' T' owner incap _ _ =>
      S' == S && T' == T && owner && !incap && w.role T == .user && w.band T == .minor &&
      w.role S == .user && w.band S == .adult && r.signer == S && !withdrawn w r
  | _ => false

/-- CC 3.4.12 `admit_adult_incapacity_binding` with the adjudicated basis: `r` makes `S` the
    steward of the adult `T`. No leg tests `r`'s signer, as in the text. -/
def incapCounts (w : World) (r : Row) (S T : Key) : Bool :=
  match r.body with
  | .bind S' T' _ incap P C =>
      S' == S && T' == T && incap && w.role T == .user && w.band T == .adult &&
      w.role S == .user && w.band S == .adult && C != S && C != P &&
      w.rows.any (fun a => a.body == .incapacitated T && a.signer != S && a.signer != P &&
        a.signer != T && a.signer != C) &&
      w.rows.any (fun a => a.signer == S && a.body == .attestOrder r.id) &&
      w.rows.any (fun a => a.signer == C && a.body == .attestOrder r.id) &&
      !withdrawn w r
  | _ => false

def stewardOf (w : World) (T S : Key) : Bool := w.rows.any (fun r => ownerCounts w r S T)
def guardianOf (w : World) (T S : Key) : Bool := w.rows.any (fun r => guardianCounts w r S T)
def incapStewardOf (w : World) (T S : Key) : Bool := w.rows.any (fun r => incapCounts w r S T)

/-! ## The binding row is the holder's own: owner and guardian -/

theorem ownerCounts_signer (w : World) (r : Row) (S T : Key) (h : ownerCounts w r S T = true) :
    r.signer = S ∧ ∃ o i P C, r.body = .bind S T o i P C := by
  unfold ownerCounts at h
  cases hb : r.body with
  | bind S' T' o i P C =>
    rw [hb] at h
    simp only [Bool.and_eq_true, beq_iff_eq, and_assoc] at h
    obtain ⟨hS, hT, _, _, _, _, hsig, _⟩ := h
    exact ⟨hsig, o, i, P, C, by rw [hS, hT]⟩
  | cosign _ => rw [hb] at h; simp at h
  | attestOrder _ => rw [hb] at h; simp at h
  | incapacitated _ => rw [hb] at h; simp at h
  | withdraws _ => rw [hb] at h; simp at h

theorem guardianCounts_signer (w : World) (r : Row) (S T : Key) (h : guardianCounts w r S T = true) :
    r.signer = S ∧ ∃ o i P C, r.body = .bind S T o i P C := by
  unfold guardianCounts at h
  cases hb : r.body with
  | bind S' T' o i P C =>
    rw [hb] at h
    simp only [Bool.and_eq_true, beq_iff_eq, and_assoc] at h
    obtain ⟨hS, hT, _, _, _, _, _, _, hsig, _⟩ := h
    exact ⟨hsig, o, i, P, C, by rw [hS, hT]⟩
  | cosign _ => rw [hb] at h; simp at h
  | attestOrder _ => rw [hb] at h; simp at h
  | incapacitated _ => rw [hb] at h; simp at h
  | withdraws _ => rw [hb] at h; simp at h

/-- **THE STEWARD OF A NODE OR AN AGENT** is seated only by a binding row the steward signed -/
theorem steward_needs_own_row (w : World) (T S : Key) (h : stewardOf w T S = true) :
    ∃ r ∈ w.rows, r.signer = S ∧ ∃ o i P C, r.body = .bind S T o i P C := by
  obtain ⟨r, hr, hc⟩ := List.any_eq_true.mp h
  exact ⟨r, hr, ownerCounts_signer w r S T hc⟩

/-- **THE GUARDIAN OF A MINOR** is seated only by a binding row the guardian signed -/
theorem guardian_needs_own_row (w : World) (T S : Key) (h : guardianOf w T S = true) :
    ∃ r ∈ w.rows, r.signer = S ∧ ∃ o i P C, r.body = .bind S T o i P C := by
  obtain ⟨r, hr, hc⟩ := List.any_eq_true.mp h
  exact ⟨r, hr, guardianCounts_signer w r S T hc⟩

/-- a binding row naming `S` and signed by anyone else counts for nothing, as an owner-binding or
    as a guardianship -/
theorem others_binding_counts_nothing (w : World) (r : Row) (S T : Key) (hne : r.signer ≠ S) :
    ownerCounts w r S T = false ∧ guardianCounts w r S T = false := by
  constructor
  · cases h : ownerCounts w r S T
    · rfl
    · exact absurd (ownerCounts_signer w r S T h).1 hne
  · cases h : guardianCounts w r S T
    · rfl
    · exact absurd (guardianCounts_signer w r S T h).1 hne

/-! ## The incapacity steward: the own act is the steward's attestation of the order -/

theorem incapCounts_attest (w : World) (r : Row) (S T : Key) (h : incapCounts w r S T = true) :
    ∃ a ∈ w.rows, a.signer = S ∧ a.body = .attestOrder r.id := by
  unfold incapCounts at h
  cases hb : r.body with
  | bind S' T' o i P C =>
    rw [hb] at h
    simp only [Bool.and_eq_true, and_assoc] at h
    obtain ⟨_, _, _, _, _, _, _, _, _, _, hatt, _⟩ := h
    obtain ⟨a, ha, hp⟩ := List.any_eq_true.mp hatt
    simp only [Bool.and_eq_true, beq_iff_eq] at hp
    exact ⟨a, ha, hp.1, hp.2⟩
  | cosign _ => rw [hb] at h; simp at h
  | attestOrder _ => rw [hb] at h; simp at h
  | incapacitated _ => rw [hb] at h; simp at h
  | withdraws _ => rw [hb] at h; simp at h

/-- **THE STEWARD OF AN ADULT UNDER INCAPACITY** is seated only with the steward's own
    attestation of the court's order the binding rests on -/
theorem incap_steward_needs_own_row (w : World) (T S : Key) (h : incapStewardOf w T S = true) :
    ∃ r ∈ w.rows, ∃ a ∈ w.rows, a.signer = S ∧ a.body = .attestOrder r.id ∧
      ∃ o i P C, r.body = .bind S T o i P C := by
  obtain ⟨r, hr, hc⟩ := List.any_eq_true.mp h
  obtain ⟨a, ha, hs, hab⟩ := incapCounts_attest w r S T hc
  refine ⟨r, hr, a, ha, hs, hab, ?_⟩
  unfold incapCounts at hc
  cases hb : r.body with
  | bind S' T' o i P C =>
    rw [hb] at hc
    simp only [Bool.and_eq_true, beq_iff_eq, and_assoc] at hc
    exact ⟨o, i, P, C, by rw [hc.1, hc.2.1]⟩
  | cosign _ => rw [hb] at hc; simp at hc
  | attestOrder _ => rw [hb] at hc; simp at hc
  | incapacitated _ => rw [hb] at hc; simp at hc
  | withdraws _ => rw [hb] at hc; simp at hc

/-! ## The claim: no guardian and no steward by someone else's signature alone -/

/-- **NO ONE IS MADE A GUARDIAN OR A STEWARD BY SOMEONE ELSE'S SIGNATURE ALONE.** Every seat of
    the three rules rests on a row its holder signed. -/
theorem seat_needs_own_row (w : World) (T S : Key)
    (h : stewardOf w T S = true ∨ guardianOf w T S = true ∨ incapStewardOf w T S = true) :
    ∃ r ∈ w.rows, r.signer = S := by
  rcases h with h | h | h
  · obtain ⟨r, hr, hs, _⟩ := steward_needs_own_row w T S h; exact ⟨r, hr, hs⟩
  · obtain ⟨r, hr, hs, _⟩ := guardian_needs_own_row w T S h; exact ⟨r, hr, hs⟩
  · obtain ⟨_, _, a, ha, hs, _⟩ := incap_steward_needs_own_row w T S h; exact ⟨a, ha, hs⟩

/-- rows by keys other than `S`, in any number, of any kind, make `S` no guardian and no steward
    of anyone -/
theorem no_seat_by_others_alone (w : World) (S : Key) (hno : ∀ r ∈ w.rows, r.signer ≠ S)
    (T : Key) :
    stewardOf w T S = false ∧ guardianOf w T S = false ∧ incapStewardOf w T S = false := by
  refine ⟨?_, ?_, ?_⟩
  · cases h : stewardOf w T S
    · rfl
    · obtain ⟨r, hr, hs⟩ := seat_needs_own_row w T S (Or.inl h); exact absurd hs (hno r hr)
  · cases h : guardianOf w T S
    · rfl
    · obtain ⟨r, hr, hs⟩ := seat_needs_own_row w T S (Or.inr (Or.inl h)); exact absurd hs (hno r hr)
  · cases h : incapStewardOf w T S
    · rfl
    · obtain ⟨r, hr, hs⟩ := seat_needs_own_row w T S (Or.inr (Or.inr h)); exact absurd hs (hno r hr)

/-! ## The worked world: the incapacity binding row signed by the petitioner

  Key 1 the steward, 2 the ward, 3 the petitioner, 4 the ward's-champion, 5 the assessor. The
  binding row is signed by the petitioner; the order is attested by the steward and the champion.
  The incapacity predicate as written admits it: the steward is seated by the steward's own
  attestation of the order, and the binding row need not be the steward's. Without the steward's
  attestation the same rows seat no one. -/

def bindingByPetitioner : Row := ⟨1, 3, .bind 1 2 false true 3 4⟩
def incapWorld : World :=
  ⟨[bindingByPetitioner, ⟨2, 5, .incapacitated 2⟩, ⟨3, 1, .attestOrder 1⟩, ⟨4, 4, .attestOrder 1⟩],
   fun _ => .user, fun _ => .adult, fun _ => []⟩
def incapWorldNoSteward : World :=
  ⟨[bindingByPetitioner, ⟨2, 5, .incapacitated 2⟩, ⟨4, 4, .attestOrder 1⟩],
   fun _ => .user, fun _ => .adult, fun _ => []⟩

theorem incap_binding_row_by_petitioner :
    incapStewardOf incapWorld 2 1 = true ∧ bindingByPetitioner.signer ≠ 1 := by decide

theorem incap_without_steward_attestation : incapStewardOf incapWorldNoSteward 2 1 = false := by
  decide

/-- the same binding row read as a guardianship or an owner-binding counts for nothing: its
    signer is not the steward it names -/
theorem petitioner_row_no_guardian :
    guardianCounts incapWorld bindingByPetitioner 1 2 = false ∧
      ownerCounts incapWorld bindingByPetitioner 1 2 = false :=
  others_binding_counts_nothing incapWorld bindingByPetitioner 1 2 (by decide)

end GuardianSeat

#print axioms GuardianSeat.ownerCounts_signer
#print axioms GuardianSeat.guardianCounts_signer
#print axioms GuardianSeat.steward_needs_own_row
#print axioms GuardianSeat.guardian_needs_own_row
#print axioms GuardianSeat.others_binding_counts_nothing
#print axioms GuardianSeat.incapCounts_attest
#print axioms GuardianSeat.incap_steward_needs_own_row
#print axioms GuardianSeat.seat_needs_own_row
#print axioms GuardianSeat.no_seat_by_others_alone
#print axioms GuardianSeat.incap_binding_row_by_petitioner
#print axioms GuardianSeat.incap_without_steward_attestation
#print axioms GuardianSeat.petitioner_row_no_guardian
