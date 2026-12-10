# AWS Stuttgart Abholtermine

A portable Agent Skill and Python checker for address-based iCalendar feeds from Abfallwirtschaft Stuttgart (AWS). Choose an AWS waste type as a parameter. The checker returns structured pickup facts only; it has no reminder or OpenMausBot dependency.

## Get a private AWS iCal feed

Use the [official AWS Stuttgart Abfallkalender](https://service.stuttgart.de/lhs-services/aws/jahreskalender) to enter the collection address, select one or more waste types, and create the iCal link. I verified that the page offers an **iCal-Link erstellen** action and currently lists Restabfall, Bioabfall, Altpapier, and Gelber Sack.

The iCal link is address-specific. Keep it private and store it in a local file outside this repository:

```sh
umask 077
mkdir -p "$HOME/.config/aws-stuttgart-abholtermine"
printf '%s\n' 'PASTE_YOUR_PRIVATE_ICAL_LINK_HERE' > "$HOME/.config/aws-stuttgart-abholtermine/feed-url.txt"
```

The placeholder above is not a real feed. Never commit or share the generated link, address, or a downloaded production calendar.

## Requirements and installation

- Python 3.10 or newer
- The `icalendar` package
- Network access to `service.stuttgart.de` for live checks

From a fresh clone, install in a virtual environment:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r aws-stuttgart-abholtermine/requirements.txt
```

## Check an AWS waste type

Pass the waste type label shown by AWS with `--waste-type`. Matching is case-insensitive and uses the start of an event summary, so a summary such as `Restabfall 120 L` matches `Restabfall`. The names currently shown by the official form include `Restabfall`, `Bioabfall`, `Altpapier`, and `Gelber Sack`.

From the repository root:

```sh
.venv/bin/python aws-stuttgart-abholtermine/scripts/check_pickup.py \
  --url-file "$HOME/.config/aws-stuttgart-abholtermine/feed-url.txt" \
  --waste-type "Restabfall"
```

For `Bioabfall`, pass `--waste-type "Bioabfall"`. The check date defaults to tomorrow in `Europe/Berlin`; `--date YYYY-MM-DD` is available for offline verification.

## Output contract

- A pickup tomorrow prints exactly one JSON object with `pickup_date` (ISO date) and `waste_type` (the selected AWS label), then exits 0.
- No matching pickup prints nothing and exits 0.
- Invalid input, an unavailable feed, or unsupported iCalendar data writes a short error to stderr and exits nonzero.

The checker does not construct a natural-language prompt, reminder, or notification. A consuming automation can decide how to use the two structured fields and must keep any fixed instructions separate from event data.

## Offline tests

The fixture contains synthetic Restabfall, Bioabfall, and Gelber Sack events; it contains no address or production feed. Install the dependency as above, then run:

```sh
.venv/bin/python -m unittest discover -s tests -v
```

The tests cover hits for Restabfall and Bioabfall, a successful no-match, an unreadable-feed error, and the JSON-only field contract.

## Privacy and feed handling

The live checker accepts HTTPS feeds on `service.stuttgart.de` under `/lhs-services/aws/`, does not follow redirects, requires `text/calendar`, limits responses to 2 MiB, and uses a 15-second timeout. The feed URL is read from the private file and is never echoed to output.

The skill is in [`aws-stuttgart-abholtermine/`](aws-stuttgart-abholtermine/), with instructions in [`SKILL.md`](aws-stuttgart-abholtermine/SKILL.md), Python under `scripts/`, synthetic data under `fixtures/`, and technical details in `references/`.
