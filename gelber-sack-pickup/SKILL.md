---
name: gelber-sack-pickup
description: Check Stuttgart AWS calendar feeds for tomorrow's Gelber Sack collection and set up an OpenMausBot reminder routine. Use for Gelber Sack pickup checks, calendar-feed setup, and collection reminders.
compatibility: Requires Python 3.10+, the icalendar package, and network access to service.stuttgart.de for live checks.
metadata:
  version: "0.1.1"
---

# Gelber Sack pickup check

Use the Python checker for structured facts and the JavaScript routine script to validate those facts before waking the assistant.

1. Keep the personal calendar URL in a private local file outside the repository. Never place the URL, a home address, or production calendar data in prompts, logs, commits, or shared files.
2. Install the Python dependency from `requirements.txt` in the bot's box.
3. Use `scripts/check_pickup.py --url-file <private-file>` to check the live feed. It returns one JSON object on a hit, empty stdout on a no-hit, and a nonzero exit on an error.
4. In the OpenMausBot routine Script field, use `scripts/openmausbot-check.js`. Set the routine's `script_args.repo_path` and `script_args.url_file` to absolute paths in the bot's box.
5. Keep the fixed reminder instruction in the routine's Instructions field, separate from the dynamic prompt. The script sends only validated `pickup_date` and `waste_type` facts; it does not compose reminder wording.
6. Configure a daily schedule such as 18:00 in `Europe/Berlin` if that timing suits the household.

See [the behavior reference](references/behavior.md) for matching rules, network limits, and supported calendar data. The repository README contains installation and offline-check examples.
