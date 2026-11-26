#!/usr/bin/env python3
"""Write one prompt file per review or fix agent, and print `label<TAB>path` for each.

Usage: projects.py ... | prompts.py review OUT_DIR [--effort E] [--max-findings M] [--context TEXT]
       fix_plan.py check ... | prompts.py fix OUT_DIR [--no-commit]
Prompts go to OUT_DIR/prompts/. Run inside the repo.
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import repo_root  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("cmd", choices=["review", "fix"])
ap.add_argument("out_dir")
ap.add_argument("--effort", default="")
ap.add_argument("--max-findings", default="all")
ap.add_argument("--context", default="")
ap.add_argument("--no-commit", action="store_true")
a = ap.parse_args()

root = repo_root()
out = Path(a.out_dir).resolve()
S = Path(__file__).resolve().parent.parent
items = json.load(sys.stdin)

SCOPE_RULE = ("Review code only: source, scripts, config, build files. Never open images, media, fonts, binaries, "
              "archives, logs, data dumps, lockfiles, minified or generated files, even when a glob in your scope "
              "matches them, unless the extra context says otherwise.")
KEEP_ALL = ("Report EVERY finding at every severity requested, never drop one to keep the list short or because it "
            "seems minor. When verification is inconclusive, keep it with severity_note \"plausible\". Drop only "
            "findings that verification proved wrong, and list those under notes. Rate severity honestly; never "
            "inflate or deflate it.")
SCHEMA = """project: <name>
description: <given below>
files: <given below>
scope: <one line: files/regions reviewed>
findings:            # most severe first; [] if nothing survived verification
  - id: 1            # 1..N, unique in this file
    title: <one-line claim>
    severity: critical | high | medium | low | nit
    category: correctness | security | efficiency | robustness | reuse | simplification | docs | test-correctness | ...
    location: <path:line as written, may add context>
    file: <repo-relative path>
    line: <int or null>
    summary: <the defect, 1-3 sentences>
    failure_scenario: <concrete inputs/state -> wrong outcome>
    suggested_fix: <prose; a short snippet only if essential>
    severity_note: <optional, e.g. "plausible">
notes:               # optional: dropped-during-verification, caveats
  - title: <heading>
    body: <text>"""


def focus(p):
    parts = []
    if p.get("since"):
        parts.append(f"This project was reviewed at commit {p['since']}. Review what changed since: "
                     f"`git diff {p['since']} -- <your files>`. The rest of the files are context; report an older "
                     "problem only if the change touches or exposes it.")
    if p.get("history"):
        rows = "\n".join(f"   - {h}" for h in p["history"])
        parts.append("Already reported on this project, with what became of each (fixed, skipped, failed, "
                     f"needs-input, open) and recorded decisions:\n{rows}\n"
                     "   Do not report these again. Exceptions: a \"fixed\" one whose fix is wrong or incomplete "
                     "(say so in the summary), an \"open\" one that is still present (report it again, same title), "
                     "or a decision the code now contradicts.")
    return "\n\n" + "\n\n".join(parts) if parts else ""


def review(p):
    files = json.dumps(p["files"])
    header = f"project: {p['name']}\ndescription: {json.dumps(p['description'])}\nfiles: {files}"
    if p.get("head"):
        header += f"\nreviewed_at: {p['head']}"
    args = " ".join(x for x in (a.effort, f"--max-findings {a.max_findings}") if x)
    target = root / p["out"]
    context = f"\n\nExtra context from the user, it wins over the rules above:\n{a.context}" if a.context else ""
    return f"""You are reviewing ONE project of the repo at {root}: `{p['name']}`.

1. Your project:
   {p['description']}
   Files, your scope: paths, globs, and `region`s naming code inside a shared file (e.g. specific functions, or a docker-compose service):
   {files}
2. Run the code-review skill via the Skill tool: skill "code-review", args "{args}" plus your scope as path targets (files, not a diff). Never pass --fix or --comment.
3. {SCOPE_RULE} {KEEP_ALL} Only report findings anchored in your scope. You may read anything else in the repo to verify a finding or suggest reuse.
4. NO FIXES. Do not edit, create or delete any file except your output file. No state-changing git, docker, DB or network commands. Never touch prod.
5. Write your result as YAML to {target} (mkdir -p its directory), exactly this shape, using block scalars (|) for multi-line text. Its first lines must be exactly:

{header}

then:

{SCHEMA}

If the skill tells you to call ReportFindings, still write the same findings to the file.
6. Validate: python3 {S}/scripts/validate.py {target.parent} — fix your file until it reports no error for it.

Return one line: "{p['name']}: <N> findings (<highest severity>)".{focus(p)}{context}"""


def fix(g):
    todo = "\n".join(f"   - {f['key']} ({f['review']})" for f in g["findings"])
    if g["duplicates"]:
        todo += "\n   Duplicates, fixed by the finding they point to:\n"
        todo += "\n".join(f"   - {d['key']} -> {d['of']}" for d in g["duplicates"])
    commit = "Do not commit." if a.no_commit else """Once the group is done, commit it, overriding any "no commits" rule: one commit with only the files you changed
   (`git add <files> && git commit -m <msg> -- <files>`), a short imperative subject, and `Co-Authored-By: puffin <puffin@aukmind.com>` as the only co-author.
   Never mention Claude, an AI or an LLM in the message. On an index.lock error, wait and retry."""
    return f"""You are the fix agent for group `{g['name']}` of the repo at {root}: {g['summary']}

1. Your files, the only ones you may edit: {json.dumps(g['files'])}
   Other fix agents edit the other files of this repo at the same time.
2. Your findings. Each key is <project>#<id>: read finding <id> in its review file.
{todo}
3. Report each finding (duplicates included) in the review viewer:
   python3 {S}/scripts/post.py {out} '<key>' --status working|needs-input|fixed|skipped|failed --note "<one line>" [--say "<message>"]
   Post `working` when you start a finding.
4. Verify each finding against the current code. If it's stale or a false positive, post `skipped` with the reason.
5. Fix the most severe first, each with the smallest change that fixes it: no refactors, new helpers, abstractions or reorganising unless the finding asks for it, and nothing outside the finding's code. Follow the repo's CLAUDE.md and the user's memory rules (no tests added unless asked, never prod, no DB writes). Run the repo's linter on changed files.
6. If a fix needs a file outside your list, don't edit it: post `failed` with --note "needs <file>" and --say the change it needs.
   If it can't be decided from the code (a product or security trade-off), post `needs-input` with the options in --say. Don't guess.
7. Each finding ends with one final status. Each duplicate gets the status of the finding it points to, with --note "with <key>".
8. {commit}

Return one line: "{g['name']}: <n> fixed, <n> skipped, <n> failed, <n> needs-input"."""


folder = out / "prompts"
folder.mkdir(parents=True, exist_ok=True)
for stale in folder.glob(f"{a.cmd}-*.md"):
    stale.unlink()
for item in items:
    path = folder / f"{a.cmd}-{item['name'].replace(':', '.')}.md"
    path.write_text((review if a.cmd == "review" else fix)(item) + "\n")
    print(f"{item['name']}\t{path}")
print(f"{len(items)} prompts", file=sys.stderr)
