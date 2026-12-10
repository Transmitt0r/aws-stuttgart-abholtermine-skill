#!/usr/bin/env python3
"""Validate the checker result and emit an OpenMausBot wake-up only on a hit."""

import argparse
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import subprocess
import sys
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--url-file", type=Path)
    source.add_argument("--feed-file", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--date", type=date.fromisoformat, help=argparse.SUPPRESS)
    args = parser.parse_args()
    target = args.date or (datetime.now(BERLIN).date() + timedelta(days=1))
    source_option = "--url-file" if args.url_file else "--feed-file"
    source_path = args.url_file or args.feed_file
    command = [sys.executable, str(Path(__file__).with_name("check_pickup.py")), source_option, str(source_path)]
    if args.date:
        command.extend(("--date", args.date.isoformat()))
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        diagnostic = result.stderr.strip() or "Checker fehlgeschlagen"
        print(diagnostic, file=sys.stderr)
        return result.returncode or 2
    if not result.stdout:
        return 0
    try:
        payload = json.loads(result.stdout)
        if (not isinstance(payload, dict) or set(payload) != {"pickup_date", "waste_type"}
                or payload["pickup_date"] != target.isoformat()
                or payload["waste_type"] != "Gelber Sack"):
            raise ValueError
    except (json.JSONDecodeError, ValueError, TypeError):
        print("Gelber Sack: Checker lieferte ein ungültiges Ergebnis", file=sys.stderr)
        return 2
    prompt = f"Erstelle die kurze Erinnerung: Morgen ({target:%d.%m.%Y}) wird der Gelbe Sack abgeholt."
    print(json.dumps({"send": {"prompt": prompt}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
