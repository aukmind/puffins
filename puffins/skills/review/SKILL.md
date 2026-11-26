---
name: review
description: Review the whole repo split into projects, one /code-review agent each, then fix the findings from a web viewer or all at once in deduplicated, file-disjoint groups.
argument-hint: "<list|review|fix|loopfix|listen|stop> [low|medium|high|xhigh|max] [--severity critical|high|medium|low|nit] [--loops N] [--agents N] [--model M] [--project NAME] [--no-commit] [extra context]"
---

# Puffin review

Commands: `list` maps files to projects, `review` reviews them in parallel, `fix` fixes every open finding in parallel groups, `loopfix` fixes and re-reviews until clean, `listen` opens the viewer and runs each fix you click, `stop` shuts it down. No command: `listen` if reviews exist, else `review`. Run from the repo root, `S=${CLAUDE_SKILL_DIR}`.

Options:

- Effort `low|medium|high|xhigh|max` and `--max-findings <n|all|default>` (default `all`): passed to /code-review. No effort given: pass none.
- `--severity <critical|high|medium|low|nit>`: the lowest severity `fix` and `loopfix` work on, default `low`. Reviews record every severity.
- `--loops N`: `loopfix` rounds, default 3.
- `--agents N`: agents in flight, default 20 for `review`, 8 for `fix`, never more than 20. Each is a full Claude Code process: warn if RAM is tight (`free -h`).
- `--model M`: model of the review and fix agents (the Agent `model`). Default: this session's.
- `--project NAME`: only that project and everything under it (`app` covers `app:ui:*`). Repeatable or comma-separated.
- `--no-commit`: `fix` leaves its changes uncommitted.
- Extra context: any other free text ("focus on thread safety"), passed as `--context` to `prompts.py review`. Scope is tracked code only; if the context asks for untracked or non-code files, run `coverage.py` with `--untracked` / `--all-files` and `list` again.
- `--out-dir`, default `.puffins/`. `--port`, default 8099.

The output dir is gitignored by the scripts; leave that change uncommitted. It holds YAML: `projects.yaml`, `<a>/<b>/<c>.review.yaml` for project `a:b:c`, `plan.yaml`, append-only `fix-*.yaml` logs, `decisions.yaml` (settled trade-offs, `scripts/decide.py`). Finding key: `<project>#<id>`.

## Agents

`prompts.py` writes one prompt file per agent and prints `label<TAB>path` lines. For each line start a background general-purpose `Agent` with description `label` and prompt `Read <path> and do exactly what it says.` Never read the prompt files yourself. Keep `--agents` in flight: start that many in one message, then one more each time one finishes. Never use Workflow: a paused workflow cannot be resumed.

Usage limit ("You've hit your ... limit · resets <time>"): don't ask. Schedule a one-shot `CronCreate` two minutes after the reset that runs this same command again; it only picks up what is not done.

## list

