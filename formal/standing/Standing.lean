/-
  formal/standing/Standing.lean — standing over a row that names another person

  CC 2.1: a key listed in subject_key_ids holds consent authority over the row (it may withdraw it
  and emit consent about it). CC 3.4.5: the subject of a row holds standing to file reconsideration
  and is promised a read over the rows it is party to. CC 6.1.5.3 / 5.2: a bounded cohort's rows
  reach its members and nobody else. CC 2.4.1.1: a subject may not withdraw an adverse record about
  itself (capacity, detection, licensure, revocation; the accountability record), only contest it;
  a cosigned row is undone only cosigned (Rule 0).

  The question this file settles: whom may a row at a bounded scope name? Three admission policies
  are compared on one world: the loose reading (any key), the strict reading (only the producer),
  and the audience rule (only keys the row reaches: members of the cohort by the roster fold at the
  row's instant, or the key the family delivers the row to). The audience rule is the one under
  which standing always comes with reach and a community can still speak about its own members.

  The second question, the steward's (2026-11-01): when is retraction by the person named not
  available? Three kinds of statement about a person are told apart: an authority's act under a
  declared legal-weight class (a conviction, a licence), a duty-holder's record on the accountability
  trail (a harm report and the action on it, a hard case, a slashing verdict, a measured capacity),
  and peer speech. A person retracts peer speech about themself and only contests the other two; an
  affiliation never retracts a statement about itself. The good-faith warning has a channel the
  accused cannot close: filed with the room's named moderator it is a duty-holder's record.

  The third question: once the person named has taken peer speech back, who still reads it? Three
  answers are compared: nobody, the room with the retraction beside it, and the speaker alone. The
  speaker alone is the one under which the retraction removes something and the speaker keeps
  their own words, which they may still file with a duty-holder (CC 2.4.1.1, 6.1.5).

  The fourth question, the steward's (2026-12-01): who withdraws a row an agent signed, its trace
  included? Its own key (rule 1), and its owner (rule 5) under three guards: the owner is the
  agent's one live owner, it holds an owner-binding in force that is in the row's own past, and it
  is the only granter in force over the agent. Two live owners leave the agent with no owner, an
  ended or later binding withdraws nothing, and the agent's own withdrawal does not change. No
  rule of 1 to 5 reaches a cosigned row (Rule 0).

  Core Lean 4.14, no Mathlib, no `sorry`, no axioms beyond core.
-/

namespace Standing

abbrev Key := Nat
abbrev Instant := Nat

inductive Kind | scores | delegatesTo | cosigned
  deriving DecidableEq, Repr

/-- the three kinds of statement about a person (CC 2.4.1.1, 4.5.5):
    * `peer` — one party's own claim or opinion about another, under no duty;
    * `dutyRecord` — a record made under a named duty on the accountability trail: a harm report
      filed with the named moderator and the action on it, a hard case, a slashing verdict, a
      measured capacity or detection;
    * `authorityAct` — an act of a body under a declared legal-weight class: a conviction, a
      licence, a revocation;
    * `ownRecord` — a producer's own record of its acts, an agent's trace: a person named in it
      withdraws consent, never the row (the kept list). -/
inductive Statement | peer | dutyRecord | authorityAct | ownRecord
  deriving DecidableEq, Repr

/-- whose standing applies: a person has consent over what is said about them; an affiliation
    (a business, a court, a professional body) has duties and no such consent (CC 4.4.3.12) -/
inductive SubjectKind | person | affiliation
  deriving DecidableEq, Repr

/-- a cohort is its roster fold: who is a member at an instant (CC 3.1.3.2; the same fold every
    bounded-scope door uses) -/
structure Cohort where
  members : Instant → List Key

structure Row where
  producer : Key
  cohort : Nat                 -- 0 = federation (everyone); n ≥ 1 indexes a bounded cohort
  instant : Instant            -- asserted_at
  kind : Kind
  subjects : List Key          -- subject_key_ids
  deliveredTo : List Key       -- the key the family delivers the row to (invitee, recipient, own node)
  statement : Statement        -- what kind of statement about its subject the row is
  subjectKind : SubjectKind    -- whether the named subject is a person or an affiliation
  reporterShielded : Bool      -- a duty-holder's record may shield the reporter's identity and content
  deriving Repr

structure World where
  everyone : List Key
  cohorts : List Cohort

def membersAt (w : World) (c : Nat) (t : Instant) : List Key :=
  match w.cohorts.get? (c - 1) with
  | some co => co.members t
  | none => []

/-- who the row reaches: everyone at federation scope; at a bounded scope the cohort's members at
    the row's instant, plus the key the family delivers it to -/
def audience (w : World) (r : Row) : List Key :=
  (if r.cohort = 0 then w.everyone else membersAt w r.cohort r.instant) ++ r.deliveredTo

def reaches (w : World) (r : Row) (k : Key) : Bool := (audience w r).contains k

/-- an owner-binding of an `agent` key, as a rule-5 withdrawal reads it (CC 2.4.1.1, CC 3.2):
    `inTargetPast` — the binding is in the target row's own past, so the row was signed under it;
    `inForce` — no end of it is in the past of the withdrawal, read at the head the withdrawal names -/
structure Binding where
  owner : Key
  agent : Key
  inTargetPast : Bool
  inForce : Bool
  deriving Repr

/-- the ownership a withdrawal reads: which keys are `agent` keys, and the owner-bindings held -/
structure Owners where
  isAgent : Key → Bool
  bindings : List Binding

/-- the owners of `a` whose binding is in force at the head the withdrawal names -/
def liveOwners (o : Owners) (a : Key) : List Key :=
  (o.bindings.filter (fun b => b.agent == a && b.inForce)).map (·.owner)

/-- rule 5: the target's signer is an `agent` key; `k` holds a binding of it in force that is in the
    target's own past; and every live owner of it is `k`, so `k` is its one live owner and the only
    granter in force over it. A cosigned row is out of reach (Rule 0). -/
def ownerWithdraws (o : Owners) (r : Row) (k : Key) : Bool :=
  o.isAgent r.producer && r.kind != .cosigned &&
  o.bindings.any (fun b => b.owner == k && b.agent == r.producer && b.inTargetPast && b.inForce) &&
  (liveOwners o r.producer).all (fun x => x == k)

/-- consent standing: the key is a listed subject (CC 2.1) -/
def hasStanding (r : Row) (k : Key) : Bool := r.subjects.contains k

/-! ## Three admission policies for a row naming another person -/

/-- the loose reading: any key may be named at any scope -/
def admitLoose (_ : World) (_ : Row) : Bool := true

/-- the strict reading: at a bounded scope a row names nobody but its producer -/
def admitStrict (_ : World) (r : Row) : Bool :=
  r.cohort = 0 || r.subjects.all (fun s => s == r.producer)

/-- the audience rule: every named subject is within the row's audience -/
def admitAudience (w : World) (r : Row) : Bool := r.subjects.all (fun s => reaches w r s)

/-! ## What a subject may do with a row about it -/

/-- the "unless" (CC 2.4.1.1): the producer withdraws its own row (rule 1) and the owner of an
    agent producer withdraws it under the guards of rule 5; a named person withdraws peer speech
    about themself (rule 2), and only contests a duty-holder's record, an authority's act, an
    agent's own record, or a cosigned act; an affiliation never withdraws a statement about itself;
    no single key withdraws a cosigned row (Rule 0) -/
def mayWithdraw (o : Owners) (r : Row) (k : Key) : Bool :=
  (k == r.producer && r.kind != .cosigned) ||
  ownerWithdraws o r k ||
  (hasStanding r k && r.subjectKind == .person && r.statement == .peer && r.kind != .cosigned)

/-- the second inviolable, refined: the person named always sees that the record exists, its kind,
    its consequence and who answers for it … -/
def seesExistence (w : World) (r : Row) (k : Key) : Bool := reaches w r k
/-- … and sees its full content and author unless a duty-holder's record shields the reporter -/
def seesContent (w : World) (r : Row) (k : Key) : Bool :=
  reaches w r k && !(r.statement == .dutyRecord && r.reporterShielded)

/-- contest: every subject, always (CC 3.4.5 reconsideration) -/
def mayContest (r : Row) (k : Key) : Bool := hasStanding r k

/-! ## Theorems -/

/-- under the audience rule, standing always comes with reach: a subject of an admitted row can
    see the row it may withdraw or contest (CC 3.4.5's promise, kept by construction) -/
theorem standing_reaches (w : World) (r : Row) (k : Key)
    (h : admitAudience w r = true) (hs : hasStanding r k = true) : reaches w r k = true := by
  unfold admitAudience at h; unfold hasStanding at hs
  have := List.all_eq_true.mp h k (List.mem_of_elem_eq_true hs)
  simpa using this

/-- a subject's contest path is never closed by the kind of row: whatever the row is, a listed
    subject may contest it -/
theorem contest_always_open (r : Row) (k : Key) (hs : hasStanding r k = true) :
    mayContest r k = true := hs

/-- a duty-holder's record is contest-only for the person named -/
theorem duty_record_is_contest_only (o : Owners) (r : Row) (k : Key) (hd : r.statement = .dutyRecord)
    (hk : k ≠ r.producer) (ho : ownerWithdraws o r k = false) : mayWithdraw o r k = false := by
  unfold mayWithdraw; simp [hd, hk, ho]

/-- an authority's act is contest-only for the person named -/
theorem authority_act_is_contest_only (o : Owners) (r : Row) (k : Key) (ha : r.statement = .authorityAct)
    (hk : k ≠ r.producer) (ho : ownerWithdraws o r k = false) : mayWithdraw o r k = false := by
  unfold mayWithdraw; simp [ha, hk, ho]

/-- an affiliation never retracts a statement about itself, whatever the statement is -/
theorem affiliation_never_retracts (o : Owners) (r : Row) (k : Key) (ha : r.subjectKind = .affiliation)
    (hk : k ≠ r.producer) (ho : ownerWithdraws o r k = false) : mayWithdraw o r k = false := by
  unfold mayWithdraw; simp [ha, hk, ho]

/-- a person retracts peer speech about themself: consent prevails between equals -/
theorem person_retracts_peer_speech (o : Owners) (r : Row) (k : Key) (hs : hasStanding r k = true)
    (hp : r.subjectKind = .person) (hpe : r.statement = .peer) (hc : r.kind ≠ .cosigned) :
    mayWithdraw o r k = true := by
  unfold mayWithdraw; simp [hs, hp, hpe, hc]

/-- the person named always sees that a record about them exists, under the audience rule -/
theorem named_person_sees_existence (w : World) (r : Row) (k : Key)
    (h : admitAudience w r = true) (hs : hasStanding r k = true) : seesExistence w r k = true :=
  standing_reaches w r k h hs

/-- content is withheld from the person named only where a duty-holder's record shields its
    reporter: peer speech and an authority's act are always fully visible -/
theorem content_withheld_only_by_a_shielded_duty_record (w : World) (r : Row) (k : Key)
    (h : seesExistence w r k = true) (hn : r.statement ≠ .dutyRecord) : seesContent w r k = true := by
  unfold seesContent; unfold seesExistence at h; simp [h, hn]

/-! ## The good-faith warning channel (CC 4.5.5)

  The same warning can be made two ways. As peer speech it is the person's to retract. Filed with
  the room's named moderator it is a duty-holder's record: the accused cannot close it, can contest
  it, and sees that it exists and what follows from it, while the reporter may be shielded. -/

/-- file a warning as a harm report with the named moderator: the same subject, now a duty record -/
def asReport (r : Row) (moderator : Key) (shield : Bool) : Row :=
  { r with producer := moderator, statement := .dutyRecord, reporterShielded := shield }

/-- the channel is never closed by the accused: a filed report is contest-only for them -/
theorem warning_channel_not_closable (o : Owners) (r : Row) (m k : Key) (shield : Bool) (hk : k ≠ m)
    (ho : ownerWithdraws o (asReport r m shield) k = false) :
    mayWithdraw o (asReport r m shield) k = false :=
  duty_record_is_contest_only o (asReport r m shield) k rfl hk ho

/-- and never closed to the accused: they may always contest it -/
theorem warning_channel_contestable (r : Row) (m : Key) (shield : Bool) (k : Key)
    (hs : hasStanding r k = true) : mayContest (asReport r m shield) k = true := by
  unfold asReport mayContest hasStanding at *; simpa using hs

/-- the filed report reaches the accused exactly where the warning would have: filing changes the
    duty, not the audience -/
theorem report_reaches_where_the_warning_did (w : World) (r : Row) (m : Key) (shield : Bool) (k : Key) :
    reaches w (asReport r m shield) k = reaches w r k := rfl

/-- a cosigned row is undone only cosigned: no single key withdraws it, its signer, an owner or a
    listed subject (Rule 0: rules 1 to 5 do not reach it) -/
theorem cosigned_undone_only_cosigned (o : Owners) (r : Row) (k : Key) (hc : r.kind = .cosigned) :
    mayWithdraw o r k = false := by
  unfold mayWithdraw ownerWithdraws; simp [hc]

/-! ## The owner's withdrawal (CC 2.4.1.1 rule 5) -/

/-- the three guards suffice: an owner whose binding of the agent signer is in force and in the
    row's own past, and who is its one live owner, withdraws the row (traces included) -/
theorem owner_withdraws_agent_row (o : Owners) (r : Row) (k : Key) (b : Binding)
    (hA : o.isAgent r.producer = true) (hc : r.kind ≠ .cosigned) (hb : b ∈ o.bindings)
    (hbo : b.owner = k) (hba : b.agent = r.producer) (hp : b.inTargetPast = true) (hf : b.inForce = true)
    (hsole : ∀ x ∈ liveOwners o r.producer, x = k) : mayWithdraw o r k = true := by
  have hany : o.bindings.any (fun b => b.owner == k && b.agent == r.producer && b.inTargetPast && b.inForce) = true :=
    List.any_eq_true.mpr ⟨b, hb, by simp [hbo, hba, hp, hf]⟩
  have hall : (liveOwners o r.producer).all (fun x => x == k) = true :=
    List.all_eq_true.mpr (fun x hx => by simp [hsole x hx])
  have hw : ownerWithdraws o r k = true := by
    unfold ownerWithdraws; simp [hA, hc, hany, hall]
  unfold mayWithdraw; simp [hw]

/-- the guards are needed: an owner withdraws under rule 5 only by a binding of its own over the
    signer that is both in the row's own past and in force. So an owner whose binding ended withdraws
    nothing, and a later owner nothing the agent signed before its binding -/
theorem owner_needs_a_binding_in_force_in_the_rows_past (o : Owners) (r : Row) (k : Key)
    (h : ownerWithdraws o r k = true) :
    ∃ b ∈ o.bindings, b.owner = k ∧ b.agent = r.producer ∧ b.inTargetPast = true ∧ b.inForce = true := by
  unfold ownerWithdraws at h
  simp only [Bool.and_eq_true] at h
  obtain ⟨b, hb, hp⟩ := List.any_eq_true.mp h.1.2
  simp only [Bool.and_eq_true, beq_iff_eq] at hp
  exact ⟨b, hb, hp.1.1.1, hp.1.1.2, hp.1.2, hp.2⟩

/-- two distinct live owners: the agent has no owner, and nobody withdraws its rows under rule 5 -/
theorem two_owners_withdraw_nothing (o : Owners) (r : Row) (k : Key) (b1 b2 : Binding)
    (h1 : b1 ∈ o.bindings) (h2 : b2 ∈ o.bindings) (ha1 : b1.agent = r.producer) (ha2 : b2.agent = r.producer)
    (hf1 : b1.inForce = true) (hf2 : b2.inForce = true) (hne : b1.owner ≠ b2.owner) :
    ownerWithdraws o r k = false := by
  have m1 : b1.owner ∈ liveOwners o r.producer :=
    List.mem_map.mpr ⟨b1, List.mem_filter.mpr ⟨h1, by simp [ha1, hf1]⟩, rfl⟩
  have m2 : b2.owner ∈ liveOwners o r.producer :=
    List.mem_map.mpr ⟨b2, List.mem_filter.mpr ⟨h2, by simp [ha2, hf2]⟩, rfl⟩
  have hall : (liveOwners o r.producer).all (fun x => x == k) = false := by
    cases h : (liveOwners o r.producer).all (fun x => x == k) with
    | false => rfl
    | true =>
      have e1 := List.all_eq_true.mp h _ m1
      have e2 := List.all_eq_true.mp h _ m2
      simp only [beq_iff_eq] at e1 e2
      exact absurd (e1.trans e2.symm) hne
  unfold ownerWithdraws; simp [hall]

/-- the agent withdraws every row it signed that is not cosigned (rule 1), whatever the bindings -/
theorem agent_withdraws_its_own_row (o : Owners) (r : Row) (hc : r.kind ≠ .cosigned) :
    mayWithdraw o r r.producer = true := by
  unfold mayWithdraw; simp [hc]

/-- the agent's own withdrawal is unaffected: whatever the owner-bindings, its key withdraws exactly
    what it withdraws under rule 1 -/
theorem agent_own_withdrawal_unaffected (o o' : Owners) (r : Row) :
    mayWithdraw o r r.producer = mayWithdraw o' r r.producer := by
  by_cases hc : r.kind = .cosigned
  · rw [cosigned_undone_only_cosigned o r _ hc, cosigned_undone_only_cosigned o' r _ hc]
  · rw [agent_withdraws_its_own_row o r hc, agent_withdraws_its_own_row o' r hc]

/-! ## What stays after a retraction (CC 2.4.1.1, 6.1.5)

  A retraction by the person named is a signed row beside the one it retires. Three answers to who
  reads the retired row's content afterwards: nobody, everyone the row reached, or the speaker. -/

inductive Keep | nobody | room | speaker
  deriving DecidableEq, Repr

/-- who reads the content of `r`: before a retraction, whoever the row reaches; after it, nobody,
    whoever it reached (the retraction shown beside it), or the speaker alone at self scope -/
def readsContent (p : Keep) (w : World) (r : Row) (retracted : Bool) (k : Key) : Bool :=
  if retracted then
    match p with
    | .nobody => false
    | .room => reaches w r k
    | .speaker => k == r.producer
  else reaches w r k

/-- shown to the room beside its retraction, the row is read by exactly those who read it before:
    the retraction removes nothing and is a label -/
theorem shown_retraction_removes_nothing (w : World) (r : Row) (k : Key) :
    readsContent .room w r true k = readsContent .room w r false k := by
  simp [readsContent]

/-- kept by nobody, the retraction takes the speaker's own words from the speaker -/
theorem kept_by_nobody_takes_the_speakers_words (w : World) (r : Row) :
    readsContent .nobody w r true r.producer = false := by
  simp [readsContent]

/-- kept by the speaker, the content leaves everyone else the row reached, the person named
    included -/
theorem retraction_clears_the_audience (w : World) (r : Row) (k : Key) (hk : k ≠ r.producer) :
    readsContent .speaker w r true k = false := by
  simp [readsContent, hk]

/-- and the speaker keeps their own words -/
theorem speaker_keeps_own_words (w : World) (r : Row) :
    readsContent .speaker w r true r.producer = true := by
  simp [readsContent]

/-- the kept copy can still be filed: the report made from it is a duty-holder's record the
    person who retracted the speech cannot close -/
theorem kept_copy_is_fileable (o : Owners) (w : World) (r : Row) (m k : Key) (shield : Bool) (hk : k ≠ m)
    (ho : ownerWithdraws o (asReport r m shield) k = false) :
    readsContent .speaker w r true r.producer = true ∧ mayWithdraw o (asReport r m shield) k = false :=
  ⟨speaker_keeps_own_words w r, warning_channel_not_closable o r m k shield hk ho⟩

/-! ## The worked world

  Everyone = keys 1..9. Cohort 1 is a community whose roster is {1, 2, 3} until instant 5, when 3
  is removed, leaving {1, 2}. Key 7 belongs to no cohort. Key 9 is a stranger invited by 1. -/

/-- the worked room has no agents: no key is owned, so rule 5 reaches nothing -/
def o0 : Owners := ⟨fun _ => false, []⟩

def room : Cohort := ⟨fun t => if t < 5 then [1, 2, 3] else [1, 2]⟩
def w : World := ⟨[1, 2, 3, 4, 5, 6, 7, 8, 9], [room]⟩

/-- member 1 scores member 2 inside the room, at instant 6 -/
def scoreAbout2 : Row := ⟨1, 1, 6, .scores, [2], [], .peer, .person, false⟩
/-- member 1 scores 3 at instant 6, after 3 was removed -/
def scoreAbout3Late : Row := ⟨1, 1, 6, .scores, [3], [], .peer, .person, false⟩
/-- member 1 scores 3 at instant 4, while 3 was a member -/
def scoreAbout3Early : Row := ⟨1, 1, 4, .scores, [3], [], .peer, .person, false⟩
/-- member 1 names outsider 7 inside the room, nothing delivered to 7 -/
def about7 : Row := ⟨1, 1, 6, .scores, [7], [], .peer, .person, false⟩
/-- a proposal: member 1 invites stranger 9, the family delivering the row to 9 -/
def proposalTo9 : Row := ⟨1, 1, 6, .scores, [9], [9], .peer, .person, false⟩
/-- a hard_case about member 2, filed by 1 -/
def hardCaseAbout2 : Row := ⟨1, 1, 6, .scores, [2], [], .dutyRecord, .person, false⟩
/-- the room removes 3: a cosigned row naming 3 -/
def removal3 : Row := ⟨1, 1, 5, .cosigned, [3], [], .peer, .person, false⟩
/-! The four scenarios. Key 4 is the room's named moderator; key 8 is a business (an affiliation)
    that is a member of the room; key 5 is a court (an affiliation). -/
/-- 1. a conviction: the court's act about member 2 -/
def conviction2 : Row := ⟨5, 0, 6, .scores, [2], [], .authorityAct, .person, false⟩
/-- 2. a bad review of the business by member 1 -/
def reviewOf8 : Row := ⟨1, 1, 6, .scores, [8], [], .peer, .affiliation, false⟩
/-- 3. malicious gossip: member 1 about member 2 -/
def gossipAbout2 : Row := ⟨1, 1, 6, .scores, [2], [], .peer, .person, false⟩
/-- 4a. a warning about member 2 made as peer speech by member 1 -/
def warningAbout2 : Row := ⟨1, 1, 6, .scores, [2], [], .peer, .person, false⟩
/-- 4b. the same warning filed with the named moderator (key 4), reporter shielded -/
def reportAbout2 : Row := asReport warningAbout2 4 true

/-- the audience rule lets a community speak about its own members -/
theorem audience_admits_a_score_about_a_member : admitAudience w scoreAbout2 = true := by decide
/-- the strict reading forbids it: a community could score nobody but the scorer -/
theorem strict_refuses_a_score_about_a_member : admitStrict w scoreAbout2 = false := by decide
/-- the loose reading admits a row whose subject can never see it: standing without reach -/
theorem loose_gives_standing_without_reach :
    admitLoose w about7 = true ∧ hasStanding about7 7 = true ∧ reaches w about7 7 = false := by decide
/-- the audience rule refuses that row -/
theorem audience_refuses_the_unreachable_subject : admitAudience w about7 = false := by decide
/-- the delivered key is within the audience: an invitee may be named -/
theorem invitee_is_reached : admitAudience w proposalTo9 = true ∧ reaches w proposalTo9 9 = true := by decide
/-- membership is judged at the row's instant: a member removed before it is outside -/
theorem removed_before_the_instant_is_outside :
    admitAudience w scoreAbout3Late = false ∧ admitAudience w scoreAbout3Early = true := by decide
/-- a subject of an admitted row may withdraw an ordinary score and only contest a hard_case -/
theorem subject_withdraws_a_score_contests_a_hard_case :
    mayWithdraw o0 scoreAbout2 2 = true ∧ mayWithdraw o0 hardCaseAbout2 2 = false ∧ mayContest hardCaseAbout2 2 = true := by decide
/-- the removed member cannot withdraw the cosigned removal, and may contest it -/
theorem removal_is_contested_not_withdrawn :
    mayWithdraw o0 removal3 3 = false ∧ mayContest removal3 3 = true := by decide

/-- 1. the convicted person contests and cannot retract; the court may withdraw its own act -/
theorem conviction_is_contest_only :
    mayWithdraw o0 conviction2 2 = false ∧ mayContest conviction2 2 = true ∧ mayWithdraw o0 conviction2 5 = true := by decide
/-- 2. the business never retracts the review; it contests, and the reviewer is attributed -/
theorem business_never_retracts_a_review :
    mayWithdraw o0 reviewOf8 8 = false ∧ mayContest reviewOf8 8 = true ∧ reviewOf8.producer = 1 := by decide
/-- 3. the person retracts gossip about themself, and may also contest it -/
theorem gossip_is_retractable :
    mayWithdraw o0 gossipAbout2 2 = true ∧ mayContest gossipAbout2 2 = true := by decide
/-- 4. the warning as peer speech is retractable by the accused; filed with the moderator it is not,
    the accused still contests it, still sees that it exists, and does not see the shielded reporter -/
theorem warning_peer_retractable_report_not :
    mayWithdraw o0 warningAbout2 2 = true ∧
    mayWithdraw o0 reportAbout2 2 = false ∧ mayContest reportAbout2 2 = true ∧
    seesExistence w reportAbout2 2 = true ∧ seesContent w reportAbout2 2 = false ∧
    admitAudience w reportAbout2 = true := by decide

/-- 5. member 2 retracts member 1's warning. Kept by the speaker: 1 still holds it, 2 no longer
    reads it, and 1 may file it with the moderator, where 2 cannot close it. Shown to the room, 2
    would still read it. Kept by nobody, 1 would hold nothing to file. -/
theorem retracted_warning_is_kept_and_fileable :
    mayWithdraw o0 warningAbout2 2 = true ∧
    readsContent .speaker w warningAbout2 true 1 = true ∧
    readsContent .speaker w warningAbout2 true 2 = false ∧
    mayWithdraw o0 reportAbout2 2 = false ∧
    readsContent .room w warningAbout2 true 2 = true ∧
    readsContent .nobody w warningAbout2 true 1 = false := by decide

/-! The owner's withdrawal on a worked agent. Key 10 is an `agent` key owned by 11; key 12 is a
    second person. The agent's trace names member 2. -/

def isAgent10 (k : Key) : Bool := k == 10
/-- 11 owns 10, the binding in force and in the trace's past -/
def owned : Owners := ⟨isAgent10, [⟨11, 10, true, true⟩]⟩
/-- 11 and 12 both hold live bindings of 10: two distinct owners -/
def twoOwners : Owners := ⟨isAgent10, [⟨11, 10, true, true⟩, ⟨12, 10, true, true⟩]⟩
/-- 11's binding has ended; 12 bound 10 after the trace was signed -/
def handedOn : Owners := ⟨isAgent10, [⟨11, 10, true, false⟩, ⟨12, 10, false, true⟩]⟩
/-- the agent's trace, its own record, naming member 2 -/
def traceAbout2 : Row := ⟨10, 0, 6, .scores, [2], [], .ownRecord, .person, false⟩

/-- 6. the owner withdraws the agent's trace; the person named does not, and contests it; the agent
    withdraws it itself -/
theorem owner_withdraws_the_trace :
    mayWithdraw owned traceAbout2 11 = true ∧ mayWithdraw owned traceAbout2 2 = false ∧
    mayContest traceAbout2 2 = true ∧ mayWithdraw owned traceAbout2 10 = true := by decide
/-- 7. two live owners: neither withdraws, and the agent still does -/
theorem two_owners_neither_withdraws :
    mayWithdraw twoOwners traceAbout2 11 = false ∧ mayWithdraw twoOwners traceAbout2 12 = false ∧
    mayWithdraw twoOwners traceAbout2 10 = true := by decide
/-- 8. the ex-owner withdraws nothing, nor does the later owner withdraw what was signed before its
    binding; the agent still does -/
theorem ex_owner_and_later_owner_withdraw_nothing :
    mayWithdraw handedOn traceAbout2 11 = false ∧ mayWithdraw handedOn traceAbout2 12 = false ∧
    mayWithdraw handedOn traceAbout2 10 = true := by decide

end Standing

-- The axioms of the headline theorems: core only (propext, Quot.sound, Classical.choice) or none.
#print axioms Standing.standing_reaches
#print axioms Standing.contest_always_open
#print axioms Standing.duty_record_is_contest_only
#print axioms Standing.authority_act_is_contest_only
#print axioms Standing.affiliation_never_retracts
#print axioms Standing.person_retracts_peer_speech
#print axioms Standing.named_person_sees_existence
#print axioms Standing.content_withheld_only_by_a_shielded_duty_record
#print axioms Standing.warning_channel_not_closable
#print axioms Standing.warning_channel_contestable
#print axioms Standing.report_reaches_where_the_warning_did
#print axioms Standing.cosigned_undone_only_cosigned
#print axioms Standing.owner_withdraws_agent_row
#print axioms Standing.owner_needs_a_binding_in_force_in_the_rows_past
#print axioms Standing.two_owners_withdraw_nothing
#print axioms Standing.agent_withdraws_its_own_row
#print axioms Standing.agent_own_withdrawal_unaffected
#print axioms Standing.shown_retraction_removes_nothing
#print axioms Standing.kept_by_nobody_takes_the_speakers_words
#print axioms Standing.retraction_clears_the_audience
#print axioms Standing.speaker_keeps_own_words
#print axioms Standing.kept_copy_is_fileable
#print axioms Standing.audience_admits_a_score_about_a_member
#print axioms Standing.strict_refuses_a_score_about_a_member
#print axioms Standing.loose_gives_standing_without_reach
#print axioms Standing.invitee_is_reached
#print axioms Standing.removed_before_the_instant_is_outside
#print axioms Standing.retracted_warning_is_kept_and_fileable
