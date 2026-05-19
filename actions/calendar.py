"""
Developed by ALIREZA AMIRI
Website: https://atlasnova.fr
Project: J.A.R.V.I.S
"""
from __future__ import annotations
import datetime as dt, json, re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CALENDAR_FILE = BASE_DIR / "memory" / "calendar.json"
TR_WEEKDAYS = ["Pazartesi", "Sali", "Carsamba", "Persembe", "Cuma", "Cumartesi", "Pazar"]
TR_MONTHS = ["", "Ocak", "Subat", "Mart", "Nisan", "Mayis", "Haziran", "Temmuz", "Agustos", "Eylul", "Ekim", "Kasim", "Aralik"]

def _load_events() -> list[dict]:
    try:
        if CALENDAR_FILE.exists():
            return json.loads(CALENDAR_FILE.read_text(encoding="utf-8"))
    except Exception: pass
    return []

def _save_events(events: list[dict]):
    CALENDAR_FILE.parent.mkdir(parents=True, exist_ok=True)
    CALENDAR_FILE.write_text(json.dumps(events, indent=2, ensure_ascii=False), encoding="utf-8")

def _parse_iso(raw: str) -> dt.datetime | None:
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try: return dt.datetime.strptime(raw.strip(), fmt)
        except ValueError: continue
    try: return dt.datetime.fromisoformat(raw.replace("Z", "+00:00").replace("+00:00", ""))
    except Exception: pass
    return None

def _day_label(when: dt.datetime, now: dt.datetime) -> str:
    today = now.date(); target = when.date()
    if target == today: return "bugun"
    if target == today + dt.timedelta(days=1): return "yarin"
    return f"{when.day} {TR_MONTHS[when.month]} {TR_WEEKDAYS[when.weekday()]}"

def _format_event_line(event: dict, now: dt.datetime) -> str:
    start = dt.datetime.fromtimestamp(event["start_ts"])
    end = dt.datetime.fromtimestamp(event["end_ts"])
    prefix = _day_label(start, now)
    time_str = f"{prefix} tum gun" if event.get("all_day") else f"{prefix} {start.strftime('%H:%M')}-{end.strftime('%H:%M')}"
    pieces = [f"{time_str} - {event['title']}"]
    if event.get("calendar"): pieces.append(f"[{event['calendar']}]")
    if event.get("location"): pieces.append(f"@ {event['location']}")
    return " ".join(pieces)

def get_calendar_events(query: str = "today", limit: int = 6) -> str:
    events = _load_events()
    now = dt.datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    q = (query or "today").strip().lower()
    if "yarin" in q or "tomorrow" in q:
        s = today_start + dt.timedelta(days=1); e = s + dt.timedelta(days=1)
        header, empty = "Yarin icin {c} etkinlik buldum:", "Yarin takviminde etkinlik gorunmuyor."
    elif "hafta" in q or "week" in q:
        s = today_start; e = s + dt.timedelta(days=7)
        header, empty = "Onumuzdeki 7 gun icin {c} etkinlik buldum:", "Onumuzdeki 7 gunde etkinlik gorunmuyor."
    elif "siradaki" in q or "next" in q:
        upcoming = [ev for ev in events if ev.get("end_ts", 0) >= int(now.timestamp())]
        upcoming.sort(key=lambda x: x.get("start_ts", 0))
        if upcoming: return f"Siradaki etkinlik: {_format_event_line(upcoming[0], now)}."
        return "Siradaki takvim etkinligini bulamadim."
    else:
        s = today_start; e = s + dt.timedelta(days=1)
        header, empty = "Bugun icin {c} etkinlik buldum:", "Bugun takviminde etkinlik gorunmuyor."
    filtered = [ev for ev in events if ev.get("start_ts", 0) >= int(s.timestamp()) and ev.get("start_ts", 0) < int(e.timestamp())]
    filtered.sort(key=lambda x: x.get("start_ts", 0))
    if not filtered: return empty
    selected = filtered[:max(1, min(60, limit))]
    lines = [header.format(c=len(selected))]
    for ev in selected: lines.append(f"- {_format_event_line(ev, now)}")
    return "\n".join(lines)

def add_calendar_event(title: str, start_iso: str, end_iso: str = "", notes: str = "", location: str = "", calendar_name: str = "", all_day: bool = False) -> str:
    if not title or not title.strip(): return "Takvime eklemek icin etkinlik basligi gerekli."
    if not start_iso or not start_iso.strip(): return "Takvime eklemek icin baslangic tarihi gerekli."
    start = _parse_iso(start_iso)
    if not start: return "Baslangic tarihi gecersiz formatta."
    end = _parse_iso(end_iso) if end_iso and end_iso.strip() else start + dt.timedelta(hours=1)
    event = {"title": title.strip(), "start_ts": int(start.timestamp()), "end_ts": int(end.timestamp()), "calendar": (calendar_name or "").strip(), "location": (location or "").strip(), "notes": (notes or "").strip(), "all_day": bool(all_day)}
    events = _load_events(); events.append(event); _save_events(events)
    now = dt.datetime.now()
    return f"Takvime eklendi: {_format_event_line(event, now)}."

def delete_calendar_event(title: str, start_iso: str = "", calendar_name: str = "", delete_all_matches: bool = False) -> str:
    if not title or not title.strip(): return "Takvimden silmek icin etkinlik basligi gerekli."
    events = _load_events(); t = title.strip().lower(); found = []
    for i, ev in enumerate(events):
        if ev.get("title", "").strip().lower() == t: found.append(i)
    if not found: return f"'{title.strip()}' adında takvim etkinliği bulunamadı."
    if start_iso and start_iso.strip():
        s = _parse_iso(start_iso)
        if s: found = [i for i in found if events[i].get("start_ts", 0) == int(s.timestamp())]
    if not found: return f"'{title.strip()}' için eşleşen takvim etkinliği bulunamadı."
    removed = events[found[0]]
    if delete_all_matches:
        for i in sorted(found, reverse=True): events.pop(i)
    else:
        events.pop(found[0])
    _save_events(events)
    now = dt.datetime.now()
    return f"Takvimden silindi: {_format_event_line(removed, now)}."
