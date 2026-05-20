"""
Developed by ALIREZA AMIRI
Website: https://atlasnova.fr
Project: J.A.R.V.I.S
"""

# Created by alireza amiri @aliqw57_

from __future__ import annotations

import io
import mimetypes
import tempfile
import time
from pathlib import Path

from google import genai
from google.genai import errors, types
from PIL import Image, ImageGrab, ImageStat

from app_config import get_app_config_value


BASE_DIR = Path(__file__).resolve().parent.parent

VISION_MODELS = (
    "models/gemini-2.0-flash",
    "models/gemini-2.5-flash-lite",
    "models/gemini-2.5-flash",
)
VISION_MAX_DIMENSION = 1800
VISION_MAX_INLINE_BYTES = 5_500_000


def _screen_permission_message() -> str:
    return (
        "Could not take a screenshot. "
        "Check if the app has screen recording permission."
    )


def _capture_active_window() -> tuple[bool, str, Path | None]:
    """Capture screenshot of the active window on Windows."""
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32

        # Active window handle
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            # Fallback to full screen if no active window
            screenshot = ImageGrab.grab()
        else:
            # Get window dimensions
            rect = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
            bbox = (rect.left, rect.top, rect.right, rect.bottom)
            # Clamp negative coordinates
            bbox = (max(0, bbox[0]), max(0, bbox[1]), bbox[2], bbox[3])
            screenshot = ImageGrab.grab(bbox=bbox)

        # Save to temp file
        tmp = tempfile.NamedTemporaryFile(prefix="jarvis-screen-", suffix=".png", delete=False)
        screenshot.save(tmp.name, format="PNG")
        tmp.close()

        # Get window title
        title_len = user32.GetWindowTextLengthW(hwnd)
        title_buf = ctypes.create_unicode_buffer(title_len + 1)
        user32.GetWindowTextW(hwnd, title_buf, title_len + 1)
        window_title = title_buf.value or "Unknown Window"

        return True, window_title, Path(tmp.name)

    except Exception as exc:
        # Fallback: capture full screen
        try:
            screenshot = ImageGrab.grab()
            tmp = tempfile.NamedTemporaryFile(prefix="jarvis-screen-", suffix=".png", delete=False)
            screenshot.save(tmp.name, format="PNG")
            tmp.close()
            return True, "Full Screen", Path(tmp.name)
        except Exception as fallback_exc:
            return False, f"Screen capture failed: {fallback_exc}", None


def _image_looks_blank(image_path: Path) -> bool:
    try:
        with Image.open(image_path) as img:
            sample = img.convert("RGB")
            stat = ImageStat.Stat(sample)
            means = stat.mean
            extrema = stat.extrema
            max_seen = max(channel[1] for channel in extrema)
            mean_total = sum(means) / max(1, len(means))
            return max_seen <= 8 or mean_total <= 3
    except Exception:
        return False


def _build_image_part(image_path: Path) -> types.Part:
    mime_type, _ = mimetypes.guess_type(str(image_path))
    if not mime_type:
        mime_type = "image/png"

    try:
        with Image.open(image_path) as img:
            work = img.copy()
        if work.mode not in {"RGB", "L"}:
            work = work.convert("RGB")

        if max(work.size) > VISION_MAX_DIMENSION:
            work.thumbnail((VISION_MAX_DIMENSION, VISION_MAX_DIMENSION), Image.Resampling.LANCZOS)

        png_buffer = io.BytesIO()
        work.save(png_buffer, format="PNG", optimize=True)
        png_bytes = png_buffer.getvalue()
        if len(png_bytes) <= VISION_MAX_INLINE_BYTES:
            return types.Part.from_bytes(data=png_bytes, mime_type="image/png")

        jpg_buffer = io.BytesIO()
        rgb = work.convert("RGB") if work.mode != "RGB" else work
        rgb.save(jpg_buffer, format="JPEG", quality=88, optimize=True)
        return types.Part.from_bytes(data=jpg_buffer.getvalue(), mime_type="image/jpeg")
    except Exception:
        return types.Part.from_bytes(
            data=image_path.read_bytes(),
            mime_type=mime_type,
        )


