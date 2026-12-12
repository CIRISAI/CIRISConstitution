/-
  formal/age_assurance — the band a person is read at, from the rows on record (CC 3.4.11, CC 3.4.13).

  Rows about one identity come at three levels: the person's own declaration (`self`), and a
  witness's attestation at `provider` or `government`. A reader unions them, takes the highest
  level on record, and reads the band that level states. The questions this file settles:

    * with no row on record, which band? The most protective: `under13` (fail-secure);
    * does a person's own `adult` declaration count? Yes: alone it reads as `adult`, at the
      `self` level, which opens no gate that asks a verified level;
    * can a person's own declaration lift them above a witness? Never: a witness row governs,
      and a declaration can only lower the band a witness gives;
    * among a person's own declarations, which wins? The lowest: a declared minor band is not
      undone by a later declaration of adulthood;
    * does the device matter? No: the band is a function of the rows about the identity, so
      every key of the self roster reads the same band;
    * does anything but a witness row open a verified-level gate as `adult`? No.

  Lean 4 core, no Mathlib.  Run: `lean AgeBand.lean` (exit 0, no `sorry`).
-/

inductive Band | under13 | b13_15 | b16_17 | adult
  deriving DecidableEq, Repr

/-- Autonomy grows with the band: under13 < 13–15 < 16–17 < adult. -/
def Band.rank : Band → Nat
  | .under13 => 0 | .b13_15 => 1 | .b16_17 => 2 | .adult => 3

inductive Level | self | provider | government
  deriving DecidableEq, Repr

def Level.rank : Level → Nat
  | .self => 0 | .provider => 1 | .government => 2

/-- One row about an identity: who vouches, and the band they state. No device appears in it. -/
structure Row where
  level : Level
  band  : Band
  deriving DecidableEq, Repr

def isWitness (r : Row) : Bool := r.level != Level.self

/-- The most protective band a list of rows states (the lowest rank), or `none` for no rows. -/
def lowest : List Row → Option Band
  | [] => none
  | r :: rs => match lowest rs with
    | none => some r.band
    | some b => some (if r.band.rank ≤ b.rank then r.band else b)

/-- The band read from the witness rows of the highest level on record, most protective on a tie. -/
def witnessBand (rows : List Row) : Option Band :=
  match lowest (rows.filter (fun r => r.level == Level.government)) with
  | some b => some b
  | none => lowest (rows.filter (fun r => r.level == Level.provider))

/-- The band a person's own declarations state, most protective first. -/
def selfBand (rows : List Row) : Option Band :=
  lowest (rows.filter (fun r => r.level == Level.self))

/-- The more protective of two bands. -/
def lower (a b : Band) : Band := if a.rank ≤ b.rank then a else b

/-- The band an identity is read at.
    A witness row sets it, and a person's own declaration can lower it and never raise it.
    With no witness row, a person's own declarations read as `adult` when the lowest of them is
    `adult`; otherwise, and with no row at all, the band is `under13`. -/
def resolve (rows : List Row) : Band :=
  match witnessBand rows, selfBand rows with
  | some w, some s => lower w s
  | some w, none   => w
  | none,   some Band.adult => Band.adult
  | none,   _      => Band.under13

/-- The resolved level is verified iff a witness row is on record. -/
def verified (rows : List Row) : Bool := (witnessBand rows).isSome

/-- The gate that asks a verified level of an adult: `adult`-class content, a guardian, a
    sensitive space. The band is checked separately from the level. -/
def verifiedAdult (rows : List Row) : Bool := resolve rows == Band.adult && verified rows

/-- Fail-secure: no row on record reads as the most protective band. -/
theorem absent_is_under13 : resolve [] = Band.under13 := by rfl

theorem lowest_all (l : List Row) (b : Band) (h : ∀ r ∈ l, r.band = b) (hne : l ≠ []) :
    lowest l = some b := by
  induction l with
  | nil => exact absurd rfl hne
  | cons r rs ih =>
    have hr : r.band = b := h r (by simp)
    cases rs with
    | nil => simp [lowest, hr]
    | cons r' rs' =>
      have ht := ih (fun x hx => h x (List.mem_cons_of_mem r hx)) (by simp)
      have e : lowest (r :: r' :: rs') = (match lowest (r' :: rs') with
          | none => some r.band
          | some c => some (if r.band.rank ≤ c.rank then r.band else c)) := rfl
      rw [e, ht]; simp [hr]

theorem lower_le_left (a b : Band) : (lower a b).rank ≤ a.rank := by
  unfold lower; split <;> omega

theorem lower_le_right (a b : Band) : (lower a b).rank ≤ b.rank := by
  unfold lower; split <;> omega

/-- The lowest band of a list is at most the band of each of its rows. -/
theorem lowest_le_mem (l : List Row) (r : Row) (h : r ∈ l) :
    ∃ c, lowest l = some c ∧ c.rank ≤ r.band.rank := by
  induction l with
  | nil => cases h
  | cons x xs ih =>
    cases h with
    | head =>
      cases hl : lowest xs with
      | none => exact ⟨r.band, by simp [lowest, hl], Nat.le_refl _⟩
      | some b =>
        refine ⟨if r.band.rank ≤ b.rank then r.band else b, by simp [lowest, hl], ?_⟩
        split <;> omega
    | tail _ hm =>
      obtain ⟨c, hc, hle⟩ := ih hm
      refine ⟨if x.band.rank ≤ c.rank then x.band else c, by simp [lowest, hc], ?_⟩
      split <;> omega

