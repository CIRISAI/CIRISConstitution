/-
  formal/trust_set/TrustSet.lean — the reader's pinned trust set

  "Who I trust" is one of the reader's options: it adds licensors, licensors of licensors, or a
  class of licensor (medical, legal, financial), and removes them — the shipped root included.

  CC 4.4.3.34: the pinned trust set is a graph and its roots are pluggable; a reader trusts an
  authority by hanging an acceptance edge off its own base, "added and removed freely"; the
  shipped root is the default entry, never the root. CC 2.4.1.3: a licence is a leaf — holding
  one never confers issuing one, and never confers trust. CC 4.1.1: a walk is capped at five hops.

  The model: a finite world of authorities, acceptance edges (each the signed row of the key it
  leaves), licence classes declared in charters, and licences. The reader's verdict on a licence
  is a function of the reader's OWN edges and the edges of the authorities those reach, within
  the depth the reader set, and of nothing else. Every theorem below is about that function.

  Core Lean 4.14, no Mathlib, no `sorry`, no axioms beyond core.
-/

namespace TrustSet

/-- a key: the reader, an authority, a licence holder; `0` is reserved for the reader -/
abbrev Key := Nat
/-- a licence class: medical, legal, financial, … -/
abbrev Class := Nat

/-- an acceptance edge: `from` trusts `to` as a licensor. `classes = []` is the wire's ABSENT
    `trust_classes` (every class the target declares); otherwise only the classes listed (on the
    wire a present list is non-empty; the empty list is refused at admission). `depth` is how far the trust walk may
    continue past `to` (0 = this authority alone, no licensors-of-licensors). -/
structure Accepts where
  src : Key
  dst : Key
  classes : List Class
  depth : Nat
  deriving DecidableEq, Repr

/-- a licence: authority `auth` licensed `holder` in class `cls` (CC 2.4.1.3) -/
structure Licence where
  auth : Key
  holder : Key
  cls : Class
  deriving DecidableEq, Repr

/-- the world the reader reads: every acceptance edge (its own and every authority's, replicated
    rows), every charter's declared classes, every licence -/
structure World where
  edges : List Accepts
  charter : Key → List Class      -- the classes an authority's charter declares (CC 2.4.1.3)
  licences : List Licence

def reader : Key := 0
/-- the CC 4.1.1 traversal cap -/
def hopCap : Nat := 5

/-- an edge admits a class when it lists it, or lists nothing -/
def Accepts.admits (e : Accepts) (c : Class) : Bool := e.classes.isEmpty || e.classes.contains c

/-- the walk, structural on a fuel so the kernel can run it: `walk w f k c b a` says that from key
    `k`, with budget `b` hops left, the reader's walk reaches authority `a` for class `c`. A step
    uses an edge that leaves `k`, admits `c`, and whose own `depth` bounds the rest of the walk. -/
def walk (w : World) : Nat → Key → Class → Nat → Key → Bool
  | 0, _, _, _, _ => false
  | f + 1, k, c, b, a =>
      match b with
      | 0 => false
      | b + 1 => w.edges.any (fun e =>
          e.src == k && e.admits c && (e.dst == a || walk w f e.dst c (min b e.depth) a))

/-- `reaches w k c n a`: the walk from `k` with `n` hops of budget (and `n` of fuel, which is
    never the binding bound: the budget falls at least as fast) -/
def reaches (w : World) (k : Key) (c : Class) (n : Nat) (a : Key) : Bool := walk w n k c n a

/-- the reader honours a licence iff its own walk, from its own base, within the cap, reaches
    the issuing authority for the licence's class, and that authority's charter declares the
    class -/
def honours (w : World) (l : Licence) : Bool :=
  (w.charter l.auth).contains l.cls && reaches w reader l.cls hopCap l.auth

/-! ## The one lemma the rest rests on

  The walk is monotone in two things at once: more edges never reach less, and more budget never
  reaches less. Stated once with an explicit bound so the inner call, whose budget is
  `min n e.depth`, is covered by the induction. -/