Write `.puffins/projects.yaml`, or refresh it: add new files, drop deleted paths, fix drifted descriptions. Never rename a project. Shape:

    projects:
      - name: <area>:<group>:<project>   # or <area>:<project>
        description: <1-3 sentences>
        files:
          - lib/main.dart
          - android/*                     # generated or huge folders
          - {path: crud.py, region: "get_devices*"}

Only list what `coverage.py` reports, never the output dir. Classify by file name when it is enough; never read images or binaries. Loop until this exits 0, fixing any `STALE?` path and dropping any `NOT CODE` one:

    python3 $S/scripts/coverage.py .puffins

## review

1. No `projects.yaml`, or the context widens the file scope: `list` first.
2. Write the prompts for projects never reviewed or changed since their review. `review all`: drop `--changed`. Tell the user how many fix-history rows were archived.

       python3 $S/scripts/projects.py --out-dir .puffins --changed --archive-fixes [--project NAME] \
         | python3 $S/scripts/prompts.py review .puffins [--effort E] [--max-findings M] [--context "..."]

3. Run the agents. None listed: nothing to review.
4. `python3 $S/scripts/validate.py .puffins`, and redo step 2 for invalid or missing reviews.

## fix

Fixes every open finding (no status yet, or `failed`). No re-review afterwards unless asked.

1. Review what has no review yet: `review` with `--skip-existing` in place of `--changed`.
2. `python3 $S/scripts/fix_plan.py auto .puffins --severity S [--project NAME]` writes a starting `plan.yaml`; `list` shows the open findings by shared file. Nothing open: say so and stop.
3. Refine `plan.yaml`. One group is one meaningful commit, and groups share no file; prefer more, smaller groups.
   - Duplicates (one root cause or one fix): keep the most severe, most precise one in `findings`, map the others to it under `duplicates`.
   - Findings sharing a file stay in one group. Merge groups of one subsystem when they make one commit. Add to `files` any file a fix needs beyond the finding's own.

       groups:
         - name: auth-session            # [\w.-]+
           summary: <one line, the commit's intent>
           files: [lib/auth.py, lib/session.py]
           findings: ["app:auth#3", "app:api#1"]
           duplicates: {"app:api#4": "app:auth#3"}

4. Loop until `check` exits 0, then run the agents:

       python3 $S/scripts/fix_plan.py check .puffins --severity S [--project NAME] \
         | python3 $S/scripts/prompts.py fix .puffins [--no-commit]

5. An agent that died: post `failed` for its findings left without a final status (`post.py .puffins <key> --status failed --note "agent stopped"`). Report one line per group, then the `failed` and `needs-input` keys with their notes. `needs-input` continues in `listen`; when the user answers one here, record it: `python3 $S/scripts/decide.py .puffins <key> "<decision>"`.

## loopfix

1. `review`.
2. Up to `--loops` rounds:
   1. `python3 $S/scripts/fix_plan.py count .puffins --severity S [--project NAME]`. 0: stop, clean at that severity.
   2. `fix` steps 2-5.
   3. `review` steps 2-4: only what the fixes changed is reviewed again.
3. Report one line per round (open before, fixed, skipped, failed, new findings), then what is still open and the `needs-input` keys. `failed` is retried next round.

## listen

1. Unless `curl -s localhost:8099/api/info` answers, start `python3 $S/assets/serve.py .puffins 8099` with Bash `run_in_background`. Give the user http://localhost:8099/.
2. Arm the listener, re-arming on every expiry until stopped:

       Monitor({command: "python3 $S/scripts/watch.py .puffins", description: "review fix queue", timeout_ms: 1800000})

Events (each emitted once ever, so re-arming is safe):

- `FIX <mode> <key> <review yaml> [agent]`: the prompt is the verbatim output of `python3 $S/scripts/agent_prompt.py <mode> <key> <review yaml> .puffins`. One fix agent per project (`<key>` minus `#<id>`), so findings of a project run in order, never in parallel: `SendMessage` the prompt to the project's agent (the `agent` field, or one you spawned this session); if there is none or it's gone, start a background general-purpose `Agent` (description `fix <project>`). Then `python3 $S/scripts/post.py .puffins <key> --agent <agentId>`.
- `REPLY <key> "<json text>"`: `SendMessage` the text, prefixed with `<key>: `, to the project's agent. None: spawn one with mode `continue`.

Fix agents commit each fix on its own (co-author `puffin <puffin@aukmind.com>`) unless the viewer's "Commit fixes" box was off when it was queued.

This session only dispatches: never verify, edit or discuss a finding itself. At most 4 project agents at once, never two on the same file; queue the rest. Report only failed agents or ones that ended without a final status. Pasted "Copy fix prompt" text gets one subagent per project.

## stop

    python3 $S/scripts/stop.py .puffins

`TaskStop` this session's serve/watch tasks and stop re-arming. Say how many fix agents are still running.
