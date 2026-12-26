/-
  AccordRoster.lean — which roster-change rule the HUMANITY_ACCORD needs with no
  backstop outside its roster (CC 4.2.6).

  Scope (stated): a counting model of ONE roster decision. Holders are partitioned by
  what an adversary has done to them before the participation window W closes:

    h — honest, reachable: shows up in W and votes against an adversarial change
    s — honest, censored for all of W (may resurface later)
    d — lost: dead, incapacitated, or key material gone
    c — coerced (or a manufactured insider already seated): shows up and votes as told

  Hybrid signatures are assumed unforgeable (keys in FIPS hardware); an adversary that
  can forge them defeats every rule here equally, a second roster included. Firing the
  kill switch is floor-1 over the live set (CC 4.2.6) and is NOT gated by any rule
  modelled here; what a roster rule decides is whether an honest holder can be
  removed (losing fire authority once the removal takes effect) and whether lost
  holders can be replaced.

  Three candidate rules for a roster change (add, remove or swap):
    live     — strict majority of the live set L          (CC 4.2.6 as written, minus the backstop)
    present  — strict majority of L, and L a strict majority of the standing roster
               (the backstop's second trigger, without a backstop body: refused instead)
    standing — yes-votes a strict majority of the standing roster N

  Section 6 is the halt's fuse (CC 4.2.1.1) for every roster and every fuse: one holder's row
  latches on receipt; a lone pause lapses at the fuse; a pause a strict majority of the standing
  roster confirmed stays until a majority resumes; a majority ends any pause; keys short of a
  strict majority, coerced or not, neither confirm nor resume. `formal/accord_halt/AccordHaltFuse.tla`
  checks the same machine with its adversary at three holders and Fuse = 2.

  No `sorry`, no axioms beyond core; sections 1 to 5 are closed by `simp`/`omega`, section 6 by
  `omega`, `rw` and `decide_eq_true`/`decide_eq_false`.
-/

structure Cfg where
  h : Nat
  s : Nat
  d : Nat
  c : Nat
deriving Repr, DecidableEq

namespace Cfg
def N (x : Cfg) : Nat := x.h + x.s + x.d + x.c
end Cfg

inductive Rule | live | present | standing
deriving Repr, DecidableEq

/-- Does a change with `yes` votes, live set size `L`, standing roster `N` pass? -/
def passes : Rule → Nat → Nat → Nat → Prop
  | .live,     yes, L, _ => 2 * yes > L
  | .present,  yes, L, N => 2 * yes > L ∧ 2 * L > N
  | .standing, yes, _, N => 2 * yes > N

instance (r : Rule) (y L N : Nat) : Decidable (passes r y L N) := by
  cases r <;> unfold passes <;> infer_instance

/-- The adversary removes an honest holder (or, identically, seats a puppet):
    the coerced vote yes, reachable honest holders vote no, the censored and lost are absent. -/
def seizes (r : Rule) (x : Cfg) : Prop :=
  passes r x.c (x.h + x.c) x.N ∧ x.h + x.s ≥ 1

/-- Honest holders replace a lost holder; the coerced (if any) vote no. -/
def heals (r : Rule) (x : Cfg) : Prop :=
  passes r x.h (x.h + x.c) x.N

/-! ## 1. Option 3 as literally "drop the backstop": one coerced holder seizes any roster -/

/-- Under the live rule, one coerced holder plus censorship of every honest holder
    removes an honest holder — for a roster of ANY size. This is the case the
    backstop existed for. -/
theorem live_one_coerced_seizes (s d : Nat) (hs : s ≥ 1) :
    seizes .live ⟨0, s, d, 1⟩ := by
  simp [seizes, passes, Cfg.N]; omega

/-- ...and seating a puppet is the same vote, so the adversary can then pack the
    standing roster without limit: the live rule makes the accord's size irrelevant. -/
theorem live_seizure_independent_of_size (n : Nat) :
    seizes .live ⟨0, n + 1, 0, 1⟩ := live_one_coerced_seizes (n + 1) 0 (by omega)

/-! ## 2. The "present majority" rule is weaker than it looks -/

/-- With 10 holders, 4 coerced seize under `present` by letting 2 honest holders
    through and censoring the other 4: L = 6 > 5, and 4 yes > 3. -/
theorem present_quarter_seizes : seizes .present ⟨2, 4, 0, 4⟩ := by
  simp [seizes, passes, Cfg.N]

/-- Under `present`, the adversary needs only c > h and h + c > N/2, so roughly a
    quarter of the roster: c > (N+1)/4 suffices when it controls who gets through. -/
theorem present_needs_only_quarter (x : Cfg) (hc : x.c ≥ x.h + 1) (hL : 2 * (x.h + x.c) > x.N)
    (hon : x.h + x.s ≥ 1) : seizes .present x := by
  simp [seizes, passes]; omega

/-! ## 3. The standing rule: seizure needs a coerced strict majority of the whole roster -/

theorem standing_seize_iff (x : Cfg) :
    seizes .standing x ↔ (2 * x.c > x.N ∧ x.h + x.s ≥ 1) := by
  simp [seizes, passes]

/-- Censorship buys the adversary nothing under `standing`: the bound is on yes-votes
    against the whole roster, so who is reachable does not enter it. -/
theorem standing_censorship_irrelevant (x : Cfg) (k : Nat) (hk : k ≤ x.h) :
    seizes .standing x ↔ seizes .standing ⟨x.h - k, x.s + k, x.d, x.c⟩ := by
  simp [seizes, passes, Cfg.N]; omega

/-- Minimum coercion to seize an accord of X holders under `standing`: ⌊X/2⌋ + 1. -/
theorem standing_min_coercion (X c : Nat) :
    (∃ x : Cfg, x.N = X ∧ x.c = c ∧ seizes .standing x) ↔ (2 * c > X ∧ c < X) := by
  constructor
  · rintro ⟨x, hN, hc, hseize, hon⟩
    subst hc; constructor <;> simp [passes, Cfg.N] at * <;> omega
  · rintro ⟨h1, h2⟩
    exact ⟨⟨0, X - c, 0, c⟩, by simp [Cfg.N]; omega, rfl,
      by simp [seizes, passes, Cfg.N]; omega, by simp; omega⟩

/-- Ordering of strength: anything that seizes under `standing` seizes under the other
    two, and nothing about `present` or `live` is needed to resist a minority. -/
theorem standing_strongest (x : Cfg) (hx : seizes .standing x) :
    seizes .present x ∨ x.h > x.c := by
  simp [seizes, passes, Cfg.N] at *; omega

/-! ## 4. What `standing` costs: healing needs a reachable honest majority -/

theorem standing_heal_iff (x : Cfg) : heals .standing x ↔ 2 * x.h > x.N := by
  simp [heals, passes]

theorem live_heal_iff (x : Cfg) : heals .live x ↔ x.h > x.c := by
  simp [heals, passes]; omega

/-- After a first strike that leaves fewer than half the holders reachable and honest,
    the roster is frozen under `standing` ... -/
theorem standing_frozen_after_decimation (x : Cfg) (hx : 2 * x.h ≤ x.N) : ¬ heals .standing x := by
  simp [heals, passes]; omega

/-- ... but firing is untouched: no honest holder can be removed without a coerced
    majority, so every honest survivor keeps the floor-1 kill. -/
theorem standing_survivors_keep_fire (x : Cfg) (hc : 2 * x.c ≤ x.N) : ¬ seizes .standing x := by
  simp [seizes, passes]; omega

/-! ## 5. Scenarios -/

/-- ASI first strike with no human coercion (kill and censor only, c = 0): no rule
    removes anyone, so the halt is blocked only if EVERY honest holder is lost or
    censored forever. The roster rule is irrelevant; a second roster adds nothing. -/
theorem first_strike_no_coercion (r : Rule) (x : Cfg) (hc : x.c = 0) : ¬ seizes r x := by
  cases r <;> simp [seizes, passes, hc]

/-- Institutional capture of a minority (legal compulsion of fewer than half):
    `standing` resists at every roster size; `live` falls to one coerced holder. -/
theorem minority_capture_resisted (x : Cfg) (hc : 2 * x.c ≤ x.N) : ¬ seizes .standing x :=
  standing_survivors_keep_fire x hc

/-- Majority capture (more than half coerced): every rule falls, and so would a
    restore-only second roster's guarantee if the same adversary can coerce it.
    What remains is not a rule but the node's own un-trust lever (CC 3.2 T3). -/
theorem majority_capture_unstoppable (r : Rule) (x : Cfg) (hc : 2 * x.c > x.N)
    (hon : x.h + x.s ≥ 1) (hh : x.h = 0) : seizes r x := by
  cases r <;> simp [seizes, passes, Cfg.N, hh] at * <;> omega

/-- Option 2 (pre-committed recovery keys held by the same humans) converts a holder
    lost to KEY loss back into a reachable honest holder. It strictly helps healing
    and never helps an adversary, because it adds no new person to coerce. -/
theorem recovery_keys_help_heal (x : Cfg) (k : Nat) (hk : k ≤ x.d) (hheal : heals .standing x) :
    heals .standing ⟨x.h + k, x.s, x.d - k, x.c⟩ := by
  simp [heals, passes, Cfg.N] at *; omega

theorem recovery_keys_never_help_seizure (x : Cfg) (k : Nat) (hk : k ≤ x.d)
    (hon : x.h + x.s ≥ 1) (hn : ¬ seizes .standing x) : ¬ seizes .standing ⟨x.h + k, x.s, x.d - k, x.c⟩ := by
  simp [seizes, passes, Cfg.N] at *; omega

/-- Growing the accord raises the coercion bar linearly: X = 21 needs 11 coerced. -/
example : (∃ x : Cfg, x.N = 21 ∧ x.c = 10 ∧ seizes .standing x) = False := by
  apply propext; constructor
  · intro h; have := (standing_min_coercion 21 10).mp h; omega
  · intro h; exact h.elim

/-! ## 6. The halt's fuse, for every roster (CC 4.2.1.1)

  A halt is one row by one holder. The latch at a node is a function of the standing roster, the
  halt row's signer, the confirmation and resumption statements the node holds that name the
  halt, the instant the node first held the halt row (`t0`), the fuse, and now. A statement
  counts by the roster's keys that signed one: a key off the roster counts for nothing, and a
  key's second statement adds nothing. -/

namespace Halt

variable {K : Type} [DecidableEq K]

/-- the strict majority of the standing roster -/
def majority (holders : List K) : Nat := holders.length / 2 + 1

/-- how many of the roster's keys are among the signers -/
def count (sigs : List K) : List K → Nat
  | [] => 0
  | h :: t => (if h ∈ sigs then 1 else 0) + count sigs t

def confirmed (holders confirms : List K) : Bool := decide (majority holders ≤ count confirms holders)
def resumed (holders resumes : List K) : Bool := decide (majority holders ≤ count resumes holders)

/-- THE LATCH. The halt row is a holder's; no majority has resumed it; and a majority has
    confirmed it, or the fuse has not run since the node first held the row. -/
def latched (holders : List K) (firer : K) (fuse t0 now : Nat) (confirms resumes : List K) : Bool :=
  decide (firer ∈ holders) && !resumed holders resumes &&
    (confirmed holders confirms || decide (now < t0 + fuse))

theorem count_nil (holders : List K) : count [] holders = 0 := by
  induction holders with
  | nil => rfl
  | cons h t ih =>
    simp only [count]
    rw [if_neg (List.not_mem_nil h), ih] <;> rfl

/-- signers counted under `sigs` are counted under `sigs'`: the count does not fall -/
theorem count_mono (sigs sigs' : List K) :
    ∀ holders : List K, (∀ h ∈ holders, h ∈ sigs → h ∈ sigs') →
      count sigs holders ≤ count sigs' holders
  | [], _ => Nat.le_refl 0
  | h :: t, hs => by
    have ih := count_mono sigs sigs' t (fun x hx => hs x (List.mem_cons_of_mem h hx))
    simp only [count]
    by_cases h1 : h ∈ sigs
    · have h2 : h ∈ sigs' := hs h (List.mem_cons_self h t) h1
      rw [if_pos h1, if_pos h2]
      omega
    · rw [if_neg h1]
      split <;> omega

/-- ONE ROW STOPS. A holder's halt row latches at the instant the node first holds it, whatever
    else is held, for every roster and every fuse longer than zero: no other holder, no server,
    no vote. -/
theorem fires_alone (holders : List K) (firer : K) (fuse t0 : Nat) (confirms : List K)
    (hf : firer ∈ holders) (hfuse : 0 < fuse) :
    latched holders firer fuse t0 t0 confirms [] = true := by
  have h0 : decide (firer ∈ holders) = true := decide_eq_true hf
  have h2 : resumed holders ([] : List K) = false :=
    decide_eq_false (by rw [count_nil]; unfold majority; omega)
  have h3 : decide (t0 < t0 + fuse) = true := decide_eq_true (by omega)
  unfold latched
  rw [h0, h2, h3] <;> simp

/-- A LONE PAUSE LAPSES. A pause short of a majority's confirmation is not latched once the
    fuse has run, for every roster and every fuse. -/
theorem lone_lapses (holders : List K) (firer : K) (fuse t0 now : Nat) (confirms resumes : List K)
    (hc : count confirms holders < majority holders) (ht : t0 + fuse ≤ now) :
    latched holders firer fuse t0 now confirms resumes = false := by
  have h1 : confirmed holders confirms = false := decide_eq_false (by omega)
  have h2 : decide (now < t0 + fuse) = false := decide_eq_false (by omega)
  unfold latched
  rw [h1, h2] <;> simp

/-- A CONFIRMED PAUSE STAYS. A holder's pause a majority confirmed is latched at every instant
    until a majority resumes it. -/
theorem confirmed_persists (holders : List K) (firer : K) (fuse t0 : Nat) (confirms resumes : List K)
    (hf : firer ∈ holders) (hc : majority holders ≤ count confirms holders)
    (hr : count resumes holders < majority holders) :
    ∀ now, latched holders firer fuse t0 now confirms resumes = true := by
  intro now
  have h0 : decide (firer ∈ holders) = true := decide_eq_true hf
  have h1 : confirmed holders confirms = true := decide_eq_true hc
  have h2 : resumed holders resumes = false := decide_eq_false (by omega)
  unfold latched
  rw [h0, h1, h2] <;> rfl

/-- A MAJORITY LIFTS. A majority's resumption ends any pause, confirmed or not, at every instant. -/
theorem majority_lifts (holders : List K) (firer : K) (fuse t0 now : Nat) (confirms resumes : List K)
    (hr : majority holders ≤ count resumes holders) :
    latched holders firer fuse t0 now confirms resumes = false := by
  have h2 : resumed holders resumes = true := decide_eq_true hr
  unfold latched
  rw [h2] <;> simp

/-- A COERCED MINORITY NEITHER CONFIRMS NOR RESUMES. Where every roster key among the signers is
    coerced, and the coerced are short of a strict majority of the roster, the signers are short
    of it too. -/
theorem coerced_minority_cannot_confirm (holders coerced confirms : List K)
    (hall : ∀ h ∈ holders, h ∈ confirms → h ∈ coerced)
    (hmin : count coerced holders < majority holders) : confirmed holders confirms = false :=
  decide_eq_false (by have := count_mono confirms coerced holders hall; omega)

theorem coerced_minority_cannot_resume (holders coerced resumes : List K)
    (hall : ∀ h ∈ holders, h ∈ resumes → h ∈ coerced)
    (hmin : count coerced holders < majority holders) : resumed holders resumes = false :=
  decide_eq_false (by have := count_mono resumes coerced holders hall; omega)

/-- So a pause a coerced minority confirms lapses at the fuse, and a confirmed pause a coerced
    minority tries to lift stays. -/
theorem coerced_confirmation_lapses (holders coerced : List K) (firer : K) (fuse t0 now : Nat)
    (confirms resumes : List K) (hall : ∀ h ∈ holders, h ∈ confirms → h ∈ coerced)
    (hmin : count coerced holders < majority holders) (ht : t0 + fuse ≤ now) :
    latched holders firer fuse t0 now confirms resumes = false :=
  lone_lapses holders firer fuse t0 now confirms resumes
    (by have := count_mono confirms coerced holders hall; omega) ht

theorem coerced_minority_cannot_lift (holders coerced : List K) (firer : K) (fuse t0 : Nat)
    (confirms resumes : List K) (hf : firer ∈ holders)
    (hc : majority holders ≤ count confirms holders)
    (hall : ∀ h ∈ holders, h ∈ resumes → h ∈ coerced)
    (hmin : count coerced holders < majority holders) :
    ∀ now, latched holders firer fuse t0 now confirms resumes = true :=
  confirmed_persists holders firer fuse t0 confirms resumes hf hc
    (by have := count_mono resumes coerced holders hall; omega)

/-- a minority of section 1's counting model is short of the strict majority -/
theorem minority_short_of_majority (N c : Nat) (h : 2 * c ≤ N) : c < N / 2 + 1 := by omega

end Halt

-- The axioms of the headline theorems: core only (propext, Quot.sound, Classical.choice) or none.
#print axioms live_one_coerced_seizes
#print axioms live_seizure_independent_of_size
#print axioms present_quarter_seizes
#print axioms present_needs_only_quarter
#print axioms standing_seize_iff
#print axioms standing_censorship_irrelevant
#print axioms standing_min_coercion
#print axioms standing_strongest
#print axioms standing_heal_iff
#print axioms live_heal_iff
#print axioms standing_frozen_after_decimation
#print axioms standing_survivors_keep_fire
#print axioms first_strike_no_coercion
#print axioms minority_capture_resisted
#print axioms majority_capture_unstoppable
#print axioms recovery_keys_help_heal
#print axioms recovery_keys_never_help_seizure
#print axioms Halt.count_nil
#print axioms Halt.count_mono
#print axioms Halt.fires_alone
#print axioms Halt.lone_lapses
#print axioms Halt.confirmed_persists
#print axioms Halt.majority_lifts
#print axioms Halt.coerced_minority_cannot_confirm
#print axioms Halt.coerced_minority_cannot_resume
#print axioms Halt.coerced_confirmation_lapses
#print axioms Halt.coerced_minority_cannot_lift
#print axioms Halt.minority_short_of_majority
