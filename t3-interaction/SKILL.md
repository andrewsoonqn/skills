---
name: t3-interaction
description: T3 Code inline HTML rules. Use when showing visual UI component variants to choose from in T3 Code, or when deciding between plain chat and inline HTML.
---

# T3 interaction

Keep plans, options, comparisons, diagrams, explanations, and missing decisions in **plain chat text**. Do not use structured question-card tools (`ask_question`, `ask_user_question`, `request_user_input`); ask in plain chat instead.

## When to use inline HTML

Use `html_preview` -> `html_render` **only** when showing **specific UI component designs** that the user needs to visually compare and pick from.

## Rules for inline component previews

- Render **only the actual components** with minimal option labels (`A`, `B`, `C`). Put all commentary, trade-offs, and questions in the chat text outside the preview.
- Do not include "copy choice", "select option", or form-submit buttons (they often break and page interactions do not message the agent).
- Build one self-contained page with inline CSS/JS using the product's real visual style and representative data.
- Preview with `html_preview`, inspect the rendered image and console for clipping or broken states, then publish with `html_render` at the preview height.
- Ask the user to reply in chat with their chosen option label (for example, `B`).
