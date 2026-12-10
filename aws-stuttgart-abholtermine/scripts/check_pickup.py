#!/usr/bin/env python3
"""Print structured facts for a selected Stuttgart waste collection, if one is due tomorrow."""

import argparse
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

from icalendar import Calendar

BERLIN = ZoneInfo("Europe/Berlin")
ALLOWED_HOST = "service.stuttgart.de"
ALLOWED_PATH = "/lhs-services/aws/"
MAX_BYTES = 2 * 1024 * 1024


class CheckError(Exception):
    """An invalid input or unavailable calendar prevents a reliable check."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_feed(url_file: Path | None, feed_file: Path | None) -> bytes:
    if feed_file is not None:
        try:
            payload = feed_file.read_bytes()
        except OSError:
            raise CheckError("iCal-Datei konnte nicht gelesen werden") from None
    else:
        try:
            url = url_file.read_text(encoding="utf-8").strip()
            address = urlsplit(url)
            if (address.scheme != "https" or address.hostname != ALLOWED_HOST
                    or address.port not in (None, 443)
                    or not address.path.startswith(ALLOWED_PATH)
                    or address.username is not None or address.password is not None
                    or any(char.isspace() for char in url)):
                raise ValueError
        except (OSError, ValueError):
            raise CheckError("URL-Datei nicht lesbar oder keine erlaubte AWS-HTTPS-Adresse") from None
        try:
            request = Request(url, headers={"Accept": "text/calendar"})
            with build_opener(NoRedirect()).open(request, timeout=15) as response:
                if response.status != 200:
                    raise CheckError(f"Unerwarteter HTTP-Status {response.status}")
                if response.headers.get_content_type() != "text/calendar":
                    raise CheckError("AWS lieferte keinen iCal-Medientyp")
                payload = response.read(MAX_BYTES + 1)
        except HTTPError as exc:
            raise CheckError(f"AWS lieferte HTTP {exc.code}") from None
        except (OSError, URLError, ValueError):
            raise CheckError("AWS-Feed konnte nicht abgerufen werden") from None
    if len(payload) > MAX_BYTES:
        raise CheckError("iCal-Feed überschreitet das Größenlimit")
    return payload


def summary_matches(summary: str, waste_type: str) -> bool:
    normalized_summary = " ".join(summary.split())
    normalized_type = " ".join(waste_type.split())
    if normalized_summary[:len(normalized_type)].casefold() != normalized_type.casefold():
        return False
    return (len(normalized_summary) == len(normalized_type)
            or normalized_summary[len(normalized_type)] in " \t:-(–")


def pickup_dates(payload: bytes, waste_type: str) -> set[date]:
    try:
        calendar = Calendar.from_ical(payload)
        if calendar.name != "VCALENDAR" or calendar.get("VERSION") != "2.0":
            raise ValueError
        if any(component.errors for component in calendar.walk()):
            raise ValueError
        dates: set[date] = set()
        for event in calendar.walk("VEVENT"):
            if any(key in event for key in ("RRULE", "RDATE", "EXDATE", "RECURRENCE-ID")):
                raise ValueError
            summary = event.get("SUMMARY")
            if not isinstance(summary, str) or not summary.strip():
                raise ValueError
            start = event.decoded("DTSTART")
            if isinstance(start, datetime):
                start = (start.astimezone(BERLIN) if start.tzinfo else start).date()
            if not isinstance(start, date):
                raise ValueError
            if summary_matches(summary, waste_type) and str(event.get("STATUS", "")).upper() != "CANCELLED":
                dates.add(start)
    except (KeyError, ValueError, TypeError, AttributeError, OverflowError):
        raise CheckError("Ungültiges oder nicht unterstütztes AWS-iCal-Format") from None
    return dates


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--url-file", type=Path, help="Lokale Datei mit der AWS-iCal-URL")
    source.add_argument("--feed-file", type=Path, help="Lokale iCal-Datei (offline-Prüfung)")
    parser.add_argument("--waste-type", required=True, help="Abfallart wie im AWS-Abfallkalender, z. B. Restabfall oder Bioabfall")
    parser.add_argument("--date", type=date.fromisoformat, help="Prüfdatum (Standard: morgen in Europe/Berlin)")
    args = parser.parse_args()
    waste_type = " ".join(args.waste_type.split())
    if (not waste_type or len(waste_type) > 80
            or any(ord(char) < 32 or ord(char) == 127 for char in args.waste_type)):
        parser.error("--waste-type must be 1-80 printable characters")
    target = args.date or (datetime.now(BERLIN).date() + timedelta(days=1))
    try:
        matching = target in pickup_dates(read_feed(args.url_file, args.feed_file), waste_type)
    except CheckError as exc:
        print(f"AWS-Abholtermine: {exc}", file=sys.stderr)
        return 2
    if matching:
        print(json.dumps({"pickup_date": target.isoformat(), "waste_type": waste_type}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
