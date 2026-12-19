---
name: tt-status
description: Report where the Mountain Course project stands - what is in progress, blocked, recently done, next, which sections are incomplete and what can run in parallel. Use when Chris asks how the project is going or what to work on next.
---

# Where the project stands

Answer from the records, not from memory. Change nothing.

| Question | Source |
| --- | --- |
| Current state, what is installed | `docs/handoff.md`, top rows of `docs/changelog.md` |
| In progress, blocked, done, needs Chris | `python tools/tasks.py` |
| What next; what can run together | `python tools/tasks.py next`: one task per lane, three writing sessions at most |
| Which sections are incomplete | `docs/sections.md`; `python tools/tasks.py list --section 2A` |
| How good it is against the goal | The last section of the newest review in `docs/reviews/` |

Check the records against the facts first: `git log -5`, `git worktree list`, and whether `out/capture` holds a drive newer than the
handoff. Say so if a record is behind, or a task is in progress with no live session.

Lead with the answer in two or three sentences, then a short table. Keep merged, checked and validated apart. End with the one
thing most worth doing next, and anything only Chris can do.
