#!/usr/bin/env python3
"""The rows of a moderator election, read over small rooms (CC 4.5.13, CC 4.5.4).

Expected answers, written before the search:
  E1  a room of one locks and seats its one person by that person's own ballot
  E2  no room is locked beyond its members' reach: wherever a seated person has not
      declined, some ballots of the seated persons seat one of them, a decliner's
      ballot counting as any other
  E3  a person who left is no voice and no candidate: with the leaving in the
      counted set, their ballots change nothing
  E4  the seated person is seated in the room, accepted, and no decline of theirs is
      in the acceptance's past or concurrent with it
  E5  nobody is seated below the floor, the smaller of two and the persons seated
  E6  the election's id is a function of the room and the latest seatings that count:
      a ballot, a decline, a leaving or an acceptance that lost does not move it,
      a new seating does, and arrival order does not
  E7  a decline that has the acceptance in its past unseats nobody
  E8  an acceptance whose set leaves out a row of the election in its own past
      seats nobody
  E9  a ballot naming another election is not counted
  E10 candidates whom no counting ballot places first are eliminated together before
      the weakest is sought: five persons, two of them ranked by nobody, still elect
  E11 the set an acceptance binds is exactly the rows it names under ack: a row of the
      election in its past that it leaves out, or a row under ack that is no row of the
      election, and it concludes nothing; a withdrawal of a decline, and of such a
      withdrawal, are rows of the election though they move no count
  E12 an acceptance rests on a landing only where it names that landing itself; with the
      landing in its past through another row alone it stands by the early close or not
      at all
  E13 an acceptance concludes only where the room is locked in its past: the end of the
      last duty seat is there, named beside the set where it is a holder's own
      withdrawal, and never counted into the set; a room never seated needs none
  E14 an id is read in the past of the row that states it: a conferral is a seating row
      there only with its acceptance, so a ballot that names a conferral and not its
      acceptance votes in the election before it

A person the text names is read here through a field the worlds already have. A person
with no key that stands, by rows the acceptance names, is out of the electorate and no
candidate, exactly as a person whose resignation is in the set (`left`). The count reads
no age row: a member barred at their own node signs no acceptance, and is passed over by
their decline (`declined`) or their grace, as any candidate is.
"""
import itertools, sys, hashlib

def subsets(xs, upto=None):
    xs = list(xs)
    upto = len(xs) if upto is None else upto
    return map(frozenset, itertools.chain.from_iterable(itertools.combinations(xs, k) for k in range(upto + 1)))

def irv(bs, cands, plant=None):
    """Instant runoff; a tie for weakest seats nobody."""
    cands = set(cands)
    while cands:
        tops, n = {}, 0
        for r in bs:
            r = [c for c in r if c in cands]
            if r:
                tops[r[0]] = tops.get(r[0], 0) + 1
                n += 1
        if n == 0:
            return None
        for c, v in tops.items():
            if 2 * v > n:
                return c
        unranked = {c for c in cands if not tops.get(c)}
        if unranked and plant != 'literal_tie':
            cands -= unranked                         # E10: together, and no ballot moves
            continue
        low = min(tops.get(c, 0) for c in cands)
        weakest = [c for c in cands if tops.get(c, 0) == low]
        if len(weakest) != 1:
            return None
        cands -= set(weakest)
    return None

def count(w, plant=None):
    """Who the count over the acceptance's set yields, or None. Ballots: p -> (ranks, names_this_id)."""
    roster, ballots, left, declined, omitted = w
    live = roster if plant == 'leaver_votes' else roster - left
    struck = {p for p, rel in declined.items() if rel == 'before'}
    if plant == 'decline_lost':
        struck = set()
    voters = live - (struck if plant == 'decliner_no_vote' else set())
    bs = [tuple(r for r in ranks if r in live) for p, (ranks, same) in ballots.items()
          if p in voters and p != omitted and (same or plant == 'any_id')]
    n = len(roster) if plant == 'floor_named' else len(roster - left)
    floor = 2 if plant == 'floor_two' else min(2, n)
    if n == 0 or len(bs) < max(floor, 1):
        return None
    return irv(bs, live - struck, plant)

def seat(w, plant=None):
    roster, ballots, left, declined, omitted = w
    if omitted is not None and plant != 'omit_ok':
        return None                                   # E8: the set is not closed over its past
    win = count(w, plant)
    if win is None:
        return None
    rel = declined.get(win)
    if rel == 'concurrent' and plant != 'concurrent_seats':
        return None                                   # contested: neither counts
    return win                                        # rel == 'after' concludes nothing (unless planted)

def unseated_by_later_decline(w, plant=None):
    win = seat(w, plant)
    return plant == 'late_decline_unseats' and win is not None and w[3].get(win) == 'after'

def election_id(room, seatings, rows, plant=None):
    """seatings: (row id, ids of seatings in its past, counts). The latest are those in no other's past."""
    live = [(s, p) for s, p, counts in seatings if counts or plant == 'lost_seats']
    past = set().union(*[p for _, p in live]) if live else set()
    tips = sorted(s for s, _ in live if s not in past) or ['genesis']
    body = [room] + tips + (sorted(rows) if plant == 'id_all_rows' else [])
    return hashlib.sha256('|'.join(body).encode()).hexdigest()

