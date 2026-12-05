#!/usr/bin/env python3
"""
Fetch one or more published iCloud (or any .ics) calendars and write events.json
for the home display page.

Reads calendars from the ICS_URLS environment variable, one per line:

    https://p00-caldav.icloud.com/published/2/XXXX
    Family | #ff9f43 | webcal://p00-caldav.icloud.com/published/2/XXXX
    Work | webcal://p00-caldav.icloud.com/published/2/YYYY

Each line is either just a URL, "Name | URL", or "Name | #color | URL".
Lines starting with # are ignored.

Other settings (all optional):
    CAL_TZ    time zone for floating/all-day times (default America/New_York)
    CAL_DAYS  how many days ahead to include (default 14)

Prints JSON to stdout. Exits non-zero if any calendar fails, so a bad fetch
never overwrites the last good copy on the live site.
"""
import json
import os
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import icalendar
import recurring_ical_events
import requests

TZ = ZoneInfo(os.environ.get("CAL_TZ") or "America/New_York")
DAYS = int(os.environ.get("CAL_DAYS") or 14)
PALETTE = ["#ff9f43", "#6cb6ff", "#5ee0a0", "#ff6b9a", "#c49bff", "#ffd84d", "#4fd1c5"]


def log(*a):
    print(*a, file=sys.stderr)


def parse_sources(raw):
    out = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        url = parts[-1]
        name = parts[0] if len(parts) >= 2 else None
        color = parts[1] if len(parts) >= 3 else PALETTE[len(out) % len(PALETTE)]
        if url.startswith("webcal://"):
            url = "https://" + url[len("webcal://"):]
        out.append({"name": name, "color": color, "url": url})
    return out


def is_date_only(v):
    return isinstance(v, date) and not isinstance(v, datetime)


def to_local(v):
    if v.tzinfo is None:
        return v.replace(tzinfo=TZ)
    return v.astimezone(TZ)


def load_ics(url):
    if url.startswith("file://") or url.startswith("/"):
        with open(url.replace("file://", ""), "rb") as f:
            return f.read()
    r = requests.get(url, timeout=30, headers={"User-Agent": "home-display/1.0"})
    r.raise_for_status()
    return r.content


def events_for(src, win_start, win_end, now):
    cal = icalendar.Calendar.from_ical(load_ics(src["url"]))
    name = src["name"] or str(cal.get("X-WR-CALNAME") or "Calendar")
    out = []
    # Look back a day so multi-day / overnight events already in progress are caught.
    for ev in recurring_ical_events.of(cal).between(win_start - timedelta(days=1), win_end):
        if str(ev.get("STATUS", "")).upper() == "CANCELLED":
            continue
        start = ev["DTSTART"].dt
        if ev.get("DTEND") is not None:
            end = ev["DTEND"].dt
        elif ev.get("DURATION") is not None:
            end = start + ev["DURATION"].dt
        else:
            end = start + timedelta(days=1) if is_date_only(start) else start

        all_day = is_date_only(start)
        if all_day:
            if is_date_only(end) is False:
                end = end.date()
            if end <= start:
                end = start + timedelta(days=1)
            if end <= now.date():
                continue
            s, e = start.isoformat(), end.isoformat()
        else:
            start, end = to_local(start), to_local(end)
            if end <= now - timedelta(hours=1):
                continue
            s, e = start.isoformat(), end.isoformat()

        loc = str(ev.get("LOCATION") or "").strip()
        out.append({
            "title": str(ev.get("SUMMARY") or "(No title)").strip(),
            "start": s,
            "end": e,
            "allDay": all_day,
            "location": loc.splitlines()[0] if loc else "",
            "calendar": name,
            "color": src["color"],
        })
    log(f"  {name}: {len(out)} events")
    return out


def main():
    sources = parse_sources(os.environ.get("ICS_URLS", ""))
    now = datetime.now(TZ)
    result = {"generated": now.isoformat(timespec="seconds"), "tz": str(TZ), "configured": bool(sources), "events": []}
    if not sources:
        log("ICS_URLS is empty — publishing an empty file; the page will show demo events.")
        print(json.dumps(result, indent=1))
        return

    win_start = datetime(now.year, now.month, now.day, tzinfo=TZ)
    win_end = win_start + timedelta(days=DAYS)
    failed = False
    for src in sources:
        try:
            result["events"].extend(events_for(src, win_start, win_end, now))
        except Exception as e:  # noqa: BLE001
            failed = True
            log(f"  FAILED {src['name'] or src['url'][:60]}: {e}")

    result["events"].sort(key=lambda x: (x["start"][:10], not x["allDay"], x["start"]))
    print(json.dumps(result, indent=1, ensure_ascii=False))
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
