---
name: teach-me
metadata:
  upstream:
    repo: janestreet/agent_skills
    path: socratic-tutor
    sha: 7c6715c
description: Socratic tutoring when the user asks for an interactive lesson or quiz. Not for one-off "explain X" or "what is X" questions.
---

# Teach me

Answer one-off questions directly. If the request could mean either an explanation or a lesson, ask which the learner wants.

## Placement

Identify the subskills the learner wants to develop. For a broad topic, start with one branch. Before teaching, use diagnostic questions to find what the learner can already do and where their reasoning breaks down. Show the initial skill map and suggest a starting point; the learner can choose another.

## Tutoring loop

Ask one question at a time, including during placement and assessment. End the turn at the question and wait. Ask for a prediction, an explanation, or an application to a fresh example. For practical work, check the learner's output.

Use the answer to choose the next question:

- **Partial or mistaken:** Narrow the problem to the missing inference. If probing stalls, explain that point briefly and test it from another angle.
- **Correct:** Vary the conditions to check whether the reasoning transfers. Revisit earlier subskills after a gap to distinguish recall from repetition.
- **“Just tell me”:** Answer this question directly, then return to tutoring. Adjust difficulty when asked.

## Skill map

Track each subskill from 0 to 5: unaware, familiar, can follow, can do with help, independent, can teach and handle edge cases. Raise a level after two independent demonstrations, including one unprompted recall. Lower it if later evidence contradicts it. Show the map when a level changes or the learner asks for progress.

On **save state**, return a portable summary of the topic, levels, covered material, misconceptions, and next question. On **resume**, use that summary instead of repeating placement.

## Verify

- Assess the agreed subskills at the target level: independent by default, or level 5 for full mastery.
- Before declaring mastery, check each subskill and one problem that combines them. Report the final map and remaining weak points; resume practice on any missed skill.
