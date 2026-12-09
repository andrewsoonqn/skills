---
name: matt-pr
description: "Use when writing a PR body or opening or updating a pull request."
metadata:
  credits:
    skill: show-me
    author: Dex Horthy
    organisation: Humanlayer
    url: "https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md"
---

## Workflow

1. Read the repository's PR template and the complete diff against the intended base. Preserve repository headings and checklists. Add the sections below within that structure where appropriate.
2. Identify the problem, demonstrable outcome, and whether the change achieves that outcome completely. Include closing issue references only when applicable.
3. Describe the user or system impact without N/F/O prefixes. Write Overview before Verification as a focused file-and-symbol tree in a `diff` fence: descriptive root, filenames by default, actual symbols with `//` role comments, and before/after behavior leaves for changed implementations.
4. Collect observed verification results and applicable artifacts. Keep the original automated commands/results/evidence format under Tests, collapsed in `<details>`. Put Artifacts immediately after Summary unless the repository template requires a different order. Keep media visible. Put a reviewer-accessible preview link, if available, and any useful local walkthrough in one "Try it yourself" disclosure. Describe reversibility and blast radius under Merge Danger. Finish when each reported result has evidence and untested behavior is explicit. Before publishing commits or creating/updating a PR, satisfy the Publication boundary below, including its staged/diff artifact check.
5. When asked to open or update a PR, identify the actual upstream repository, source remote and its repository owner, head branch, and explicit base; confirm the base and head exist on their intended remotes. Do not infer the source owner from a branch-name prefix. Run `gh pr list --head <branch> --repo <owner/repo> --state open --limit 100 --json number,url,headRefName,headRepositoryOwner,baseRefName` first. Establish lookup completeness before selecting a unique PR or concluding none exists: if the returned count reaches the requested limit, increase `--limit` and rerun until the returned count is strictly below the requested limit. If the lookup fails or completeness cannot be established, retain the draft and do not edit or create a PR. A larger fixed limit alone is not proof of completeness. The branch filter cannot distinguish forks: match `headRepositoryOwner.login`, `headRefName` and `baseRefName` against the intended source owner, head branch and explicit base before selecting a PR. Edit the single exact match by explicit number and target repository with `gh pr edit <number> --repo <owner/repo>`. If metadata is missing or several exact matches remain, retain the draft and report the ambiguity instead of guessing. If no exact match exists, create a PR with the explicit target repository, source head/fork and base; do not edit another owner's PR or a PR with a different base. Push the branch first if it is not yet on the remote or has unpushed commits.

Before publishing a PR, use the user's title and opening line verbatim when supplied. If either is missing, show the draft in chat and ask once if they want to reword it. Proceed without waiting unless they explicitly asked to approve the wording first.

Keep the rendered description within 1.5–2 pages, including code blocks and images. Prefer shorter when sufficient. Link to supporting detail instead of repeating it. Leave PR paragraphs and bullets unwrapped.

**Escape hatch (tiny, config, or docs-only PRs):** Use a brief summary plus verification result; omit the diff-fenced symbol tree, empty `"None"` placeholders, and Merge Danger unless the change carries real rollback risk.


## Watch to Mergeable

After opening or updating a PR, automatically watch it (using the harness's PR-watch tool when available, such as `watch_pull_request`) and loop on wakes until the PR reaches a mergeable state, then stop watching and hand back the merge call (never merge unless explicitly asked):

- [ ] **All CI checks green:** Every required and relevant check passes (zero failing or pending checks). Inspect logs, fix failures, verify locally, and push.
- [ ] **All bot and human comments addressed:** For every valid finding, fix, verify, push, and reply in the original thread with one sentence stating what changed, the commit SHA, and how it was verified. For false positives, reply concisely with concrete evidence.
- [ ] **Never mark or claim resolved:** Do not write "Resolved" or click "Resolve conversation" on review threads. Leave resolving strictly to the reviewer (bot or human).
- [ ] **No merge conflicts:** Rebase or update cleanly against the base branch and re-verify if conflicts appear.
- [ ] **PR description current:** Summary, verification results, UI media/walkthrough (when applicable), and limitations match the final pushed commit.

## References

- PR template and retained template structure: [references/template.md](references/template.md)
- Detailed per-section rules (Summary, Evidence, Impact, Overview, Artifacts, Verification, Merge Danger): [references/sections.md](references/sections.md)

## Publication boundary

The deliverable is product source plus concise, human-readable verification and useful application evidence. Raw reviewer transcripts, model provenance JSON, agent-process/debug dumps and private session records stay outside tracked product docs and PR diffs. An evidence-accessibility request does not authorize committing those records. Preserve them privately outside the product checkout when needed. Do not delete existing user work or clean unrelated files. If an existing tracked artifact needs removal or history repair, retain the draft and obtain scope for that change.

Summarize the review findings, fixes, actual commands/results and verification limits in the existing Tests format. Keep useful screenshots, recordings, profiling evidence, real application fixtures, configs, schemas, migrations and reviewer-facing docs when they explain or exercise the application. JSON, size, a docs directory, or the word "review" alone does not determine whether a file belongs. A product that handles agent transcripts may legitimately need synthetic transcript fixtures; state their application purpose and avoid private run records.

Before a push or PR create/edit, run the bundled checker from this skill's directory against the actual product repository and intended base, with the exact draft body when publishing a PR:

```sh
python3 <skill-directory>/scripts/check-artifacts.py --repo <product-repository> --base <intended-base-ref> --pr-body <draft-body-file>
```

It inspects index blobs and complete changed files from the merge base to HEAD, including committed artifacts that are no longer staged. Resolve every flag deliberately before publication. An error/incomplete check also blocks publication. Read flagged content and its purpose. Keep process records outside the product diff, or retain a legitimate application artifact only with a concise explanation. For a reviewed false positive, rerun with `--allow <exact-path> <reported-sha256> <application-purpose-reason>` per flagged blob. Record that reason in the concise verification summary. The allowance is tied to exact bytes and must be reviewed again after changes; do not allow raw process records merely to make the check pass. The checker never removes or unstages files. Rerun after changes to the index, commits or draft. Inspect the final diff and draft yourself for process material that signatures miss, including links/attachments; do not publish raw dumps as an accessibility workaround.

Coverage is heuristic, not perfect prevention or an enforced Git hook. Filename and text signatures catch common transcript/provenance/runtime dumps, with deliberate exceptions for legitimate app data. Ordinary files of any extension are eligible; there is no blanket JSON or docs ban. Files over 8 MiB require manual resolution. Binary contents, opaque/encoded/renamed or novel dump formats, untracked/unstaged files, external attachments and remote-only changes may escape detection. The body check is text-only and optional at the CLI level, required here when publishing a PR. This does not scan all repository history or prevent a caller from skipping the skill. Check the intended remote/base/head separately under the existing lookup rules. Exit 0 means no unresolved heuristic flags, not proof that all evidence is appropriate.
