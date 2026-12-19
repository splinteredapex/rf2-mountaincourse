---
name: tt-finish
description: Finish or hand over a Mountain Course session - run the checks, record the evidence, update the task and docs, and pass the branch to the coordinator. Use when a task is done, when stopping part way, or when Chris says to wrap up.
---

# Finish a session

Go down the list. Say plainly what was skipped.

1. **Checks:** `python -m pytest -q tests` passes. A model change was built on a test section (1.2 km or longer, or the sections in
   `data/sections.csv`) and looked at beside the film.
2. **Acceptance:** go through the task's list. Each item passes with its evidence, or is named as open.
3. **Records:** the topic's doc; `docs/knowledge.md` if a data file or module is new; `docs/windows-findings.md` with the reason if the
   road's paint, surface or line changed; `docs/decisions.md` if Chris decided something lasting. SEEN and ESTIMATED marked.
4. **New finds** outside the task: `python tools/tasks.py new`, not a wider task.
5. **Commit and push the branch.** Do not merge it.
6. **Hand over.** Put this in the task's log (by `release --note` if unfinished; otherwise tell the coordinator):
   branch and commit; what changed and its switch; evidence; what is not done; what to check in the game.
7. **Coordinator only:** merge into `grip-and-events`, run the tests again, `tasks.py set T-nnn merged --note "..."`, commit the register,
   rewrite `docs/handoff.md`, push, then `python tools/worktree.py remove <name>` (add `--yes` after reading what it says).

## After a build (coordinator)

`docs/build.md` has the commands. Then: tasks in the build whose checks pass go to `checked`; `python tools/section_report.py`;
the review's plan items become tasks. After a drive: the findings section, Chris's verdicts in `data/sections.csv`, and
`validated` only for what was measured or what he confirmed.
