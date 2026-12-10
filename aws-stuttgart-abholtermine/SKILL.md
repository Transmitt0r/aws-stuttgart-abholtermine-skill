---
name: aws-stuttgart-abholtermine
description: Read an address-specific AWS Stuttgart iCalendar feed and return tomorrow's collection date for a selected waste type. Use when checking Abfallwirtschaft Stuttgart pickup dates or processing its iCal calendar.
compatibility: Requires Python 3.10+, the icalendar package, and network access to service.stuttgart.de for live calendar checks.
metadata:
  version: "0.1.2"
---

# AWS Stuttgart collection dates

Use the checker as a portable command-line skill. It returns structured facts; it does not compose reminders or send notifications.

1. Generate a personal address-based iCal link on the [official AWS Stuttgart Abfallkalender](https://service.stuttgart.de/lhs-services/aws/jahreskalender). Store the link in a private local file outside the repository. Never place the link, address, or production calendar data in prompts, logs, commits, or shared files.
2. Install the requirement from `requirements.txt` in the Python environment that will run the check.
3. Run `scripts/check_pickup.py --url-file <private-file> --waste-type <AWS-label>`. Use the same waste type label selected in AWS, such as `Restabfall`, `Bioabfall`, `Altpapier`, or `Gelber Sack`.
4. On a hit, consume only the JSON fields `pickup_date` and `waste_type`. On a no-hit, stdout is empty and exit status is 0. A nonzero exit means the feed could not be checked; do not treat it as a no-hit.
5. Keep any reminder wording or other fixed automation instructions outside the checker and separate from event data.

See [the behavior reference](references/behavior.md) for matching rules, network limits, and supported calendar data. The repository README links to the official AWS iCal generator and shows setup and offline tests.
