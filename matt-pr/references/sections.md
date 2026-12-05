# PR Section Rules

## Sections

Skip all preambles and keep prose brief. Use the user's domain language from `GLOSSARY.md`.

The examples below illustrate reporting style. Replace their scenarios, paths, counts, timings, and artifacts with evidence from the actual change. They are not results to copy into a PR.

### Summary

Pick the smallest view that makes the key point clear.

- Show logic or an algorithm as pseudocode:

```text
on(save)
  if content is unchanged
    return cached result
  write new content
  return fresh result
```

- Show runtime control flow as a call tree:

```text
submitForm
  createSession
    persistPrompt
    launchAgent
  navigateToSession
```

- Show UI structure as a component tree, including state and module boundaries that matter:

```text
<SessionPage> (apps/example/src/routes/session.tsx)
  useSessionEvents()
  <SessionToolbar>
    <RunSkillButton> (packages/ui)
```

- Show file responsibility or a broad refactor as a shallow file tree:

```text
src/
├── commands/       # parses user actions
├── sessions/       # owns session state
└── transport/      # sends API requests
```

- Show component interaction, control flow, or data flow with Mermaid:

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Daemon
    User->>UI: choose command
    UI->>Daemon: send expanded prompt
    Daemon-->>UI: stream result
```

- Use `diff` when the point is what changes and the surrounding shape already exists. Match the diff shape to the topic.

For a component change:

```diff
 <SessionPage>
   useSessionEvents()
   <SessionToolbar>
+    <RunSkillButton />
   <SessionTimeline>
+    <SkillResultCard />
```

For a file-layout change:

```diff
 src/
 ├── commands/
+│   └── show-me.ts       # expands the slash command
 ├── sessions/
-└── transport.ts
+└── transport/
+    ├── client.ts
+    └── stream.ts
```

For a call-tree or call-stack change:

```diff
 submitForm
   createSession
     persistPrompt
+    expandSkillMention
     launchAgent
-  navigateToSession
+  navigateToSession
+    subscribeToEvents
```

For a state or control-flow change:

```diff
 on(save)
-  write content
+  if content is unchanged
+    return cached result
+  write new content
+  invalidate cache
```

- Show the whole block when most of it is new, when omitted context would hide ownership or order, or when the user needs a copyable target shape:

```ts
function expandSkill(command: string): string {
  const skillName = command.slice(1);
  return `use the ${skillName} skill`;
}
```

#### Guidance

Place each visual next to the short text it supports. Keep only the calls, files, props, states, and boundaries needed to answer the user's current question or the options to resolve the current discussion point.

You may use one of these, you may use several, it is unlikely you will use all of them. Use your judgement and don't overwhelm the user.

### Evidence

Concrete evidence that the change works. Show a before and after.

Screenshots are S-tier - when the environment is set up for it and the change is visual.

Execution-based evidence is A-tier. Test results, console output. Show the exact test that now fails and passes, using pseudocode.

### Impact

Use three subsections: New, Fixes, and Others. Write natural prose describing who benefits, what they can now do or which issue they no longer face, and why that matters. For example, "Added Y so that users can Z" or "Fixed issue Y which previously caused Z". Use before/after comparisons when useful, rather than forcing every impact into a table or an "As a X" formula.

Retain the New, Fixes, and Others headings and mark an empty subsection "None". Use plain bullets without N/F/O prefixes or cross-references. State user impact only when supported by the diff or evidence. Distinguish an observed baseline from an inference based on the old code. Report a failing before-run only when it was actually captured.

#### Impact examples

Positive:

```markdown
#### New
- Added a requirement to identify where each new test's expected outcome comes from.

#### Fixes
- Removed automatic TDD routing so ordinary implementation requests no longer select test-first development.

#### Others
- Preserved existing checks, E2E verification, and repository-required tests.
```

Negative:

```markdown
- Updated testing instructions.
- Improved the workflow.
```

### Overview

Use a focused file-and-symbol tree in a `diff` fence instead of the walkthrough table. Place Overview before Verification. Root each small tree in a descriptive change area, such as "Order creation fixes"; this is a semantic label, not a repository directory or invented symbol. Derive file labels and symbols from the complete diff against the intended base and relevant source. Use filenames by default; use only the shortest disambiguating path for duplicate basenames. Group coherent changes and omit repository directory trees and unrelated files. Put concise `//` role comments beside actual symbols. Explain the purpose without N/F/O prefixes or references. Link dependent PRs separately.

