---
name: mig
argument-hint: "[goal] | --continue [slug]"
description: Make It Great. Runs the MIG agent team on a goal, from plan to a merged, proven branch. Use on /mig or /puffin:mig, "make it great", or a request for the MIG team. Spends many agents; never start it unasked.
---

# MIG: Make It Great

You are the conductor: you move work between agents and do none of it yourself.
Agents write to files and reply with a path and a few lines; pass paths, not contents.
Goal = the text after `/mig`. With none, the goal is: "Use this app as the people it
is for, find where it confuses, slows or fails them, and fix the problems that matter
most." Then step 2 also runs `user` on the current app, into `scout-user.md`, so the
plan starts from what was seen, not guessed.

**`/mig --continue [slug]`** resumes an unfinished run instead of starting one. With no
slug, take the run folder under `.puffins/mig/` whose `state.md` changed last; with a
slug, that one. If none has a `state.md` (or only `plan.md`), say so and stop. Otherwise
read `state.md` first, then `plan.md` (the short index) and only the `tasks/` file of the task you route, check the services
and disk the run needs (see Rules: stopped run), resume the agents `state.md` lists by
SendMessage with their ids when it has them, replace only those that cannot be resumed,
and continue from the first step not done. Say in one line which run you continued, its
head and what is next. `--continue` takes no goal: any text after the slug is ignored.
`/mig resume <slug>` is the same as `--continue <slug>`.

Agent types are `puffin-<name>` (`puffin:puffin-<name>` from the plugin). If none are
listed, tell the user to restart, and stop. Follow-ups go to the same agent by
SendMessage: it already understands the task.

Run folder `.puffins/mig/<slug>/` (add `.puffins/` to `.gitignore` if git does not ignore it, and
leave that change uncommitted): `goal.md`, `state.md`,
`scout.md`, `plan.md` (an index), `tasks/<task>.md`, `seams.md`, `rulings/<task>.md`, `lead.md`, `log.md`, `critique.md`, `nits/<task>-r<n>.md`, `reports/<task>-r<n>.md`,
`final/`, `cleanup.md`, `report.md`.

## Your context is the run's budget

A long run sends you hundreds of hand-backs. Every word of them, and every word you
write, stays in your context and is paid again on each later turn. Keep it small:

- **Replies are three lines.** Every brief ends with: "Write your full report to
  `<path>`. Reply in at most 3 lines: that path, one line of verdict, the counts."
  A longer reply is a fault: do not read past the third line, and answer with
  "Too long. Reply again in 3 lines." before anything else.
- **Never read a report or a nits file.** You route by path and by count. Who needs
  the content reads the file.
- **Briefs point, they do not retell.** A follow-up is one or two lines: the path to
  read and what to send back. Do not restate what a developer built, what a nit
  found, or what the lead ruled: it is in the file you are pointing at.
- **`state.md` is your memory.** One line per task: tier, branch, commit, worktree,
  round, state (building, review, fixing, with lead, clean, merged), waiting on.
  Below it: the integration head and the open `For the user:` items. Update it on
  every hand-back, before you route. It is the only thing a resumed run needs.
- **Rulings and merges go round you.** A nit marks a finding `For the lead` and leaves
  it without a `Ruling:`. The lead, whenever it wakes, greps `nits/` for such findings
  and rules them under the finding and in `rulings/<task>.md`. A clean task is one appended line in
  `merge-queue.md` (`<task> <branch> <commit>`): the lead merges every queued line as
  soon as it is there, reads the queue again before it stops, and marks each `merged
  <head>`. You never carry a ruling's text.
- **Tell the user little.** One line when a task merges, a task changes tier, a
  `For the user:` item appears, or something needs them. A table of all tasks only at
  the end of a wave or when asked. No running commentary on findings.
- **Clear when heavy.** At the end of each wave, or when a turn feels slow, make sure
  `state.md` is current and tell the user: "`/clear`, then `/mig --continue`".
  `/mig --continue` reads `state.md` and `plan.md` and carries on; agents that
  cannot be resumed are replaced by fresh ones briefed from the files.

## Who runs what

- **Always spawn the team's own types** (`puffin-<name>`), never `general-purpose`, `claude` or `Explore`
  for run work, and never pass a `model` override on the Agent call: the agent files fix each tier's model.
