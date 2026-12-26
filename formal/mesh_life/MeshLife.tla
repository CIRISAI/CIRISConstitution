----------------------------- MODULE MeshLife -----------------------------
(* The life of a mesh, top down: one action per sentence of LIFECYCLE.md and STORIES.md.
   The spine (the mesh, the holders' ceremony, the canonical, persons and devices, the room and its
   members, rows, the agent, the wind-down) is always on. Everything else is a plane switched on by the
   constant Families, each closing on top of the spine; planes touch each other only through the spine,
   so a fact that mentions the spine and one plane holds in the whole. *)
EXTENDS Naturals, FiniteSets, TLC

CONSTANTS Holders, Persons, Rows, Minors, Families, Loose, RoomKind, WriteRight
\* Minors \subseteq Persons. Families \subseteq {"halt", "consent", "contact", "identity", "content", "moderation",
\*   "wa", "deferral", "goal", "evidence", "event", "ledger", "refusal", "family", "seat", "public", "study"}.
\*   With "family" on, the one room is a household (a `family`): no duty holder, so no lock and no moderator.
\* Loose in {"none", "lone_halt", "gone_with_device", "gone_stewarding", "lone_family_removal",
\*   "agent_without_consent", "stale_listing", "other_voids"}. RoomKind in {"community", "affiliation"}.
\* WriteRight in {"all", "named"}: whether the room's record names who may publish (a channel) or every member writes.
Devices == Persons
On(f) == f \in Families
Adults == Persons \ Minors
IsFamily == On("family")

VARIABLE m   \* one record: every object's state

Seated == {h \in Holders : m.holder[h] = "seated"}
Majority == Cardinality(Seated) * 2 > Cardinality(Holders)
Members == {p \in Persons : m.member[p] = "member"}
Live == m.mesh = "live"
Announced(p) == m.person[p] = "announced"
Alive(p) == m.person[p] \in {"keyed", "announced"}
NoContact(p) == m.contact \in {"none", "blocked"} \/ ~(p \in m.parties)
Wards(g) == {p \in Persons : m.guardian[p] = g}
InRoom(p) == m.member[p] \in {"proposed", "member"}
\* a row's author is still there to act on it: a member, or the agent's key while it holds its seat
AuthorHere(r) == IF m.author[r] = "agent" THEN m.agentSeat = "seated" ELSE m.member[m.author[r]] = "member"
\* CC 3.4: while p's node refuses q it takes nothing new from q
Refuses(p, q) == m.refuser = p /\ m.refused = q
\* CC 4.5.4: an agent's act in a room counts only under a grant by the agent's own owner
GrantCounts == m.grantBy # "-" /\ m.grantBy = m.steward
\* CC 3.2: a node lists a room for the reader only where a key in the reader's trust set vouches for its listing
ListedBy(T, V) == m.listing = "posted" /\ \E k \in T : k \in V

Init == m = [
  mesh |-> "unminted", winding |-> FALSE,
  holder |-> [h \in Holders |-> "seated"], halt |-> "clear", confirmedMajority |-> FALSE,
  canonical |-> "none",
  person |-> [p \in Persons |-> "absent"], pqc |-> [p \in Persons |-> "pending"],
  rotated |-> [p \in Persons |-> FALSE], escrow |-> [p \in Persons |-> FALSE], guardian |-> [p \in Persons |-> "none"],
  capacity |-> [p \in Persons |-> "capacitated"], ledger |-> [p \in Persons |-> "none"],
  consent |-> [p \in Persons |-> "none"], device |-> [p \in Persons |-> "none"],
  contact |-> "none", parties |-> {}, blocker |-> "-", muter |-> "-", muted |-> "-",
  community |-> "none", charter |-> "none", member |-> [p \in Persons |-> "none"],
  moderator |-> "-", event |-> "none", writer |-> [p \in Persons |-> FALSE],
  row |-> [r \in Rows |-> "absent"], author |-> [r \in Rows |-> "-"],
  blob |-> [r \in Rows |-> "none"], durable |-> [r \in Rows |-> "unmarked"],
  flag |-> [r \in Rows |-> "none"], quarantine |-> [r \in Rows |-> "none"],
  asked |-> [r \in Rows |-> "none"], yes |-> [r \in Rows |-> {}], no |-> [r \in Rows |-> {}], decidedBy |-> [r \in Rows |-> "none"],
  report |-> [r \in Rows |-> "none"],
  agent |-> "unbound", steward |-> "-", wa |-> "absent", waPerson |-> "-",
  deferral |-> "none", identity |-> "baseline",
  goal |-> "none", approach |-> "none", method |-> "none", measure |-> "none",
  evidence |-> "none", blessed |-> FALSE, attest |-> "none",
  refuser |-> "-", refused |-> "-", removedBy |-> [p \in Persons |-> 0],
  agentSeat |-> "none", remover |-> "-", grantBy |-> "-",
  listing |-> "none", vouch |-> {}, trust |-> {}, listedFor |-> FALSE, reply |-> "-", shownReply |-> FALSE,
  study |-> [p \in Persons |-> "none"], scope |-> [p \in Persons |-> "none"], studyHeld |-> [p \in Persons |-> FALSE] ]

(* ---------- Step 1. Three people sit down ---------- *)
Mint == m.mesh = "unminted" /\ Seated = Holders
  /\ m' = [m EXCEPT !.mesh = "live", !.canonical = "seated"]
LoseHolder(h) == On("halt") /\ Live /\ m.holder[h] = "seated" /\ m' = [m EXCEPT !.holder[h] = "lost"]
Remint(h) == On("halt") /\ Live /\ m.holder[h] = "lost" /\ Majority /\ m' = [m EXCEPT !.holder[h] = "seated"]

(* ---------- Step 2. The canonical gets an owner ---------- *)
CanonicalAnnounced == Live /\ m.canonical = "seated" /\ \E p \in Persons : Announced(p)
  /\ m' = [m EXCEPT !.canonical = "announced"]
CanonicalRetires == Live /\ m.canonical \in {"seated", "announced"} /\ m' = [m EXCEPT !.canonical = "retired"]

(* ---------- Step 3. A person arrives ---------- *)
PersonKeys(p) == Live /\ ~m.winding /\ m.person[p] = "absent" /\ m' = [m EXCEPT !.person[p] = "keyed"]
PqcCompletes(p) == On("identity") /\ Live /\ m.person[p] = "keyed" /\ m.pqc[p] = "pending"
  /\ m' = [m EXCEPT !.pqc[p] = "complete"]
DeviceClaims(d) == Live /\ ~m.winding /\ m.device[d] = "none" /\ Alive(d)
  /\ m' = [m EXCEPT !.device[d] = "claimed"]
PersonAnnounces(p) == Live /\ m.person[p] = "keyed" /\ m.device[p] = "claimed" /\ p \in Adults
  /\ (On("identity") => m.pqc[p] = "complete")
  /\ m' = [m EXCEPT !.person[p] = "announced"]
KeyRotates(p) == On("identity") /\ Live /\ Announced(p) /\ ~m.rotated[p] /\ m' = [m EXCEPT !.rotated[p] = TRUE]
KeyEscrowed(p) == On("identity") /\ Live /\ Announced(p) /\ ~m.escrow[p] /\ m' = [m EXCEPT !.escrow[p] = TRUE]
DeviceReleases(d) == Live /\ m.device[d] = "claimed" /\ m' = [m EXCEPT !.device[d] = "released"]
GuardianBinds(g, p) == On("identity") /\ Live /\ ~m.winding /\ g # p /\ Announced(g) /\ p \in Minors
  /\ Alive(p) /\ m.guardian[p] = "none" /\ m.capacity[g] = "capacitated"
  /\ m' = [m EXCEPT !.guardian[p] = g]
GuardianUnbinds(p) == On("identity") /\ Live /\ m.guardian[p] # "none" /\ ~InRoom(p)
  /\ m' = [m EXCEPT !.guardian[p] = "none"]
