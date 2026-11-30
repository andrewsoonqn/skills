---
name: to-brief
description: Use when the user asks to turn a conversation (or part of one) into a dense, lossless markdown brief: every user turn and assistant turn kept, restructured by topic, with all sources and links. Not a handoff, though it can feed one. Run it in a helper with full transcript access, then do a final safeguard pass.
disable-model-invocation: true
---

# To-brief: conversation into a lossless dense markdown

Goal: one markdown file a reader (the user later, or another agent) can use instead of rereading the chat, with NO loss of context or density. Restructuring is allowed; dropping content is not.

This skill is manual. Do not start it unasked.

## 0. Run it in a helper with the real transcript

Do this work in a helper or subagent that has full access to the session transcript. That helper must read the real transcript, not summaries or compacted recaps, including tool traces, helper reports, and files produced along the way. Do not brief from a summary alone. When you dispatch that helper, write the ask with `ask-another-agent`.

## 1. Scope the source
- Find where the topic starts. Do not trust a summary: read the real transcript (transcript tools, chat history, saved files) from the first relevant message to the latest.
- List every user turn and every assistant turn in that range, with its id/time. This list is the completeness checklist.
- Collect every artifact produced along the way (drafts, prompts, skills, files, reports from helpers) and every source given (articles, posts, docs, with URLs and dates).

## 2. Restructure, don't compress
- Group by topic or decision thread, not by chronology, when that reads better. Keep a short chronology/turn index at the end so nothing is orphaned.
- For each user turn: keep the user's own words (quote verbatim or near-verbatim, including corrections, pushback and tone). Corrections and changes of mind are the most important content; never smooth them away.
- For each assistant turn: keep every claim, recommendation, number, quote, template, code block and caveat. Rewording is fine; deleting a point is not.
- Mark what was decided vs open vs superseded ("earlier X, then the user changed it to Y because Z").
- Keep templates, prompts and code blocks in full, in fenced blocks.

## 3. Sources section
- Every article, post, doc, or paper mentioned: title, author, date, URL, one-line what it says, and how it was used or judged (agreed, rejected, weak evidence, product blog, etc.).
- Keep any filters the user set on sources (e.g. date windows) and which sources were dropped for failing them.

## 4. Required sections (adapt names)
1. Header, as two compact labelled lines (not a long intro paragraph):
   - `TOPIC: <one compact line naming the workstream>`
   - `TIME: <date and time range, with timezone; use real start and end times you can support, and say so if a time is approximate>`
2. Current decisions / where we landed.
3. Threads by topic (user turns + assistant turns, full density).
4. Artifacts (full text or path + full text inline if short).
5. Sources.
6. Open questions and pending offers.
7. Turn index: every turn id/time with a one-line pointer to the section that covers it.

## 5. Verify before delivering
- Walk the turn checklist: each turn appears in the turn index and its substance is in the body. Fix gaps.
- Every URL from the conversation is in Sources. No invented facts, quotes, or links; if something can't be recovered, say so in the doc.
- Follow the user's writing rules (straight quotes, no em dashes) inside the file.

## 6. FINAL SAFEGUARD (required, a separate pass)

After the brief is drafted, do a second, separate check. Do not skip this, and do not treat the first verify walk as enough.

Walk, one by one:
- every user turn
- every assistant send
- every tool trace, helper report, and attached or produced file
- every user direction or instruction

List anything not reflected in the brief: missing directions, unread traces, dropped corrections, unanswered questions, cut-off messages. Then fix the brief, or flag what you cannot recover. Put leftover flags in Open questions.

## 7. Deliver
- Save as a .md file and send it as an attachment with a one or two line note. Do not paste the body in chat.
- Then, if and only if the brief shows a real workflow change (not a one-off fix), offer `to-post` once, phrased like: "do you want to ...? i can talk about <concise toc>". Never push. Skip the offer if there is no lasting workflow change.

## Brief vs TASK.md
A brief is the right output when the user wants more context and a lossless record of the discussion. If they want something denser and compact enough to build from, turn it into a `TASK.md` instead (see `start-build`). This skill still produces a brief, not a `TASK.md`, unless they ask to compact it.

## Not a handoff
This is a record of the discussion, not instructions for a next agent. If it is later used as a handoff, add a short "what to do next" section on top rather than changing the body.
