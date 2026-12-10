#!/usr/bin/env python3
"""Print one JSON pickup result for tomorrow, or nothing when there is no pickup."""

import argparse
from datetime import date, datetime, timedelta
import json
from pathlib import Path
import re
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
YELLOW_BAG = re.compile(r"gelber sack\b", re.IGNORECASE)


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


def pickup_dates(payload: bytes) -> set[date]:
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
            if YELLOW_BAG.match(" ".join(summary.split())) and str(event.get("STATUS", "")).upper() != "CANCELLED":
                dates.add(start)
    except (KeyError, ValueError, TypeError, AttributeError, OverflowError):
        raise CheckError("Ungültiges oder nicht unterstütztes AWS-iCal-Format") from None
    return dates


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--url-file", type=Path, help="Lokale Datei mit der AWS-iCal-URL")
    source.add_argument("--feed-file", type=Path, help="Lokale iCal-Datei (offline-Prüfung)")
    parser.add_argument("--date", type=date.fromisoformat, help="Prüfdatum (Standard: morgen in Europe/Berlin)")
    args = parser.parse_args()
    target = args.date or (datetime.now(BERLIN).date() + timedelta(days=1))
    try:
        matching = target in pickup_dates(read_feed(args.url_file, args.feed_file))
    except CheckError as exc:
        print(f"Gelber Sack: {exc}", file=sys.stderr)
        return 2
    if matching:
        print(json.dumps({"pickup_date": target.isoformat(), "waste_type": "Gelber Sack"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
