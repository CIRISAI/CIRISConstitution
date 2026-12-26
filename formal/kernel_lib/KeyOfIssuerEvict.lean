import KeyOfIssuer

/-
  formal/kernel_lib/KeyOfIssuerEvict.lean — the eviction arm of "a statement's key is a key of its
  issuer", at the current text

  `formal/vendor/kernel/KeyOfIssuer.lean` (vendored, pinned by hash, not edited) proves CC 2.6.1.7
  against the rc21 text. Its `Evicted W H d r` holds when a held eviction row names the occurrence
  and one of its voices is a key of the eviction row's own `iss`. The current text
  (constitution/part_2_the_grammar.md, CC 2.6.1.7 and step 8 of CC 2.6.1.8) says three things that
  rule does not:

    * "An occurrence is evicted only by an eviction that has concluded." (`Concluded`)
    * "It is also Invalid, `kid_not_of_iss`, where an occurrence of `iss` is evicted by a concluded
      eviction, the statement is after that eviction, and no later occurrence of `iss` is held."
      (`After`, read for every meaning of "after": an instant or the causal order)
    * the eviction is of an occurrence of `iss`: an eviction row of another identity evicts
      nothing (the vendored header: "not evicted by an eviction a key of its `iss` signs").

  The way by occurrence also "covers the statement's instant", which the vendored file lists as
  not modelled; `KeyOf'` carries it, over a statement with its instant (`StmtAt`).

  Proved: `Evicted'` implies `Evicted` (`evicted'_imp_evicted`), so every Valid of the rc21 rule
  whose occurrence covers the instant is Valid at the current text (`keyOf'_of_keyOf`); an
  eviction that has not concluded evicts nothing, and nothing before an eviction is evicted
  (`unconcluded_evicts_nothing`, `before_evicts_nothing`); and three worked worlds where the
  vendored verdict answers Invalid and the current rule gives the key (an eviction not concluded,
  a statement before the eviction, an eviction by another identity), and one where both rules
  answer that the key is not of its issuer (a concluded eviction before the statement).

  Compiles against the vendored module's olean: `lean -o KeyOfIssuer.olean KeyOfIssuer.lean` in
  formal/vendor/kernel, then this file with `LEAN_PATH` on that olean (formal/lean_axioms.sh with
  formal/vendor/kernel on its search path).

  Core Lean 4.14, no Mathlib, no `sorry`, no axioms beyond core.
-/

namespace KeyOfIssuer

/-- a statement with its instant -/
structure StmtAt where
  s : Stmt
  inst : Nat

/-- **THE CURRENT RULE.** The occurrence `r` is evicted for statement `st`: a held eviction row
    naming it, of the occurrence's own `iss`, voiced by a key of that `iss`, that has concluded,
    with the statement after it. `Concluded q` is the reader's conclusion of row `q`; `After q st`
    is "the statement is after that eviction". -/
def Evicted' (W : World) (H : List Item) (d : Nat) (Concluded : Nat → Prop)
    (After : Nat → StmtAt → Prop) (r : Nat) (st : StmtAt) : Prop :=
  ∃ q v, Item.stmt q v ∈ H ∧ (W.row q).kind = .ev ∧ (W.row q).tgt = some r ∧
    (W.row q).iss = (W.row r).iss ∧ KeyOfChain W H d v (W.row q).iss ∧ Concluded q ∧ After q st

/-- The four ways of CC 2.6.1.7 at the current text: the first three as in `KeyOf`; the
    occurrence not evicted under `Evicted'` and covering the statement's instant. -/
inductive KeyOf' (W : World) (d : Nat) (H : List Item) (Concluded : Nat → Prop)
    (After : Nat → StmtAt → Prop) (st : StmtAt) : Prop
  | genesis : st.s.kid = W.gen st.s.iss → KeyOf' W d H Concluded After st
  | rotation (r : Nat) : Held H r → (W.row r).kind = .keyRec → (W.row r).k = st.s.kid →
      (W.row r).iss = st.s.iss → Reaches W H st.s.iss d r → KeyOf' W d H Concluded After st
  | seat (b : Nat) : st.s.bun = some b → Placed H b → (W.bun b).seat st.s.iss = some st.s.kid →
      (∀ m, b < m → Placed H m → (W.bun m).seat st.s.iss = some st.s.kid) →
      KeyOf' W d H Concluded After st
  | occurrence (r : Nat) : Held H r → (W.row r).kind = .occ → (W.row r).k = st.s.kid →
      (W.row r).iss = st.s.iss → ¬ (W.machine st.s.kid = true ∧ W.person st.s.iss = true) →
      ¬ Evicted' W H d Concluded After r st → Covers (W.row r) st.inst →
      (∃ v, v ≠ st.s.kid ∧ Item.stmt r v ∈ H ∧ KeyOfChain W H d v st.s.iss) →
      Item.stmt r st.s.kid ∈ H → KeyOf' W d H Concluded After st

