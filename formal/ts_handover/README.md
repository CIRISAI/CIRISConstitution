# `formal/ts_handover` — a Transparency Service hands its place on

**The rule it models.** CC 3.2 T6, the handover: a named service passes its place for a lineage to another service by
registering that service's Receipt for a head in its own log and issuing a Receipt over it. The set the charter names
and the quorum do not change.

**What is checked.** Three named services (two Receipts make a head receipted), two services the charter does not
name, a head at position 1 and a fork of two heads at position 2. Every service but one is honest; the one signs any
Receipts and up to two handovers. Over every such world: where both heads of the fork are receipted, each for the
reader that holds its rows, the rows of the two readers together name a service by two acts of its own, and every
service they name broke a rule. Twelve cases fix the counting: a handover and silence, a chain of two handovers, a
stop with no handover, a place counted once, two handovers of one service, a service bound to the lineage.

**Wrong readings, each of which fails.** A place that passes with no act of the service that held it (a standby the
holders name ahead, or any service that watched the lineage): two honest services receipt two heads. A service that
keeps signing after its handover: the same. A handover that is not its signer's own registration of the head. A place
that counts for both the outgoing and the incoming service. A service bound to the lineage filling a place.

**Run.** `python3 -I ts_handover.py` (about three minutes).

**Not modelled.** The bytes of a Receipt over a Receipt; the cadence and the attach window; a set that a later bundle
changes; more than one dishonest service.
