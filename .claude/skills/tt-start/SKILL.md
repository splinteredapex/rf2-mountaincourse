---
name: tt-start
description: Start a work session on the Mountain Course - read the state, pick or take a named task from the register, claim it and make its worktree. Use at the start of any session that will change the model, data, tools or docs.
---

# Start a session

1. Read `docs/handoff.md`. Run `python tools/tasks.py` and `git status --short` in the main checkout.
2. **Coordinator or element session?** If Chris names an element or a task, this is an element session. If he asks about state,
   priorities, merging, building or exporting, this is the coordinator. Only one coordinator at a time: check `ListAgents`.
3. Element session: take the task Chris named, or the first that fits from `python tools/tasks.py next`. No task for what he
   asked? `tasks.py new`, and fill in the objective, where to start and the acceptance checks before any work.
4. Claim it: `python tools/tasks.py claim T-nnn --owner "<short session name>" --branch <name>`. If it is refused, say why and offer
   the next one. Do not work round a refusal.
5. Make the worktree: `python tools/worktree.py new <name>`. Work there, never in the main checkout.
6. Read the task file, the docs it names, and its topic's rows in `docs/knowledge.md`. Look at the model beside the films before
   changing anything.
7. Tell Chris in two or three lines: the task, the lane, and what will show it is done.