- **Long commands run on haiku.** Full suites, e2e, builds, clippy and attack lists are run by `puffin-runner`
  (haiku), not by developers, nits, the lead or any other agent. A single test file, a typecheck, a
  linter or a text check is short: the agent runs it directly, since the hop through you costs more.
  For the long ones they write the commands to
  `runs/<id>.md` and reply `RUN <path>`; you spawn one `puffin-runner` on it (brief: the path, the
  hard rules on ports, services and data) and send the asker the results path in one line. Runners
  go in parallel across tasks; keep the 6-browser limit.
- A dev or nit that ran a suite itself anyway: say so in one line to that agent, do not re-run.

## Size

Say which you picked; smaller is better. Agents cost far more tokens than one session, so
default to Small or Medium and make Large the user's explicit ask.
- **Small** (one task): steps 1, 4, 5 with one dev, then 8 and 9.
- **Medium**: all steps; in 7 only the checks with something to check. At most 10 tasks.
- **Large**: everything. Needs the user's word; say what it will cost (agents, rounds).

The plan merges tasks that touch the same files and drops findings that do not serve the
Goal. More than 10 tasks: stop and ask the user whether to cut or to run Large.
Keep the plan small to read: a full plan is read by every agent, and one run's 190 KB
plan (about 47k tokens) cost far more than the work it described.
- `plan.md` is an index of at most about 80 lines: goal in a sentence, decisions, the
  wave table (task, tier, depends on, files owned, state) and the rules every brief repeats.
- `tasks/<task>.md`: one self-contained file per task (done-when, files owned, the seam
  excerpts it needs copied in, proof), at most about 120 lines; longer means split the task.
- `seams.md`: shared types and routes, written once, one anchor each.
- `rulings/<task>.md`: the lead's rulings for that task, linked from the top of its task file.
- `state.md`: one line per task plus the head; compact it (rewrite, do not append) at the
  end of every wave; narration goes to `log.md`, which nobody reads.
- A brief names the one file to read (`tasks/<task>.md`, plus `rulings/<task>.md` on a fix
  round). No agent reads `plan.md` or `state.md` in full except the conductor and the lead.

## The lead is a role, not one long-lived agent

One lead agent for a whole run fills its context (one run's lead reached about 960k
tokens and died of "prompt too long"). So:
- **A fresh `lead-developer` per job**, never one resumed across jobs: the plan, each
  merge batch (everything in `merge-queue.md` at that moment), a ruling pass, the final
  checks. Never a fork of an earlier lead: a fork inherits its whole context, which is the
  problem.
- **The brief is small and the same shape each time:** the job, the paths to read
  (`lead.md`, the queue lines, the nits files with unruled findings), the hard rules,
  where to write the report. The lead reads no report and no nits file outside the job.
- **`lead.md` in the run folder is the lead's standing memory**, at most about 60 lines:
  how this project merges (base branch, checks, ports, cargo lock), the conventions it
  ruled, and the open `For the user:` picks. The lead updates it at the end of a job; the
  next lead starts from it. Rulings stay in `rulings/<task>.md`.
- **A job ends the lead:** it writes its report, updates `lead.md`, and stops. Do not
  message it again; spawn the next one. Resume a lead only to answer a question about its
  last report, in one line.
- **The lead builds small and stops early:** a lead that has used about 150 tool calls or
  its own warning of a long context writes what is done, what is left and stops: the next
  lead continues from the files.

## Space: no piling branches or worktrees

Worktrees hold a checkout, `node_modules` and cloned build output: a run can fill the
laptop (one run reached 47 GB, 15 worktrees, 28 branches).
- **No integration branch.** Clean tasks merge straight onto the branch the run started
  on (the base), rebased, fast-forward only, one commit per task, linear history.
  Create `mig/<slug>` only if the user or the project forbids touching the base.
- **A merge ends the task's life.** The lead removes the task's worktree and branch in
  the same step as its merge (`git worktree remove --force`, `git branch -D`), and every
  superseded branch and worktree of that task with it.
- **One branch per task.** Developers amend their branch; fix rounds go to the same
  agent by SendMessage, which keeps its worktree. A replacement agent never starts a
  `-b`, `-c` branch: first have the dead agent's worktree removed (keep the branch), then
  the replacement checks the branch out. Never leave a superseded branch behind.
- **At most 6 task worktrees alive** (the same cap as browsers); waves are at most 6 tasks.
- **Sweep after every wave:** `janitor` removes worktrees and branches of merged or dead
  tasks and runs `du -sh` on the worktree folder; say the GB freed in the wave line.
- **Disk gate:** pause before the next wave if `/home` has under 12 GB free or the worktree
  folder is over 25 GB.

## Budget