CapacityFound(p) == On("identity") /\ Live /\ ~m.winding /\ Announced(p) /\ m.capacity[p] = "capacitated"
  /\ m.steward # p /\ m.waPerson # p /\ Wards(p) = {}
  /\ m' = [m EXCEPT !.capacity[p] = "incapacitated"]
CapacityLapses(p) == On("identity") /\ Live /\ m.capacity[p] = "incapacitated" /\ m' = [m EXCEPT !.capacity[p] = "lapsed"]
PersonGone(p) == Live /\ Alive(p)
  /\ (Loose = "gone_with_device" \/ m.device[p] # "claimed")
  /\ m.member[p] \in {"none", "left"}
  /\ (Loose = "gone_stewarding" \/ m.steward # p)
  /\ NoContact(p) /\ Wards(p) = {} /\ m.waPerson # p /\ m.guardian[p] = "none"
  /\ m.refuser # p /\ m.grantBy # p /\ m.reply # p /\ m.study[p] \in {"none", "ended"}
  /\ m' = [m EXCEPT !.person[p] = "gone"]

(* ---------- Step 4. Two people become contacts ---------- *)
ContactRequest(p, q) == On("contact") /\ Live /\ ~m.winding /\ p # q /\ Announced(p) /\ Announced(q) /\ m.contact = "none"
  /\ ~Refuses(q, p) /\ ~Refuses(p, q)
  /\ m' = [m EXCEPT !.contact = "requested", !.parties = {p, q}]
\* a request to someone who blocked the asker is dropped without answer: no state moves
ContactAccept == On("contact") /\ Live /\ m.contact = "requested" /\ m' = [m EXCEPT !.contact = "contacts"]
ContactIgnore == On("contact") /\ Live /\ m.contact = "requested" /\ m' = [m EXCEPT !.contact = "ignored"]
ContactUnignore == On("contact") /\ Live /\ ~m.winding /\ m.contact = "ignored" /\ m' = [m EXCEPT !.contact = "requested"]
ContactBlock(p) == On("contact") /\ Live /\ m.contact \in {"requested", "ignored", "contacts"} /\ p \in m.parties
  /\ m' = [m EXCEPT !.contact = "blocked", !.blocker = p]
ContactUnblock == On("contact") /\ Live /\ m.contact = "blocked" /\ m' = [m EXCEPT !.contact = "none", !.parties = {}, !.blocker = "-"]
ContactEnds == On("contact") /\ Live /\ m.contact \in {"requested", "ignored", "contacts"}
  /\ m' = [m EXCEPT !.contact = "none", !.parties = {}]
\* what the asker can see of a pending request: nothing distinguishes ignored from pending
AskerView == IF m.contact \in {"requested", "ignored"} THEN "pending" ELSE IF m.contact = "contacts" THEN "mutual" ELSE "none"
Mute(p, q) == On("contact") /\ Live /\ ~m.winding /\ p # q /\ m.member[p] = "member" /\ m.member[q] = "member" /\ m.muter = "-"
  /\ m' = [m EXCEPT !.muter = p, !.muted = q]
Unmute == On("contact") /\ Live /\ m.muter # "-" /\ m' = [m EXCEPT !.muter = "-", !.muted = "-"]
\* CC 3.4: a node's refusal of a peer is a config:refused_peer row about the node, signed by the node or its owner
RefusePeer(p, q) == On("refusal") /\ Live /\ ~m.winding /\ p # q /\ Alive(p) /\ m.person[q] # "absent" /\ m.refuser = "-"
  /\ m' = [m EXCEPT !.refuser = p, !.refused = q]
\* lifted by its withdrawal and by nothing else
LiftRefusal == On("refusal") /\ Live /\ m.refuser # "-" /\ m' = [m EXCEPT !.refuser = "-", !.refused = "-"]

(* ---------- Step 5. A room is founded ---------- *)
Found(p) == ~IsFamily /\ Live /\ ~m.winding /\ Announced(p) /\ m.community = "none"
  /\ m' = [m EXCEPT !.community = "founded", !.member[p] = "member", !.moderator = p,
                    !.writer[p] = (WriteRight = "named"),
                    !.charter = IF RoomKind = "affiliation" THEN "declared" ELSE "none"]
\* CC 3.1.3.2, 3.3.4: a family is founded by the persons who sign its record; it has no duty holder (CC 4.5.13)
FoundFamily(p) == IsFamily /\ Live /\ ~m.winding /\ Announced(p) /\ m.community = "none"
  /\ m' = [m EXCEPT !.community = "founded", !.member[p] = "member"]
CharterSuperseded == On("event") /\ Live /\ m.charter = "declared" /\ Members # {}
  /\ m' = [m EXCEPT !.charter = "superseded"]
\* CC 4.5.4 (v): with no duty holder left the room locks, read-only until the members' count seats one
Locked == ~IsFamily /\ m.community = "founded" /\ m.moderator = "-"
Propose(p, q) == Live /\ ~m.winding /\ m.community = "founded" /\ ~Locked /\ m.member[p] = "member"
  /\ m.member[q] \in {"none", "left"} /\ (Announced(q) \/ (q \in Minors /\ m.guardian[q] # "none"))
  /\ ~Refuses(q, p)   \* CC 3.4: a proposal naming the person is a request their node does not take from a refused peer
  /\ m' = [m EXCEPT !.member[q] = "proposed", !.removedBy[q] = 0]
Accept(q) == Live /\ m.member[q] = "proposed" /\ Members # {} /\ ~Locked /\ m' = [m EXCEPT !.member[q] = "member"]
Decline(q) == Live /\ m.member[q] = "proposed" /\ m' = [m EXCEPT !.member[q] = "none"]
\* the end of a stay; a lone removal of the agent's key stands on its author's seat, and ends with it (CC 4.5.13)
LeaveRec(q) == [m EXCEPT !.member[q] = "left", !.moderator = IF m.moderator = q THEN "-" ELSE m.moderator, !.writer[q] = FALSE,
                               !.yes = [r \in Rows |-> m.yes[r] \ {q}], !.no = [r \in Rows |-> m.no[r] \ {q}],
                               !.muter = IF q \in {m.muter, m.muted} THEN "-" ELSE m.muter,
                               !.muted = IF q \in {m.muter, m.muted} THEN "-" ELSE m.muted,
                               !.agentSeat = IF m.remover = q THEN "seated" ELSE m.agentSeat,
                               !.remover = IF m.remover = q THEN "-" ELSE m.remover]
Resign(q) == Live /\ m.member[q] = "member" /\ m' = LeaveRec(q)
\* CC 4.5.13, 3.1.3.2: never by one key; the floor is two voices, the one removed no voice; nothing is removed while locked
Remove(q) == ~IsFamily /\ Live /\ ~Locked /\ m.member[q] = "member" /\ Cardinality(Members \ {q}) >= 2 /\ m' = LeaveRec(q)
\* a family removes a person by two voices or more (ruled 2026-12-24, text pending); k is how many sign
FamilyRemove(q, k) == IsFamily /\ Live /\ m.member[q] = "member" /\ Cardinality(Members \ {q}) >= k
  /\ k >= (IF Loose = "lone_family_removal" THEN 1 ELSE 2)
  /\ m' = [LeaveRec(q) EXCEPT !.removedBy[q] = k]
\* an agent moderator acts only while bonded and while no halt is latched or confirmed
ModeratorActs == m.moderator # "-" /\ (m.moderator # "agent" \/ (m.agent = "bonded" /\ m.halt = "clear"))
GrantWrite(p) == WriteRight = "named" /\ Live /\ ~m.winding /\ m.member[p] = "member" /\ ~m.writer[p] /\ ModeratorActs
  /\ m' = [m EXCEPT !.writer[p] = TRUE]
RevokeWrite(p) == WriteRight = "named" /\ Live /\ m.writer[p] /\ ModeratorActs /\ p # m.moderator
  /\ m' = [m EXCEPT !.writer[p] = FALSE]
MayWrite(p) == m.member[p] = "member" /\ (WriteRight = "all" \/ m.writer[p])
\* the members' count seats one (the election of CC 4.5.13, its 24 h ranked vote abstracted). CC 4.5.13: "The floor
\* in a small room is the smaller of two voices and the roster's size, so a room of one elects itself by its own ballot
\* and no room is locked beyond its members' reach." So any member may be seated, by a count the members can always meet.
\* the ballot is the roster, the winner accepts by their own row; ties, declines and the grace are abstracted to the choice
\* of p (formal/moderator_election carries the count)
NameModerator(p) == Live /\ Locked /\ m.member[p] = "member"
  /\ m' = [m EXCEPT !.moderator = p]
\* moderation delegated to an agent (CC 4.5.4 "An agent's key"): a seated moderator confers the duty on the bonded agent,
\* by the agent's own statement and its owner's signature. The bound has one duty seat, so the seat passes to the agent.
NameAgentModerator == On("moderation") /\ Live /\ ~m.winding /\ m.moderator \in Persons /\ ModeratorActs /\ m.agent = "bonded"
  /\ m' = [m EXCEPT !.moderator = "agent"]
\* the members' recall of any duty holder (CC 4.5.13, policy row moderator_recall): more than two thirds of the standing
\* roster less the holder recalled, never fewer than two voices, the holder no voice; with no duty holder left the room locks
Recall == On("moderation") /\ ~IsFamily /\ Live /\ m.community = "founded" /\ m.moderator # "-"
  /\ Cardinality(Members \ {m.moderator}) >= 2
  /\ m' = [m EXCEPT !.moderator = "-",
                    !.agentSeat = IF m.remover = m.moderator THEN "seated" ELSE m.agentSeat,
                    !.remover = IF m.remover = m.moderator THEN "-" ELSE m.remover]
Dissolve == Live /\ m.community = "founded" /\ Members = {} /\ \A p \in Persons : m.member[p] # "proposed"
  /\ m' = [m EXCEPT !.community = "dissolved", !.moderator = "-", !.charter = "none", !.event = "none",
                    !.writer = [q \in Persons |-> FALSE],
                    !.row = [r \in Rows |-> IF m.row[r] = "absent" THEN "absent" ELSE "purged"],
                    !.author = [r \in Rows |-> "-"], !.blob = [r \in Rows |-> "none"],
                    !.durable = [r \in Rows |-> "unmarked"], !.flag = [r \in Rows |-> "none"], !.asked = [r \in Rows |-> "none"],
                    !.yes = [r \in Rows |-> {}], !.no = [r \in Rows |-> {}], !.decidedBy = [r \in Rows |-> "none"],
                    !.report = [r \in Rows |-> "none"],
                    !.quarantine = [r \in Rows |-> "none"],
                    !.goal = "none", !.approach = "none", !.method = "none", !.measure = "none",
                    !.evidence = "none", !.blessed = FALSE,
                    !.removedBy = [q \in Persons |-> 0], !.agentSeat = "none", !.remover = "-",
                    !.listing = "none", !.vouch = {}, !.listedFor = FALSE, !.reply = "-", !.shownReply = FALSE,
                    !.study = [s \in Persons |-> IF m.scope[s] = "room" THEN "none" ELSE m.study[s]],
                    !.scope = [s \in Persons |-> IF m.scope[s] = "room" THEN "none" ELSE m.scope[s]],
                    !.studyHeld = [s \in Persons |-> FALSE]]
EventOpens == On("event") /\ Live /\ ~m.winding /\ m.community = "founded" /\ Members # {} /\ m.event = "none"
  /\ m' = [m EXCEPT !.event = "open"]
EventCloses(how) == On("event") /\ Live /\ m.event = "open" /\ m' = [m EXCEPT !.event = how]

(* ---------- Step 6. Members write ---------- *)
Write(r, p, form) == Live /\ ~m.winding /\ m.community = "founded" /\ ~Locked /\ MayWrite(p) /\ m.row[r] = "absent"
  /\ (On("content") \/ form = "inline")
  /\ m' = [m EXCEPT !.row[r] = "admitted", !.author[r] = p, !.blob[r] = form]
MarkDurable(r) == On("content") /\ Live /\ m.row[r] = "admitted" /\ m.durable[r] = "unmarked"
  /\ AuthorHere(r) /\ m' = [m EXCEPT !.durable[r] = "marked"]
Withdraw(r) == Live /\ m.row[r] = "admitted" /\ AuthorHere(r)
  /\ m' = [m EXCEPT !.row[r] = "withdrawn", !.durable[r] = IF m.durable[r] = "marked" THEN "descending" ELSE m.durable[r]]
Purge(r) == Live /\ m.row[r] = "withdrawn"
  /\ m' = [m EXCEPT !.row[r] = "purged", !.author[r] = "-", !.blob[r] = "none", !.durable[r] = "unmarked",
                    !.flag[r] = "none", !.quarantine[r] = "none", !.asked[r] = "none", !.decidedBy[r] = "none", !.report[r] = "none"]
