"""
Utility / helper functions untuk text processing dan parsing.
"""

from __future__ import annotations

import re


def clean_text(text: str) -> str:
    """Bersihkan whitespace berlebih dari teks."""
    if not text:
        return ""
    return " ".join(text.split()).strip()


def parse_location_slugs(raw: str) -> list[str]:
    """Parse input lokasi (comma/newline/space separated) jadi list unik."""
    if not raw:
        return []
    parts = [p.strip() for p in re.split(r"[\s,;]+", raw) if p and p.strip()]
    seen: set[str] = set()
    out: list[str] = []
    for p in parts:
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out


def extract_year_from_title(title: str) -> str:
    """Ekstrak tahun dari judul iklan."""
    if not title:
        return ""
    match = re.search(r'\((\d{4})\)', title)
    if match:
        return match.group(1)
    match = re.search(r'\b(20[0-3]\d|19\d{2})\b', title)
    return match.group(1) if match else ""


def extract_brand_model_from_title(title: str) -> tuple[str, str]:
    """Ekstrak merk dan model mobil dari judul iklan."""
    if not title:
        return "", ""
    cleaned = clean_text(title)
    tokens = [t for t in re.split(r"\s+", cleaned) if t]
    if not tokens:
        return "", ""

    stopwords = {
        "jual", "dijual", "cepat", "mulus", "nego", "cash",
        "kredit", "dp", "mobil", "unit", "second", "bekas",
        "istimewa", "santai",
    }

    def normalize(tok: str) -> str:
        return re.sub(r"[^A-Za-z0-9\-]", "", tok).strip("-_")

    brand = ""
    start_index = 0
    for i, tok in enumerate(tokens[:5]):
        nt = normalize(tok)
        if not nt or nt.lower() in stopwords:
            continue
        brand = nt
        start_index = i
        break

    if not brand:
        return "", ""

    model = ""
    for tok in tokens[start_index + 1 : start_index + 4]:
        nt = normalize(tok)
        if not nt or nt.lower() in stopwords:
            continue
        model = nt
        break

    return brand, model