private theorem bool_and_left {a b : Bool} (h : (a && b) = true) : a = true := by
  cases a <;> simp at h ⊢
private theorem bool_and_right {a b : Bool} (h : (a && b) = true) : b = true := by
  cases a <;> simp at h ⊢; exact h

theorem walk_mono (w w' : World) (hsub : ∀ e ∈ w.edges, e ∈ w'.edges) (c : Class) (a : Key) :
    ∀ f f' b b' k, f ≤ f' → b ≤ b' → walk w f k c b a = true → walk w' f' k c b' a = true := by
  intro f
  induction f with
  | zero => intro f' b b' k _ _ h; simp [walk] at h
  | succ f ih =>
    intro f' b b' k hf hb h
    cases f' with
    | zero => exact absurd hf (Nat.not_succ_le_zero f)
    | succ f' =>
      cases b with
      | zero => simp [walk] at h
      | succ b =>
        cases b' with
        | zero => exact absurd hb (Nat.not_succ_le_zero b)
        | succ b' =>
          simp only [walk] at h ⊢
          rw [List.any_eq_true] at h ⊢
          obtain ⟨e, he, hp⟩ := h
          refine ⟨e, hsub e he, ?_⟩
          have h12 := bool_and_left hp
          have h3 := bool_and_right hp
          have h1 := bool_and_left h12
          have h2 := bool_and_right h12
          rw [h1, h2]
          simp only [Bool.true_and]
          cases hd : (e.dst == a) with
          | true => simp
          | false =>
            rw [hd] at h3
            simp only [Bool.false_or] at h3
            have hle : min b e.depth ≤ min b' e.depth :=
              Nat.le_min.mpr ⟨Nat.le_trans (Nat.min_le_left _ _) (Nat.le_of_succ_le_succ hb), Nat.min_le_right _ _⟩
            simp [ih f' (min b e.depth) (min b' e.depth) e.dst (Nat.le_of_succ_le_succ hf) hle h3]

theorem reaches_mono_gen (w w' : World) (hsub : ∀ e ∈ w.edges, e ∈ w'.edges) (c : Class) (a : Key) :
    ∀ m n k, m ≤ n → reaches w k c m a = true → reaches w' k c n a = true := by
  intro m n k hmn h
  exact walk_mono w w' hsub c a m n m n k hmn hmn h

/-- more edges, more reach -/
theorem reaches_mono (w w' : World) (hsub : ∀ e ∈ w.edges, e ∈ w'.edges)
    (k : Key) (c : Class) (n : Nat) (a : Key) (h : reaches w k c n a = true) :
    reaches w' k c n a = true :=
  reaches_mono_gen w w' hsub c a n n k (Nat.le_refl n) h

/-- more budget, more reach -/
theorem reaches_mono_budget (w : World) (k : Key) (c : Class) (m n : Nat) (hmn : m ≤ n) (a : Key)
    (h : reaches w k c m a = true) : reaches w k c n a = true :=
  reaches_mono_gen w w (fun _ he => he) c a m n k hmn h

/-- the same edges, the same reach, whatever else the world holds -/
theorem reaches_same_edges (w w' : World) (he : ∀ e, e ∈ w.edges ↔ e ∈ w'.edges)
    (k : Key) (c : Class) (n : Nat) (a : Key) : reaches w k c n a = reaches w' k c n a := by
  have h1 := reaches_mono w w' (fun e h => (he e).mp h) k c n a
  have h2 := reaches_mono w' w (fun e h => (he e).mpr h) k c n a
  cases hx : reaches w k c n a <;> cases hy : reaches w' k c n a
  · rfl
  · exact absurd (h2 hy) (by simp [hx])
  · exact absurd (h1 hx) (by simp [hy])
  · rfl