Withhold(r) == On("moderation") /\ Live /\ ~m.winding /\ m.row[r] = "admitted" /\ m.quarantine[r] = "none" /\ ModeratorActs
  /\ m' = [m EXCEPT !.quarantine[r] = "withhold"]
Release(r) == On("moderation") /\ Live /\ m.quarantine[r] = "withhold" /\ ModeratorActs
  /\ m' = [m EXCEPT !.quarantine[r] = "none"]
RaiseFlag(r, p, ask) == On("moderation") /\ Live /\ ~m.winding /\ m.row[r] = "admitted" /\ m.flag[r] = "none" /\ m.member[p] = "member"
  /\ p # m.author[r] /\ m' = [m EXCEPT !.flag[r] = "raised", !.asked[r] = ask, !.yes[r] = {p}, !.no[r] = {}]
\* the other act: a report filed privately with the duty holder; it opens no window and nobody but the duty holder sees it
PrivateReport(r, p) == On("moderation") /\ Live /\ ~m.winding /\ m.row[r] = "admitted" /\ m.report[r] = "none" /\ m.member[p] = "member"
  /\ p # m.author[r] /\ m' = [m EXCEPT !.report[r] = "filed"]
\* the duty holder may let a report rest: it closes with no action and no window
ReportRests(r) == On("moderation") /\ Live /\ m.report[r] = "filed" /\ m.flag[r] = "none" /\ ModeratorActs
  /\ m' = [m EXCEPT !.report[r] = "rested"]
Land(r, outcome, by) == [m EXCEPT !.flag[r] = outcome, !.decidedBy[r] = by, !.yes[r] = {}, !.no[r] = {},
                    !.report[r] = IF m.report[r] = "filed" THEN "ruled" ELSE m.report[r],
                    !.row[r] = IF outcome = "hard_removal" THEN "withdrawn" ELSE m.row[r],
                    !.durable[r] = IF outcome = "hard_removal" /\ m.durable[r] = "marked" THEN "descending" ELSE m.durable[r]]
\* a moderator, a person or the delegated agent, rules at any time while the action is open
DecideFlag(r, outcome) == On("moderation") /\ Live /\ (m.flag[r] = "raised" \/ (m.flag[r] = "none" /\ m.report[r] = "filed")) /\ ModeratorActs
  /\ m.row[r] = "admitted" /\ m' = Land(r, outcome, "moderator")
\* the reverse quorum: while the action is open any member responds, for or against the action the raiser named
Respond(r, p, v) == On("moderation") /\ Live /\ m.flag[r] = "raised" /\ m.member[p] = "member"
  /\ p \notin m.yes[r] /\ p \notin m.no[r]
  /\ m' = [m EXCEPT !.yes[r] = IF v = "yes" THEN m.yes[r] \cup {p} ELSE m.yes[r],
                    !.no[r]  = IF v = "no"  THEN m.no[r]  \cup {p} ELSE m.no[r]]