# ---- an acceptance read from the rows it names (CC 3.1.4, CC 4.5.13) ---------------------------------------
# A past is {row id: (kind, of)}: every row in a row's causal past, however it comes in. Kinds: ballot, decline,
# withdrawal (of a ballot, of a decline or of such a withdrawal), resignation, no_key (a person has no key left that
# stands), landing, founding (of=True where the record seats a duty holder), conferral, conferral_acceptance (of the
# conferral), seat_end (of the seating row it ends), other.
SET_KINDS = {'ballot', 'decline', 'withdrawal', 'resignation', 'no_key'}

def seatings(past, plant=None):
    """The seating rows that count in a past, and of those the ones whose seat has not ended there."""
    accepted = {of for kind, of in past.values() if kind == 'conferral_acceptance'}
    seated = {i for i, (kind, of) in past.items()
              if (kind == 'founding' and of) or (kind == 'conferral' and (i in accepted or plant == 'conferral_alone'))}
    ended = {of for kind, of in past.values() if kind == 'seat_end'}
    return seated, seated - ended

def id_in(room, past, plant=None):
    """The election id a row states, read in its own past (the latest seating rows; here every seating is latest)."""
    seated, _ = seatings(past, plant)
    return election_id(room, [(i, frozenset(), True) for i in sorted(seated)], set())

def accepted(named, past, plant=None):
    """'counts', 'early' (it rests on no landing and stands by the early close alone) or None."""
    ack, cites = set(named.get('ack', ())), set(named.get('cites', ()))
    kinds = {i: k for i, (k, _) in past.items()}
    if plant != 'set_may_omit' and {i for i, k in kinds.items() if k in SET_KINDS} - ack:
        return None                                   # E11: a row of the election in its past is not in its set
    if plant != 'set_any_row' and any(kinds.get(i) not in SET_KINDS for i in ack):
        return None                                   # E11: a row under ack that is no row of the election
    if plant != 'lock_unread' and seatings(past)[1]:
        return None                                   # E13: a duty seat stands in its past, so the room is not locked there
    landings = {i for i, k in kinds.items() if k == 'landing'}
    return 'counts' if (landings if plant == 'landing_in_past' else landings & cites) else 'early'   # E12

def naming_facts(plant=None):
    """(key, what) for each expected answer about naming that fails."""
    bad = []
    F = ('founding', True)                            # the founding record seats a duty holder
    base = {'f': F, 'end': ('seat_end', 'f'), 'b1': ('ballot', None), 'b2': ('ballot', None), 'L': ('landing', None)}
    full = {'ack': {'b1', 'b2'}, 'cites': {'f', 'end', 'L'}}
    def want(key, what, got, expected):
        if got != expected: bad.append((key, f'{what}: {got}, expected {expected}'))
    want('E11', 'the whole set named', accepted(full, base, plant), 'counts')
    want('E11', 'a ballot in its past left out of the set', accepted({'ack': {'b1'}, 'cites': {'f', 'end', 'L'}}, base, plant), None)
    want('E11', 'the seat end counted into the set', accepted({'ack': {'b1', 'b2', 'end'}, 'cites': {'f', 'L'}}, base, plant), None)
    want('E11', 'the landing counted into the set', accepted({'ack': {'b1', 'b2', 'L'}, 'cites': {'f', 'end'}}, base, plant), None)
    wd = dict(base, d=('decline', None), wd=('withdrawal', 'd'), wwd=('withdrawal', 'wd'))
    want('E11', 'a withdrawal of a decline and of that withdrawal, under ack',
         accepted({'ack': {'b1', 'b2', 'd', 'wd', 'wwd'}, 'cites': {'f', 'end', 'L'}}, wd, plant), 'counts')
    want('E11', 'a withdrawal of a decline named beside the set',
         accepted({'ack': {'b1', 'b2', 'd', 'wwd'}, 'cites': {'f', 'end', 'L', 'wd'}}, wd, plant), None)
    want('E12', 'the landing in its past through another row alone', accepted({'ack': {'b1', 'b2'}, 'cites': {'f', 'end'}}, base, plant), 'early')
    want('E13', 'the last holder laid the duty down, and the row is named beside the set', accepted(full, base, plant), 'counts')
    no_end = {k: v for k, v in base.items() if k != 'end'}
    want('E13', 'the end of the last duty seat is not in its past', accepted({'ack': {'b1', 'b2'}, 'cites': {'f', 'L'}}, no_end, plant), None)
    never = {'f0': ('founding', False), 'b1': ('ballot', None), 'b2': ('ballot', None), 'L': ('landing', None)}
    want('E13', 'a room never seated', accepted({'ack': {'b1', 'b2'}, 'cites': {'f0', 'L'}}, never, plant), 'counts')
    conf = {'f': F, 'end': ('seat_end', 'f'), 'c': ('conferral', None)}
    with_acc = dict(conf, ca=('conferral_acceptance', 'c'))
    if id_in('room', conf, plant) != id_in('room', {'f': F}, plant):
        bad.append(('E14', 'a conferral with no acceptance in the past moves the id'))
    if id_in('room', with_acc, plant) == id_in('room', {'f': F}, plant):
        bad.append(('E14', 'a conferral with its acceptance in the past does not move the id'))
    return bad

