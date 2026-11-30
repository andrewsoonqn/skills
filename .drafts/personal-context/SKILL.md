---
name: personal-context
description: Use when reading, searching, summarizing, or acting on Andrew's personal external context: Google Calendar, NUS Outlook / Gmail, or Telegram. Routes to the right channel reference.
---

# Personal context

Single entry point for Andrew's core personal communication and schedule channels. Load only the reference needed for the requested channel(s).

## Channel routing

| Channel | When to load | Reference |
| --- | --- | --- |
| **Google Calendar** | Checking or changing Andrew's schedule, commitments, or reminders | [calendar.md](references/calendar.md) (currently `~/.agents/skills/calendar/SKILL.md`) |
| **Mail (Outlook / Gmail)** | Reading, searching, summarizing, drafting, or replying to email | [mail.md](references/mail.md) (currently `~/.agents/skills/mail/SKILL.md`) |
| **Telegram** | Reading, scanning, searching, or acting on Telegram via `telegram-mcp` | [telegram.md](references/telegram.md) (currently `~/.agents/skills/using-telegram-mcp/SKILL.md`) |

## Cross-channel rules

- Check only the channels relevant to the ask; stop once the answer is found.
- Confirm before sending any external message, email, or calendar invite to others.
- Future migration note: when the unified personal-context MCP/CLI is built, replace the per-channel references above with the unified tool contract while keeping this skill name and trigger unchanged.