/-! ## T1. Nothing is honoured without the reader's own edge

  Every honoured licence rests on an edge that leaves the reader. Delete the reader's edges and
  the verdict is `false` for every licence, whatever the rest of the graph says. -/

theorem reaches_needs_an_edge_from (w : World) (k : Key) (c : Class) (n : Nat) (a : Key)
    (h : reaches w k c n a = true) : ∃ e ∈ w.edges, e.src = k := by
  unfold reaches at h
  cases n with
  | zero => simp [walk] at h
  | succ n =>
    simp only [walk] at h
    rw [List.any_eq_true] at h
    obtain ⟨e, he, hp⟩ := h
    refine ⟨e, he, ?_⟩
    have h1 := bool_and_left (bool_and_left hp)
    exact beq_iff_eq.mp h1

/-- the reader's verdict needs the reader's own edge -/
theorem no_trust_without_my_edge (w : World) (l : Licence) (h : honours w l = true) :
    ∃ e ∈ w.edges, e.src = reader := by
  unfold honours at h
  exact reaches_needs_an_edge_from w reader l.cls hopCap l.auth (bool_and_right h)

/-- a world whose reader has no edge honours nothing -/
theorem empty_set_honours_nothing (w : World) (hno : ∀ e ∈ w.edges, e.src ≠ reader) (l : Licence) :
    honours w l = false := by
  cases hh : honours w l with
  | false => rfl
  | true =>
    obtain ⟨e, he, hs⟩ := no_trust_without_my_edge w l hh
    exact absurd hs (hno e he)

/-! ## T2. A licence confers no trust

  The walk reads acceptance edges only. Licences are not edges: adding any licence to the world,
  or removing every one, changes no reach. Holding a licence from A makes nobody a licensor the
  reader trusts (CC 2.4.1.3: a licence is a leaf; I4 of `formal/authority_tree`). -/

theorem licences_move_no_reach (w : World) (ls : List Licence) (k : Key) (c : Class) (n : Nat) (a : Key) :
    reaches { w with licences := ls } k c n a = reaches w k c n a :=
  reaches_same_edges { w with licences := ls } w (fun _ => Iff.rfl) k c n a

/-- the verdict on a licence does not depend on which other licences exist -/
theorem licence_confers_no_trust (w : World) (ls : List Licence) (l : Licence) :
    honours { w with licences := ls } l = honours w l := by
  unfold honours; rw [licences_move_no_reach]

/-! ## T3. The shipped root is one entry

  Removing the edge to the shipped root removes exactly what reached only through it; what the
  reader reaches through another of its edges is reached still, because the walk is monotone in
  the edge list. -/

/-- remove one edge -/
def without (w : World) (x : Accepts) : World := { w with edges := w.edges.filter (fun e => e != x) }

theorem without_sub (w : World) (x : Accepts) : ∀ e ∈ (without w x).edges, e ∈ w.edges := by
  intro e he; simp [without, List.mem_filter] at he; exact he.1

/-- removing an edge never adds reach -/
theorem removal_only_removes (w : World) (x : Accepts) (l : Licence)
    (h : honours (without w x) l = true) : honours w l = true := by
  unfold honours at h ⊢
  have hc := bool_and_left h
  have hr := bool_and_right h
  simp only [without] at hc
  rw [hc]
  simp only [Bool.true_and]
  exact reaches_mono (without w x) w (without_sub w x) reader l.cls hopCap l.auth hr

/-! ## T4. Class trust

  An edge that lists classes admits exactly those; an edge that lists none admits what the
  target declares. So "trust A for medical" honours A's medical licences and none of A's legal
  ones, through that edge. -/

theorem class_edge_admits_listed (e : Accepts) (c : Class) (hc : e.classes.contains c = true) :
    e.admits c = true := by
  unfold Accepts.admits; rw [hc]; cases e.classes.isEmpty <;> rfl

