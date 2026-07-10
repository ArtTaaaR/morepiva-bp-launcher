#!/usr/bin/env python3
"""Конвертує Excel-таблицю (назва | посилання) у data.json."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

try:
    import pandas as pd
except ImportError:
    print("Встановіть залежності: pip install pandas openpyxl")
    sys.exit(1)

DEFAULT_XLSX = Path(r"c:\Users\GameX\OneDrive\Робочий стіл\111.xlsx")
PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_JSON = PROJECT_DIR / "data.json"
OUTPUT_JS = PROJECT_DIR / "data.js"


def clean_bitrix_url(url: str) -> str:
    parsed = urlparse(url.strip())
    if not parsed.scheme or not parsed.netloc:
        return url.strip()

    path = parsed.path
    start_match = re.match(
        r'^(.*\/services\/bp\/[^/]+\/)(\d+)\/start\.php$',
        path,
    )
    if start_match:
        path = f"{start_match.group(1)}{start_match.group(2)}/"

    query = parse_qs(parsed.query, keep_blank_values=True)
    for key in ("sessid", "bxajaxid", "bxrand"):
        query.pop(key, None)

    clean_query = urlencode(query, doseq=True)
    return urlunparse(parsed._replace(path=path, query=clean_query))


def convert(xlsx_path: Path) -> list[dict[str, str]]:
    df = pd.read_excel(xlsx_path, header=None)
    if df.shape[1] < 2:
        raise ValueError("У таблиці має бути мінімум 2 колонки: назва та посилання")

    links: list[dict[str, str]] = []
    for _, row in df.iterrows():
        name = str(row.iloc[0]).strip()
        url = clean_bitrix_url(str(row.iloc[1]).strip())
        if not name or not url or name.lower() == "nan" or url.lower() == "nan":
            continue
        links.append({"name": name, "url": url})

    payload = {"links": links}
    json_text = json.dumps(payload, ensure_ascii=False, indent=2)

    OUTPUT_JSON.write_text(json_text, encoding="utf-8")
    OUTPUT_JS.write_text(f"const LINKS_DATA = {json_text};\n", encoding="utf-8")
    return links


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_XLSX
    if not source.exists():
        print(f"Файл не знайдено: {source}")
        sys.exit(1)

    items = convert(source)
    print(f"Saved {len(items)} items to data.json and data.js")
    for item in items:
        print(f"- {item['name']}")
        if "/start.php" in item["url"]:
            print("  WARNING: start.php links expire. Use department-services URL instead.")