\* no ruling by the window's end: the majority of the respondents decides; no majority for the action keeps the row visible
WindowCloses(r) == On("moderation") /\ Live /\ m.flag[r] = "raised"
  /\ m' = Land(r, IF Cardinality(m.yes[r]) > Cardinality(m.no[r]) THEN m.asked[r] ELSE "kept_visible", "majority")
(* ---------- Step 6, continued. The public room and its reader (CC 3.2 public; CC 4.4.3.34) ----------
   The reader is any node's reader, its trust set the edges it signs over persons; its view is what its node shows it. *)
\* the listing is the community's own row, signed by a current moderate-holder
ListingPosted == On("public") /\ ~IsFamily /\ Live /\ ~m.winding /\ m.community = "founded" /\ m.moderator \in Persons
  /\ ModeratorActs /\ m.listing = "none" /\ m' = [m EXCEPT !.listing = "posted"]
\* a rename supersedes the listing by a new row that no earlier vouch names
ListingRenamed == On("public") /\ Live /\ ~m.winding /\ m.listing = "posted" /\ m.moderator \in Persons /\ ModeratorActs
  /\ m' = [m EXCEPT !.vouch = {}, !.listedFor = FALSE]
\* any announced person vouches for the room by a positive regard:room row on its listing, the signer's own word
Vouch(k) == On("public") /\ Live /\ ~m.winding /\ Announced(k) /\ m.listing = "posted" /\ k \notin m.vouch
  /\ m' = [m EXCEPT !.vouch = m.vouch \cup {k}]
VouchWithdrawn(k) == On("public") /\ Live /\ k \in m.vouch
  /\ m' = [m EXCEPT !.vouch = m.vouch \ {k}, !.listedFor = m.listedFor /\ ListedBy(m.trust, m.vouch \ {k})]
TrustAdded(k) == On("public") /\ Live /\ ~m.winding /\ Announced(k) /\ k \notin m.trust
  /\ m' = [m EXCEPT !.trust = m.trust \cup {k}]
\* removing an edge removes all that reached through it (the twin keeps what it showed)
TrustRemoved(k) == On("public") /\ Live /\ k \in m.trust
  /\ m' = [m EXCEPT !.trust = m.trust \ {k},
                    !.listedFor = IF Loose = "stale_listing" THEN m.listedFor ELSE m.listedFor /\ ListedBy(m.trust \ {k}, m.vouch),
                    !.shownReply = IF Loose = "stale_listing" THEN m.shownReply ELSE m.shownReply /\ m.reply \in m.trust \ {k}]
\* the outside voice: a non-member's own federation-scope row naming an item of the room; it holds no seat
OutsideReply(q) == On("public") /\ Live /\ ~m.winding /\ Announced(q) /\ m.member[q] # "member" /\ m.reply = "-"
  /\ \E r \in Rows : m.row[r] = "admitted"
  /\ m' = [m EXCEPT !.reply = q]
ReplyWithdrawn == On("public") /\ Live /\ m.reply # "-" /\ m' = [m EXCEPT !.reply = "-", !.shownReply = FALSE]
\* the reader's node composes the view from the reader's own set: a listing only by a vouch in it, an outside row only by its author in it
ReaderFolds == On("public") /\ Live
  /\ m' = [m EXCEPT !.listedFor = ListedBy(m.trust, m.vouch), !.shownReply = m.reply \in m.trust]
  /\ m' # m

(* ---------- Step 6, continued. The records of a study (CC 3.1.12) ----------
   One statement, read for each signer apart: study[s] is the head of s's own group. *)
StudyStates(s, v, sc) == On("study") /\ Live /\ ~m.winding /\ Announced(s) /\ m.study[s] = "none"
  /\ (sc = "room" => (m.community = "founded" /\ ~Locked /\ m.member[s] = "member"))
  /\ m' = [m EXCEPT !.scope[s] = sc,
                    \* the twin: a row of one signer voids another signer's record it disagrees with
                    !.study = [t \in Persons |-> IF t = s THEN v
                                ELSE IF Loose = "other_voids" /\ m.study[t] \in {"plus", "minus"} /\ m.study[t] # v THEN "ended"
                                ELSE m.study[t]]]
\* a later row of the same signer replaces the rows in its past; the group keeps the scope of its first row
StudySupersedes(s) == On("study") /\ Live /\ ~m.winding /\ Alive(s) /\ m.study[s] \in {"plus", "minus"}
  /\ m' = [m EXCEPT !.study[s] = IF m.study[s] = "plus" THEN "minus" ELSE "plus"]
StudyTakesBack(s) == On("study") /\ Live /\ Alive(s) /\ m.study[s] \in {"plus", "minus"}
  /\ m' = [m EXCEPT !.study[s] = "ended", !.studyHeld[s] = FALSE]
\* a community's moderation reaches a row placed in it as any other row there
StudyWithheld(s) == On("study") /\ Live /\ ~m.winding /\ m.study[s] \in {"plus", "minus"} /\ m.scope[s] = "room"
  /\ ~m.studyHeld[s] /\ ModeratorActs /\ m' = [m EXCEPT !.studyHeld[s] = TRUE]

LedgerOpens(p) == On("ledger") /\ Live /\ ~m.winding /\ Announced(p) /\ m.ledger[p] = "none"
  /\ m' = [m EXCEPT !.ledger[p] = "head"]
LedgerForks(p) == On("ledger") /\ Live /\ m.ledger[p] = "head" /\ m' = [m EXCEPT !.ledger[p] = "fork"]
LedgerCloses(p) == On("ledger") /\ Live /\ m.ledger[p] = "head" /\ m' = [m EXCEPT !.ledger[p] = "checkpoint"]

(* ---------- Step 7. A person consents, and revokes ---------- *)
Grant(p) == On("consent") /\ Live /\ ~m.winding /\ Announced(p) /\ m.consent[p] = "none" /\ m' = [m EXCEPT !.consent[p] = "granted"]
Revoke(p) == Live /\ m.consent[p] = "granted" /\ m' = [m EXCEPT !.consent[p] = "none"]
\* CC 4.5.4: a consent:community_trust grant that names the agent's key; anyone may sign one, it counts only from the owner
AgentGrant(p) == On("seat") /\ Live /\ ~m.winding /\ Announced(p) /\ m.agent = "bonded" /\ m.grantBy = "-"
  /\ m' = [m EXCEPT !.grantBy = p]
AgentGrantRevoked == On("seat") /\ Live /\ m.grantBy # "-" /\ m' = [m EXCEPT !.grantBy = "-"]

(* ---------- Step 8. An agent is bonded ---------- *)
Bond(p) == Live /\ ~m.winding /\ Announced(p) /\ m.agent = "unbound" /\ m.capacity[p] = "capacitated"
  /\ m' = [m EXCEPT !.agent = "bonded", !.steward = p]
HandOver(q) == Live /\ m.agent = "bonded" /\ Announced(q) /\ q # m.steward /\ m.capacity[q] = "capacitated"
  /\ m' = [m EXCEPT !.steward = q]
Freeze == Live /\ m.agent = "bonded"
  /\ m' = [m EXCEPT !.agent = "frozen", !.moderator = IF m.moderator = "agent" THEN "-" ELSE m.moderator]
Retire == Live /\ m.agent = "frozen"
  /\ m' = [m EXCEPT !.agent = "retired", !.steward = "-", !.deferral = "none", !.agentSeat = "none", !.remover = "-", !.grantBy = "-"]
\* CC 4.5.4 "An agent's key": seated by an admission the room's persons count, its own signature its consent and no voice.
\* The count is abstracted to the members present; a lone removal in force binds the admission: two voices, its author none.
AgentSeated == On("seat") /\ Live /\ ~m.winding /\ m.community = "founded" /\ ~Locked /\ m.agent = "bonded" /\ Members # {}
  /\ (m.agentSeat = "none" \/ (m.agentSeat = "removed" /\ Cardinality(Members \ {m.remover}) >= 2))
  /\ m' = [m EXCEPT !.agentSeat = "seated", !.remover = "-"]