theorem class_edge_refuses_unlisted (e : Accepts) (c : Class) (hne : e.classes ≠ [])
    (hc : e.classes.contains c = false) : e.admits c = false := by
  unfold Accepts.admits
  have hemp : e.classes.isEmpty = false := by
    cases h : e.classes with
    | nil => exact absurd h hne
    | cons _ _ => rfl
  rw [hemp, hc]; rfl

/-- and the charter is the second gate: a class the authority's charter does not declare is never
    honoured, whatever the reader's edges say -/
theorem undeclared_class_never_honoured (w : World) (l : Licence)
    (h : (w.charter l.auth).contains l.cls = false) : honours w l = false := by
  unfold honours; rw [h]; rfl

/-! ## T5. Depth

  More budget never reaches less (`reaches_mono_budget`), so an edge's `depth` can only lower the
  walk past that authority, and the global cap of five (CC 4.1.1) is the outer bound: the verdict
  is the walk at the cap. -/

theorem verdict_is_the_capped_walk (w : World) (l : Licence) :
    honours w l = ((w.charter l.auth).contains l.cls && reaches w reader l.cls hopCap l.auth) := rfl

/-! ## T6. Determinism: order never matters

  The verdict reads the edge list as a set: permuting the edges changes nothing. -/

theorem reaches_perm (w w' : World) (h : ∀ e, e ∈ w.edges ↔ e ∈ w'.edges)
    (k : Key) (c : Class) (n : Nat) (a : Key) : reaches w k c n a = reaches w' k c n a := by
  have h1 := reaches_mono w w' (fun e he => (h e).mp he) k c n a
  have h2 := reaches_mono w' w (fun e he => (h e).mpr he) k c n a
  cases hx : reaches w k c n a <;> cases hy : reaches w' k c n a
  · rfl
  · exact absurd (h2 hy) (by simp [hx])
  · exact absurd (h1 hx) (by simp [hy])
  · rfl

/-! ## The worked world: the clause as a run

  The reader ships with one edge, to the CIRIS root (key 1), every class, depth 5. A hospital
  board (key 2) declares the medical class and licenses a clinician (key 10). The reader adds
  "medical under the board" as its own edge, then removes the CIRIS root. The clinician's medical
  licence is honoured before and after; the board's legal licence (key 11) never is; a licence
  from an authority the reader never trusted (key 3 licensing key 12) never is. -/

def ciris : Key := 1
def board : Key := 2
def stranger : Key := 3
def medical : Class := 1
def legal : Class := 2

def rootEdge : Accepts := ⟨reader, ciris, [], 5⟩
def boardEdge : Accepts := ⟨reader, board, [medical], 0⟩

def charter0 : Key → List Class
  | 1 => [medical, legal]
  | 2 => [medical, legal]
  | 3 => [medical]
  | _ => []

def clinician : Licence := ⟨board, 10, medical⟩
def boardLegal : Licence := ⟨board, 11, legal⟩
def strangerMed : Licence := ⟨stranger, 12, medical⟩

/-- as shipped: the root alone -/
def shipped : World := ⟨[rootEdge], charter0, [clinician, boardLegal, strangerMed]⟩
/-- the reader added the board for medical -/
def withBoard : World := ⟨[rootEdge, boardEdge], charter0, shipped.licences⟩
/-- and removed the CIRIS root -/
def withoutCiris : World := without withBoard rootEdge

theorem shipped_trusts_no_board : honours shipped clinician = false := by decide
theorem board_added : honours withBoard clinician = true := by decide
theorem board_legal_not_trusted : honours withBoard boardLegal = false := by decide
theorem stranger_never : honours withBoard strangerMed = false := by decide
/-- the root removed: the reader's own medical trust stands -/
theorem root_removed_board_stands : honours withoutCiris clinician = true := by decide
theorem root_removed_edges : withoutCiris.edges = [boardEdge] := by decide

/-- licensors of licensors: the board trusts a college (key 4) for medical; with depth 1 on the
    reader's edge, the college's licence (key 13) is honoured; with depth 0 it is not -/