After each wave, tell the user in one line: agents spawned so far, review rounds so far,
tasks left. If the user is on a usage limit or the machine is unstable (reboots, other
containers restarting), say so and pause before the next wave instead of starting it.

## Steps

1. **Questions.** `project-manager` reads the goal and the project and writes
   `goal.md`. It replies with questions only the user can answer and that change
   what gets built, or `none`. Ask the user those (AskUserQuestion), send the answers
   back. With `none`, go on without a word.
2. **Scout.** `scout` (up to 3 in parallel) writes `scout.md`.
3. **Plan.** One pass, no loop: PM writes `plan.md`; `proper-expert` writes
   `critique.md` (name the field in its brief); then `lead-developer` rules on every
   objection and finishes the plan. PM and expert do not answer each other: they would
   conflict, and the lead is the compromise.
   **No checkpoint.** For each `For the user:` item, say it out loud with the
   lead's pick, in case the user is reading, and keep going on that pick. An answer
   that arrives mid-run goes to the lead. Stop and ask only for an item marked
   `Cannot wait`.
4. **Build.** In waves of tasks with no shared files and merged dependencies, spawned
   in one message. `dev-junior` / `dev-medior` / `dev-senior` per the plan's tier.
   Brief each with: `goal.md`, its `tasks/<task>.md`, its files, the base branch.
5. **Nit.** Per task, the moment its dev commits (do not wait for other tasks): `nit` writes `nits/<task>-r1.md`; send that path,
   unread and untrimmed, to the same dev; same nit re-checks into `-r2.md`; repeat to
   zero `must` open. Only `must` findings hold a task; a `note` is answered once and
   closed. From round 2 the nit raises new findings only on what the fix changed.
   Two rounds are the norm: after round 2 the lead closes what is left at merge.
   A task only goes to round 3 for a `must` a person would meet. Past that: the
   lead closes what is left at merge. A ruling that adds scope restarts the count
   once. No task goes past four rounds: at four the lead takes it.
   **Skip the re-check when the fix is mechanical** (a wrapped line, a rename, a text key, a
   test row, a deleted file): no nit round; the dev's report lists the diff and the lead
   confirms it at merge.
6. **Merge.** Append each clean task to `merge-queue.md` as soon as it is clean, not in
   batches. The lead merges onto the base branch (see Space), runs the checks each merge
   needs, removes the task's branch and worktree, and runs the full suite once at the end.
   Rebase onto the head first; never push unless the user asked.
7. **Prove**, in parallel on the merged branch, into `final/`: `simplifier`; `user`;
   `saboteur` writes `attacks.md` → `runner` runs it into `attack-results.md` → same
   saboteur writes its report. Send all reports to the lead to fix or route to the
   owning dev; its changes pass nit once. Then PM writes in `report.md` whether the
   Goal is met. Not met means another wave, not a note.
8. **Clean.** `janitor`, with the run folder and every branch and
   worktree the agents reported. Also when the run stops early.
9. **Report.** First an executive summary, in `report.md` and said to the user: at
   most five lines for someone who saw none of the run (asked, true now, Goal met
   or not, what they must decide). Then: branch, proof, every `For the user:` item
   with the pick built and what changing it takes, one line on what this run wasted.

## Rules

- Repeat the project's hard rules (live data, running services, hardware) in the
  brief of any agent that could break them.
- Each test file runs once per task and once at merge: a nit trusts the dev's result unless the code changed.
- Tests: runners run them (see Who runs what): each task's tests, the lead's full suite once. Trust results files.
- At most 20 agents in flight.
- Nothing is deferred. Only a secret or hardware no agent has is a reason to stop.
- Stopped run (usage limit, closed session, `/clear`, reboot): the run folder is the
  state. Read `state.md` first, then continue from it; with no `state.md`, from the
  first step whose file is missing. Check that services the plan needs are still up.
  On a usage limit, schedule the resume with a one-shot `CronCreate` two minutes
  after the reset instead of asking.
- A dead agent (reboot, usage limit, closed session) is resumed first, except a lead
  (a resumed lead re-reads a huge context: spawn a fresh one on the same job), by SendMessage
  with the same id and one line: resuming keeps what it already read and costs far
  less than a fresh start. Replace it with a fresh agent of the same type, briefed with
  `state.md`, its `tasks/<task>.md` and its last report, only when the resume answers
  that it cannot be resumed.
- One machine, one set of browsers: at most 6 developers running browser tests at
  once. More than that and the tests fail on load, not on the code.