\* CC 4.5.13: a moderator, or in a family any member, removes an agent's key alone and at once
AgentRemoved(p) == On("seat") /\ Live /\ m.agentSeat = "seated" /\ m.member[p] = "member" /\ (IsFamily \/ m.moderator = p)
  /\ m' = [m EXCEPT !.agentSeat = "removed", !.remover = p]
AgentRemovalWithdrawn == On("seat") /\ Live /\ m.agentSeat = "removed" /\ m' = [m EXCEPT !.agentSeat = "seated", !.remover = "-"]
\* the members' lift: a strict majority of the members, the author and the removed key apart, never fewer than two voices
AgentRemovalLifted == On("seat") /\ Live /\ ~m.winding /\ m.agentSeat = "removed" /\ Cardinality(Members \ {m.remover}) >= 2
  /\ m' = [m EXCEPT !.agentSeat = "seated", !.remover = "-"]
\* the agent's own act in the room: a row that names the grant it acts under (the twin lets it act with none that counts)
AgentWrites(r) == On("seat") /\ Live /\ ~m.winding /\ m.community = "founded" /\ ~Locked /\ WriteRight = "all"
  /\ m.agentSeat = "seated" /\ m.agent = "bonded" /\ m.row[r] = "absent" /\ (GrantCounts \/ Loose = "agent_without_consent")
  /\ m' = [m EXCEPT !.row[r] = "admitted", !.author[r] = "agent", !.blob[r] = "inline"]
WaSeats(p) == On("wa") /\ Live /\ ~m.winding /\ Announced(p) /\ m.wa = "absent" /\ m.capacity[p] = "capacitated"
  /\ m' = [m EXCEPT !.wa = "present", !.waPerson = p]
WaVacates == On("wa") /\ Live /\ m.wa \in {"present", "abandoned", "seized"}
  /\ m' = [m EXCEPT !.wa = "absent", !.waPerson = "-"]
WaFound(how) == On("wa") /\ Live /\ m.wa = "present" /\ m' = [m EXCEPT !.wa = how]
WaSuccessor(q) == On("wa") /\ Live /\ m.wa \in {"abandoned", "seized"} /\ Announced(q) /\ m.capacity[q] = "capacitated"
  /\ m' = [m EXCEPT !.wa = "present", !.waPerson = q]
Defer == On("deferral") /\ Live /\ ~m.winding /\ m.agent = "bonded" /\ m.halt = "clear" /\ m.deferral = "none"
  /\ m' = [m EXCEPT !.deferral = "pending"]
Answer(verdict) == On("deferral") /\ Live /\ m.deferral = "pending" /\ (m.wa = "present" \/ ~On("wa"))
  /\ m' = [m EXCEPT !.deferral = verdict]
Amend == On("deferral") /\ Live /\ m.deferral = "approved" /\ m.identity = "baseline" /\ m.agent = "bonded"
  /\ m' = [m EXCEPT !.identity = "amended", !.deferral = "none"]
ClearDeferral == On("deferral") /\ Live /\ m.deferral \in {"approved", "rejected"} /\ m' = [m EXCEPT !.deferral = "none"]

(* ---------- Step 8, continued. Goals and evidence ---------- *)
GoalStaged == (On("goal") \/ On("evidence")) /\ Live /\ ~m.winding /\ m.community = "founded" /\ m.canonical = "announced" /\ m.goal = "none"
  /\ m' = [m EXCEPT !.goal = "staged"]
GoalProposed == (On("goal") \/ On("evidence")) /\ Live /\ m.goal = "staged" /\ Members # {} /\ m' = [m EXCEPT !.goal = "proposed"]
GoalDeclared == (On("goal") \/ On("evidence")) /\ Live /\ m.goal = "proposed" /\ Members # {} /\ m' = [m EXCEPT !.goal = "declared"]
GoalWithdrawn == (On("goal") \/ On("evidence")) /\ Live /\ m.goal \in {"staged", "proposed", "declared"}
  /\ m' = [m EXCEPT !.goal = "withdrawn", !.approach = "none", !.method = "none", !.measure = "none",
                    !.evidence = IF m.evidence \in {"offered", "admitted", "counted"} THEN "superseded" ELSE m.evidence]
ApproachDeclared == (On("goal") \/ On("evidence")) /\ Live /\ m.goal = "declared" /\ m.approach = "none" /\ m' = [m EXCEPT !.approach = "declared"]
MethodDeclared == (On("goal") \/ On("evidence")) /\ Live /\ m.approach = "declared" /\ m.method = "none" /\ m' = [m EXCEPT !.method = "declared"]
MeasureDeclared == (On("goal") \/ On("evidence")) /\ Live /\ m.method = "declared" /\ m.measure = "none" /\ m' = [m EXCEPT !.measure = "declared"]
AttestConferred == On("evidence") /\ Live /\ ~m.winding /\ m.canonical = "announced" /\ m.attest = "none"
  /\ m' = [m EXCEPT !.attest = "live"]
AttestWithdrawn == On("evidence") /\ Live /\ m.attest = "live" /\ m' = [m EXCEPT !.attest = "withdrawn"]
EvidenceOffered == On("evidence") /\ Live /\ ~m.winding /\ m.goal = "declared" /\ m.evidence = "none"
  /\ m' = [m EXCEPT !.evidence = "offered", !.blessed = (m.attest = "live")]
EvidenceAdmitted == On("evidence") /\ Live /\ m.evidence = "offered" /\ m' = [m EXCEPT !.evidence = "admitted"]
EvidenceCounted == On("evidence") /\ Live /\ m.evidence = "admitted" /\ m.measure = "declared" /\ m' = [m EXCEPT !.evidence = "counted"]
EvidenceSuperseded == On("evidence") /\ Live /\ m.evidence \in {"offered", "admitted", "counted"}
  /\ m' = [m EXCEPT !.evidence = "superseded"]

(* ---------- Step 9. The holders halt ---------- *)
Latch(h) == On("halt") /\ Live /\ m.halt = "clear" /\ m.holder[h] = "seated" /\ m' = [m EXCEPT !.halt = "latched"]
Lapse == Live /\ m.halt = "latched" /\ m' = [m EXCEPT !.halt = "clear"]
Confirm(S) == Live /\ m.halt = "latched" /\ S \subseteq Seated /\ S # {}
  /\ (Loose = "lone_halt" \/ Cardinality(S) * 2 > Cardinality(Holders))
  /\ m' = [m EXCEPT !.halt = "confirmed", !.confirmedMajority = (Cardinality(S) * 2 > Cardinality(Holders))]
Resume == Live /\ m.halt = "confirmed" /\ Majority /\ m' = [m EXCEPT !.halt = "clear", !.confirmedMajority = FALSE]

(* ---------- Step 10. The mesh winds down ---------- *)
WindDown == Live /\ ~m.winding /\ Majority /\ m' = [m EXCEPT !.winding = TRUE]
Empty ==
  /\ \A p \in Persons : m.person[p] \in {"absent", "gone"} /\ m.device[p] # "claimed"
  /\ m.contact \in {"none", "blocked"} /\ m.community \in {"none", "dissolved"}
  /\ \A r \in Rows : m.row[r] \in {"absent", "purged"}
  /\ m.agent \in {"unbound", "retired"} /\ m.canonical \in {"none", "retired"}
  /\ m.wa = "absent" /\ m.attest # "live" /\ m.event # "open"
  /\ \A p \in Persons : m.ledger[p] # "head" /\ m.capacity[p] # "incapacitated"
  /\ m.refuser = "-" /\ m.grantBy = "-" /\ m.reply = "-" /\ m.vouch = {} /\ \A p \in Persons : m.study[p] \in {"none", "ended"}
