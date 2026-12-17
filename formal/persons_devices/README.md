# `formal/persons_devices` — a person's devices, read from the rows held

**The rules it models.** CC 2.6.1.7 (which key speaks for a person, and what an eviction ends), CC 3.3.6.4 (the list of a
person's devices: additions, evictions, the two paths, heads and further heads, signs of life) and CC 4.4.3.30 (what an
act of a removed key is worth). Every answer is a function of the rows a reader holds and the changes it has
acknowledged: no clock and no order of arrival. The only instants compared are one key's own.

**How.** The expected answers were written first, as a table and as stories. The rules are run against them, against
every closed subset of each world, and against a holder of one key who signs whatever it likes, over two and three
devices. Each switch in `RULE` is a wrong reading, and each must fail a case.

**Run.** `python3 -I persons_devices.py` (seconds); `--deep` adds three changes over three devices (about ten seconds).
The gate runs the first.

**Not modelled.** A reader of a public row before it holds the list; seats and founding records under a key's own
revocation; rooms' encrypted groups (the kernel's commit model has those).
