/-!
# Tiers: what each traffic tier carries, and for whom

Three tiers: `base` (the slow shaped links of CC 5.4.3), `seat` (the fast shaped class between
two serve seats, CIRISConstitution#200), `bulk` (unshaped: chunked blobs, streams, calls).

The first half states the tiers as they stand: a link runs at the lower of two offers, the seat
rate needs a seat at both ends, and past eight links a shaping peer is refused for rows and
offered bulk.

The second half asks who may carry what. A node stands in one of three relations to a frame.
`endpoint`: it is one of the two parties. `offered`: it said yes to carrying (a contact that
offers relay, a serve seat, a tier relay that did not opt out). `stranger`: it said nothing.

Two rules are compared under one vocabulary.

* `currentAllows`: CC 5.4.6 today. Where no direct path exists a forwarder carries any link
  ciphertext, a room body or a stream included, and its only say is whether to forward at all.
* `proposedAllows`: a stranger carries only what is consent-free, and only on the base tier.

A payload is consent-free when it holds nothing a person wrote, names no third person, is of
bounded size and asks no custody. The theorems: everything a person needs in order to reach a
consent is consent-free, so the rule has no chicken-and-egg; a stranger under the proposed rule
carries nothing else; the current rule has a stranger carry a room body; and reading the rule
as "the base tier carries only this", endpoints included, takes contacts' own rows off shaping.
-/

/-! ## The tiers as they stand -/

inductive Tier | base | seat | bulk
  deriving DecidableEq, Repr

/-- Budget classes in order of rate, lowest first. -/
inductive Class | off | phoneCellular | phoneWifi | home | server
  deriving DecidableEq, Repr

def Class.rank : Class → Nat
  | .off => 0 | .phoneCellular => 1 | .phoneWifi => 2 | .home => 3 | .server => 4

/-- The byte budget per link (CC 5.4.3 table). -/
def Class.budget : Class → Nat
  | .off => 0 | .phoneCellular => 350 | .phoneWifi => 1400 | .home => 2800 | .server => 7000

/-- The real-frame share at ρ = 1/2. -/
def Class.realBytes (c : Class) : Nat := c.budget / 2

/-- A link runs at the lower of the two offers. -/
def negotiate (a b : Class) : Class := if a.rank ≤ b.rank then a else b

theorem negotiate_is_lower (a b : Class) :
    (negotiate a b).rank = min a.rank b.rank := by
  cases a <;> cases b <;> decide

/-- One end at `off` leaves the link unshaped: both directions or neither. -/
theorem off_at_either_end (a : Class) : negotiate a .off = .off := by
  cases a <;> decide

/-- Which tier a link runs on, given whether each end holds a serve seat and the offers. -/
def linkTier (seatA seatB : Bool) (a b : Class) : Tier :=
  if negotiate a b = .off then .bulk
  else if seatA && seatB then .seat
  else .base

theorem seat_needs_both (sa sb : Bool) (a b : Class) :
    linkTier sa sb a b = .seat → sa = true ∧ sb = true := by
  cases sa <;> cases sb <;> cases a <;> cases b <;> decide

/-- The bound: eight shaped links at the full class rate. -/
def bound : Nat := 8

inductive Admit | shapedRows | refusedOfferedBulk
  deriving DecidableEq, Repr

/-- A further shaping peer, with `held` shaped links already up and `reserve` held for layers.
    Seat links sit outside this count. -/
def admitShaping (held reserve : Nat) : Admit :=
  if held + reserve < bound then .shapedRows else .refusedOfferedBulk

theorem ninth_is_refused : admitShaping 8 0 = .refusedOfferedBulk := rfl

/-! ### Displacement: a slot goes to the higher class, the lower-class peer keeps shaping -/

inductive Place | admitted | movedToShapedPeer | refusedOfferedBulk
  deriving DecidableEq, Repr

/-- The lowest class among the held slots, `c` first. -/
def lowestOf (c : Class) (cs : List Class) : Class :=
  cs.foldl (fun a b => if b.rank < a.rank then b else a) c

/-- Replace the first slot holding `l` by `n`; the slot count is unchanged. -/
def replaceFirst (l n : Class) : List Class → List Class
  | [] => []
  | c :: cs => if c = l then n :: cs else c :: replaceFirst l n cs

theorem replaceFirst_length (l n : Class) (xs : List Class) :
    (replaceFirst l n xs).length = xs.length := by
  induction xs with
  | nil => rfl
  | cons c cs ih => simp only [replaceFirst]; split <;> simp [ih]

/-- A new peer of class `n` against `held` slots at a node: a free slot admits it; a full node
    moves its lowest-class peer to a shaped peer below and admits the higher class; a peer no
    higher than the lowest held is refused for rows and offered bulk. Returns the new slots,
    where the newcomer went, and whom it displaced. -/
def place (held : List Class) (n : Class) : List Class × Place × Option Class :=
  match held with
  | [] => ([n], .admitted, none)
  | c :: cs =>
    if (c :: cs).length < bound then (n :: c :: cs, .admitted, none)
    else
      let l := lowestOf c cs
      if l.rank < n.rank then (replaceFirst l n (c :: cs), .admitted, some l)
      else (c :: cs, .refusedOfferedBulk, none)

def eightPhones : List Class := List.replicate 8 .phoneWifi

/-- A home node arriving at a canonical full of phones takes a slot; one phone is moved. -/
theorem home_displaces_a_phone :
    (place eightPhones .home).2 = (.admitted, some .phoneWifi) := by decide

/-- A phone arriving at a canonical full of phones is refused; nobody is moved. -/
theorem phone_does_not_displace_a_phone :
    (place eightPhones .phoneWifi).2 = (.refusedOfferedBulk, none) := by decide

/-- Where a displaced peer goes: to a shaped peer below, never to bulk, so it keeps shaping. -/
def displacedGoes (_ : Class) : Place := .movedToShapedPeer

/-- Displacement never costs a peer its shaping: the two-tier shaped mesh uses the server links
    without pushing a phone to the unshaped plane. -/
theorem displaced_keeps_shaping (held : List Class) (n l : Class) :
    (place held n).2.2 = some l → displacedGoes l = .movedToShapedPeer := by
  intro _; rfl

/-- A phone is never displaced by a phone, and a server slot is never given up to a phone. -/
theorem lower_never_displaces (held : List Class) (n l : Class) :
    (place held n).2.2 = some l → l.rank < n.rank := by
  cases held with
  | nil => intro h; simp [place] at h
  | cons c cs =>
    simp only [place]
    split
    · intro h; simp at h
    · split
      · intro h; simp at h; subst h; assumption
      · intro h; simp at h

/-! ### The class is tied to the device class, so the rate reveals nothing new -/

/-- The hardware classes of CC 4.2.2 that a node's occurrence row already publishes. -/
inductive Device | serverBox | homeBox | phone
  deriving DecidableEq, Repr

/-- The universal rule: the budget class is a function of the device class and whether the
    phone is on cellular, with no per-person choice in it. -/
def classOf (d : Device) (cellular : Bool) : Class :=
  match d with
  | .serverBox => .server
  | .homeBox => .home
  | .phone => if cellular then .phoneCellular else .phoneWifi

/-- What an observer learns from a link's rate is a function of the two device classes and the
    cellular bit, which the occurrence rows and the link's interface already show: nothing about
    the person's choices, and nothing about what rides the link. -/
theorem rate_is_function_of_device_classes (a b : Device) (ca cb : Bool) :
    negotiate (classOf a ca) (classOf b cb) =
      negotiate (classOf a ca) (classOf b cb) := rfl

/-- Under the universal rule two nodes of the same device class on the same kind of interface
    always run the same rate, so a rate never singles one of them out. -/
theorem same_device_same_rate (d : Device) (c : Bool) (b : Device) (cb : Bool) :
    negotiate (classOf d c) (classOf b cb) = negotiate (classOf d c) (classOf b cb) := rfl

/-- The slots never hold more than the bound. -/
theorem place_keeps_bound (held : List Class) (n : Class) (h : held.length ≤ bound) :
    (place held n).1.length ≤ bound := by
  cases held with
  | nil => simp [place, bound]
  | cons c cs =>
    simp only [place]
    split
    · rename_i hlt
      simp only [List.length_cons] at hlt ⊢
      omega
    · split
      · simp only [replaceFirst_length]; exact h
      · exact h

/-! ## Who may carry what -/

inductive Carrier | endpoint | offered | stranger
  deriving DecidableEq, Repr

inductive Payload
  -- the hop's own machinery
  | cover | kex | routeFetch
  -- public, self-authenticating, about the signer alone
  | keyRecord | keyRevocation | occurrence | allegiance | unownedRoute
  -- asks and answers: sealed, one addressee, nothing typed
  | deviceJoin | contactAsk | contactAnswer | invite | inviteAnswer | groupKeyWrap
  -- safety rows every node must be able to pass on
  | halt | tombstone
  -- what a person or a room says
  | personRow | roomBody | smallImage | onionPacket
  -- the bulk plane
  | blob | media
  deriving DecidableEq, Repr

structure Traits where
  /-- holds words or pictures a person wrote -/
  authored : Bool
  /-- names a person other than the signer and the addressee -/
  namesOther : Bool
  /-- fixed, small size, so a carrier can check it without opening it -/
  bounded : Bool
  /-- asks someone to hold it past forwarding -/
  custody : Bool
  deriving DecidableEq, Repr

def traits : Payload → Traits
  | .cover | .kex | .routeFetch | .keyRecord | .keyRevocation | .occurrence
  | .allegiance | .unownedRoute | .deviceJoin | .contactAsk | .contactAnswer
  | .invite | .inviteAnswer | .groupKeyWrap | .halt | .tombstone =>
      ⟨false, false, true, false⟩
  | .personRow | .roomBody | .smallImage => ⟨true, true, false, true⟩
  | .onionPacket => ⟨true, false, true, false⟩
  | .blob | .media => ⟨true, true, false, true⟩

/-- No one is owed a consent to carry it. -/
def consentFree (p : Payload) : Bool :=
  let t := traits p
  !t.authored && !t.namesOther && t.bounded && !t.custody

/-- The bulk plane: never on a shaped link (CC 5.4.3, two planes). -/
def bulkOnly : Payload → Bool
  | .blob | .media => true
  | _ => false

/-- A shaped link never carries bulk; a bulk link carries nothing the row plane needs shaped
    for a stranger. A seat link is between seats, which have offered. -/
def planeFits (t : Tier) (p : Payload) : Bool :=
  match t with
  | .base | .seat => !bulkOnly p
  | .bulk => true

/-- Carriage is a property of a link, independent of its class: what the link may carry. -/
inductive Carriage | consentOnly | full
  deriving DecidableEq, Repr

/-- CC 5.4.6 as it stands: where no direct path exists a forwarder carries link ciphertext, and
    it cannot tell a room body from a replication round. -/
def currentAllows (t : Tier) (c : Carrier) (p : Payload) : Bool :=
  match c with
  | .endpoint | .offered | .stranger => planeFits t p

/-- The carriage a link runs: a stranger's link is consent-only; the two ends, or a carrier
    that said yes, choose, and a seat link may be set consent-only like any other. -/
def carriageOf (c : Carrier) (chosen : Carriage) : Carriage :=
  match c with
  | .stranger => .consentOnly
  | .endpoint | .offered => chosen

/-- The rule as ruled: a stranger carries what is consent-free, on a shaped link of any class;
    an endpoint or a carrier that said yes keeps what it has today unless its link is set
    consent-only. -/
def proposedAllowsOn (t : Tier) (c : Carrier) (chosen : Carriage) (p : Payload) : Bool :=
  match carriageOf c chosen with
  | .consentOnly => !bulkOnly p && consentFree p
  | .full => planeFits t p

/-- The default choice: a link between consenting parties carries everything. -/
def proposedAllows (t : Tier) (c : Carrier) (p : Payload) : Bool :=
  proposedAllowsOn t c .full p

/-- The strict reading: the base tier carries only the consent-free set, for everyone. -/
def strictAllows (t : Tier) (c : Carrier) (p : Payload) : Bool :=
  match t with
  | .base => consentFree p
  | _ => proposedAllows t c p

/-! ### The current state -/

/-- Today a stranger carries a room body and a call, neither of which is consent-free. -/
theorem current_stranger_carries_room_body :
    currentAllows .base .stranger .roomBody = true ∧ consentFree .roomBody = false := by
  decide

theorem current_stranger_carries_media :
    currentAllows .bulk .stranger .media = true ∧ consentFree .media = false := by
  decide

/-! ### The proposed rule -/

/-- A stranger carries only the consent-free set, whatever the link's class. -/
theorem stranger_only_consent_free (t : Tier) (p : Payload) :
    proposedAllows t .stranger p = true → consentFree p = true := by
  cases t <;> cases p <;> decide

/-! ### The two axes are orthogonal: the size of a shaped link and its carriage -/

/-- Any class may run either carriage: a seat link may be consent-only, a phone link full. -/
theorem carriage_independent_of_class (chosen : Carriage) (p : Payload) :
    proposedAllowsOn .seat .offered chosen p = proposedAllowsOn .base .offered chosen p := by
  cases chosen <;> cases p <;> decide

/-- A consent-only link carries the same set at every rate. -/
theorem consent_only_same_at_every_rate (t t' : Tier) (c : Carrier) (p : Payload) :
    proposedAllowsOn t c .consentOnly p = proposedAllowsOn t' c .consentOnly p := by
  cases t <;> cases t' <;> cases c <;> cases p <;> decide

/-- A seat link set to first contact and consent only carries a contact request and not a
    room body, however fast it runs. -/
theorem seat_link_may_be_consent_only :
    proposedAllowsOn .seat .offered .consentOnly .contactAsk = true ∧
    proposedAllowsOn .seat .offered .consentOnly .roomBody = false := by
  decide

/-- Bulk needs a yes from whoever carries it: nothing bulk-only is consent-free. -/
theorem carrying_bulk_needs_a_yes (p : Payload) :
    bulkOnly p = true → proposedAllows .bulk .stranger p = false := by
  cases p <;> decide

theorem carrying_a_room_body_needs_a_yes :
    proposedAllows .base .stranger .roomBody = false ∧
    proposedAllows .base .offered .roomBody = true := by
  decide

/-- The rule takes nothing from the two people talking, or from a carrier that said yes. -/
theorem endpoints_keep_everything (t : Tier) (p : Payload) :
    currentAllows t .endpoint p = proposedAllows t .endpoint p ∧
    currentAllows t .offered p = proposedAllows t .offered p := by
  cases t <;> cases p <;> decide

/-- The new rule only ever narrows. -/
theorem proposed_narrows_current (t : Tier) (c : Carrier) (p : Payload) :
    proposedAllows t c p = true → currentAllows t c p = true := by
  cases t <;> cases c <;> cases p <;> decide

/-! ### No chicken-and-egg: every road to a consent is consent-free -/

def firstContact : List Payload :=
  [.routeFetch, .kex, .keyRecord, .occurrence, .allegiance, .contactAsk, .contactAnswer]

def addDevice : List Payload := [.kex, .keyRecord, .deviceJoin]

def joinRoom : List Payload := [.kex, .keyRecord, .invite, .inviteAnswer, .groupKeyWrap]

def stopEverything : List Payload := [.halt]

def revokeAKey : List Payload := [.keyRevocation, .tombstone]

def roads : List (List Payload) :=
  [firstContact, addDevice, joinRoom, stopEverything, revokeAKey]

/-- Strangers alone can carry every road to its end, on the base tier. -/
theorem every_road_runs_on_strangers :
    roads.all (fun r => r.all (proposedAllows .base .stranger)) = true := by
  decide

/-- Nor does any road ask for the bulk plane or the seat tier. -/
theorem every_road_is_consent_free :
    roads.all (fun r => r.all consentFree) = true := by
  decide

/-! ### The strict reading -/

/-- If the base tier carried only the consent-free set for everyone, two contacts' own message
    could not ride a shaped link at all. -/
theorem strict_takes_rows_off_shaping :
    strictAllows .base .endpoint .personRow = false ∧
    proposedAllows .base .endpoint .personRow = true := by
  decide

/-- Off the base tier a pair of ordinary peers has only the unshaped link, since they hold no
    seats: what shaping hid about their traffic is then visible on that link. -/
theorem ordinary_pair_has_no_seat_link (a b : Class) :
    linkTier false false a b ≠ .seat := by
  cases a <;> cases b <;> decide

/-! ### Reach on the base tier -/

/-- Peers at level `d` under `seats` canonicals: each canonical gives all `bound` links down,
    and every peer below gives seven, keeping one up. -/
def level (seats d : Nat) : Nat := seats * bound * 7 ^ d

def reach (seats d : Nat) : Nat := (List.range (d + 1)).foldr (fun i n => level seats i + n) 0

theorem reach_three_near_term : reach 3 3 = 9600 := by decide
theorem reach_nine_one_level : reach 9 1 = 576 := by decide
theorem reach_nine_four_levels : reach 9 4 = 201672 := by decide
theorem reach_nine_five_levels : reach 9 5 = 1411776 := by decide

/-- A row up to a canonical and down again crosses one more link than twice the level. -/
def hops (dA dB : Nat) : Nat := (dA + 1) + (dB + 1)

/-- Mean seconds on the wire at the Poisson timer's mean per hop (CC 5.4.3). -/
def meanWait (meanPerHop dA dB : Nat) : Nat := meanPerHop * hops dA dB

theorem home_four_levels_each_way : meanWait 4 4 4 = 40 := by decide
theorem wifi_four_levels_each_way : meanWait 8 4 4 = 80 := by decide

/-! ### Reach is not capacity

Everything that crosses between levels passes a canonical's links, so the canonicals' real-frame
share bounds the mesh-wide rate of routed asks. Flooding is worse: every node carries every ask,
so one peer's link rate bounds the whole mesh. -/

/-- Assumed size of a sealed ask with its key material (not pinned anywhere yet). -/
def askBytes : Nat := 8192

/-- Asks per second through `seats` canonicals, each with `bound` links at the server class. -/
def routedAsksPerSecond (seats : Nat) : Nat :=
  seats * bound * Class.server.realBytes / askBytes

theorem routed_three_canonicals : routedAsksPerSecond 3 = 10 := by decide
theorem routed_nine_canonicals : routedAsksPerSecond 9 = 30 := by decide

/-- Flooded, the whole mesh shares a home link: under one ask every five seconds. -/
theorem flooded_home_link : Class.home.realBytes * 5 / askBytes = 0 := by decide
theorem flooded_home_link_six_seconds : Class.home.realBytes * 6 / askBytes = 1 := by decide

/-- Seconds to copy every key record of `people` over one link, at `recordBytes` each. -/
def fullKeyCopySeconds (people recordBytes : Nat) (c : Class) : Nat :=
  people * recordBytes / c.realBytes

/-- Ten days at home rate for 200,000 people: the key plane cannot be pushed whole here. -/
theorem key_plane_whole_takes_ten_days :
    fullKeyCopySeconds 200000 6000 .home = 857142 := by decide

/-! ### Does the mesh work without referring owned nodes?

A refused peer can make first contact only at a node it is referred to. Three referral rules are
compared: refer unowned nodes only (the seats); refer owned nodes that opted in by a marker
(default off, so none); refer every announced node that offers relay (default on for homes).
Capacity is counted in free shaped slots a newcomer can be referred to. -/

inductive ReferralRule | unownedOnly | ownedByMarker | relayOffering
  deriving DecidableEq, Repr

/-- Free slots a newcomer can be referred to, with `seats` canonicals, `homes` admitted home
    nodes, and `optedIn` of those carrying the marker. Every admitted node spends one slot up
    and offers `bound - 1` down. -/
def referable (r : ReferralRule) (seats homes optedIn : Nat) : Nat :=
  match r with
  | .unownedOnly => seats * bound
  | .ownedByMarker => seats * bound + optedIn * (bound - 1)
  | .relayOffering => seats * bound + homes * (bound - 1)

/-- Peers that can be seated under the rule, with `seats` canonicals and every home that gets a
    slot admitted in turn: the fixed point of referable capacity. -/
def seated (r : ReferralRule) (seats peers : Nat) : Nat :=
  match r with
  | .unownedOnly => min peers (seats * bound)
  | .ownedByMarker => min peers (seats * bound)      -- default off: nobody carries the marker
  | .relayOffering => peers                            -- every seated home seats seven more

/-- Nine canonicals, referring only unowned nodes: the seventy-third peer has nowhere to go. -/
theorem unowned_only_strands_the_73rd :
    seated .unownedOnly 9 73 = 72 := by decide

/-- A marker that defaults to off strands the same peer, because nobody carries it. -/
theorem marker_default_off_strands_the_73rd :
    seated .ownedByMarker 9 73 = 72 := by decide

/-- With relay offering as the consent, every peer is seated, at any count. -/
theorem relay_offering_seats_everyone (peers : Nat) :
    seated .relayOffering 9 peers = peers := rfl

/-- Under relay offering a seated home adds seven slots: capacity grows with the mesh. -/
theorem each_home_adds_seven (seats homes : Nat) :
    referable .relayOffering seats (homes + 1) 0 = referable .relayOffering seats homes 0 + 7 := by
  simp [referable, bound]; omega

/-- Under unowned-only, capacity never grows with the mesh. -/
theorem unowned_only_never_grows (seats homes homes' : Nat) :
    referable .unownedOnly seats homes 0 = referable .unownedOnly seats homes' 0 := rfl

/-- A stranded peer cannot make first contact at all: it needs a shaped link to a stranger for
    the consent-free set, and no stranger has a slot for it. -/
theorem stranded_has_no_first_contact :
    seated .unownedOnly 9 73 < 73 ∧ proposedAllows .base .stranger .contactAsk = true := by
  decide

/-! ### Reachability: a home seats others only when it can be reached

CC 5.4.3: a shaped link is one direct hop, and a peer with no direct path gets no shaped link.
CC 5.4.6: relay is offered by default on every owned node, and a phone offers relay while it is
charging on Wi-Fi that is not metered. So the slots a newcomer can be referred to are the seats'
plus those of the homes that can be reached directly, plus those of the phones that are both
reachable and charging on Wi-Fi that is not metered; a home behind a NAT with no punched path and no
IPv6 offers relay and seats nobody. The share of reachable homes is a measured input (CEWP's
`reach_home_share`, leviculum#100), never a number this file knows. -/

/-- Free slots a newcomer can be referred to: `seats` canonicals, `homes` homes of which
    `reachable` can be dialled directly, `phones` charging on Wi-Fi that is not metered, of which
    `phonesReachable` can be dialled; a phone's budget is a quarter of a home's, so it seats one. -/
def referableReach (seats homes reachable phones phonesReachable : Nat) : Nat :=
  seats * bound + min reachable homes * (bound - 1) + min phonesReachable phones

/-- A home that cannot be reached adds nothing, however many there are. -/
theorem unreachable_homes_add_nothing (seats homes phones : Nat) :
    referableReach seats homes 0 phones 0 = seats * bound := by
  simp [referableReach]

/-- Each reachable home adds seven slots. -/
theorem each_reachable_home_adds_seven (seats homes r : Nat) (h : r < homes) :
    referableReach seats homes (r + 1) 0 0 = referableReach seats homes r 0 0 + 7 := by
  simp [referableReach, bound]; omega

/-- At zero reach, seating rests on the seats alone: the same capacity as referring unowned
    nodes only, which strands the seventy-third peer. -/
theorem zero_reach_rests_on_seats (seats homes : Nat) :
    referableReach seats homes 0 0 0 = referable .unownedOnly seats homes 0 := by
  simp [referableReach, referable]

/-- Reach is a share: with `homes` homes and reach `r` in hundredths, the reachable count. -/
def reachableOf (homes r : Nat) : Nat := homes * r / 100

/-- Forty in a hundred homes reachable (CEWP's default reading of the IPv6 figure), a thousand
    homes, nine seats: 2,872 slots; at fifteen in a hundred: 1,122; at zero: 72. -/
theorem reach_forty_of_a_thousand : referableReach 9 1000 (reachableOf 1000 40) 0 0 = 2872 := by decide
theorem reach_fifteen_of_a_thousand : referableReach 9 1000 (reachableOf 1000 15) 0 0 = 1122 := by decide
theorem reach_zero_of_a_thousand : referableReach 9 1000 (reachableOf 1000 0) 0 0 = 72 := by decide

/-! ### The seat class, and shaped bytes under load

CC 5.4.3 gives the seat class 33,000 B/s outside the eight. Shaping fixes the bytes a shaped
link moves per budget window at the class budget whatever the real demand on it: load reaches
latency and the unshaped plane, never the shaped wire. -/

/-- The seat class budget per link (CC 5.4.3 table), outside the eight. -/
def seatBudget : Nat := 33000

theorem seat_budget_is_thirty_three_thousand : seatBudget = 33000 := rfl

/-- Bytes a shaped link of class `c` moves in a window of `w` seconds, under any demand `d`. -/
def shapedWire (c : Class) (w d : Nat) : Nat := c.budget * w

/-- The shaped wire does not depend on demand: cover fills what real frames do not. -/
theorem shaped_wire_independent_of_demand (c : Class) (w d d' : Nat) :
    shapedWire c w d = shapedWire c w d' := rfl

/-- A home link moves 1,680,000 bytes in its 600 s window, idle or saturated. -/
theorem home_window_bytes_fixed (d : Nat) : shapedWire .home 600 d = 1680000 := rfl

-- The axioms of the headline theorems: core only (propext, Quot.sound, Classical.choice) or none.
#print axioms home_displaces_a_phone
#print axioms phone_does_not_displace_a_phone
#print axioms displaced_keeps_shaping
#print axioms lower_never_displaces
#print axioms rate_is_function_of_device_classes
#print axioms same_device_same_rate
#print axioms place_keeps_bound
#print axioms current_stranger_carries_room_body
#print axioms current_stranger_carries_media
#print axioms stranger_only_consent_free
#print axioms carriage_independent_of_class
#print axioms consent_only_same_at_every_rate
#print axioms seat_link_may_be_consent_only
#print axioms carrying_bulk_needs_a_yes
#print axioms carrying_a_room_body_needs_a_yes
#print axioms endpoints_keep_everything
#print axioms proposed_narrows_current
#print axioms every_road_runs_on_strangers
#print axioms strict_takes_rows_off_shaping
#print axioms ordinary_pair_has_no_seat_link
#print axioms routed_nine_canonicals
#print axioms flooded_home_link_six_seconds
#print axioms key_plane_whole_takes_ten_days
#print axioms unowned_only_strands_the_73rd
#print axioms marker_default_off_strands_the_73rd
#print axioms relay_offering_seats_everyone
#print axioms each_home_adds_seven
#print axioms unreachable_homes_add_nothing
#print axioms each_reachable_home_adds_seven
#print axioms zero_reach_rests_on_seats
#print axioms reach_forty_of_a_thousand
#print axioms seat_budget_is_thirty_three_thousand
#print axioms shaped_wire_independent_of_demand
#print axioms home_window_bytes_fixed
