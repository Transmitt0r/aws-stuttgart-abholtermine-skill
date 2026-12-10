# Gelber Sack checks for OpenMausBot

This repository contains the `gelber-sack-pickup` Agent Skill. Its Python checker reads Stuttgart's AWS calendar endpoint and looks for a non-cancelled “Gelber Sack” event for tomorrow in `Europe/Berlin`. The automation adapter validates the check result and wakes the assistant only when a pickup is found.

## Requirements and installation

- Python 3.10 or newer
- A personal Stuttgart AWS calendar HTTPS URL, stored privately in a local file
- Network access to `service.stuttgart.de`

From a fresh clone, install the dependency in a virtual environment:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r gelber-sack-pickup/requirements.txt
```

Create a URL file outside the repository with restrictive permissions. Put only your own AWS calendar URL in it; do not commit or share the file.

```sh
umask 077
printf '%s\n' 'https://service.stuttgart.de/lhs-services/aws/REPLACE-WITH-YOUR-URL' > "$HOME/.config/gelber-sack/calendar-url.txt"
```

The placeholder is illustrative; obtain the actual URL from your local calendar service. The checker accepts only HTTPS URLs on `service.stuttgart.de` under `/lhs-services/aws/`, does not follow redirects, limits responses to 2 MiB, and uses a 15 second network timeout.

## OpenMausBot automation

Use the adapter as the automation's script:

```sh
.venv/bin/python gelber-sack-pickup/scripts/automation.py --url-file "$HOME/.config/gelber-sack/calendar-url.txt"
```

Schedule it daily at **18:00 Europe/Berlin** as an example. The adapter runs `check_pickup.py`, validates its JSON fields and tomorrow's date, then follows this contract:

- Pickup tomorrow: stdout contains one `send` object with the fixed reminder prompt. The assistant wakes only for this result.
- No pickup tomorrow: empty stdout, exit 0. Do not wake the assistant.
- Feed or parsing error: exit nonzero and write a short diagnostic to stderr. Do not send a reminder; surface the failed check for repair.

The fixed reminder text is `Morgen (<DD.MM.YYYY>) wird der Gelbe Sack abgeholt.` The scripts do not send notifications themselves.

## Offline check

The checked-in iCal fixture is synthetic. Run the three paths from the repository root without network access:

```sh
.venv/bin/python gelber-sack-pickup/scripts/automation.py --feed-file gelber-sack-pickup/fixtures/pickup.ics --date 2027-01-02
.venv/bin/python gelber-sack-pickup/scripts/automation.py --feed-file gelber-sack-pickup/fixtures/pickup.ics --date 2027-01-03
.venv/bin/python gelber-sack-pickup/scripts/automation.py --feed-file gelber-sack-pickup/fixtures/does-not-exist.ics --date 2027-01-02
```

Expected: hit emits the `send` object and exits 0; idle emits nothing and exits 0; error emits a diagnostic to stderr and exits 2.

## Privacy

Do not add real addresses, personal calendar URLs, tokens, private file paths, or production calendar exports to this repository. The URL file is excluded by `.gitignore`; keep it outside the repository. The fixture contains only a fabricated event.

See [`gelber-sack-pickup/SKILL.md`](gelber-sack-pickup/SKILL.md) for the reusable skill and its execution instructions.
