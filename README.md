<p align="center"><img src="puffins/assets/logo.svg" alt="Puffin" width="128"></p>

# Puffin skills

Claude Code skills so Puffins come to your aid.

## Quick start

```
/plugin marketplace add aukmind/puffins
/plugin install puffin@aukmind

/puffin:review review medium --agents 20
/puffin:review listen      # pick fixes one by one in the viewer
/puffin:review fix         # or fix everything at once
/puffin:review loopfix high --severity medium --loops 3   # fix, re-review the changes, repeat until clean

/puffin:mig [goal]         # a whole team makes it great; no goal: find and fix usability problems
```

## Skills

- `/puffin:autoresume <on|off|status>`: resume headless runs stopped by the usage limit right after the reset. Off by default.
- `/puffin:mig [goal]`: Make It Great. Without a goal it uses the app as its users would and fixes what gets in their way. A team of agents (`puffins/agents/mig-*.md`) takes a goal to a merged branch `mig/<slug>`. [mig skill](puffins/skills/mig/SKILL.md).
- - Plan: the project manager asks you what only you can answer (often nothing), a scout maps the code, the manager plans, the proper expert (a specialist in the app's field) attacks the plan for up to three rounds, and the lead developer rules on what is left and finishes the plan. It then just goes, stopping only for a choice that truly needs you.
- - Build: junior (Sonnet), medior (Opus) and senior (Fable) developers build file-disjoint tasks in parallel worktrees. Nit reports every finding, unfiltered, and the same developer fixes them until none are open.
- - Merge: the same lead developer merges the branches and runs the full suite once.
- - Prove: a simplifier lists what can go, a saboteur designs attacks that a Haiku runner executes, and a user agent uses the result for real. Findings are fixed before the project manager says whether the goal is met.
- `/puffin:review <list|review|fix|loopfix|listen|stop> [low|medium|high|xhigh|max] [--severity critical|high|medium|low|nit] [--loops N] [--agents N] [--project NAME] [--no-commit] [extra context]`
- - `/puffin:review`: VERY fast full repo review with fixes from a web viewer. [review skill](puffins/skills/review/SKILL.md).
- - `list`: List projects and subprojects of your repo. Only tracked code files (`git ls-files`, no images, binaries, logs, data or lockfiles); ask in the extra context to widen it
- - `review`: Reviews each subproject with `/code-review` using N agents (runs list if needed). Only new projects and those changed since their last review, focused on the diff; `review all` redoes everything. Every finding is recorded at every severity, and a re-review is told what was already found, fixed, skipped or decided, so it does not report it again.
- - `fix`: Fixes all open findings (runs review if needed): dedups them, groups them by file set and subsystem, then fixes the groups in parallel, one commit per group (`--no-commit` to skip). Only findings at or above `--severity` (default `low`). No re-review afterwards.
- - `loopfix`: `fix`, then re-review only what the fixes changed, until nothing at or above `--severity` is left or after `--loops` rounds (default 3).
- - `listen`: Starts a web page and integration to review the changes from it (runs review if needed)
- - `stop`: Stops the server and monitoring

Fix statuses from `fix` show up in the viewer, and `needs-input` findings continue there with `listen`. Settled trade-offs go to `.puffins/decisions.yaml` (`scripts/decide.py`) and are passed to every later review.

Usage limits: interactive sessions continue on their own after the reset (Claude Code's `autoContinueAtUsageLimit`, on by default). For headless `claude -p` runs, turn on `/puffin:autoresume on` (off by default): the plugin's `StopFailure` hook (`puffins/hooks/`) resumes the session with `claude --resume <session> -p` two minutes after the reset, in the same permission mode, unless it already continued. `/puffin:autoresume off` (or `PUFFIN_NO_RESUME=1`) turns it off. Log: `$CLAUDE_PLUGIN_DATA/resume.log`. When only review or fix agents hit the limit, the skill schedules their resume itself.

More agents: Claude Code runs at most `min(16, CPUs-2)` agents per workflow. `review` gets past that by splitting the work across several workflows, but `fix` runs as one. To raise the limit, start Claude Code with the undocumented `CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS` (1 to 256):

    CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS=32 claude

Each agent is a full Claude Code process, so check your RAM first (`free -h`).

![project-review](docs/project-review.png)

## Local hacking

    ln -s "$PWD/puffins/skills/review" "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/review"

For `mig`, link `puffins/skills/mig` and each `puffins/agents/mig-*.md` (into `agents/`) the same way.

## License

MIT, see [LICENSE](LICENSE).