def college : Key := 4
def collegeMed : Licence := ⟨college, 13, medical⟩
def boardTrustsCollege : Accepts := ⟨board, college, [medical], 0⟩
def charter1 : Key → List Class
  | 4 => [medical]
  | k => charter0 k
def deep : World := ⟨[⟨reader, board, [medical], 1⟩, boardTrustsCollege], charter1, [collegeMed]⟩
def shallow : World := ⟨[⟨reader, board, [medical], 0⟩, boardTrustsCollege], charter1, [collegeMed]⟩

theorem licensor_of_licensor_at_depth_one : honours deep collegeMed = true := by decide
theorem licensor_of_licensor_cut_at_depth_zero : honours shallow collegeMed = false := by decide

/-! ## T7. Removal is exact: what came through the removed edge goes, and nothing else

  A *path* is the list of edges the walk takes: each leaves the key the walk stands on, admits the
  class, and spends one hop; past it the budget is the lesser of what is left and the edge's own
  `depth`; the last edge lands on the target. `reaches` is true exactly when such a path exists
  (`reaches_iff_path`). A licence *came through* an edge `x` when it is honoured and every path the
  reader's walk can take to its authority uses `x`. Removing `x` takes away exactly the licences
  that came through it (`removal_removes_exactly`), keeps every licence some path reaches without
  `x` (`removal_keeps_what_avoids`), and the same holds for every authority the walk reaches
  (`reach_removal_exact`), for every world and every edge. -/

/-- `PathOk es k c b a p`: `p` is a walk over the edges `es` from `k` to `a` for class `c` within
    budget `b` -/
