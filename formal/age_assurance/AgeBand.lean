/-
  formal/age_assurance — the band a person is read at (CC 3.4.11, CC 3.4.13).

  Each signer has at most one entry that stands: the person's own declaration, and the witnesses'
  attestations, of which the highest level decides (`age_band.py` in this folder reads which entry of
  a signer stands, and which witness decides, over every small set of entries). This file is the last
  step: from the person's own standing declaration, the witnesses' standing band and whether a
  guardian's binding stands, to the band read. The questions it settles:

    * with nothing on record, which band? None, which every rule reads as `under13` (fail-secure);
    * can a person's own word lift them over a witness? Never: it can only lower;
    * does a person's own `adult` count? Where no witness entry stands and no guardian's binding
      does, yes, at the self level, which opens no gate that asks a verified level;
    * can a ward leave their guardian by their own word? No;
    * what opens a gate that asks a verified level? Only a witness's `adult`.

  Lean 4 core, no Mathlib.  Run: `lean AgeBand.lean` (exit 0, no `sorry`).
-/

inductive Band | under13 | b13_15 | b16_17 | adult
  deriving DecidableEq, Repr

/-- Autonomy grows with the band: under13 < 13–15 < 16–17 < adult. -/
def Band.rank : Band → Nat
  | .under13 => 0 | .b13_15 => 1 | .b16_17 => 2 | .adult => 3

inductive Level | self | provider | government
  deriving DecidableEq, Repr

def Level.verified : Level → Bool
  | .self => false | _ => true

/-- What is read: a band and the level it rests on, or nothing. -/
abbrev Reading := Option (Band × Level)

/-- The band a person is read at.
    `own`: the person's own declaration that stands. `wit`: the band of the witness entry that
    decides, with its level (never `self`). `ward`: a guardian's binding over the person stands. -/
def resolve (own : Option Band) (wit : Option (Band × Level)) (ward : Bool) : Reading :=
  match own, wit with
  | some o, some (w, l) => if o ≠ Band.adult ∧ o.rank < w.rank then some (o, Level.self) else some (w, l)
  | none,   some (w, l) => some (w, l)
  | some o, none        => if o ≠ Band.adult then some (o, Level.self)
                           else if ward then none else some (Band.adult, Level.self)
  | none,   none        => none

/-- The band every rule reads: nothing on record is the most protective band. -/
def band (r : Reading) : Band := match r with
  | some (b, _) => b
  | none => Band.under13

/-- A gate that asks a verified level opens for `adult` at a verified level only. -/
def gateOpen (r : Reading) : Bool := match r with
  | some (Band.adult, l) => l.verified
  | _ => false

/-- Fail-secure: nothing on record reads as the most protective band. -/
theorem absent_is_under13 (ward : Bool) : band (resolve none none ward) = Band.under13 := by
  cases ward <;> rfl

/-- A person's own `adult`, with no witness entry and no guardian, reads as adult at the self level. -/
theorem own_adult_alone_is_adult_at_self :
    resolve (some Band.adult) none false = some (Band.adult, Level.self) := by rfl

/-- A person's own word never raises the band over the witnesses': with a witness entry standing,
    the band read is at most the witnesses' band. -/
theorem own_never_raises (own : Option Band) (w : Band) (l : Level) (ward : Bool) :
    (band (resolve own (some (w, l)) ward)).rank ≤ w.rank := by
  cases own with
  | none => simp [resolve, band]
  | some o =>
    simp only [resolve]
    split
    · rename_i h; simp [band]; omega
    · simp [band]

/-- A person's own younger declaration lowers the witnesses' band to it. -/
theorem own_younger_lowers (o w : Band) (l : Level) (ward : Bool) (h : o.rank < w.rank) :
    band (resolve (some o) (some (w, l)) ward) = o := by
  have ho : o ≠ Band.adult := by
    intro he; subst he; cases w <;> simp [Band.rank] at h
  simp [resolve, band, ho, h]

/-- A ward never reads as adult by their own word. -/
theorem ward_not_adult_by_own_word (own : Option Band) :
    resolve own none true ≠ some (Band.adult, Level.self) := by
  cases own with
  | none => simp [resolve]
  | some o => cases o <;> simp [resolve]

/-- A gate that asks a verified level opens only where a witness's entry says `adult`. -/
theorem gate_needs_witness_adult (own : Option Band) (wit : Option (Band × Level)) (ward : Bool)
    (hl : ∀ w l, wit = some (w, l) → l.verified = true)
    (h : gateOpen (resolve own wit ward) = true) : ∃ l, wit = some (Band.adult, l) := by
  cases wit with
  | none =>
    cases own with
    | none => simp [resolve, gateOpen] at h
    | some o => cases o <;> cases ward <;> simp [resolve, gateOpen, Level.verified] at h
  | some p =>
    obtain ⟨w, l⟩ := p
    cases own with
    | none =>
      cases w <;> simp [resolve, gateOpen] at h
      exact ⟨l, rfl⟩
    | some o =>
      simp only [resolve] at h
      split at h
      · cases o <;> simp [gateOpen, Level.verified] at h
      · cases w <;> simp [gateOpen] at h
        exact ⟨l, rfl⟩

/-- The band is a function of the entries about the identity and of nothing else: two keys of one
    self roster, holding the same entries, read the same band. -/
theorem device_independent (own : Option Band) (wit : Option (Band × Level)) (ward : Bool)
    (deviceA deviceB : Nat) :
    (fun (_ : Nat) => resolve own wit ward) deviceA = (fun (_ : Nat) => resolve own wit ward) deviceB := rfl

/-- Worked cases. A desktop with nothing on record; the same person's own declaration; a phone's
    platform signal attested at the provider rung. -/
example : band (resolve none none false) = Band.under13 := by decide
example : resolve (some .adult) none false = some (.adult, .self) := by decide
example : gateOpen (resolve (some .adult) none false) = false := by decide
example : gateOpen (resolve (some .adult) (some (.adult, .provider)) false) = true := by decide
/-- A person may always declare themselves younger: the declaration lowers. -/
example : band (resolve (some .b13_15) (some (.adult, .provider)) false) = Band.b13_15 := by decide
/-- A person's own `adult` raises nothing over a witness's minor band. -/
example : band (resolve (some .adult) (some (.b16_17, .government)) false) = Band.b16_17 := by decide
/-- A ward's own `adult` is read as nothing, which is the most protective band. -/
example : band (resolve (some .adult) none true) = Band.under13 := by decide

-- The axioms of the headline theorems: core only (propext, Quot.sound, Classical.choice) or none.
#print axioms absent_is_under13
#print axioms own_adult_alone_is_adult_at_self
#print axioms own_never_raises
#print axioms own_younger_lowers
#print axioms ward_not_adult_by_own_word
#print axioms gate_needs_witness_adult
#print axioms device_independent
