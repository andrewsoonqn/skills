# Personal skills

Every skill lives as a flat top-level `<name>/SKILL.md` directory so Pi, Codex, Devin, Gemini CLI, and Antigravity discover the same catalog directly without symlinks or extra scan paths.

- Upstream-tracked skill forks are prefixed by source (`matt-*` for `mattpocock/skills`, `poteto-*` for `cursor/plugins`) unless renamed for local composition (such as `authoring-skills`). They are locked-in forks with Andrew's local testing and PR-evidence rules baked in directly. Edit them in place, preserve their `LICENSE` files, and record `metadata.upstream` (`repo`, `path`, `sha`) in `SKILL.md` frontmatter so `dream` can check upstream changes.