def worlds(maxn=3):
    for n in range(1, maxn + 1):
        roster = frozenset(range(n))
        rank_opts = [None] + [r for k in (1, 2) for r in itertools.permutations(range(n), k)]
        for left in subsets(roster, n - 1):
            for ranks in itertools.product(rank_opts, repeat=n):
                for other in [None] + [p for p in range(n) if ranks[p]]:
                    ballots = {p: (r, p != other) for p, r in enumerate(ranks) if r}
                    for dec in subsets(roster, 1):
                        for rel in (('before', 'concurrent', 'after') if dec else (None,)):
                            for omitted in [None] + list(ballots):
                                yield (roster, ballots, left, {p: rel for p in dec}, omitted)

def check(plant=None):
    bad = {}
    def fail(k, w):
        bad.setdefault(k, w)
    seen, reach = 0, {}
    for w in worlds():
        seen += 1
        roster, ballots, left, declined, omitted = w
        live = roster - left
        s = seat(w, plant)
        if s is not None:
            if s not in live or declined.get(s) in ('before', 'concurrent'):
                fail('E4', w)
            if sum(1 for p in ballots if p in live) < min(2, len(live)):
                fail('E5', w)
            if omitted is not None:
                fail('E8', w)
        if unseated_by_later_decline(w, plant):
            fail('E7', w)
        w2 = (roster, {p: b for p, b in ballots.items() if p not in left}, left, declined, omitted if omitted not in left else None)
        if omitted not in left and seat(w2, plant) != s:
            fail('E3', w)
        w3 = (roster, {p: b for p, b in ballots.items() if b[1]}, left, declined, omitted if omitted is None or ballots[omitted][1] else None)
        if (omitted is None or ballots[omitted][1]) and seat(w3, plant) != s:
            fail('E9', w)
        struck = frozenset(p for p, rel in declined.items() if rel == 'before')
        if omitted is None and all(b[1] for b in ballots.values()) and 'concurrent' not in declined.values() and live - struck:
            k = (roster, left, struck)
            reach[k] = reach.get(k, False) or s is not None
    for k, ok in reach.items():
        if not ok:
            fail('E1' if len(k[0]) == 1 else 'E2', k)
    if irv([(0,), (0,), (1,), (1,), (2, 0)], range(5), plant) != 0:
        fail('E10', 'two candidates nobody ranks stop the count')
    s1 = [('s1', frozenset(), True)]
    base = election_id('room', s1, set(), plant)
    if election_id('room', s1, {'b0', 'leave1', 'decline2'}, plant) != base:
        fail('E6', 'rows move the id')
    if election_id('room', s1 + [('a_lost', frozenset({'s1'}), False)], set(), plant) != base:
        fail('E6', 'an acceptance that lost moves the id')
    if election_id('room', s1 + [('s2', frozenset({'s1'}), True)], set(), plant) == base:
        fail('E6', 'a new seating does not move the id')
    two = [('s1', frozenset(), True), ('s2', frozenset(), True)]
    if election_id('room', two, set(), plant) != election_id('room', two[::-1], set(), plant):
        fail('E6', 'order of arrival moves the id')
    if election_id('room', [], set(), plant) != election_id('room', [], {'b0'}, plant):
        fail('E6', 'unseated room')
    for key, what in naming_facts(plant):
        fail(key, what)
    return seen, bad

PLANTS = {'floor_two': 'E1', 'floor_named': 'E2', 'decliner_no_vote': 'E2', 'leaver_votes': 'E3',
          'decline_lost': 'E4', 'concurrent_seats': 'E4', 'id_all_rows': 'E6', 'lost_seats': 'E6',
          'late_decline_unseats': 'E7', 'omit_ok': 'E8', 'any_id': 'E9', 'literal_tie': 'E10',
          'set_may_omit': 'E11', 'set_any_row': 'E11', 'landing_in_past': 'E12', 'lock_unread': 'E13',
          'conferral_alone': 'E14'}

if __name__ == '__main__':
    seen, bad = check()
    print(f'worlds: {seen}; expected answers failing: {sorted(bad) or "none"}')
    for k, w in bad.items():
        print('  ', k, w)
    caught = 0
    for p, want in PLANTS.items():
        _, b = check(p)
        hit = want in b
        caught += hit
        print(f'plant {p}: {"caught by " + want if hit else "NOT CAUGHT"} (all: {sorted(b)})')
    ok = not bad and caught == len(PLANTS)
    print(f'plants caught: {caught}/{len(PLANTS)}; RESULT: {"ok" if ok else "FAIL"}')
    if '--check' in sys.argv:
        sys.exit(0 if ok else 1)
