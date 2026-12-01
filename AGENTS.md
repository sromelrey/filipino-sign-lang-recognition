# Repository instructions for coding agents

This repository uses two files as persistent project memory:

- `docs/PROJECT_MEMORY.md` is the current source of truth for scope, decisions,
  phase status, open questions, and the next action.
- `docs/WORKLOG.md` is the chronological, append-only record of material work,
  commands given to the user, results received, verification, and blockers.

Before planning or changing the project:

1. Read all of `docs/PROJECT_MEMORY.md`.
2. Read the most recent entries in `docs/WORKLOG.md`.
3. Inspect the working tree before assuming that a logged change exists.

After material work:

1. Update `docs/PROJECT_MEMORY.md` when the scope, architecture, decisions,
   phase status, open questions, or next action changes.
2. Append an entry to `docs/WORKLOG.md`; do not rewrite previous entries except
   to correct an objectively false statement.
3. Record evidence before marking anything complete. Evidence can be a test
   result, command output reported by the user, or an inspected artifact.
4. Use dates and times in Asia/Manila time.
5. Never put passwords, tokens, private keys, participant identities, or other
   secrets in either memory file.

Working agreement:

- The assistant develops and maintains the code and gives exact command blocks.
- The user runs hardware-dependent commands on the Raspberry Pi and returns the
  complete output or error.
- Keep commands small and phase-specific. Do not advance a phase until its exit
  criteria are supported by evidence.
- Treat assumptions marked `Unconfirmed` as questions, not established facts.