def PathOk (es : List Accepts) : Key → Class → Nat → Key → List Accepts → Prop
  | _, _, _, _, [] => False
  | k, c, b, a, e :: p => ∃ b', b = b' + 1 ∧ e ∈ es ∧ e.src = k ∧ e.admits c = true ∧
      ((e.dst = a ∧ p = []) ∨ PathOk es e.dst c (min b' e.depth) a p)

theorem walk_to_path (w : World) (c : Class) (a : Key) :
    ∀ f b k, walk w f k c b a = true → ∃ p, PathOk w.edges k c b a p := by
  intro f
  induction f with
  | zero => intro b k h; simp [walk] at h
  | succ f ih =>
    intro b k h
    cases b with
    | zero => simp [walk] at h
    | succ b =>
      simp only [walk] at h
      rw [List.any_eq_true] at h
      obtain ⟨e, he, hp⟩ := h
      have h12 := bool_and_left hp
      have h3 := bool_and_right hp
      have h1 := beq_iff_eq.mp (bool_and_left h12)
      have h2 := bool_and_right h12
      cases hd : (e.dst == a) with
      | true =>
        exact ⟨[e], b, rfl, he, h1, h2, Or.inl ⟨beq_iff_eq.mp hd, rfl⟩⟩
      | false =>
        rw [hd] at h3
        simp only [Bool.false_or] at h3
        obtain ⟨p, hp'⟩ := ih (min b e.depth) e.dst h3
        exact ⟨e :: p, b, rfl, he, h1, h2, Or.inr hp'⟩

theorem path_to_walk (w : World) (c : Class) (a : Key) :
    ∀ f b k p, b ≤ f → PathOk w.edges k c b a p → walk w f k c b a = true := by
  intro f
  induction f with
  | zero =>
    intro b k p hb hp
    have hb0 : b = 0 := Nat.le_zero.mp hb
    subst hb0
    cases p with
    | nil => exact absurd hp id
    | cons e p =>
      obtain ⟨b', hb', _⟩ := hp
      exact absurd hb' (by omega)
  | succ f ih =>
    intro b k p hb hp
    cases p with
    | nil => exact absurd hp id
    | cons e p =>
      obtain ⟨b', hb', he, hs, hadm, hrest⟩ := hp
      subst hb'
      simp only [walk]
      rw [List.any_eq_true]
      refine ⟨e, he, ?_⟩
      have hs' : (e.src == k) = true := beq_iff_eq.mpr hs
      rw [hs', hadm]
      simp only [Bool.true_and]
      cases hrest with
      | inl hl => simp [hl.1]
      | inr hr =>
        have hle : min b' e.depth ≤ f := Nat.le_trans (Nat.min_le_left _ _) (by omega)
        simp [ih (min b' e.depth) e.dst p hle hr]

/-- the walk reaches `a` exactly when a path does -/
theorem reaches_iff_path (w : World) (k : Key) (c : Class) (n : Nat) (a : Key) :
    reaches w k c n a = true ↔ ∃ p, PathOk w.edges k c n a p := by
  constructor
  · intro h; exact walk_to_path w c a n n k h
  · intro ⟨p, hp⟩; exact path_to_walk w c a n n k p (Nat.le_refl n) hp

/-- a path over the edges less `x` is a path over all the edges that does not use `x` -/
theorem path_without_iff (es : List Accepts) (x : Accepts) :
    ∀ p k c b a, PathOk (es.filter (fun e => e != x)) k c b a p ↔ (PathOk es k c b a p ∧ x ∉ p) := by
  intro p
  induction p with
  | nil => intro k c b a; simp [PathOk]
  | cons e p ih =>
    intro k c b a
    simp only [PathOk, List.mem_filter, List.mem_cons, not_or]
    constructor
    · intro ⟨b', hb', ⟨he, hne⟩, hs, hadm, hrest⟩
      have hex : e ≠ x := by simpa using hne
      cases hrest with
      | inl hl =>
        exact ⟨⟨b', hb', he, hs, hadm, Or.inl hl⟩, fun h => hex h.symm, by rw [hl.2]; simp⟩
      | inr hr =>
        have := (ih e.dst c (min b' e.depth) a).mp hr
        exact ⟨⟨b', hb', he, hs, hadm, Or.inr this.1⟩, fun h => hex h.symm, this.2⟩
    · intro ⟨⟨b', hb', he, hs, hadm, hrest⟩, hxe, hxp⟩
      have hne : (e != x) = true := by simpa using (fun h : e = x => hxe h.symm)
      cases hrest with
      | inl hl => exact ⟨b', hb', ⟨he, hne⟩, hs, hadm, Or.inl hl⟩
      | inr hr => exact ⟨b', hb', ⟨he, hne⟩, hs, hadm, Or.inr ((ih e.dst c (min b' e.depth) a).mpr ⟨hr, hxp⟩)⟩

/-- after removing `x`, an authority is reached exactly when some path reached it without `x` -/
theorem reach_removal_exact (w : World) (x : Accepts) (k : Key) (c : Class) (n : Nat) (a : Key) :
    reaches (without w x) k c n a = true ↔ ∃ p, PathOk w.edges k c n a p ∧ x ∉ p := by
  rw [reaches_iff_path]
  simp only [without]
  constructor
  · intro ⟨p, hp⟩; exact ⟨p, (path_without_iff w.edges x p k c n a).mp hp⟩
  · intro ⟨p, hp⟩; exact ⟨p, (path_without_iff w.edges x p k c n a).mpr hp⟩

/-- the reader's verdict after removing `x`: honoured before, by a path that avoids `x` -/
theorem removal_exact (w : World) (x : Accepts) (l : Licence) :
    honours (without w x) l = true ↔
      (honours w l = true ∧ ∃ p, PathOk w.edges reader l.cls hopCap l.auth p ∧ x ∉ p) := by
  unfold honours
  have hch : (without w x).charter = w.charter := rfl
  rw [hch]
  cases hc : (w.charter l.auth).contains l.cls with
  | false => simp
  | true =>
    simp only [Bool.true_and]
    rw [reach_removal_exact, reaches_iff_path]
    constructor
    · intro ⟨p, hp, hx⟩; exact ⟨⟨p, hp⟩, p, hp, hx⟩
    · intro ⟨_, p, hp, hx⟩; exact ⟨p, hp, hx⟩

/-- what a path reaches without `x` stays honoured when `x` is removed -/
theorem removal_keeps_what_avoids (w : World) (x : Accepts) (l : Licence) (h : honours w l = true)
    (p : List Accepts) (hp : PathOk w.edges reader l.cls hopCap l.auth p) (hx : x ∉ p) :
    honours (without w x) l = true :=
  (removal_exact w x l).mpr ⟨h, p, hp, hx⟩

/-- a licence came through `x`: it is honoured, and every path to its authority uses `x` -/
def CameThrough (w : World) (x : Accepts) (l : Licence) : Prop :=
  honours w l = true ∧ ∀ p, PathOk w.edges reader l.cls hopCap l.auth p → x ∈ p

/-- removing `x` takes away exactly the licences that came through it, and nothing else -/
theorem removal_removes_exactly (w : World) (x : Accepts) (l : Licence) :
    (honours w l = true ∧ honours (without w x) l = false) ↔ CameThrough w x l := by
  constructor
  · intro ⟨h, hn⟩
    refine ⟨h, fun p hp => ?_⟩
    apply Classical.byContradiction
    intro hx
    have := removal_keeps_what_avoids w x l h p hp hx
    rw [hn] at this; exact Bool.false_ne_true this
  · intro ⟨h, hall⟩
    refine ⟨h, ?_⟩
    cases hn : honours (without w x) l with
    | false => rfl
    | true =>
      obtain ⟨_, p, hp, hx⟩ := (removal_exact w x l).mp hn
      exact absurd (hall p hp) hx

/-- and what did not come through it is untouched: honoured after exactly when honoured before -/
theorem removal_nothing_else (w : World) (x : Accepts) (l : Licence) (hn : ¬ CameThrough w x l) :
    honours (without w x) l = honours w l := by
  cases hb : honours w l with
  | false =>
    cases ha : honours (without w x) l with
    | false => rfl
    | true => rw [removal_only_removes w x l ha] at hb; exact absurd hb (by decide)
  | true =>
    cases ha : honours (without w x) l with
    | true => rfl
    | false => exact absurd ((removal_removes_exactly w x l).mp ⟨hb, ha⟩) hn

/-- the worked world: the clinician's licence did not come through the CIRIS root edge -/
theorem clinician_not_through_root : ¬ CameThrough withBoard rootEdge clinician := by
  intro ⟨_, hall⟩
  have hp : PathOk withBoard.edges reader clinician.cls hopCap clinician.auth [boardEdge] :=
    ⟨4, rfl, by decide, rfl, by decide, Or.inl ⟨rfl, rfl⟩⟩
  exact absurd (hall _ hp) (by decide)

end TrustSet

-- The axioms of the headline theorems: core only (propext, Quot.sound, Classical.choice) or none.
#print axioms TrustSet.reaches_mono
#print axioms TrustSet.reaches_mono_budget
#print axioms TrustSet.reaches_same_edges
#print axioms TrustSet.no_trust_without_my_edge
#print axioms TrustSet.empty_set_honours_nothing
#print axioms TrustSet.licence_confers_no_trust
#print axioms TrustSet.removal_only_removes
#print axioms TrustSet.class_edge_admits_listed
#print axioms TrustSet.class_edge_refuses_unlisted
#print axioms TrustSet.undeclared_class_never_honoured
#print axioms TrustSet.verdict_is_the_capped_walk
#print axioms TrustSet.root_removed_board_stands
#print axioms TrustSet.reaches_iff_path
#print axioms TrustSet.path_without_iff
#print axioms TrustSet.reach_removal_exact
#print axioms TrustSet.removal_exact
#print axioms TrustSet.removal_keeps_what_avoids
#print axioms TrustSet.removal_removes_exactly
#print axioms TrustSet.removal_nothing_else
#print axioms TrustSet.clinician_not_through_root
