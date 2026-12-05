# PR Templates

## Base PR template

Use the following repository template as the base. Impact, Overview, test commands and verification bullets, Artifacts, Merge Danger, and Limitations are additions. Preserve the Summary, Description of Changes, Verification, Tests, and Checklist structure and its existing instructions. Apply repository-specific checklists only where applicable.

````markdown
<!--
Keep the entire rendered PR description within 1.5–2 pages, including code blocks and images. Prefer shorter when sufficient. Keep the outcome, essential changes, repeatable evidence and material limitations. Link to supporting detail instead of repeating it.
-->

## Summary

<!--
Provide a concise summary of what this pull request is addressing.

If this PR closes any issues, list them here by number (e.g., Closes #123).

What is the demonstrable outcome of this PR? And is it complete or needs future changes to achieve these outcomes? State in natural prose.
-->

Closes #

## Artifacts

<Before/after screenshots for visual differences, video for interactive flows, or flame charts when profiling is relevant. Keep media visible outside the disclosure, use reviewer-accessible URLs, and label fixture or synthetic data. Omit Artifacts when empty unless the repository requires it.>

<details>
<summary>Try it yourself</summary>

<If a reviewer-accessible preview exists, link directly to the affected screen or state. Label prototypes and simulated data. Include local setup, steps, and cleanup only when useful. Omit this disclosure if neither a preview nor a useful walkthrough is available.>

**Setup:** <Exact existing launch/setup script, prerequisites, test login or synthetic roles, entry URL and readiness cue. State if data/auth/services are simulated.>

1. <Reach the feature through the actual app's controls or user-facing CLI.> **Visible result:** <What appears.>
2. <Perform the meaningful interaction or role change.> **Visible result:** <What changes; reopen/reload or cross-check when needed.>

**Cleanup:** <Stop only processes launched for this walkthrough and reset only its disposable data; retain the media/evidence.>

<Include setup instructions, actions, expected/observed results, captions/explanations and cleanup inside this block. Do not substitute unit-test commands for app use or invent scripts, accounts, credentials or execution results.>

</details>

## Merge Danger

**Door:** <One-way or two-way. Explain what's involved in reversing it.>

**Blast Radius:** <Which users, workflows, data, or systems could be affected?>

## Description of Changes

<!--
Detail the specific changes made in this pull request. Explain the problem addressed and how it was resolved. If applicable, provide before and after comparisons, screenshots, or any relevant details to help reviewers understand the changes easily.
-->

### Impact

#### New

- <Added Y so that users can Z.>

#### Fixes

- <Fixed issue Y which previously caused Z.>

#### Others

- <Other meaningful user or system outcomes.>

### Overview

Simplified behavior leaves; file/symbol names come from the actual base-to-head diff. The root describes the change area, not the repository path.

```diff
 <change area>
 └── <file.ext>
     └── <existingSymbol> // <role>
-        └── <previous behavior>
+        └── <new behavior>
```

Use filenames by default; include only the shortest path needed to disambiguate duplicate basenames. Mark file/symbol nodes `+` or `-` only when actually added or removed. Keep retained nodes unmarked; omit incidental test symbols.

## Verification

### Tests

<details>
<summary>Automated test evidence</summary>

<!--
Give repeatable commands, observed results and the behavior each proves. State what was not exercised, such as real login, persistence or production routing. For a foundation-only change, show its interface and a test or caller exercising it. Be concise
-->

**<Test scenario>** <append (new) only for a newly added test>

```sh
<Concrete test run command, including working directory when needed>
```

- <Ran or checked X using Y and observed Z, with actual output, counts, errors, or measurements>

</details>

### Limitations

- <Material limitation or behavior not exercised>

### Checklist

- [ ] Documentation has been updated where applicable, including docstrings for API changes.
- [ ] Go code passes formatting and correctness checks (`make fmt` to format, `make lint` to verify).
````

## Retained template reference

The earlier template and guidance remain below for later pruning. The base template above controls the PR structure.

Historical reference only. Do not use this retained template for new PR bodies; use the authoritative Base PR template above.

````markdown
## Summary

<Problem, demonstrable outcome, and whether the outcome is complete>
Closes #... <when applicable>

<diagram, diff-sketch, or tree>

## Before / After

| Before | After |
|---|---|
| Previous behavior | New behavior |

## Overview

Simplified behavior leaves; file/symbol names come from the actual base-to-head diff. The root describes the change area, not the repository path.

```diff
 <change area>
 └── <file.ext>
     └── <existingSymbol> // <role>
-        └── <previous behavior>
+        └── <new behavior>
```

Use filenames by default; include only the shortest path needed to disambiguate duplicate basenames. Mark file/symbol nodes `+` or `-` only when actually added or removed. Keep retained nodes unmarked; omit incidental test symbols.

## Verification

### Tests

<details>
<summary>Automated test evidence</summary>

- <Action performed, actual command, observed result and verification boundary>

</details>

### Artifacts

<Screenshots, video, or profiling artifacts>

#### Walkthrough (optional)

<Photos/videos remain visible outside details.>

<details>
<summary>Try it yourself</summary>

<All written setup, app-use steps, visible results and cleanup; no unit-test command walkthrough>

</details>

<Material limitations and anything not exercised>

## Evidence

- **Before:** <screenshot/output/failing test run>
  **After:** <screenshot/output/passing test run>

## Merge Danger

**Door:** <one-way or two-way>

<optional: description>

**Blast Radius:** <one-word description>

<optional: potential ramifications of merge>
````