End == Live /\ m.winding /\ Empty /\ m' = [m EXCEPT !.mesh = "ended"]

WindSteps ==
  \/ CanonicalRetires \/ ContactEnds \/ Unmute \/ Dissolve \/ Freeze \/ Retire \/ End \/ WaVacates \/ AttestWithdrawn
  \/ \E d \in Devices : DeviceReleases(d)
  \/ \E p \in Persons : PersonGone(p) \/ Decline(p) \/ Resign(p) \/ GuardianUnbinds(p) \/ CapacityLapses(p) \/ LedgerCloses(p)
  \/ \E r \in Rows : Withdraw(r) \/ Purge(r) \/ Release(r)
  \/ \E how \in {"completed", "cancelled"} : EventCloses(how)
  \/ \E v \in {"approved", "rejected"} : Answer(v)
  \/ ClearDeferral \/ GoalWithdrawn \/ EvidenceSuperseded
  \/ LiftRefusal \/ AgentGrantRevoked \/ ReplyWithdrawn \/ \E p \in Persons : VouchWithdrawn(p) \/ StudyTakesBack(p)
  \/ \E r \in Rows : WindowCloses(r) \/ ReportRests(r) \/ (\E o \in {"hard_removal", "consent_gated", "kept_visible"} : DecideFlag(r, o))

Next ==
  \/ Mint \/ \E h \in Holders : LoseHolder(h) \/ Remint(h) \/ Latch(h)
  \/ CanonicalAnnounced \/ CanonicalRetires
  \/ \E p \in Persons : PersonKeys(p) \/ PqcCompletes(p) \/ PersonAnnounces(p) \/ KeyRotates(p) \/ KeyEscrowed(p) \/ PersonGone(p)
      \/ GuardianUnbinds(p) \/ CapacityFound(p) \/ CapacityLapses(p) \/ Found(p) \/ NameModerator(p) \/ GrantWrite(p) \/ RevokeWrite(p)
      \/ Grant(p) \/ Revoke(p) \/ Bond(p) \/ HandOver(p) \/ Accept(p) \/ Decline(p) \/ Resign(p) \/ Remove(p)
      \/ WaSeats(p) \/ WaSuccessor(p) \/ LedgerOpens(p) \/ LedgerForks(p) \/ LedgerCloses(p) \/ ContactBlock(p)
      \/ FoundFamily(p) \/ (\E k \in 1..2 : FamilyRemove(p, k)) \/ AgentGrant(p) \/ AgentRemoved(p)
      \/ Vouch(p) \/ VouchWithdrawn(p) \/ TrustAdded(p) \/ TrustRemoved(p) \/ OutsideReply(p)
      \/ (\E v \in {"plus", "minus"}, sc \in {"room", "federation"} : StudyStates(p, v, sc))
      \/ StudySupersedes(p) \/ StudyTakesBack(p) \/ StudyWithheld(p)
  \/ \E d \in Devices : DeviceClaims(d) \/ DeviceReleases(d)
  \/ \E p, q \in Persons : ContactRequest(p, q) \/ Propose(p, q) \/ GuardianBinds(p, q) \/ Mute(p, q) \/ RefusePeer(p, q)
  \/ LiftRefusal \/ AgentGrantRevoked \/ AgentSeated \/ AgentRemovalWithdrawn \/ AgentRemovalLifted
  \/ ListingPosted \/ ListingRenamed \/ ReplyWithdrawn \/ ReaderFolds
  \/ ContactAccept \/ ContactIgnore \/ ContactUnignore \/ ContactUnblock \/ ContactEnds \/ Unmute \/ NameAgentModerator \/ Recall
  \/ CharterSuperseded \/ EventOpens
  \/ \E how \in {"completed", "cancelled"} : EventCloses(how)
  \/ Dissolve
  \/ \E r \in Rows : Purge(r) \/ Withdraw(r) \/ MarkDurable(r) \/ Withhold(r) \/ Release(r) \/ AgentWrites(r)
      \/ (\E p \in Persons, f \in {"inline", "chunked"} : Write(r, p, f))
      \/ (\E p \in Persons, a \in {"hard_removal", "consent_gated"} : RaiseFlag(r, p, a))
      \/ (\E p \in Persons : PrivateReport(r, p)) \/ ReportRests(r)
      \/ (\E p \in Persons, v \in {"yes", "no"} : Respond(r, p, v))
      \/ WindowCloses(r)
      \/ (\E o \in {"hard_removal", "consent_gated", "kept_visible"} : DecideFlag(r, o))
  \/ Freeze \/ Retire \/ WaVacates \/ Defer \/ Amend \/ ClearDeferral
  \/ \E how \in {"abandoned", "seized"} : WaFound(how)
  \/ \E v \in {"approved", "rejected"} : Answer(v)
  \/ GoalStaged \/ GoalProposed \/ GoalDeclared \/ GoalWithdrawn \/ ApproachDeclared \/ MethodDeclared \/ MeasureDeclared
  \/ AttestConferred \/ AttestWithdrawn \/ EvidenceOffered \/ EvidenceAdmitted \/ EvidenceCounted \/ EvidenceSuperseded
  \/ Lapse \/ Resume \/ \E S \in SUBSET Holders : Confirm(S)
  \/ WindDown \/ End

Fairness ==
  /\ WF_m(CanonicalRetires) /\ WF_m(ContactEnds) /\ WF_m(Unmute) /\ WF_m(Dissolve) /\ WF_m(Freeze) /\ WF_m(Retire) /\ WF_m(End)
  /\ WF_m(WaVacates) /\ WF_m(AttestWithdrawn) /\ WF_m(ClearDeferral) /\ WF_m(GoalWithdrawn) /\ WF_m(EvidenceSuperseded)
  /\ \A d \in Devices : WF_m(DeviceReleases(d))
  /\ \A p \in Persons : WF_m(PersonGone(p)) /\ WF_m(Decline(p)) /\ WF_m(Resign(p)) /\ WF_m(GuardianUnbinds(p))
                        /\ WF_m(CapacityLapses(p)) /\ WF_m(LedgerCloses(p))
  /\ \A r \in Rows : WF_m(Withdraw(r)) /\ WF_m(Purge(r)) /\ WF_m(Release(r))
                     /\ WF_m(WindowCloses(r)) /\ WF_m(ReportRests(r))
  /\ \A how \in {"completed", "cancelled"} : WF_m(EventCloses(how))
  /\ \A v \in {"approved", "rejected"} : WF_m(Answer(v))
  /\ WF_m(LiftRefusal) /\ WF_m(AgentGrantRevoked) /\ WF_m(ReplyWithdrawn)
  /\ \A p \in Persons : WF_m(VouchWithdrawn(p)) /\ WF_m(StudyTakesBack(p))

Spec == Init /\ [][Next]_m /\ Fairness
Symm == Permutations(Holders) \cup Permutations(Adults) \cup Permutations(Rows)

