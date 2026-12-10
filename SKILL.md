---
name: gelber-sack-pickup
description: Check the configured yellow-bag iCal feed and return a reminder result only when collection is tomorrow.
---

# Gelber Sack pickup check

Run `python3 automation.py --url-file /absolute/path/to/calendar-url.txt`.

- The URL file is local and must contain one HTTPS AWS calendar URL for `service.stuttgart.de` under `/lhs-services/aws/`.
- A pickup is a non-cancelled event whose summary begins with “Gelber Sack”.
- The adapter validates that the checker returned exactly `pickup_date` (ISO date) and `waste_type` (`Gelber Sack`) for tomorrow.
- On a hit, the adapter prints one `send` object containing the fixed reminder prompt.
- On no hit, stdout is empty and the process exits 0. Do nothing on this result.
- A nonzero exit means the feed or data could not be checked. Report the error; do not send a pickup reminder.
- For a hit, use the fixed reminder text: `Morgen (<DD.MM.YYYY>) wird der Gelbe Sack abgeholt.`
- Schedule the check for 18:00 in `Europe/Berlin`, or at a time that suits the household.

Keep the URL file outside the repository. Never paste the calendar URL into logs, prompts, issues, or commits.
