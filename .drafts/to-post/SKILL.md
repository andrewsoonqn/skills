---
name: to-post
description: Turn recent AI-workflow work into ready answers or posts for common interview questions, such as a time you corrected the AI, what you recently added to your AI workflow, or the biggest way you have changed how you use AI. Use when the user asks for interview stories, a recap of a workflow change, or a short post version of one, or when offering this skill once after to-brief.
disable-model-invocation: true
---

# To-post: workflow stories for interviews and posts

Goal: ready, fact-only answers (and optional post versions) that show a lasting change in how the user works with AI, not a one-off fix.

This skill is manual. Do not start it unasked, and never push it.

## When to offer it

After `to-brief` finishes, if the brief shows a real workflow change (not a one-off fix), offer this skill once, phrased like: "do you want to ...? i can talk about <concise toc>". Offer it only once. If they say no or ignore it, stop. Do not offer it when the brief has no lasting workflow change.

## 1. Mine for concrete moments

Look in sessions, briefs, lessons, and any workflow notes the user points at. Find moments that could answer questions like:
- a time you corrected the AI / points where you corrected AI
- what did you recently add to your AI workflow
- the biggest way you have changed how you use AI
- similar prompts (a rule you now always use, a time a plan or spec failed, a time you skipped one and it worked)

For each candidate moment, capture:
- what the AI did
- what the user noticed
- what they changed
- the lasting effect on the workflow

Skip moments that were one-off fixes with no lasting change, unless the user asks for those too.

## 2. Write short STAR-ish stories

For each kept moment, write a short story with:
- Situation: the task and the old habit, in one or two lines
- Action: the correction or the new practice, with a concrete before/after
- Result: what is different in the workflow now

Keep it tight. Use the user's own wording where you have it. Facts only. If a number, date, tool, or outcome is unknown, use a visible placeholder such as `[number?]` rather than inventing it.

## 3. Optional post version

If useful, or if the user asked for a post, add a short X or LinkedIn version under the story. One idea per post. No invented metrics, no hype.

## 4. Deliver

Show the stories together. Lead with the ones that best fit the question they asked. Note any moment that looked promising but lacked enough evidence to write up.
