# Checker behavior

## Parameters and event matching

Pass the waste category with required `--waste-type`. The checker normalizes repeated whitespace and compares case-insensitively. A non-cancelled event matches when its summary is exactly the selected label or starts with it followed by a space, colon, hyphen, parenthesis, or en dash. For example, `Restabfall 120 L` matches `Restabfall`, while `Restabfall` does not match `Restabfalltonne`.

The official AWS form currently offers Restabfall, Bioabfall, Altpapier, and Gelber Sack. The checker accepts the requested label as a parameter rather than baking one category into the program. It returns the normalized selected label as `waste_type`.

Date-only iCalendar events use their stated date. Date-time values are converted to `Europe/Berlin`. The default target is tomorrow in that zone; `--date` overrides it for offline checks. The output includes only events matching the selected waste type and target date.

Recurring events (`RRULE`, `RDATE`, `EXDATE`, or `RECURRENCE-ID`) are rejected because their expanded instances are not calculated. Empty results are a normal no-match.

## Network and errors

The live checker accepts HTTPS URLs only on `service.stuttgart.de`, under `/lhs-services/aws/`. It does not follow redirects, requires `text/calendar`, uses a 15-second timeout, and reads no more than 2 MiB. The URL is read from a local file and is never echoed to stderr.

On a hit, stdout is one JSON object with exactly `pickup_date` and `waste_type`, followed by exit 0. On a no-hit, stdout is empty and exit 0. Invalid input, an unavailable feed, or unsupported iCalendar data writes a short diagnostic to stderr and exits nonzero. No prompt or notification is generated.

The offline `--feed-file` and `--date` options exercise the same parser without network access. Do not use production calendar exports as fixtures.
