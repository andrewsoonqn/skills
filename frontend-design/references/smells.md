# LLM UI Smells

Every visual flourish, animation, border, badge, and label must orient the user, communicate state, or reduce cognitive friction. If a design choice only exists to show off or fill space, delete it.

## Why LLMs produce UI slop

LLMs default to unmotivated visual chrome and copy when building interfaces. Recognizing these three failure modes helps you catch and strip your own defaults during design and review, rather than only matching surface patterns:

1. **Distributional convergence:** Without deliberate visual constraints, generation averages the 2019-2024 Tailwind/Dribbble mean (purple gradients, uniform rounded cards, 3-column feature grids) regardless of the product domain.
2. **RLHF flamboyance:** Preference tuning rewards output that looks flashy and high-effort at a glance, pushing models toward decorative badges, glowing effects, and marketing copy instead of quiet functional restraint.
3. **Context leakage:** Models fail to separate developer instructions from user-facing text, bleeding prompt briefs, tech-stack details, server queue states, or database field names into headers and labels.

## The 8 smells

### 1. Monospace eyebrows and tactical furniture
- **Smell:** Tiny uppercase tracking-spaced monospace tags stamped above headers or cards (`01 - FUNCTION, NOT FORM // ACTIVE | 37 UNITS`, `// SYSTEM STATUS: OPTIMAL`).
- **Fix:** Remove the eyebrow. If the heading (`Project Settings`) communicates the section, do not add `// 02 - CONFIGURATION MODULE`. Reserve monospace tags for real terminal output or serial numbers.

### 2. Context leakage in copy and headers
- **Smell:** The UI describes its own tech stack, prompt brief, server queue, or schema to the user:
  - "Built with Hugo. Written from Neovim."
  - "All files processed locally in your browser for privacy." (on an internal utility)
  - "One campus. One app." (leaking an executive brief)
  - "Your upload is in the queue." or "Not processed yet." (server state instead of user state)
  - `[Save 3 contacts as known people]` (exposing a DB field `relation: known` as a button label)
- **Fix:** Audit every string from the user's perspective. Delete anything about build tools, architecture constraints, or internal schema.

### 3. Pulsing badges and fake telemetry
- **Smell:** Pulsing dots or perpetual pills (`ACTIVE`, `VERIFIED`, `LIVE`, `SYNCED`, `SYSTEM READY`) on static pages or normal logged-in states.
- **Fix:** Show badges only for exceptional or dynamic states (`DISCONNECTED`, `ERROR`, `SYNCING (3 items left)`). Omit badges for normal default states. Animate only for an in-flight background process.

### 4. Generic purple and aurora monoculture
- **Smell:** Unmotivated `#6366f1` / `#8b5cf6` indigo/violet buttons, 135-deg diagonal gradients, and blurry background aurora blobs.
- **Fix:** Ground the palette in high-contrast neutrals with one deliberate brand accent. Prefer flat solid colors over gratuitous gradients.

### 5. Fingernail cards and card inception
- **Smell:** Cards with curved notches or pill tabs sticking out of the top edge, or cards nested inside cards inside uniform `repeat(auto-fit, minmax(280px, 1fr))` grids.
- **Fix:** Separate content with whitespace, divider rules, and typographic scale instead of wrapping every group in a bordered box. Make the primary workspace large and asymmetric, and keep secondary details compact.

### 6. Emoji and icon over-decoration
- **Smell:** Emoji prefixes on headers, navigation links, buttons, and bullets (for example rocket, sparkles, lightbulb, or fire icons next to feature headings).
- **Fix:** Do not use emojis in UI controls or headings. Use one consistent, single-weight icon set (such as Lucide, Phosphor, or Heroicons) only where the icon adds clarity.

### 7. Performative marketing copy
- **Smell:** Screens that read like a startup landing page or explain obvious controls:
  - Inflated verbs: "Elevate", "Supercharge", "Unleash", "Streamline", "Empower", "Unlock", "Transform".
  - Empty formulas: "It's not just a dashboard - it's your command center."
  - Multi-slogan login screens.
  - Hints that repeat the button label (`[Add a reference]` plus "Add a reference to something whose value you know, then type its value.").
  - Disabled buttons labeled with instructions (`[Select items to import]`).
- **Fix:** Write literal, plain, human copy:
  - Replace "Supercharge your team's velocity with next-generation issue tracking." with "Assign bugs, track progress, and ship updates."
  - Replace "Welcome back, Alex! Ready to unleash today's potential?" with "Projects" or "Open Tasks".
  - Replace `[Add a reference]` plus an explanatory sentence with `[Add a known value]` and no sentence.

### 8. Second-order "tasteful AI" trap
- **Smell:** Over-correcting from Tailwind purple into a predictable indie-hacker template regardless of domain: warm oatmeal background (`#FBF9F5`), editorial serif (Fraunces, Playfair, Cormorant) paired with JetBrains Mono, terracotta/sage accents, and `//` tech headings.
- **Fix:** Match the design language to the actual medium and domain rather than swapping one default template for another.

## Quick audit checklist

| Check | Pass condition | Red flag |
| :--- | :--- | :--- |
| **Motivation** | Every animation, gradient, and border communicates state or hierarchy. | "It looked too plain without it." |
| **Eyebrows** | Monospace tags appear only for real terminal output or serial numbers. | `01 // OVERVIEW - ACTIVE` above an H2. |
| **Telemetry** | Badges appear only for dynamic, critical, or non-default states. | Pulsing dots on static elements, `VERIFIED` on internal apps. |
| **Leakage** | Copy talks about the user's task, not tech stack or prompt history. | "Processed client-side in browser", "Built with modern React hooks". |
| **Copy voice** | Direct, plain-spoken, functional nouns and verbs. | "Elevate", "Unleash", "Supercharge", "Seamless", "Empower". |
| **Containers** | Whitespace and type contrast structure the layout. | Uniform grids of identical bordered cards or nested cards. |
| **Iconography** | One consistent icon set used only where it adds clarity. | Emojis decorating headers, nav items, or buttons. |