/-- every eviction the current rule counts, the rc21 rule counts -/
theorem evicted'_imp_evicted (W : World) (H : List Item) (d : Nat) (C : Nat → Prop)
    (A : Nat → StmtAt → Prop) (r : Nat) (st : StmtAt) (h : Evicted' W H d C A r st) :
    Evicted W H d r := by
  obtain ⟨q, v, h1, h2, h3, _, h5, _, _⟩ := h
  exact ⟨q, v, h1, h2, h3, h5⟩

/-- an eviction that has not concluded evicts nothing -/
theorem unconcluded_evicts_nothing (W : World) (H : List Item) (d : Nat) (C : Nat → Prop)
    (A : Nat → StmtAt → Prop) (r : Nat) (st : StmtAt) (hc : ∀ q, ¬ C q) :
    ¬ Evicted' W H d C A r st := by
  intro ⟨q, _, _, _, _, _, _, h, _⟩; exact hc q h

/-- a statement before every eviction is evicted by none -/
theorem before_evicts_nothing (W : World) (H : List Item) (d : Nat) (C : Nat → Prop)
    (A : Nat → StmtAt → Prop) (r : Nat) (st : StmtAt) (ha : ∀ q, ¬ A q st) :
    ¬ Evicted' W H d C A r st := by
  intro ⟨q, _, _, _, _, _, _, _, h⟩; exact ha q h

/-- every key of its issuer under the rc21 rule is one under the current rule, where the
    occurrence covers the statement's instant -/
theorem keyOf'_of_keyOf (W : World) (d : Nat) (H : List Item) (C : Nat → Prop)
    (A : Nat → StmtAt → Prop) (st : StmtAt) (h : KeyOf W d H st.s)
    (hcov : ∀ r, Held H r → (W.row r).kind = .occ → (W.row r).k = st.s.kid →
      (W.row r).iss = st.s.iss → Covers (W.row r) st.inst) :
    KeyOf' W d H C A st := by
  cases h with
  | genesis h => exact .genesis h
  | rotation r h1 h2 h3 h4 h5 => exact .rotation r h1 h2 h3 h4 h5
  | seat b h1 h2 h3 h4 => exact .seat b h1 h2 h3 h4
  | occurrence r h1 h2 h3 h4 h5 h6 h7 h8 =>
    exact .occurrence r h1 h2 h3 h4 h5 (fun he => h6 (evicted'_imp_evicted W H d C A r st he))
      (hcov r h1 h2 h3 h4) h7 h8

/-! ## The worked worlds

  Identity 0 has genesis key 0; identity 7 has genesis key 7. Row 1 is an occurrence of 0 binding
  key 5, covering instants 0 to 99. Row 2 is an eviction of row 1 by identity 0 at instant 10.
  Row 3 is an eviction of row 1 by identity 7. The statement is by key 5 under identity 0, naming
  no bundle. -/

def W1 : World where
  row := fun r => match r with
    | 0 => ⟨.keyRec, 0, 0, 0, 100, none⟩
    | 1 => ⟨.occ, 5, 0, 0, 100, none⟩
    | 2 => ⟨.ev, 0, 0, 10, 100, some 1⟩
    | 3 => ⟨.ev, 7, 7, 10, 100, some 1⟩
    | _ => ⟨.keyRec, 99, 99, 0, 1, none⟩
  gen := fun i => i
  machine := fun _ => false
  person := fun _ => true
  bun := fun _ => ⟨fun _ => none⟩

def s5 : Stmt := ⟨5, 0, none⟩

/-- the occurrence voiced by identity 0's genesis key and by key 5, and identity 0's eviction -/
def H1 : List Item := [.stmt 1 0, .stmt 1 5, .stmt 2 0]
/-- the occurrence, and identity 7's eviction -/
def H3 : List Item := [.stmt 1 0, .stmt 1 5, .stmt 3 7]

/-- "after", read by instant: the statement's instant is at or after the eviction's -/
def afterAt (q : Nat) (st : StmtAt) : Prop := (W1.row q).asserted ≤ st.inst

theorem occ_way (H : List Item) (C : Nat → Prop) (A : Nat → StmtAt → Prop) (t : Nat)
    (ht : t < 100) (h10 : Item.stmt 1 0 ∈ H) (h15 : Item.stmt 1 5 ∈ H)
    (hne : ¬ Evicted' W1 H 3 C A 1 ⟨s5, t⟩) : KeyOf' W1 3 H C A ⟨s5, t⟩ :=
  .occurrence 1 ⟨0, h10⟩ rfl rfl rfl (by simp [W1]) hne ⟨Nat.zero_le t, ht⟩
    ⟨0, by simp [s5], h10, Or.inl rfl⟩ h15

/-- **AN EVICTION NOT CONCLUDED.** The eviction has not concluded: the rc21 verdict
    answers Invalid, and the key is a key of its issuer at the current text -/
theorem unconcluded_rc21_invalid_current_keyOf :
    verdict W1 3 H1 s5 = .invalid ∧
      KeyOf' W1 3 H1 (fun q => q ≠ 2) afterAt ⟨s5, 50⟩ := by
  refine ⟨by decide, occ_way H1 _ _ 50 (by decide) (by simp [H1]) (by simp [H1]) ?_⟩
  intro ⟨q, v, hq, hk, _, _, _, hc, _⟩
  simp [H1] at hq
  rcases hq with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
  · exact absurd hk (by decide)
  · exact absurd hk (by decide)
  · exact hc rfl

/-- **A STATEMENT BEFORE THE EVICTION.** The eviction concluded at instant 10; a statement at
    instant 5: the rc21 verdict answers Invalid, the current rule gives the key -/
theorem before_rc21_invalid_current_keyOf :
    verdict W1 3 H1 s5 = .invalid ∧ KeyOf' W1 3 H1 (fun _ => True) afterAt ⟨s5, 5⟩ := by
  refine ⟨by decide, occ_way H1 _ _ 5 (by decide) (by simp [H1]) (by simp [H1]) ?_⟩
  intro ⟨q, v, hq, hk, _, _, _, _, ha⟩
  simp [H1] at hq
  rcases hq with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
  · exact absurd hk (by decide)
  · exact absurd hk (by decide)
  · exact absurd ha (by unfold afterAt; decide)

/-- **AN EVICTION BY ANOTHER IDENTITY.** Identity 7's eviction row names identity 0's occurrence,
    voiced by 7's genesis key: the rc21 rule counts it and answers Invalid; at the current text it
    evicts nothing -/
theorem other_identity_rc21_invalid_current_keyOf :
    Evicted W1 H3 3 1 ∧ verdict W1 3 H3 s5 = .invalid ∧
      KeyOf' W1 3 H3 (fun _ => True) (fun _ _ => True) ⟨s5, 50⟩ := by
  refine ⟨⟨3, 7, by simp [H3], rfl, rfl, Or.inl rfl⟩, by decide,
    occ_way H3 _ _ 50 (by decide) (by simp [H3]) (by simp [H3]) ?_⟩
  intro ⟨q, v, hq, hk, _, hi, _, _, _⟩
  simp [H3] at hq
  rcases hq with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
  · exact absurd hk (by decide)
  · exact absurd hk (by decide)
  · exact absurd hi (by decide)

/-- **A CONCLUDED EVICTION BEFORE THE STATEMENT.** The current rule answers as the text's step 8
    does: the key is not a key of its issuer -/
theorem concluded_before_not_keyOf' : ¬ KeyOf' W1 3 H1 (fun _ => True) afterAt ⟨s5, 50⟩ := by
  intro h
  cases h with
  | genesis h => exact absurd h (by decide)
  | rotation r hr hk _ _ _ =>
    obtain ⟨v, hv⟩ := hr
    simp [H1] at hv
    rcases hv with ⟨rfl, _⟩ | ⟨rfl, _⟩ | ⟨rfl, _⟩ <;> exact absurd hk (by decide)
  | seat b hb _ _ _ => exact absurd hb (by simp [s5])
  | occurrence r hr hk _ _ _ hne _ _ _ =>
    obtain ⟨v, hv⟩ := hr
    simp [H1] at hv
    have hev : Evicted' W1 H1 3 (fun _ => True) afterAt 1 ⟨s5, 50⟩ :=
      ⟨2, 0, by simp [H1], rfl, rfl, rfl, Or.inl rfl, trivial, by unfold afterAt; decide⟩
    rcases hv with ⟨rfl, _⟩ | ⟨rfl, _⟩ | ⟨rfl, _⟩
    · exact hne hev
    · exact hne hev
    · exact absurd hk (by decide)

end KeyOfIssuer

#print axioms KeyOfIssuer.evicted'_imp_evicted
#print axioms KeyOfIssuer.unconcluded_evicts_nothing
#print axioms KeyOfIssuer.before_evicts_nothing
#print axioms KeyOfIssuer.keyOf'_of_keyOf
#print axioms KeyOfIssuer.unconcluded_rc21_invalid_current_keyOf
#print axioms KeyOfIssuer.before_rc21_invalid_current_keyOf
#print axioms KeyOfIssuer.other_identity_rc21_invalid_current_keyOf
#print axioms KeyOfIssuer.concluded_before_not_keyOf'
