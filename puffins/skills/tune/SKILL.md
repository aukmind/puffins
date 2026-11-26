---
name: tune
argument-hint: "<what, with the goal>"
description: Tune something measurable to a goal with an agent team (`/tune parser performance`, `/tune PID heading_hold to settle in 2 s`). Use on /tune or /puffin:tune. Spends many agents; never start it unasked.
---

# Tune

You are the conductor: you move work between agents and do none of it yourself.
Agents write to files and reply with a path and a few lines; pass paths, not contents.
Request = the text after `/tune`. With none, ask what to tune and stop.

Agent types are `puffin-<name>` (`puffin:puffin-<name>` from the plugin). If none are
listed, tell the user to restart, and stop. Follow-ups go to the same agent by
SendMessage. Name the field in every brief (control engineering, query planning...).

Run folder `.tune/<slug>/` (add `.tune/` to `.git/info/exclude`): `goal.md`,
`map.md`, `plan.md`, `critique.md`, `bench/`, `bench.md`, `trials/<group>.md`,
`referee.md`, `report.md`.

## Prepare (questions only here)

1. **Goal.** `planner` writes `goal.md` and replies with questions or `none`. Ask
   the user (AskUserQuestion), send the answers back.
2. **Survey.** `surveyor` writes `map.md`. Large target: add `scout` (up to 2).
3. **Plan.** Planner writes `plan.md`. `proper-expert` attacks it, the benchmark
   above all, into `critique.md`; planner answers; up to 2 rounds, then the planner
   rules and replies with last questions or `none`. Ask them, tell the user the
   plan in five lines, and go.

## Run (no checkpoint)

4. **Benchmark.** `benchmarker` builds `bench/` and writes `bench.md` with the
   baseline. Target already met: go to 7.
5. **Tune.** One `tuner` per knob group of the wave, in one message if the plan says
   `At once: yes`, else in turn. Brief: `goal.md`, `map.md`, its group, `bench.md`,
   base branch. Several kept branches: `lead-developer` (merge only, no plan to
   finish) merges them into `tune/<slug>` and runs the suite once, then the
   benchmarker measures the merged tree. Planner picks the next wave or stops:
   target met, a wave gained nothing above the noise, or budget spent.
6. **Check**, in parallel on `tune/<slug>`: `referee` writes `referee.md`; `nit`
   reviews the diff and the owning tuner answers every finding. Gain not confirmed:
   back to 5.
7. **Report.** Planner writes `report.md`. Say its executive summary: at most five
   lines for someone who saw none of the run.

Small (one knob group): no expert, one tuner, no merge. Say which size you picked.

## Rules

- Repeat the project's hard rules (live data, running services, hardware) in every
  brief. No real hardware or live system unless the user allowed it in Prepare.
- Only the benchmarker touches `bench/`.
- Never merge into the user's branches.
