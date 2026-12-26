import TipsFold

/-
  formal/kernel_lib/TipsFoldBounds.lean — the fold at tips: least set, monotone, stops

  `formal/vendor/kernel/TipsFold.lean` (vendored, pinned by hash, not edited) states the fold of CC
  2.7.8 as passes from the common keys and proves seven bounds. This file proves what those seven do
  not:

    * `pass_mono`, `pass_mono_rule`: a later pass holds every key an earlier one holds, and the fold
      grows with the common keys, the candidates and the admission rule.
    * `pass_least`: where an admission stays met when more keys are in (a monotone count), every pass
      lies inside every set that holds the common keys and every candidate it admits.
    * `pass_stops`: where an admission reads only which keys are in and the candidates are among a
      finite list of keys, the fold stops by the pass numbered the list's length and is the same at
      every later pass; `fold_least_fixpoint`: with a monotone count it is then the least set that
      holds the common keys and every candidate it admits.
    * `pass_not_least_without_mono`, `no_least_closed_set`: without a monotone count the passes leave
      that set, and there may be no least such set at all. The text counts an addition "on the voices
      of members the fold seats, over the members of its heads that the fold seats": the voices and
      the count's base both grow with the fold, so a count by fraction need not stay met.
    * `out_never_in_lines`: `out_never_in` takes as hypotheses that no common key and no candidate is
      out; over tips' lines, with out, common and candidate defined as the text defines them, both
      hold and every key the fold seats is not out, with no hypothesis.
    * `refused_key_no_voice'`: where an admission is a count over the vouches of the keys in, the
      vouches of a key the fold never seats change no pass: the forged line's key is a voice for
      nobody. (`refused_key_is_no_voice` takes the two folds equal as its hypothesis.)

  Compiles against the vendored module's olean (formal/lean_axioms.sh with formal/vendor/kernel on its
  search path). Core Lean 4.14, no Mathlib, no `sorry`, no axioms beyond core.
-/

namespace TipsFold

variable {K : Type}

/-! ## Monotone -/

/-- a later pass holds every key an earlier one holds -/
theorem pass_mono (common cand : K → Prop) (admits : (K → Prop) → K → Prop) (n m : Nat) (hnm : n ≤ m)
    (k : K) (h : pass common cand admits n k) : pass common cand admits m k := by
  induction m with
  | zero => have : n = 0 := Nat.le_zero.mp hnm; subst this; exact h
  | succ m ih =>
    rcases Nat.lt_or_eq_of_le hnm with hlt | heq
    · exact pass_grows common cand admits m k (ih (Nat.le_of_lt_succ hlt))
    · subst heq; exact h

