# Checker behavior

## Matching an event

The checker reads iCalendar 2.0 data and treats a non-cancelled event as a pickup when its summary begins with `Gelber Sack`, case-insensitively. Date-time values are converted to `Europe/Berlin`; date-only values are used as supplied. The check target defaults to tomorrow in that zone.

Recurring events (`RRULE`, `RDATE`, `EXDATE`, or `RECURRENCE-ID`) are rejected because their expanded instances are not calculated. An empty set of pickup events is a normal no-match result.

## Network and errors

The live checker accepts HTTPS URLs only on `service.stuttgart.de`, under `/lhs-services/aws/`. It does not follow redirects, requires `text/calendar`, uses a 15-second timeout, and reads no more than 2 MiB. The URL is read from a local file and is never echoed to stderr.

The checker exits 0 with one JSON object on a match, or exits 0 with empty stdout on a no-match. It emits only the structured facts `pickup_date` and `waste_type`; reminder wording does not belong in Python. Errors are nonzero and go to stderr; they must never produce a reminder.

The OpenMausBot routine script checks shell success, keeps a successful empty result quiet, and validates the JSON shape, event type, ISO date, and expected Berlin-tomorrow date. It sends only those validated facts as the dynamic prompt. The fixed reminder wording belongs in the routine's separate Instructions field.

The offline `--feed-file` and `--date` arguments exist to exercise behavior without contacting the live service. They are intended for tests, not the scheduled production check.