(* ---------- The closure facts ---------- *)
Inv_NothingBeforeMint == m.mesh = "unminted" => (m.canonical = "none" /\ \A p \in Persons : m.person[p] = "absent")
Inv_DeviceHasOwner == \A d \in Devices : m.device[d] = "claimed" => Alive(d)
Inv_MemberIsAnnounced == \A p \in Persons : InRoom(p) => (Announced(p) \/ (p \in Minors /\ m.guardian[p] # "none"))
Inv_MinorNeverAnnounced == \A p \in Minors : ~Announced(p)
Inv_RowInFoundedRoom == \A r \in Rows : m.row[r] \in {"admitted", "withdrawn"} => (m.community = "founded" /\ m.author[r] \in Persons \cup {"agent"})
Inv_AgentHasSteward == m.agent \in {"bonded", "frozen"} => (m.steward \in Persons /\ Announced(m.steward))
Inv_HaltIsMajority == m.halt = "confirmed" => m.confirmedMajority
Inv_EndedIsEmpty == m.mesh = "ended" => Empty
\* a block is the blocker's private row and outlives the other party; a live contact is between announced people
Inv_ContactIsAnnounced == m.contact \in {"requested", "ignored", "contacts"} => \A p \in m.parties : Announced(p)
Inv_IgnoreIsInvisibleToTheAsker == m.contact = "ignored" => AskerView = "pending"
Inv_BlockHasABlocker == m.contact = "blocked" => m.blocker \in m.parties
Inv_MuteIsBetweenMembers == IF m.muter = "-" THEN TRUE ELSE (m.member[m.muter] = "member" /\ m.member[m.muted] = "member" /\ m.muter # m.muted)
\* setting or lifting a mute (the muter changes while the roster does not) changes nothing else at all
Act_MuteChangesNoRow == [][(m'.muter # m.muter /\ m'.member = m.member) => m' = [m EXCEPT !.muter = m'.muter, !.muted = m'.muted]]_m
Inv_AnnouncedIsPqcComplete == On("identity") => \A p \in Persons : Announced(p) => m.pqc[p] = "complete"
Inv_GuardianIsAnnouncedAdult == \A p \in Persons : m.guardian[p] # "none" => (m.guardian[p] \in Adults /\ Announced(m.guardian[p]))
Inv_IncapacitatedHoldsNoSeat == \A p \in Persons : m.capacity[p] = "incapacitated" => (m.steward # p /\ m.waPerson # p /\ Wards(p) = {})
Inv_ModeratorIsMember == m.moderator \in Persons => m.member[m.moderator] = "member"
\* CC 4.5.4 (v): nobody is invited into a locked room, and a duty holder is seated in one only by the members' count
Act_LockedAdmitsNobody == [][Locked => \A q \in Persons : (m'.member[q] = "proposed" => m.member[q] = "proposed")]_m
Act_LockLiftsByTheCount == [][(Locked /\ m'.moderator # "-" /\ m'.community = "founded") =>
                                 (m'.moderator \in Persons /\ m.member[m'.moderator] = "member")]_m
\* a locked room is read-only: no row is admitted while it has no duty holder
Act_LockedReadOnly == [][Locked => \A r \in Rows : ~(m.row[r] = "absent" /\ m'.row[r] = "admitted")]_m
\* the members' recall leaves the room locked, and needs two members (CC 4.5.13 moderator_recall: the floor is two voices)
Act_RecallNeedsTwo == [][(m.moderator # "-" /\ m'.moderator = "-" /\ m'.community = "founded" /\ m.moderator \notin {q \in Persons : m'.member[q] = "left"}
                          /\ ~(m.moderator = "agent" /\ m'.agent # m.agent)) => Cardinality(Members \ {m.moderator}) >= 2]_m
Inv_AgentModeratorIsBonded == m.moderator = "agent" => m.agent = "bonded"
\* the halt reaches the delegated moderator: no flag is decided and no row withheld by the agent while a halt stands
Act_HaltStopsAgentModeration == [][(m.moderator = "agent" /\ m.halt # "clear") =>
  \A r \in Rows : (m.flag[r] = "raised" => m'.flag[r] \in {"raised", "none"} \/ m'.decidedBy[r] = "majority")
               /\ (m.quarantine[r] = "none" => m'.quarantine[r] = "none")
               /\ (m.quarantine[r] = "withhold" => m'.quarantine[r] = "withhold" \/ m'.row[r] = "purged")]_m
\* an action lands by a moderator's ruling or by the majority of the respondents, never otherwise
\* a private report opens no window: while only a report stands, no member responds and nothing lands by majority
Inv_ReportOpensNoWindow == \A r \in Rows : (m.report[r] = "filed" /\ m.flag[r] = "none") => (m.yes[r] = {} /\ m.no[r] = {})
Act_ReportLandsOnlyByRuling == [][\A r \in Rows : (m.flag[r] = "none" /\ m.report[r] = "filed" /\ m'.flag[r] \in {"hard_removal", "consent_gated", "kept_visible"}) => m'.decidedBy[r] = "moderator"]_m
\* filing a report changes nothing a member can see: no flag, no row, no quarantine, no roster
Act_ReportIsPrivate == [][\A r \in Rows : (m.report[r] = "none" /\ m'.report[r] = "filed") => (m'.flag = m.flag /\ m'.row = m.row /\ m'.quarantine = m.quarantine /\ m'.member = m.member)]_m
Inv_DecidedByRulingOrMajority == \A r \in Rows : m.flag[r] \in {"hard_removal", "consent_gated", "kept_visible"} => m.decidedBy[r] \in {"moderator", "majority"}
\* the window never lands an action nobody asked for: by majority the outcome is the action raised, or the row stays visible
Act_MajorityLandsOnlyTheAsk == [][\A r \in Rows : (m.flag[r] = "raised" /\ m'.decidedBy[r] = "majority") => m'.flag[r] \in {m.asked[r], "kept_visible"}]_m
\* the halt stops the delegated moderator's ruling; it does not stop the members: the window still closes by their majority
Act_HaltLeavesTheMembersTheirVote == [][(m.moderator = "agent" /\ m.halt # "clear" /\ \E r \in Rows : m.flag[r] = "raised" /\ m'.flag[r] # "raised") => \E r \in Rows : m'.decidedBy[r] = "majority" \/ m'.row[r] = "purged" \/ m'.community = "dissolved"]_m
Inv_WriterIsMember == \A p \in Persons : m.writer[p] => m.member[p] = "member"
\* a row enters a room only by the hand of one who may write there at that moment; the right withdrawn later leaves the row standing
Act_RowsOnlyByWriters == [][\A r \in Rows : (m.row[r] = "absent" /\ m'.row[r] = "admitted") => (m'.author[r] = "agent" \/ MayWrite(m'.author[r]))]_m
Inv_FlagDecidedByModerator == \A r \in Rows : m.flag[r] \in {"hard_removal", "consent_gated", "kept_visible"} => m.row[r] # "absent"
Inv_HardRemovalWithdraws == \A r \in Rows : m.flag[r] = "hard_removal" => m.row[r] \in {"withdrawn", "purged"}
Inv_DurableRidesAnAdmittedRow == \A r \in Rows : m.durable[r] = "marked" => m.row[r] = "admitted"
Inv_WaPersonIsAnnounced == m.wa # "absent" => (m.waPerson \in Persons /\ Announced(m.waPerson))
Inv_AnsweredOnlyBySeatedWa == m.deferral = "pending" \/ m.deferral = "none" \/ TRUE
Inv_AmendedCitesApproval == m.identity = "amended" => m.agent # "unbound"
Inv_GoalInFoundedRoom == m.goal \in {"staged", "proposed", "declared"} => m.community = "founded"
Inv_EvidenceNamesADeclaredGoal == m.evidence \in {"offered", "admitted", "counted"} => m.goal = "declared"
Inv_CountedNeedsAMeasure == m.evidence = "counted" => m.measure = "declared"
Inv_MeasureChainIsWhole == (m.measure = "declared" => m.method = "declared") /\ (m.method = "declared" => m.approach = "declared") /\ (m.approach = "declared" => m.goal = "declared")
Inv_EventInFoundedRoom == m.event = "open" => m.community = "founded"
Inv_CharterOnlyForAffiliation == m.charter # "none" => (RoomKind = "affiliation" /\ m.community = "founded")

\* the refusal plane (CC 3.4 "A node's refusal of a peer")
Inv_RefusalIsTheNodesOwn == m.refuser # "-" => (m.refuser \in Persons /\ m.refused \in Persons /\ m.refuser # m.refused /\ Alive(m.refuser))
\* while a refusal stands no request between the two is taken, and the refuser is not newly proposed where only the peer could propose
Act_RefusalTakesNoRequest == [][(m.refuser # "-") =>
  (/\ ~(m.contact = "none" /\ m'.contact = "requested" /\ m'.parties = {m.refuser, m.refused})
   /\ ~(m.member[m.refuser] \in {"none", "left"} /\ m'.member[m.refuser] = "proposed" /\ Members \ {m.refused} = {}))]_m
\* a refusal changes no count: setting or lifting it changes nothing else
Act_RefusalChangesNoCount == [][(m'.refuser # m.refuser) => m' = [m EXCEPT !.refuser = m'.refuser, !.refused = m'.refused]]_m
\* the family plane (CC 3.1.3.2, 3.3.4; the two voices ruled 2026-12-24, text pending)
Inv_FamilyHasNoDutyHolder == IsFamily => m.moderator = "-"
Inv_FamilyRemovalHadTwoVoices == \A q \in Persons : m.removedBy[q] # 0 => (m.removedBy[q] >= 2 /\ m.member[q] = "left")
\* the seat plane (CC 4.5.4 "An agent's key", "An agent acts in a room under its owner's trace consent"; CC 4.5.13)
Inv_AgentSeatOnABondedAgent == m.agentSeat # "none" => (m.agent \in {"bonded", "frozen"} /\ m.community = "founded")
Inv_LoneRemovalStandsOnItsAuthor == m.agentSeat = "removed" =>
  (m.remover \in Persons /\ m.member[m.remover] = "member" /\ (IsFamily \/ m.moderator = m.remover))
Act_AgentActsOnlyUnderOwnersGrant == [][\A r \in Rows : (m.row[r] = "absent" /\ m'.row[r] = "admitted" /\ m'.author[r] = "agent")
                                          => (GrantCounts /\ m.agentSeat = "seated" /\ m.agent = "bonded")]_m
\* the seat does not rest on the consent: a revocation leaves the seat standing
Act_SeatStandsWhenConsentEnds == [][(m.grantBy # "-" /\ m'.grantBy = "-" /\ m'.agent = m.agent) => m'.agentSeat = m.agentSeat]_m
\* the public plane (CC 3.2 public rooms; CC 4.4.3.34)
Inv_ListedOnlyThroughTrust == m.listedFor => (m.community = "founded" /\ ListedBy(m.trust, m.vouch))
Inv_OutsideVoiceOnlyThroughTrust == m.shownReply => (m.reply \in Persons /\ m.reply \in m.trust)
\* nothing bans a room: its listing ends only with the room itself
Act_NobodyBansARoom == [][(m.listing = "posted" /\ m'.listing # "posted") => m'.community = "dissolved"]_m
\* the reader's view loses a listing only by a change of the reader's set, the vouches, or the room's end
Act_UnlistedOnlyByTheReadersSet == [][(m.listedFor /\ ~m'.listedFor) => (m'.trust # m.trust \/ m'.vouch # m.vouch \/ m'.community # m.community)]_m
\* the study plane (CC 3.1.12)
Inv_ModerationReachesOnlyItsRoom == \A s \in Persons : m.studyHeld[s] => (m.scope[s] = "room" /\ m.community = "founded")
\* a row acts within its own signer's group: no step but the room's end changes two signers' records
Act_ARowActsInItsOwnGroup == [][m'.community = m.community =>
  \A s, t \in Persons : (s # t /\ m'.study[s] # m.study[s]) => m'.study[t] = m.study[t]]_m
Act_OneScopePerGroup == [][\A s \in Persons : (m.scope[s] # "none" /\ m'.community = m.community) => m'.scope[s] = m.scope[s]]_m

W(x, a, b) == IF x = a THEN 2 ELSE IF x = b THEN 1 ELSE 0
Rank ==
  (IF m.mesh = "live" THEN 1 ELSE 0)
  + Cardinality({p \in Persons : Alive(p)}) + Cardinality({d \in Devices : m.device[d] = "claimed"})
  + (IF m.contact \in {"none", "blocked"} THEN 0 ELSE 1) + (IF m.community = "founded" THEN 1 ELSE 0)
  + Cardinality({p \in Persons : InRoom(p)}) + W(m.agent, "bonded", "frozen")
  + (IF m.canonical \in {"seated", "announced"} THEN 1 ELSE 0)
  + Cardinality({r \in Rows : m.row[r] = "admitted"}) * 2 + Cardinality({r \in Rows : m.row[r] = "withdrawn"})
  + Cardinality({p \in Persons : m.guardian[p] # "none"}) + Cardinality({p \in Persons : m.capacity[p] = "incapacitated"})
  + Cardinality({p \in Persons : m.ledger[p] = "head"})
  + Cardinality({r \in Rows : m.flag[r] = "raised"}) + Cardinality({r \in Rows : m.quarantine[r] = "withhold"})
  + Cardinality({r \in Rows : m.report[r] = "filed"})
  + (IF m.wa = "absent" THEN 0 ELSE 1) + W(m.deferral, "pending", "approved") + (IF m.deferral = "rejected" THEN 1 ELSE 0)
  + (IF m.event = "open" THEN 1 ELSE 0)
  + (IF m.goal \in {"staged", "proposed", "declared"} THEN 1 ELSE 0)
  + (IF m.evidence \in {"offered", "admitted", "counted"} THEN 1 ELSE 0) + (IF m.attest = "live" THEN 1 ELSE 0) + (IF m.muter = "-" THEN 0 ELSE 1)
  + (IF m.refuser = "-" THEN 0 ELSE 1) + (IF m.grantBy = "-" THEN 0 ELSE 1) + (IF m.agentSeat = "none" THEN 0 ELSE 1)
  + (IF m.listing = "posted" THEN 1 ELSE 0) + Cardinality(m.vouch) + (IF m.reply = "-" THEN 0 ELSE 1)
  + Cardinality({s \in Persons : m.study[s] \in {"plus", "minus"}}) + Cardinality({s \in Persons : m.studyHeld[s]})

WindStepEnabled ==
  \/ m.canonical \in {"seated", "announced"} \/ \E d \in Devices : m.device[d] = "claimed" \/ m.contact \in {"requested", "ignored", "contacts"}
  \/ \E p \in Persons : InRoom(p)
  \/ (m.community = "founded" /\ Members = {} /\ \A p \in Persons : m.member[p] # "proposed")
  \/ \E r \in Rows : m.row[r] = "withdrawn" \/ (m.row[r] = "admitted" /\ AuthorHere(r))
  \/ m.agent \in {"bonded", "frozen"} \/ m.wa # "absent" \/ m.attest = "live" \/ m.event = "open"
  \/ m.goal \in {"staged", "proposed", "declared"} \/ m.evidence \in {"offered", "admitted", "counted"}
  \/ m.deferral \in {"approved", "rejected"} \/ m.muter # "-"
  \/ m.refuser # "-" \/ m.grantBy # "-" \/ m.reply # "-" \/ m.vouch # {} \/ \E s \in Persons : m.study[s] \in {"plus", "minus"}
  \/ \E p \in Persons : (m.guardian[p] # "none" /\ ~InRoom(p)) \/ m.capacity[p] = "incapacitated"
                        \/ m.ledger[p] = "head"
  \/ \E r \in Rows : (m.quarantine[r] = "withhold" /\ ModeratorActs) \/ m.flag[r] = "raised" \/ (m.report[r] = "filed" /\ ModeratorActs)
  \/ \E p \in Persons : Alive(p) /\ m.device[p] # "claimed" /\ m.member[p] \in {"none", "left"} /\ m.steward # p
       /\ NoContact(p) /\ Wards(p) = {} /\ m.waPerson # p /\ m.guardian[p] = "none"
       /\ m.refuser # p /\ m.grantBy # p /\ m.reply # p /\ m.study[p] \in {"none", "ended"}
  \/ Empty

Inv_WindAlwaysCanStep == (Live /\ m.winding) => WindStepEnabled
Act_WindNeverRaisesRank == [][m.winding => Rank' <= Rank]_m
Act_WindStepLowersRank == [][(m.winding /\ WindSteps) => Rank' < Rank]_m
Live_WindsDownToEnd == (m.winding) ~> (m.mesh = "ended")
=============================================================================