/-- more common keys, more candidates and a weaker admission give more at every pass -/
theorem pass_mono_rule (common common' cand cand' : K → Prop) (admits admits' : (K → Prop) → K → Prop)
    (hc : ∀ k, common k → common' k) (hd : ∀ k, cand k → cand' k)
    (ha : ∀ S T : K → Prop, (∀ k, S k → T k) → ∀ k, admits S k → admits' T k) :
    ∀ n k, pass common cand admits n k → pass common' cand' admits' n k := by
  intro n
  induction n with
  | zero => intro k h; exact hc k h
  | succ n ih =>
    intro k h
    cases h with
    | inl h => exact Or.inl (ih k h)
    | inr h => exact Or.inr ⟨hd k h.1, ha _ _ ih k h.2⟩

/-! ## Least -/

/-- **LEAST.** With a monotone count, every pass lies inside every set that holds the common keys and
    every candidate it admits -/
theorem pass_least (common cand : K → Prop) (admits : (K → Prop) → K → Prop)
    (mono : ∀ S T : K → Prop, (∀ k, S k → T k) → ∀ k, admits S k → admits T k)
    (S : K → Prop) (hc : ∀ k, common k → S k) (hcl : ∀ k, cand k → admits S k → S k) :
    ∀ n k, pass common cand admits n k → S k := by
  intro n
  induction n with
  | zero => intro k h; exact hc k h
  | succ n ih =>
    intro k h
    cases h with
    | inl h => exact ih k h
    | inr h => exact hcl k h.1 (mono _ S ih k h.2)

/-! ## Stops -/

open Classical in
/-- whether a key is in at pass `n`, as a Boolean -/
noncomputable def inAt (common cand : K → Prop) (admits : (K → Prop) → K → Prop) (n : Nat) (k : K) : Bool :=
  decide (pass common cand admits n k)

theorem inAt_iff (common cand : K → Prop) (admits : (K → Prop) → K → Prop) (n : Nat) (k : K) :
    inAt common cand admits n k = true ↔ pass common cand admits n k := by
  simp [inAt]

theorem filter_length_le (l : List K) (p q : K → Bool) (h : ∀ k, p k = true → q k = true) :
    (l.filter p).length ≤ (l.filter q).length := by
  induction l with
  | nil => simp
  | cons a t ih =>
    by_cases hp : p a = true
    · have hq := h a hp
      simp [List.filter_cons, hp, hq]; omega
    · by_cases hq : q a = true
      · simp [List.filter_cons, hp, hq]; omega
      · simp [List.filter_cons, hp, hq]; omega

theorem filter_length_lt (l : List K) (p q : K → Bool) (h : ∀ k, p k = true → q k = true)
    (hk : ∃ k ∈ l, q k = true ∧ p k = false) : (l.filter p).length < (l.filter q).length := by
  induction l with
  | nil => obtain ⟨k, hk, _⟩ := hk; simp at hk
  | cons a t ih =>
    have hle := filter_length_le t p q h
    obtain ⟨k, hk, hq, hp⟩ := hk
    rcases List.mem_cons.mp hk with rfl | ht
    · simp [List.filter_cons, hp, hq]; omega
    · have := ih ⟨k, ht, hq, hp⟩
      by_cases hpa : p a = true
      · simp [List.filter_cons, hpa, h a hpa]; omega
      · by_cases hqa : q a = true
        · simp [List.filter_cons, hpa, hqa]; omega
        · simp [List.filter_cons, hpa, hqa]; omega

/-- **STOPS.** Where an admission reads only which keys are in and every candidate is among `keys`,
    the fold at pass `keys.length` is the fold at every later pass -/
theorem pass_stops (common cand : K → Prop) (admits : (K → Prop) → K → Prop)
    (ext : ∀ S T : K → Prop, (∀ k, S k ↔ T k) → ∀ k, admits S k ↔ admits T k)
    (keys : List K) (hkeys : ∀ k, cand k → k ∈ keys) :
    ∀ m k, pass common cand admits (keys.length + m) k ↔ pass common cand admits keys.length k := by
  let c : Nat → Nat := fun n => (keys.filter (inAt common cand admits n)).length
  have hgrow : ∀ n k, inAt common cand admits n k = true → inAt common cand admits (n + 1) k = true :=
    fun n k h => (inAt_iff _ _ _ _ _).2 (pass_grows _ _ _ n k ((inAt_iff _ _ _ _ _).1 h))
  -- a pass that adds a key raises the count
  have hA : ∀ n, (∀ k, pass common cand admits (n + 1) k ↔ pass common cand admits n k) ∨ c n < c (n + 1) := by
    intro n
    by_cases hall : ∀ k, pass common cand admits (n + 1) k → pass common cand admits n k
    · exact Or.inl (fun k => ⟨hall k, pass_grows _ _ _ n k⟩)
    · right
      have : ∃ k, pass common cand admits (n + 1) k ∧ ¬ pass common cand admits n k :=
        Classical.byContradiction fun hno => hall fun k hk =>
          Classical.byContradiction fun hn => hno ⟨k, hk, hn⟩
      obtain ⟨k, hk1, hk0⟩ := this
      have hcand : cand k := by
        cases hk1 with
        | inl h => exact absurd h hk0
        | inr h => exact h.1
      apply filter_length_lt keys _ _ (hgrow n)
      refine ⟨k, hkeys k hcand, (inAt_iff _ _ _ _ _).2 hk1, ?_⟩
      cases hb : inAt common cand admits n k
      · rfl
      · exact absurd ((inAt_iff _ _ _ _ _).1 hb) hk0
  have hB : ∀ n, c n ≤ keys.length := fun n => List.length_filter_le _ _
  -- some pass at or before `keys.length` adds nothing
  have hC : ∃ n, n ≤ keys.length ∧ ∀ k, pass common cand admits (n + 1) k ↔ pass common cand admits n k := by
    apply Classical.byContradiction
    intro hno
    have hlt : ∀ n, n ≤ keys.length → c n < c (n + 1) := by
      intro n hn
      rcases hA n with h | h
      · exact absurd ⟨n, hn, h⟩ hno
      · exact h
    have hge : ∀ n, n ≤ keys.length + 1 → n ≤ c n := by
      intro n
      induction n with
      | zero => intro _; exact Nat.zero_le _
      | succ n ih =>
        intro hn
        have h1 := ih (by omega)
        have h2 := hlt n (by omega)
        omega
    have := hge (keys.length + 1) (Nat.le_refl _)
    have := hB (keys.length + 1)
    omega
  obtain ⟨n, hn, hst⟩ := hC
  have hs := stable common cand admits ext n hst
  intro m k
  have e1 : keys.length + m = n + (keys.length - n + m) := by omega
  have e2 : keys.length = n + (keys.length - n) := by omega
  rw [e1, hs (keys.length - n + m) k]
  conv => rhs; rw [e2]
  rw [hs (keys.length - n) k]

/-- **THE LEAST FIXPOINT.** With a count that reads only which keys are in and stays met when more
    keys are in, and finitely many candidates, the fold at pass `keys.length` holds the common keys,
    holds every candidate it admits, and lies inside every set that does both -/
theorem fold_least_fixpoint (common cand : K → Prop) (admits : (K → Prop) → K → Prop)
    (ext : ∀ S T : K → Prop, (∀ k, S k ↔ T k) → ∀ k, admits S k ↔ admits T k)
    (mono : ∀ S T : K → Prop, (∀ k, S k → T k) → ∀ k, admits S k → admits T k)
    (keys : List K) (hkeys : ∀ k, cand k → k ∈ keys) :
    (∀ k, common k → pass common cand admits keys.length k) ∧
    (∀ k, cand k → admits (pass common cand admits keys.length) k → pass common cand admits keys.length k) ∧
    (∀ S : K → Prop, (∀ k, common k → S k) → (∀ k, cand k → admits S k → S k) →
      ∀ k, pass common cand admits keys.length k → S k) := by
  refine ⟨fun k h => common_in common cand admits _ k h, ?_, ?_⟩
  · intro k hc ha
    exact (pass_stops common cand admits ext keys hkeys 1 k).1 (Or.inr ⟨hc, ha⟩)
  · intro S hc hcl k h
    exact pass_least common cand admits mono S hc hcl keys.length k h

/-! ## Without a monotone count -/

/-- two candidates, each admitted only while the other is out -/
def swapAdmits : (Bool → Prop) → Bool → Prop := fun S k => ¬ S (!k)

/-- **FINDING.** Without a monotone count the passes leave a set that holds the common keys and every
    candidate it admits -/
theorem pass_not_least_without_mono :
    (∀ k, (fun _ : Bool => False) k → (fun k => k = true) k) ∧
    (∀ k, (fun _ : Bool => True) k → swapAdmits (fun k => k = true) k → (fun k => k = true) k) ∧
    pass (fun _ : Bool => False) (fun _ => True) swapAdmits 1 false ∧ ¬ ((fun k : Bool => k = true) false) := by
  refine ⟨fun _ h => h.elim, ?_, ?_, by decide⟩
  · intro k _ ha
    cases k with
    | true => rfl
    | false => exact absurd rfl ha
  · exact Or.inr ⟨trivial, fun h => h⟩

/-- **FINDING.** And there may be no least such set -/
theorem no_least_closed_set :
    ¬ ∃ L : Bool → Prop, (∀ k, (fun _ : Bool => True) k → swapAdmits L k → L k) ∧
      ∀ S : Bool → Prop, (∀ k, (fun _ : Bool => True) k → swapAdmits S k → S k) → ∀ k, L k → S k := by
  intro ⟨L, hL, hleast⟩
  have hT : ∀ k, (fun _ : Bool => True) k → swapAdmits (fun k => k = true) k → (fun k => k = true) k := by
    intro k _ ha; cases k with
    | true => rfl
    | false => exact absurd rfl ha
  have hF : ∀ k, (fun _ : Bool => True) k → swapAdmits (fun k => k = false) k → (fun k => k = false) k := by
    intro k _ ha; cases k with
    | false => rfl
    | true => exact absurd rfl ha
  have nT : ¬ L true := fun h => Bool.noConfusion (hleast _ hF true h)
  have nF : ¬ L false := fun h => Bool.noConfusion (hleast _ hT false h)
  exact nT (hL true trivial nF)

/-! ### The text's count is a fraction over a base that grows with the fold

  CC 2.7.8 counts an addition "on the voices of members the fold seats, over the members of its
  heads that the fold seats". As a strict majority: key 0 is common; key 1 is added over a head
  whose members are {0}, key 2 over a head whose members are {0, 1}; key 0 vouches for both, key 1
  for neither. Key 2's count is met while key 1 is out and not met once key 1 is in; the passes
  seat key 2 at the first pass with key 1, and at every pass after, key 2's count is not met over
  the members the fold seats. -/

open Classical in
/-- a strict majority of the members of `k`'s heads that are in, among the vouches of those in -/
noncomputable def majority (base : Nat → List Nat) (vouch : Nat → Nat → Prop) (S : Nat → Prop) (k : Nat) : Prop :=
  ((base k).filter (fun y => decide (S y))).length < 2 * ((base k).filter (fun y => decide (S y ∧ vouch y k))).length

def mBase : Nat → List Nat
  | 1 => [0]
  | 2 => [0, 1]
  | _ => []
def mVouch (y _ : Nat) : Prop := y = 0
def mCommon (k : Nat) : Prop := k = 0
def mCand (k : Nat) : Prop := k = 1 ∨ k = 2

/-- **FINDING.** The majority count is not monotone: met with key 1 out, not met with key 1 in -/
theorem majority_not_monotone :
    majority mBase mVouch (fun y => y = 0) 2 ∧ ¬ majority mBase mVouch (fun y => y = 0 ∨ y = 1) 2 := by
  simp [majority, mBase, mVouch]

/-- **FINDING.** The fold seats key 2 at every pass from the first, and at every such pass key 2's
    count is not met over the members the fold seats -/
theorem count_unmet_in_fold (n : Nat) (hn : 1 ≤ n) :
    pass mCommon mCand (majority mBase mVouch) n 2 ∧
      ¬ majority mBase mVouch (pass mCommon mCand (majority mBase mVouch) n) 2 := by
  have h1 : pass mCommon mCand (majority mBase mVouch) 1 1 :=
    Or.inr ⟨Or.inl rfl, by simp [majority, mBase, mVouch, mCommon, pass]⟩
  have h2 : pass mCommon mCand (majority mBase mVouch) 1 2 :=
    Or.inr ⟨Or.inr rfl, by simp [majority, mBase, mVouch, mCommon, pass]⟩
  have p0 := common_in mCommon mCand (majority mBase mVouch) n 0 rfl
  have p1 := pass_mono mCommon mCand (majority mBase mVouch) 1 n hn 1 h1
  refine ⟨pass_mono mCommon mCand (majority mBase mVouch) 1 n hn 2 h2, ?_⟩
  simp [majority, mBase, mVouch, p0, p1]

/-! ## Out is never in, over lines -/

section Lines

variable [DecidableEq K]

/-- the last change to `k` on a tip's line (oldest first): `some true` an addition, `some false` a
    removal, `none` no change -/
def lastChange (k : K) : List (K × Bool) → Option Bool
  | [] => none
  | (x, b) :: rest =>
    match lastChange k rest with
    | some c => some c
    | none => if x = k then some b else none

/-- the tip seats `k`: its last change adds `k`, or the line never changes `k` and the start seats it -/
def seatsAt (base : K → Prop) (line : List (K × Bool)) (k : K) : Prop :=
  lastChange k line = some true ∨ (lastChange k line = none ∧ base k)

/-- CC 2.7.8: out, a version of some tip's line removed `k` and no later addition of `k` follows it -/
def outT (tips : List (List (K × Bool))) (k : K) : Prop := ∃ t ∈ tips, lastChange k t = some false

/-- the members common to the tips -/
def commonT (base : K → Prop) (tips : List (List (K × Bool))) (k : K) : Prop := ∀ t ∈ tips, seatsAt base t k

/-- a candidate: a key some tip seats that is not out -/
def candT (base : K → Prop) (tips : List (List (K × Bool))) (k : K) : Prop :=
  (∃ t ∈ tips, seatsAt base t k) ∧ ¬ outT tips k

/-- **OUT IS NEVER IN**, from the definitions: no hypothesis on the common keys or the candidates -/
theorem out_never_in_lines (base : K → Prop) (tips : List (List (K × Bool)))
    (admits : (K → Prop) → K → Prop) (n : Nat) (k : K)
    (h : pass (commonT base tips) (candT base tips) admits n k) : ¬ outT tips k := by
  apply out_never_in (commonT base tips) (candT base tips) (outT tips) admits _ _ n k h
  · intro k hcom ⟨t, ht, hout⟩
    rcases hcom t ht with h1 | ⟨h1, _⟩ <;> rw [hout] at h1 <;> simp at h1
  · intro k hc; exact hc.2

/-- a member one tip admits and another removes is out, and never in -/
theorem admitted_and_removed_never_in (base : K → Prop) (tips : List (List (K × Bool)))
    (admits : (K → Prop) → K → Prop) (k : K) (t : List (K × Bool)) (ht : t ∈ tips)
    (hrem : lastChange k t = some false) (n : Nat) :
    ¬ pass (commonT base tips) (candT base tips) admits n k :=
  fun h => out_never_in_lines base tips admits n k h ⟨t, ht, hrem⟩

end Lines

/-! ## A refused key is a voice for nobody -/

/-- an admission as a count `Q` over the keys in and the vouches of the keys in -/
def countAdmits (Q : K → (K → Prop) → (K → Prop) → Prop) (vouch : K → K → Prop)
    (S : K → Prop) (k : K) : Prop :=
  Q k S (fun y => S y ∧ vouch y k)

/-- **A REFUSED KEY IS A VOICE FOR NOBODY.** Change every vouch of a key `x` the fold never seats:
    every pass is the same -/
theorem refused_key_no_voice' (common cand : K → Prop) (Q : K → (K → Prop) → (K → Prop) → Prop)
    (Qext : ∀ k S S' A B, (∀ y, S y ↔ S' y) → (∀ y, A y ↔ B y) → (Q k S A ↔ Q k S' B))
    (vouch vouch' : K → K → Prop) (x : K) (hsame : ∀ y k, y ≠ x → (vouch y k ↔ vouch' y k))
    (hx : ∀ n, ¬ pass common cand (countAdmits Q vouch) n x) :
    ∀ n k, pass common cand (countAdmits Q vouch) n k ↔ pass common cand (countAdmits Q vouch') n k := by
  intro n
  induction n with
  | zero => intro k; exact Iff.rfl
  | succ n ih =>
    intro k
    have hset : ∀ y, (pass common cand (countAdmits Q vouch) n y ∧ vouch y k) ↔
        (pass common cand (countAdmits Q vouch') n y ∧ vouch' y k) := by
      intro y
      constructor
      · intro ⟨hp, hv⟩
        have hne : y ≠ x := fun e => hx n (e ▸ hp)
        exact ⟨(ih y).1 hp, (hsame y k hne).1 hv⟩
      · intro ⟨hp, hv⟩
        have hp' := (ih y).2 hp
        have hne : y ≠ x := fun e => hx n (e ▸ hp')
        exact ⟨hp', (hsame y k hne).2 hv⟩
    have hq := Qext k _ _ _ _ ih hset
    show step cand (countAdmits Q vouch) _ k ↔ step cand (countAdmits Q vouch') _ k
    unfold step countAdmits
    constructor
    · intro h
      cases h with
      | inl h => exact Or.inl ((ih k).1 h)
      | inr h => exact Or.inr ⟨h.1, hq.1 h.2⟩
    · intro h
      cases h with
      | inl h => exact Or.inl ((ih k).2 h)
      | inr h => exact Or.inr ⟨h.1, hq.2 h.2⟩

end TipsFold

#print axioms TipsFold.pass_mono
#print axioms TipsFold.pass_mono_rule
#print axioms TipsFold.pass_least
#print axioms TipsFold.pass_stops
#print axioms TipsFold.fold_least_fixpoint
#print axioms TipsFold.pass_not_least_without_mono
#print axioms TipsFold.no_least_closed_set
#print axioms TipsFold.majority_not_monotone
#print axioms TipsFold.count_unmet_in_fold
#print axioms TipsFold.out_never_in_lines
#print axioms TipsFold.admitted_and_removed_never_in
#print axioms TipsFold.refused_key_no_voice'
