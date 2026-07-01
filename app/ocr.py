import pathlib
import re
import uuid
from typing import TypedDict

import cv2
import pytesseract

from .config import settings


class OcrResult(TypedDict):
    serial_number: str
    name: str
    check_code: str | None
    raw_text: str


TMP_DIR = pathlib.Path(settings.ocr_tmp_dir)
TMP_DIR.mkdir(parents=True, exist_ok=True)


def save_temp_image(content: bytes, filename: str) -> str:
    ext = pathlib.Path(filename).suffix or ".jpg"
    temp_path = TMP_DIR / f"{uuid.uuid4()}{ext}"
    temp_path.write_bytes(content)
    return str(temp_path)


def _preprocess(image_path: str) -> str:
    img = cv2.imread(image_path, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Could not read uploaded image")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (3, 3), 0)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_OTSU + cv2.THRESH_BINARY)
    processed_path = f"{image_path}_proc.png"
    cv2.imwrite(processed_path, thresh)
    return processed_path


def process_image(image_path: str) -> OcrResult:
    proc_path = _preprocess(image_path)
    raw_text = pytesseract.image_to_string(proc_path, lang="eng")
    return {
        "serial_number": _extract_serial(raw_text),
        "name": _extract_name(raw_text),
        "check_code": _extract_code(raw_text),
        "raw_text": raw_text.strip(),
    }


def _extract_serial(text: str) -> str:
    patterns = [
        r"SN[:\s#]*([A-Z0-9\-]{5,})",
        r"S/?N[:\s]*([A-Z0-9\-]{5,})",
        r"Serial[:\s#]*([A-Z0-9\-]{5,})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip().upper()
    return ""


def _extract_name(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in lines:
        if re.search(r"^(SN|S/N|Serial|UPC|EAN|CODE)\b", line, re.IGNORECASE):
            continue
        if len(line) >= 3:
            return line
    return lines[0] if lines else ""


def _extract_code(text: str) -> str | None:
    match = re.search(r"(?:UPC|EAN|CODE)[:\s#]*([0-9]{8,13})", text, re.IGNORECASE)
    return match.group(1) if match else None
