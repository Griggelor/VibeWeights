# dev291 — explicit standalone read-only source guard

Candidate on the exact measured dev290 head. Addresses the previously documented unguarded/no-REMEMBER release race, without a second execution loop. Host explicitly opts in through Environment.run(..., knowledge=ledger, guarded_read_only=True).

- The existing Environment loop runs within an IMMEDIATE SQLite reservation, preventing other connections from changing current knowledge or dependencies through result construction. Same connection query_only is enabled after BEGIN IMMEDIATE; cleanup rolls back the read-only transaction and restores the original OFF state on every exit.
- This is an explicit policy for trusted, bounded local callbacks, not a Python sandbox, wall-clock scheduler or persistent guarantee after return. It can delay concurrent source writes up to the duration of a run; lock acquisition uses existing SQLite timeout. Existing default unguarded path and Population's guarded persistent memory run remain unchanged.
- Mixed REMEMBER, external EventLedger, caller-owned transaction, internal run identity/writer, missing ledger, or preexisting query_only policy are refused before callback. No new persistent event or experience; the return records only read_guard='immediate-read-only-v1'. Any callback fault withholds value. No new source or inference work.
- Tests use actual two-connection SQLite rollback-journal and WAL lock contention, source revalidation after release, blocked same-connection UPDATE, mixed policy rejection, cleanup on exceptions, busy DB before callback, exact default shape parity.

Acceptance: full CPU matrix pending. No new neural model work, no scientific or full K1/K2 acceptance, no package release. Existing dev290 both scientific gates FAIL. Do not equate transaction isolation with learning.