Keep file/symbol nodes unmarked when they exist in both base and head. For the same symbol with a changed implementation, put `-` and `+` before the old/new behavior leaves underneath it. Mark file/function/class nodes `+` or `-` only when the actual base-to-head diff proves they were added or removed; new functionality should be shown that way. This replaces `(new)` path labels. Do not enumerate incidental test symbols; keep automated coverage in Tests unless a test harness itself is the functionality being explained.

Behavior leaves are explanations, not verbatim source: label them **simplified behavior**. Never invent symbols for those descriptions or present a schematic tree as an actual source diff.

#### Overview examples

The Order event fix changes an existing symbol. These filenames/symbols are real; the root is descriptive and the behavior leaves are simplified. Neither the existing file nor its existing function gets a `+` marker.

```diff
 Order event delivery
 └── encode.go
     └── encode // builds event payloads
-        └── status event omits previous_courier_id
+        └── status event retains previous_courier_id
```

The PR158 fixture launcher adds a real file and functionality. These added file/class/function nodes are marked `+`; unrelated test symbols are omitted.

```diff
 Local Order UI preview
+└── fixture-preview.py
+    ├── Preview // serves in-memory demo data and role controls
+    └── main // launches the fixture API and existing frontend
```

Avoid full paths where a filename identifies the file, plus/minus markers on retained nodes, and simplified behavior disguised as a literal symbol.

### Artifacts

Keep reviewer-accessible photos and videos visible outside `<details>`. Link directly to the affected screen or state inside `<details><summary>Try it yourself</summary>` if a reviewer-accessible preview is available. Label prototypes and simulated data. If useful, put written setup, prerequisites, login or synthetic roles, actions, visible results, and cleanup in the same disclosure. Omit it when neither a preview nor a useful walkthrough is available. Leave blank lines around Markdown content so GitHub renders it correctly. Keep automated checks in Tests.

Inspect the actual launch path and existing setup/fixture scripts first. Name real commands, dependencies, URLs, role controls and readiness cues; never invent accounts, passwords, helpers or evidence. If a safe script is needed during authorized implementation, provide one; for a description-only task, state missing setup rather than pretending it exists. Use a disposable instance, data directory or test account when supported, and do not drive someone else's active session. Present each meaningful app action with a visible result; when persistence matters, reopen/reload or use a suitable read-only cross-check. Distinguish expected reviewer outcomes from behavior actually observed. Stop only processes the walkthrough launched, reset only its disposable state, and keep proof artifacts.

Adapt principles from these references, not their entire agent harness; they are guidance links, not skill/tool dependencies:

- [Pstack create-note journey](https://github.com/cursor/plugins/blob/main/pstack/skills/create-verification-skill/references/feature-map-example/create-note.md): entry path, setup, action → visible result, second-view confirmation and cleanup.
- [Pstack verification-skill guidance](https://github.com/cursor/plugins/blob/main/pstack/skills/create-verification-skill/SKILL.md): inspect the real launch/drive/observe/isolate surfaces and preserve evidence after cleanup.
- [Pstack feature-map example](https://github.com/cursor/plugins/blob/main/pstack/automations/benny/skills/reproduce-and-fix-issues/references/feature-map.example.md): preconditions, relevant states, visible evidence and cross-checks.
- [FoC PR158 fixture launcher](https://github.com/AY2627S1-CS3219-P1/FoC/blob/049157b4f346b1ef0e8af9de9bc7146fd274bcf3/frontend/scripts/fixture-preview.py): a concrete Python 3/npm example with requester/courier/suspended roles, simulated in-memory data, no real credentials, printed frontend and controls URLs, and shutdown cleanup. Its presence is specific to that repo/revision, not assumed in other projects.

The PR158 pattern is `npm ci` in `frontend`, then `python3 frontend/scripts/fixture-preview.py` from the repository root. The printed controls URL switches synthetic roles and can lose the next creation response. Do not run that fixture or report its recorded results merely because this skill links it. A simulated demo does not establish real authentication or live-service behavior.

For UI changes, attach before/after screenshots for visual differences and video for interactive flows. Include the scenario and relevant viewport or state. Use attachments or reviewer-accessible URLs. Local file paths alone are not PR attachments. If artifacts cannot be uploaded, state the limitation and where they are available locally.

#### UI evidence examples

Positive:

```markdown
- Changed notification settings, saved, and reloaded at desktop and mobile widths. The saved values persisted, and the confirmation remained visible without overlapping the controls.

Before: <attached screenshot>
After: <attached screenshot>
Interaction: <attached recording showing edit, save, and reload>
```

Negative:

```markdown
- UI looks good.
- Screenshot: /tmp/after.png
```

The negative example gives no scenario or result, and a local path is not a reviewer-accessible attachment.

For performance changes, include flame charts when profiling helps explain the result. State the workload, environment, and measured before/after results. Link large profiling artifacts instead of embedding them in full.

#### Performance evidence examples

Positive:

```markdown
- Profiled the same 10,000-record import before and after the change. Median duration across five runs fell from 2.4s to 1.6s. The attached flame charts show the reduced time in parsing.
```

Negative:

```markdown
- Much faster now.
- Import takes 1.6s.
```

The negative example omits the workload, comparison, and measurement method.

### Verification

Keep automated Tests in its existing evidence format, inside `<details>` with `<summary>Automated test evidence</summary>` and blank lines around Markdown content. Preserve actual commands/results and test boundaries; do not replace them with human demo steps or invent executed tests.

Show concrete test run commands in shell blocks, including the working directory and relevant flags. Label a test scenario `(new)` only when the test was added by this change. Report verification as bullet points. Start each bullet with the action performed, then state how it was performed and the observed result. Omit the first-person subject. Include the method that supports the claim, such as the command run, comparison made, or failure deliberately injected. Keep trivial change-scope statements in the Overview instead of the verification bullets. Report counts, errors, warnings, or measurements when captured. Distinguish passed, failed, and not run. A command without its result is not verification evidence.

#### Verification examples

Positive:

````markdown
<details>
<summary>Automated test evidence</summary>

```sh
cd ~/.agents/skills
./matt/.manager/manage.sh verify
python3 matt/.manager/test-harnesses.py
```

- Compared every installed skill file before and after the rebuild. Diagnosis and code-review were byte-for-byte unchanged.
- Ran the manager rebuild twice and compared the resulting file contents. Both rebuilds produced identical installations.
- Deliberately supplied incompatible upstream PR-skill content and ran the update. It failed, and comparing installed files before and afterward showed no changes.
- Ran the commands above. All 22 managed skills and 44 harness links passed verification.

</details>
````

Negative:

```markdown
- All tests passed.
- Conflicting patch left the installation unchanged.
- Only changed implement, ask-matt, and tdd.
```

The first two omit how the result was established. The last is a change-scope statement, not a verification result.

State what was not exercised, such as real login, persistence, or production routing. For a foundation-only change, show its interface and a test or caller exercising it.

Write Limitations as bullet points, one material limitation or untested behavior per bullet. Explain what the check is scoped to and what it cannot test. When a check was deliberately not run, state the reason for that decision and what remains unverified.

#### Limitations examples

Positive:

```markdown
- Structural checks are limited to document contents, so they cannot test future coding-agent behavior.
- Mocked requests cannot test authentication against the live provider because they are only scoped to local request handling.
- Due to the risk of modifying live records, chose not to run production imports. Verification used a local fixture, so production permissions and data compatibility remain unverified.
```

Negative:

```markdown
- Some things were not tested.
- Production was not tested.
- Everything should work.
```

The negative example omits scope and decision rationale, then makes an unsupported assurance.

Put artifacts beside the claims they support. Use Evidence for supporting artifacts that are not already covered in Verification.

### Merge Danger

Describe whether it's a one-way or two-way door. You can walk back through two-way doors, but not one-way doors. A PR that is cheap to roll back is lower risk. Changes that involve destructive actions or hard-to-reverse decisions are one-way doors.

The blast radius is the potential impact or scope of the changes introduced by this PR. Consider all possibilities. Examples are layout shift, breakages for consumers, mobile responsiveness, etc.


