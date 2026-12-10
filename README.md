# Gelber Sack checks for OpenMausBot

A small Python checker for the Stuttgart AWS calendar endpoint. It looks for a non-cancelled “Gelber Sack” event on tomorrow's date in `Europe/Berlin` and prints a machine-readable result only when there is a pickup.

## Requirements

- Python 3.10 or newer
- A personal Stuttgart AWS calendar HTTPS URL, stored privately in a local file

Install the dependency in a virtual environment:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

Create a URL file outside this repository with restrictive permissions. Put only your own AWS calendar URL in it; do not commit or share the file.

```sh
umask 077
printf '%s\n' 'https://service.stuttgart.de/lhs-services/aws/REPLACE-WITH-YOUR-URL' > "$HOME/.config/gelber-sack/calendar-url.txt"
```

The placeholder above is illustrative. Obtain the actual URL from your local calendar service. The checker accepts only HTTPS URLs on `service.stuttgart.de` under `/lhs-services/aws/`, does not follow redirects, limits responses to 2 MiB, and uses a 15 second network timeout.

## OpenMausBot setup

Use the adapter as the automation's script:

```sh
/absolute/path/to/.venv/bin/python /absolute/path/to/automation.py --url-file "$HOME/.config/gelber-sack/calendar-url.txt"
```

Schedule it daily at **18:00 Europe/Berlin** as an example. The process contract is:

- The adapter runs `check_pickup.py` and validates its JSON fields and tomorrow's date.
- Pickup tomorrow: stdout contains a single `{"send":{"prompt":"..."}}` object with the fixed reminder prompt. The assistant wakes only for this result.
- No pickup tomorrow: empty stdout, exit 0. Do not wake the assistant.
- Feed or parsing error: exit nonzero and write a short diagnostic to stderr. Do not send a reminder; surface the failed check for repair.

For a hit, use the fixed reminder text `Morgen (<DD.MM.YYYY>) wird der Gelbe Sack abgeholt.` The script does not send notifications itself.

## Offline check

The checked-in fixture is synthetic. Run the three paths without network access:

```sh
python automation.py --feed-file fixtures/pickup.ics --date 2027-01-02
python automation.py --feed-file fixtures/pickup.ics --date 2027-01-03
python automation.py --feed-file fixtures/does-not-exist.ics --date 2027-01-02
```

Expected: hit emits the `send` object and exits 0; idle emits nothing and exits 0; error emits a diagnostic to stderr and exits 2.

## Privacy

Do not add real addresses, personal calendar URLs, tokens, private file paths, or production calendar exports to this repository. The URL file is excluded by `.gitignore`; keep it outside the repository and out of backups or support bundles you share. The fixture contains only a fabricated event.
