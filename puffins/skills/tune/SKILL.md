---
name: tune
argument-hint: "<what, with the goal>"
description: "Tune something measurable to a goal with an agent team: code, a controller, a neural network or vision model (`/tune parser performance`, `/tune PID heading_hold to settle in 2 s`, `/tune detector mAP to 0.6`). Use on /tune or /puffin:tune. Spends many agents; never start it unasked."
---

# Tune

You are the conductor: you move work between agents and do none of it yourself.
Agents write to files and reply with a path and a few lines; pass paths, not contents.
Request = the text after `/tune`. With none, ask what to tune and stop.

Agent types are `puffin-<name>` (`puffin:puffin-<name>` from the plugin). If none are
listed, tell the user to restart, and stop. Follow-ups go to the same agent by
SendMessage. Name the field in every brief (control engineering, query planning...).

Run folder `.puffins/tune/<slug>/` (add `.puffins/` to `.gitignore` if git does not ignore it, and
leave that change uncommitted): `goal.md`,
`map.md`, `prior.md`, `data.md`, `plan.md`, `critique.md`, `bench/`, `bench.md`,
`trials/<group>.md`, `errors-<wave>.md`, `referee.md`, `cleanup.md`, `report.md`.

## Prepare (questions only here)

1. **Goal.** `planner` writes `goal.md` and replies with questions or `none`. Ask
   the user (AskUserQuestion), send the answers back.
2. **Survey**, in parallel: `surveyor` writes `map.md`; `researcher` writes
   `prior.md`; for a learned model `data-auditor` writes `data.md`. Large target:
   add `scout` (up to 2).
3. **Plan.** Planner writes `plan.md`. `proper-expert` (give it the survey files
   in place of `scout.md`) checks the plan, the benchmark above all, into
   `critique.md`. `Sound`: go on. Else the planner answers, the expert marks what
   is still open, once, and the planner rules on it. Planner replies with last
   questions or `none`. Ask them, tell the user the plan in five lines, and go.

## Run (no checkpoint)

4. **Benchmark.** `benchmarker` builds `bench/` and writes `bench.md` with the
   baseline. Target already met: go to 7. Learned model: `error-analyst` writes
   `errors-0.md` from the baseline, and the planner fits wave 1 to it.
5. **Tune**, per wave:
   - One `tuner` per knob group, in one message if the plan says `At once: yes`,
     else in turn. Brief: `goal.md`, `map.md`, `prior.md`, its group, `bench.md`,
     the latest `errors-*.md`, and the base: `tune/<slug>` once it exists.
   - Each branch that kept a change: `nit` once, the same tuner answers.
   - One kept branch becomes `tune/<slug>`. Several: `lead-developer` (merge only,
     into `tune/<slug>`) merges them and runs the suite once, then the benchmarker
     measures the merged tree, since gains rarely add up.
   - Learned model: `error-analyst` writes `errors-<wave>.md` on it.
   - Planner picks the next wave or stops: target met, a wave gained nothing above
     the noise, or budget spent.
6. **Check.** `referee` writes `referee.md` on `tune/<slug>`. Gain not confirmed:
   back to 5.
7. **Clean.** `janitor`, with the run folder, `tune/<slug>` and every branch and
   worktree the tuners reported. Also when the run stops early.
8. **Report.** Planner writes `report.md`. Say its executive summary: at most five
   lines for someone who saw none of the run.

Small (one knob group): no expert, one tuner, no merge. Say which size you picked.

## Rules

- Repeat the project's hard rules (live data, running services, hardware) in every
  brief. No real hardware or live system unless the user allowed it in Prepare.
- Only the benchmarker touches `bench/`.
- Timing: the machine is the instrument. Before step 4 tell the user to stop other
  builds, sessions and heavy apps on it. Builds and runs go through the benchmark's
  lock, and the referee measures alone.
- `unquiet` from any agent: no number was taken. Tell the user what disturbs the
  machine and wait for it; never go on with a noisy number.
- A device that hangs, is absent or is a fallback is a finding for the user, not
  something to tune around.
- Tuning for speed, memory or size leaves the output identical.
- Never merge into the user's branches.
- At most 20 agents in flight.
- Stopped run (usage limit, closed session): the run folder is the state. Continue
  from the first step whose file is missing; on a usage limit, schedule that with a
  one-shot `CronCreate` two minutes after the reset instead of asking.
