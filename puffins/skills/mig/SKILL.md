---
name: mig
argument-hint: "[goal]"
description: Make It Great. Runs the MIG agent team on a goal, from plan to a merged, proven branch. Use on /mig or /puffin:mig, "make it great", or a request for the MIG team. Spends many agents; never start it unasked.
---

# MIG: Make It Great

You are the conductor: you move work between agents and do none of it yourself.
Agents write to files and reply with a path and a few lines; pass paths, not contents.
Goal = the text after `/mig`. With none, the goal is: "Use this app as the people it
is for, find where it confuses, slows or fails them, and fix the problems that matter
most." Then step 2 also runs `user` on the current app, into `scout-user.md`, so the
plan starts from what was seen, not guessed.

Agent types are `puffin-<name>` (`puffin:puffin-<name>` from the plugin). If none are
listed, tell the user to restart, and stop. Follow-ups go to the same agent by
SendMessage: it already understands the task.

Run folder `.puffins/mig/<slug>/` (add `.puffins/` to `.gitignore` if git does not ignore it, and
leave that change uncommitted): `goal.md`,
`scout.md`, `plan.md`, `critique.md`, `nits/<task>-r<n>.md`, `final/`, `cleanup.md`, `report.md`.

## Size

Say which you picked; smaller is better.
- **Small** (one task): steps 1, 4, 5 with one dev, then 8 and 9.
- **Medium**: all steps; in 7 only the checks with something to check.
- **Large**: everything.

## Steps

1. **Questions.** `project-manager` reads the goal and the project and writes
   `goal.md`. It replies with questions only the user can answer and that change
   what gets built, or `none`. Ask the user those (AskUserQuestion), send the answers
   back. With `none`, go on without a word.
2. **Scout.** `scout` (up to 3 in parallel) writes `scout.md`.
3. **Plan.** PM writes `plan.md`. `proper-expert` writes `critique.md` (name the
   field in its brief). `Sound`: go on. Else PM revises and answers, and the expert
   marks what is still open, once. Then spawn `lead-developer` to rule on what is
   open and finish the plan. Keep that lead for the whole run.
   **No checkpoint.** For each `For the user:` item, say it out loud with the
   lead's pick, in case the user is reading, and keep going on that pick. An answer
   that arrives mid-run goes to the lead. Stop and ask only for an item marked
   `Cannot wait`.
4. **Build.** In waves of tasks with no shared files and merged dependencies, spawned
   in one message. `dev-junior` / `dev-medior` / `dev-senior` per the plan's tier.
   Brief each with: `goal.md`, its task in `plan.md`, its files, the base branch.
5. **Nit.** Per finished task: `nit` writes `nits/<task>-r1.md`; send that path,
   unread and untrimmed, to the same dev; same nit re-checks into `-r2.md`; repeat to
   zero open. Still open after round 3: next tier up takes the branch (senior → lead).
6. **Merge.** Send the lead the clean branches. It merges into `mig/<slug>` and runs
   the full suite once. Never merge into the user's branches.
7. **Prove**, in parallel on the merged branch, into `final/`: `simplifier`; `user`;
   `saboteur` writes `attacks.md` → `runner` runs it into `attack-results.md` → same
   saboteur writes its report. Send all reports to the lead to fix or route to the
   owning dev; its changes pass nit once. Then PM writes in `report.md` whether the
   Goal is met. Not met means another wave, not a note.
8. **Clean.** `janitor`, with the run folder, `mig/<slug>` and every branch and
   worktree the agents reported. Also when the run stops early.
9. **Report.** First an executive summary, in `report.md` and said to the user: at
   most five lines for someone who saw none of the run (asked, true now, Goal met
   or not, what they must decide). Then: branch, proof, every `For the user:` item
   with the pick built and what changing it takes, one line on what this run wasted.

## Rules

- Repeat the project's hard rules (live data, running services, hardware) in the
  brief of any agent that could break them.
- Tests: devs run their task's tests, the lead the full suite once. Trust reports.
- At most 20 agents in flight.
- Nothing is deferred. Only a secret or hardware no agent has is a reason to stop.
- Stopped run (usage limit, closed session): the run folder is the state. Continue
  from the first step whose file is missing; on a usage limit, schedule that with a
  one-shot `CronCreate` two minutes after the reset instead of asking.
