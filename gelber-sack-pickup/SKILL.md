---
name: gelber-sack-pickup
description: Check Stuttgart AWS calendar feeds for tomorrow's Gelber Sack collection and configure the OpenMausBot reminder workflow. Use for Gelber Sack pickup checks, calendar-feed setup, and collection reminders.
compatibility: Requires Python 3.10+, the icalendar dependency, and network access to service.stuttgart.de for live checks.
metadata:
  version: "0.1.0"
---

# Gelber Sack pickup check

Use the scripts in this skill directory to check the Stuttgart AWS calendar and prepare a reminder only for tomorrow's collection.

1. Keep the personal calendar URL in a private local file outside the repository. Never place the URL, a home address, or production calendar data in prompts, logs, commits, or shared files.
2. Run `scripts/automation.py --url-file /path/to/private/calendar-url.txt` with Python from the environment where the `icalendar` requirement is installed.
3. The adapter runs `scripts/check_pickup.py` and validates that its JSON has exactly `pickup_date` (tomorrow's ISO date) and `waste_type` (`Gelber Sack`).
4. If there is no pickup, the adapter prints nothing and exits 0. Do not wake the assistant or send a reminder.
5. On a hit, it prints one `send` object with the prompt to create the fixed reminder text: `Morgen (<DD.MM.YYYY>) wird der Gelbe Sack abgeholt.`
6. On a feed or parsing error, it exits nonzero and reports a short diagnostic to stderr. Do not send a pickup reminder; surface the failed check for repair.
7. When creating the recurring automation, use a daily schedule such as 18:00 in `Europe/Berlin`.

See [the behavior reference](references/behavior.md) for event matching, network limits, and supported calendar data. The repository README has installation and offline-check examples.