def _vision_prompt(query: str, window_title: str) -> str:
    label = window_title or "active window"
    user_query = (query or "What's on the screen?").strip()
    return (
        "You are an image interpreter performing screen analysis for JARVIS on Windows.\n"
        "The screenshot below is from the active window.\n"
        f"Window context: {label}\n\n"
        "Your tasks:\n"
        "1. Describe the general purpose of the window in 1-2 sentences.\n"
        "2. Read any visible text, error messages, buttons, titles, and status labels.\n"
        "3. Answer the user's question based on this image directly.\n"
        "4. If there is an error, warning, or something notable, state it clearly and separately.\n"
        "5. Do not make things up. Say so if you are unsure about something.\n\n"
        f"User question: {user_query}\n\n"
        "Provide the answer in the user's language. Be concise but give readable details."
    )


def _extract_response_text(response) -> str:
    text = str(getattr(response, "text", "") or "").strip()
    if text:
        return text

    candidates = getattr(response, "candidates", None) or []
    chunks: list[str] = []
    for candidate in candidates:
        content = getattr(candidate, "content", None)
        parts = getattr(content, "parts", None) or []
        for part in parts:
            part_text = str(getattr(part, "text", "") or "").strip()
            if part_text:
                chunks.append(part_text)
    return "\n".join(chunk for chunk in chunks if chunk).strip()


def _is_transient_vision_error(exc: Exception) -> bool:
    if isinstance(exc, (errors.ServerError, TimeoutError)):
        return True

    message = str(exc or "").lower()
    transient_markers = (
        "503",
        "429",
        "deadline",
        "timed out",
        "timeout",
        "unavailable",
        "temporarily unavailable",
        "service unavailable",
        "internal error",
        "busy",
        "overloaded",
        "resource exhausted",
        "try again later",
        "backend error",
        "connection reset",
    )
    return any(marker in message for marker in transient_markers)


def _is_quota_vision_error(exc: Exception) -> bool:
    message = str(exc or "").lower()
    quota_markers = (
        "quota",
        "rate limit",
        "resource exhausted",
        "too many requests",
        "quota exceeded",
        "limit exceeded",
        "billing",
    )
    return any(marker in message for marker in quota_markers)


def _friendly_vision_error(exc: Exception) -> str:
    if _is_quota_vision_error(exc):
        return "Gemini vision request hit a quota or rate limit. Wait a bit and try again, or check your API plan."
    if _is_transient_vision_error(exc):
        return "Gemini vision service is currently busy or temporarily unavailable. Try again later."
    return f"Gemini vision request failed: {exc}"


def _analyze_with_gemini(query: str, image_path: Path, window_title: str) -> str:
    api_key = str(get_app_config_value("gemini_api_key", "") or "").strip()
    if not api_key:
        return "Cannot perform screen analysis because the Gemini API key is missing."

    prompt = _vision_prompt(query, window_title)
    client = genai.Client(api_key=api_key)
    image_part = _build_image_part(image_path)
    retry_delays = (0.9, 1.8, 3.0)
    last_error: Exception | None = None

    for model_name in VISION_MODELS:
        for attempt, delay in enumerate(retry_delays, start=1):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[
                        types.Part.from_text(text=prompt),
                        image_part,
                    ],
                    config=types.GenerateContentConfig(
                        temperature=0.2,
                    ),
                )
                merged = _extract_response_text(response)
                if merged:
                    return merged
                raise RuntimeError("Gemini did not return a valid screen analysis text.")
            except Exception as exc:
                last_error = exc
                if attempt < len(retry_delays) and _is_transient_vision_error(exc):
                    time.sleep(delay)
                    continue
                if _is_transient_vision_error(exc):
                    break
                raise RuntimeError(_friendly_vision_error(exc)) from exc

    assert last_error is not None
    raise RuntimeError(_friendly_vision_error(last_error))


def analyze_screen(query: str, target: str = "active_window") -> str:
    target = (target or "active_window").strip().lower()
    if target != "active_window":
        return "Screen Vision v1 only supports active window analysis."

    ok, window_title, image_path = _capture_active_window()
    if not ok:
        return f"Could not capture screenshot: {window_title}"

    assert image_path is not None

    try:
        if not image_path.exists():
            return "Screenshot file not found. Try again."
        if image_path.stat().st_size <= 0:
            return "Screenshot came back empty."
        if _image_looks_blank(image_path):
            return "Screenshot appears black or empty."

        try:
            analysis = _analyze_with_gemini(query, image_path, window_title)
        except Exception as exc:
            return f"Screenshot taken but analysis could not be completed: {exc}"

        if window_title:
            return f"[Active window: {window_title}]\n{analysis}"
        return analysis
    finally:
        try:
            if image_path.exists():
                image_path.unlink()
        except Exception:
            pass
