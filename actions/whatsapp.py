"""
Developed by ALIREZA AMIRI
Website: https://atlasnova.fr
Project: J.A.R.V.I.S
"""

# Created by alireza amiri @aliqw57_

from __future__ import annotations
import json, re, unicodedata, urllib.parse, webbrowser
from pathlib import Path
from memory.memory_manager import load_memory, update_memory

BASE_DIR = Path(__file__).resolve().parent.parent
PHONEBOOK_FILE = BASE_DIR / "memory" / "phone_book.json"

def _normalize_phone(phone_number: str) -> str:
    digits = re.sub(r"\D+", "", phone_number or "")
    if len(digits) == 11 and digits.startswith("0"):
        digits = "90" + digits[1:]
    elif len(digits) == 10:
        digits = "90" + digits
    if len(digits) < 8 or len(digits) > 15:
        raise ValueError("Phone number must be in international format. E.g.: +905551112233")
    return digits

def _normalize_lookup(text: str) -> str:
    text = (text or "").strip().casefold()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("ı", "i")
    return re.sub(r"\s+", " ", text)

def _contact_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", _normalize_lookup(name)).strip("_") or "contact"

def _load_contacts() -> dict:
    memory = load_memory()
    contacts = memory.get("whatsapp_contacts", {})
    return contacts if isinstance(contacts, dict) else {}

def _load_phone_book() -> dict:
    try:
        if PHONEBOOK_FILE.exists():
            return json.loads(PHONEBOOK_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}

def _save_phone_book(phone_book: dict):
    PHONEBOOK_FILE.parent.mkdir(parents=True, exist_ok=True)
    PHONEBOOK_FILE.write_text(json.dumps(phone_book, indent=2, ensure_ascii=False), encoding="utf-8")

def _contact_candidates() -> list[dict]:
    candidates = []
    for source_name, source in (("whatsapp", _load_contacts()), ("phone_book", _load_phone_book())):
        if not isinstance(source, dict): continue
        for key, entry in source.items():
            if not isinstance(entry, dict): continue
            item = dict(entry)
            item.setdefault("display_name", key)
            item["_source"] = source_name
            item["_key"] = key
            candidates.append(item)
    return candidates

def _match_score(needle: str, candidate: str) -> int:
    c = _normalize_lookup(candidate)
    if not c: return 0
    if c == needle: return 300
    if c.startswith(needle) or needle.startswith(c): return 220
    if needle in c: return 160
    parts = needle.split()
    if parts and all(p in c for p in parts): return 120
    return 0

def _find_contact(recipient_name: str) -> dict | None:
    needle = _normalize_lookup(recipient_name)
    if not needle: return None
    best_match, best_score = None, 0
    for entry in _contact_candidates():
        names = [entry.get("display_name", ""), entry.get("_key", "")]
        aliases = entry.get("aliases", [])
        if isinstance(aliases, list): names.extend(str(a) for a in aliases)
        elif aliases: names.append(str(aliases))
        for name in names:
            score = _match_score(needle, name)
            if score > best_score:
                best_score = score
                best_match = entry
    return best_match

def save_whatsapp_contact(display_name: str, phone_number: str, aliases: str = "") -> str:
    if not display_name or not display_name.strip():
        return "Contact name cannot be empty."
    try:
        normalized_phone = _normalize_phone(phone_number)
    except ValueError as exc:
        return str(exc)
    alias_list = [p.strip() for p in aliases.split(",") if p.strip()] if aliases and aliases.strip() else []
    key = _contact_key(display_name)
    update_memory({"whatsapp_contacts": {key: {"value": f"+{normalized_phone}", "display_name": display_name.strip(), "aliases": alias_list}}})
    if alias_list:
        return f"{display_name.strip()} saved to WhatsApp contacts. Aliases: {', '.join(alias_list)}"
    return f"{display_name.strip()} saved to WhatsApp contacts."

def import_phone_book_from_vcf(vcf_path: str) -> str:
    source = Path(vcf_path).expanduser()
    if not source.exists(): return f"Phone book file not found: {source}"
    try:
        text = source.read_text(encoding="utf-8", errors="ignore")
    except Exception as exc:
        return f"Phone book file could not be read: {exc}"
    entries, current_lines, imported, skipped = {}, [], 0, 0
    def _flush(lines):
        nonlocal imported, skipped
        if not lines: return
        dn, aliases, nums = "", [], []
        for l in lines:
            u = l.upper()
            if u.startswith("FN:"): dn = l.split(":", 1)[1].strip()
            elif u.startswith("N:") and not dn:
                ps = [p.strip() for p in l.split(":", 1)[1].split(";") if p.strip()]
                if ps: dn = " ".join(reversed(ps[:2])).strip()
            elif "TEL" in u and ":" in l:
                n = l.split(":", 1)[1].strip()
                if n: nums.append(n)
        if not dn or not nums: skipped += 1; return
        nn = []
        for r in nums:
            try: nn.append("+" + _normalize_phone(r))
            except ValueError: continue
        if not nn: skipped += 1; return
        if " " in dn: aliases.extend(p for p in dn.split() if len(p) > 1)
        k = _contact_key(dn)
        entries[k] = {"display_name": dn, "value": nn[0], "numbers": nn, "aliases": sorted({a for a in aliases if _normalize_lookup(a) != _normalize_lookup(dn)}), "source": "vcf_import"}
        imported += 1
    for l in text.splitlines():
        l = l.rstrip("\r\n")
        if l.upper() == "BEGIN:VCARD": current_lines = []
        elif l.upper() == "END:VCARD": _flush(current_lines); current_lines = []
        else: current_lines.append(l)
    pb = _load_phone_book(); pb.update(entries); _save_phone_book(pb)
    return f"{imported} phone book contacts imported, {skipped} entries skipped."

def send_whatsapp_message(message: str, phone_number: str = "", recipient_name: str = "", send_now: bool = False, app_target: str = "auto") -> str:
    if not message or not message.strip(): return "Message cannot be empty."
    normalized_phone = ""
    if phone_number and phone_number.strip():
        try: normalized_phone = _normalize_phone(phone_number)
        except ValueError as exc: return str(exc)
    resolved_name = recipient_name.strip() if recipient_name else ""
    contact = _find_contact(resolved_name) if resolved_name else None
    contact_source = ""
    if contact and not normalized_phone:
        try: normalized_phone = _normalize_phone(str(contact.get("value", "")).strip())
        except ValueError: normalized_phone = ""
        resolved_name = str(contact.get("display_name", resolved_name)).strip() or resolved_name
        contact_source = contact.get("_source", "")
    if resolved_name and normalized_phone and (contact is None or contact.get("_source") == "phone_book"):
        al = contact.get("aliases", []) if isinstance(contact, dict) else []
        save_whatsapp_contact(resolved_name, normalized_phone, aliases=", ".join(str(a) for a in al) if al else "")
    if not normalized_phone:
        if resolved_name: return f"Could not find a saved phone number for '{resolved_name}'. Save the contact with their number first."
        return "Contact name or phone number required for WhatsApp message."
    url = f"https://web.whatsapp.com/send?phone={normalized_phone}&text={urllib.parse.quote(message.strip())}"
    try: webbrowser.open(url)
    except Exception as exc: return f"Could not open WhatsApp Web: {exc}"
    label = resolved_name or f"+{normalized_phone}"
    note = " (found in phone book)" if contact_source == "phone_book" else ""
    return f"Draft message opened on WhatsApp Web for {label}{note}. Press Enter to send."
