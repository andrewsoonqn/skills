# Calendar

Andrew's calendar is a working document he reads on a phone, often while
walking somewhere. An event earns its place by answering one question fast:
*what do I do now, and where.* Everything below serves that.

Primary calendar: `andrewsoonqn@gmail.com`. Every one of his calendars is
set to `Asia/Kuala_Lumpur` - same UTC+8 offset as Singapore, so nothing
shifts, but write `Asia/Kuala_Lumpur` unless the event genuinely happens
elsewhere. See **Time and timezone**; it is not automatic.

His calendars, and what belongs on each:

| Calendar | For |
|---|---|
| `andrewsoonqn@gmail.com` | Personal, default, anything uncategorised |
| `NUSWS` (`de8465...`) | Band: rehearsals, concerts, sectionals, FOP |
| `NUS Classes` (`7b1dec...`) | Academic: lectures, deadlines, CourseReg |
| `AHMA` (`e9fca6...`) | Family |
| `Craters` (`07fef5...`) | Craters work |

Two are read-only imports and should never be written to: `ANDREW SOON
QIAN Calendar (Canvas)` and `Calendar` (`ouuclj...`), both UTC.

## The loop

Ground, propose, wait for go, write, report. Never skip the middle.

**Propose before every write, without exception** - including a single
obvious event. This is not a size-scaled rule. Andrew typed "confirm and
wait for go" in three separate sessions, and the two largest writes in his
history (9 events, then 17) were the ones that had no gate at all. A rule
with exceptions gets its exceptions wrong exactly when the stakes are
highest, so this one has none.

Reading the calendar is not writing. `list_events`, `search_events`,
`get_event`, `list_calendars` need no gate - use them freely and early.

### 1. Ground

Before proposing anything, know what is already there.

- `list_calendars` if you have not this session. Events land on the wrong
  calendar otherwise, and moving them later means a delete plus a create.
- `list_events` over the target dates, plus a day either side. You are
  looking for two things: **something already covering this slot**, and
  **something that is this event under another name.**
- `search_events` with `fullText` when the thing might already exist under
  wording you would not guess. Also worth doing to see how Andrew has
  logged this kind of event before - matching his own past wording beats
  inventing a house style per event.

The duplicate check is the step most likely to be skipped and the one that
caused the most rework historically: an entire session was spent deleting
and rewriting events another session had created blind. If you find a
possible duplicate, say so in the proposal and offer replace-or-skip. Do
not silently create alongside it, and do not silently delete it either.

### 2. Propose

Show every field you resolved, not just the date. Andrew asked for this
specifically: the failure he is guarding against is a value he never
supplied appearing on the calendar as though he had.

Mark anything you inferred. Anything unmarked is a claim that he said it.

```
Wed 5 Aug 2026

1. Movie at GSC Imago
   2:00-4:30pm        ~ time inferred, see below
   GSC Imago, Imago Shopping Mall, Kota Kinabalu
   Asia/Kuala_Lumpur  ~ from "KK"
   -> primary calendar

2. Ahma call
   9:00-9:30pm        ~ "wed night" -> 9pm
   -> Family (shared)

Two things I need from you:
  - Movie showtime? I've put 2pm as a placeholder.
  - How long is the Ahma call usually - 30 min?
```

Resolve relative dates to an absolute date with the weekday attached. "Wed
5 Aug 2026", never "Wednesday". A wrong week is invisible in the second
form and obvious in the first.

**When something is missing, ask - but bring a guess.** An open question
costs a round trip; a question with a proposed answer lets him say "go" and
be done. Put the proposal in the event, flag it, and ask in the same
breath. Never invent a time and stay quiet about it - a calendar that
mixes his facts with your guesses, indistinguishably, is worse than one
with gaps.

For more than a handful of events, or anything opt-in, curate rather than
dump. Firm commitments with a time and a place belong on a calendar.
Maybes, FYIs, and undated tasks belong in a list in your message. When
Andrew was handed 15 candidates he kept 1 - so surfacing everything as a
calendar candidate wastes his attention rather than saving it.

### 3. Write

Only after an explicit go. Then report what landed, briefly.

For field formatting rules (title, description, location, colour, reminders, calendar routing, timezone, recurring shape, editing/deleting, and worked example), read [calendar-anatomy.md](calendar-anatomy.md).
