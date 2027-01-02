# `formal/persons_devices` — a person's devices, read from the rows held

**The rules it models.** CC 2.6.1.7 (which key speaks for a person, and what an eviction ends), CC 3.3.6.4 (the list
of a person's devices: additions, evictions, the two paths, heads and further heads, signs of life, and which places
an eviction ends), CC 4.4.3.30 (what an act of a removed key is worth) and CC 4.5.4 (whose a room's seat is that names
a key of the list). Every answer is a function of the rows a reader holds and the changes it has acknowledged: no
clock and no order of arrival. The only instants compared are one key's own.

**How.** The expected answers were written first, as a table and as stories. The rules are run against them, against
every closed subset of each world, and against a holder of one key who signs whatever it likes, over two and three
devices. A removal from the list is added to every past of a counted row of a room, and then a first record that the
removed phone signs, 7,456 steps in twenty small worlds: no room gains or loses a member by either, and no key gains a
voice. One stated cost must show itself: a seat's row that names the phone, with neither the list nor a record of the
phone behind it, reads like one that seats an agent, so a record that calls the phone an agent's decides. A room that
one person founded and let people into alone is read over every set of rows a reader can hold, with the founder's
phone taken off and a thief's admission beside. Each switch in `RULE` is a wrong reading, and each must fail a case.

**Run.** `python3 -I persons_devices.py` (seconds); `--deep` adds three changes over three devices (about ten
seconds). The gate runs the first.

**Not modelled.** A reader of a public row before it holds the list; a place on the list that a rotation hands on;
seats and founding records under a key's own revocation; rooms' encrypted groups (the kernel's commit model has
those).
