"""
Developed by ALIREZA AMIRI
Website: https://atlasnova.fr
Project: J.A.R.V.I.S
"""
from __future__ import annotations
import datetime as dt, json, re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REMINDERS_FILE = BASE_DIR / "memory" / "reminders.json"
TR_WEEKDAYS = ["Pazartesi", "Sali", "Carsamba", "Persembe", "Cuma", "Cumartesi", "Pazar"]
TR_MONTHS = ["", "Ocak", "Subat", "Mart", "Nisan", "Mayis", "Haziran", "Temmuz", "Agustos", "Eylul", "Ekim", "Kasim", "Aralik"]


def _load_reminders() -> list[dict]:
    try:
        if REMINDERS_FILE.exists():
            return json.loads(REMINDERS_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return []


def _save_reminders(reminders: list[dict]):
    REMINDERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    REMINDERS_FILE.write_text(
        json.dumps(reminders, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def _day_label(when: dt.datetime, now: dt.datetime) -> str:
    today = now.date()
    target = when.date()
    if target == today:
        return "bugun"
    if target == today + dt.timedelta(days=1):
        return "yarin"
    return f"{when.day} {TR_MONTHS[when.month]} {TR_WEEKDAYS[when.weekday()]}"


def _format_due(item: dict, now: dt.datetime) -> str:
    if item.get("due_ts", 0) <= 0:
        return "zaman atanmamis"
    due = dt.datetime.fromtimestamp(item["due_ts"])
    if item.get("all_day"):
        return f"{_day_label(due, now)} tum gun"
    return f"{_day_label(due, now)} {due.strftime('%H:%M')}"


def _format_reminder_line(item: dict, now: dt.datetime) -> str:
    parts = [f"{_format_due(item, now)} - {item['title']}"]
    if item.get("list_name"):
        parts.append(f"[{item['list_name']}]")
    if item.get("priority") == 1:
        parts.append("(yuksek oncelik)")
    return " ".join(parts)


def _normalize_query(query: str) -> tuple[str, int]:
    q = (query or "").strip().lower()
    if any(t in q for t in ("bugun", "today")):
        return "today", 8
    if any(t in q for t in ("geciken", "gecmis", "overdue")):
        return "overdue", 8
    if any(t in q for t in ("siradaki", "sıradaki", "next")):
        return "next", 1
    if any(t in q for t in ("hepsi", "tum", "tüm", "all", "listele")):
        return "all", 10
    return "upcoming", 8


def _normalize_due_iso(due_iso: str) -> tuple[str, bool]:
    raw = (due_iso or "").strip()
    if not raw:
        return "", False
    candidates = (
        ("%Y-%m-%dT%H:%M:%S", False), ("%Y-%m-%dT%H:%M", False),
        ("%Y-%m-%d %H:%M:%S", False), ("%Y-%m-%d %H:%M", False),
        ("%d.%m.%Y %H:%M", False), ("%Y-%m-%d", True), ("%d.%m.%Y", True),
    )
    if raw.endswith("Z"):
        try:
            parsed = dt.datetime.fromisoformat(raw.replace("Z", "+00:00"))
            return parsed.isoformat(), False
        except ValueError:
            pass
    if re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", raw):
        try:
            parsed = dt.datetime.fromisoformat(raw)
            return parsed.isoformat(timespec="minutes"), False
        except ValueError:
            pass
    for fmt, is_all_day in candidates:
        try:
            parsed = dt.datetime.strptime(raw, fmt)
            if is_all_day:
                return parsed.date().isoformat(), True
            return parsed.isoformat(timespec="minutes"), False
        except ValueError:
            continue
    raise ValueError("Animsatici tarihi gecersiz. 'YYYY-MM-DD' veya 'YYYY-MM-DDTHH:MM' kullan.")


def get_reminders(query: str = "upcoming", limit: int = 8, list_name: str = "") -> str:
    mode, default_limit = _normalize_query(query)
    limit = max(1, min(20, int(limit or default_limit)))
    all_reminders = _load_reminders()
    now = dt.datetime.now()
    now_ts = int(now.timestamp())

    # Filtrele
    if list_name and list_name.strip():
        ln = list_name.strip().lower()
        all_reminders = [r for r in all_reminders if r.get("list_name", "").lower() == ln]

    # Tamamlanmamışları al
    open_reminders = [r for r in all_reminders if not r.get("completed", False)]

    if mode == "today":
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + dt.timedelta(days=1)
        filtered = [r for r in open_reminders if today_start.timestamp() <= r.get("due_ts", 0) < today_end.timestamp()]
    elif mode == "overdue":
        filtered = [r for r in open_reminders if 0 < r.get("due_ts", 0) < now_ts]
    elif mode == "next":
        upcoming = [r for r in open_reminders if r.get("due_ts", 0) >= now_ts]
        upcoming.sort(key=lambda x: x.get("due_ts", 0))
        if upcoming:
            return f"Siradaki animsatici: {_format_reminder_line(upcoming[0], now)}."
        return "Siradaki animsaticiyi bulamadim."
    elif mode == "all":
        filtered = open_reminders
    else:  # upcoming
        filtered = [r for r in open_reminders if r.get("due_ts", 0) >= now_ts]

    filtered.sort(key=lambda x: (x.get("due_ts", 0) <= 0, x.get("due_ts", 0), x.get("title", "").lower()))

    if not filtered:
        messages = {"today": "Bugun icin animsatici gorunmuyor.", "overdue": "Geciken animsatici gorunmuyor.",
                    "all": "Kayitli acik animsatici gorunmuyor."}
        return messages.get(mode, "Yaklasan animsatici gorunmuyor.")

    selected = filtered[:limit]
    headers = {"today": f"Bugun icin {len(selected)} animsatici buldum:",
               "overdue": f"Gecikmis {len(selected)} animsatici buldum:",
               "all": f"Acik {len(selected)} animsatici buldum:"}
    header = headers.get(mode, f"Yaklasan {len(selected)} animsatici buldum:")
    lines = [header]
    for item in selected:
        lines.append(f"- {_format_reminder_line(item, now)}")
    return "\n".join(lines)


def add_reminder(title: str, due_iso: str = "", notes: str = "", list_name: str = "",
                 priority: str = "", all_day: bool = False) -> str:
    if not title or not title.strip():
        return "Animsatici basligi bos olamaz."
    normalized_due = ""
    normalized_all_day = bool(all_day)
    due_ts = 0
    if due_iso and due_iso.strip():
        try:
            normalized_due, inferred_all_day = _normalize_due_iso(due_iso)
        except ValueError as exc:
            return str(exc)
        normalized_all_day = normalized_all_day or inferred_all_day
        parsed = dt.datetime.fromisoformat(normalized_due) if "T" in normalized_due else dt.datetime.strptime(normalized_due, "%Y-%m-%d")
        due_ts = int(parsed.timestamp())

    priority_val = 0
    if priority:
        p = priority.strip().lower()
        if p == "high":
            priority_val = 1
        elif p == "medium":
            priority_val = 5
        elif p == "low":
            priority_val = 9

    reminder = {
        "title": title.strip(), "due_ts": due_ts, "notes": (notes or "").strip(),
        "list_name": (list_name or "").strip(), "priority": priority_val,
        "all_day": normalized_all_day, "completed": False,
    }
    reminders = _load_reminders()
    reminders.append(reminder)
    _save_reminders(reminders)
    now = dt.datetime.now()
    when = _format_due(reminder, now)
    list_suffix = f" [{reminder['list_name']}]" if reminder["list_name"] else ""
    return f"Animsatici eklendi: {when} - {reminder['title']}{list_suffix}"