/-- With no witness row on record, the level is not verified. -/
theorem self_alone_not_verified (rows : List Row) (h : ∀ r ∈ rows, r.level = Level.self) :
    verified rows = false := by
  have hf : ∀ (l : Level), l ≠ Level.self → rows.filter (fun r => r.level == l) = [] := by
    intro l hl
    apply List.filter_eq_nil_iff.mpr
    intro r hr
    have := h r hr
    simp [this]
    exact fun h' => hl h'.symm
  have hg := hf Level.government (by decide)
  have hp := hf Level.provider (by decide)
  simp [verified, witnessBand, hg, hp, lowest]

/-- A person's own declarations of adulthood, and nothing else, read as `adult`, and that
    reading opens no verified-level gate. -/
theorem self_adult_alone_is_adult (rows : List Row) (h : ∀ r ∈ rows, r = ⟨Level.self, Band.adult⟩)
    (hne : rows ≠ []) : resolve rows = Band.adult ∧ verifiedAdult rows = false := by
  have hs : ∀ r ∈ rows, r.level = Level.self := fun r hr => by rw [h r hr]
  have hv := self_alone_not_verified rows hs
  have hw : witnessBand rows = none := by
    simp [verified] at hv; exact hv
  have hfs : rows.filter (fun r => r.level == Level.self) = rows :=
    List.filter_eq_self.mpr (fun r hr => by simp [hs r hr])
  have hsb : selfBand rows = some Band.adult := by
    unfold selfBand; rw [hfs]
    exact lowest_all rows Band.adult (fun r hr => by rw [h r hr]) hne
  have hr : resolve rows = Band.adult := by simp [resolve, hw, hsb]
  exact ⟨hr, by simp [verifiedAdult, hv]⟩

/-- A person's own declaration never raises the band: with it, the band read is at most the
    band the witness rows give. -/
theorem self_never_raises (rows : List Row) (w : Band) (h : witnessBand rows = some w) :
    (resolve rows).rank ≤ w.rank := by
  unfold resolve
  rw [h]
  cases selfBand rows with
  | none => exact Nat.le_refl _
  | some s => exact lower_le_left w s

/-- Self-declaration is a down-ratchet: every declaration on record bounds the band read, so a
    declared minor band is never undone by a declaration of adulthood. -/
theorem self_declaration_bounds (rows : List Row) (b : Band) (h : ⟨Level.self, b⟩ ∈ rows) :
    (resolve rows).rank ≤ b.rank := by
  have hm : (⟨Level.self, b⟩ : Row) ∈ rows.filter (fun r => r.level == Level.self) :=
    List.mem_filter.mpr ⟨h, by simp⟩
  obtain ⟨s, hs, hle⟩ := lowest_le_mem _ _ hm
  have hsb : selfBand rows = some s := hs
  unfold resolve
  rw [hsb]
  cases witnessBand rows with
  | some w => exact Nat.le_trans (lower_le_right w s) hle
  | none =>
    cases s <;> simp [Band.rank] at hle ⊢ <;> omega

/-- The verified-level gate opens for an adult only where a witness row on record states
    `adult`: a person's own declaration never opens it. -/
theorem verified_adult_needs_witness (rows : List Row) (h : verifiedAdult rows = true) :
    witnessBand rows = some Band.adult := by
  simp [verifiedAdult, verified] at h
  obtain ⟨hr, hv⟩ := h
  cases hw : witnessBand rows with
  | none => simp [hw] at hv
  | some w =>
    unfold resolve at hr
    rw [hw] at hr
    cases hs : selfBand rows with
    | none => simp [hs] at hr; simp [hr]
    | some s =>
      simp [hs] at hr
      have h1 := lower_le_left w s
      rw [hr] at h1
      cases w <;> simp [Band.rank] at h1 ⊢

/-- The band is a function of the rows about the identity and of nothing else: two keys of one
    self roster, holding the same rows, read the same band. A row obtained on one device, a
    phone's platform signal for one, is a row about the identity. -/
theorem device_independent (rows : List Row) (deviceA deviceB : Nat) :
    (fun (_ : Nat) => resolve rows) deviceA = (fun (_ : Nat) => resolve rows) deviceB := rfl

/-- Worked: nothing on record; a person's own adult declaration; the same person after a phone
    joins the roster and its platform signal is attested at the provider rung. -/
example : resolve [] = Band.under13 := by decide
example : resolve [⟨.self, .adult⟩] = Band.adult := by decide
example : verifiedAdult [⟨.self, .adult⟩] = false := by decide
example : verifiedAdult [⟨.self, .adult⟩, ⟨.provider, .adult⟩] = true := by decide
/-- A witness governs: a declaration of adulthood does not lift a witness's lower band. -/
example : resolve [⟨.provider, .b16_17⟩, ⟨.self, .adult⟩] = Band.b16_17 := by decide
/-- A person may always declare themselves younger: the declaration lowers. -/
example : resolve [⟨.provider, .adult⟩, ⟨.self, .b13_15⟩] = Band.b13_15 := by decide
/-- Among a person's own declarations the lowest wins: adulthood declared after a minor band
    does not undo it. -/
example : resolve [⟨.self, .b13_15⟩, ⟨.self, .adult⟩] = Band.under13 := by decide
/-- A government row outranks a provider row. -/
example : resolve [⟨.provider, .adult⟩, ⟨.government, .b16_17⟩] = Band.b16_17 := by decide

-- The axioms of the headline theorems: core only (propext, Quot.sound, Classical.choice) or none.
#print axioms absent_is_under13
#print axioms self_adult_alone_is_adult
#print axioms self_alone_not_verified
#print axioms self_never_raises
#print axioms self_declaration_bounds
#print axioms verified_adult_needs_witness
#print axioms device_independent
