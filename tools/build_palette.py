#!/usr/bin/env python3
"""Generate the palette index and independently fetchable colour values."""
import argparse, json
from pathlib import Path
from urllib.parse import urlparse

KEYS = ("clock", "date", "wifi", "companion")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path, help="palette-source.json")
    p.add_argument("--base-url", required=True, help="HTTPS directory URL for published values")
    p.add_argument("--output", type=Path, default=Path("generated-palette"))
    a = p.parse_args()
    if urlparse(a.base_url).scheme != "https" or not urlparse(a.base_url).netloc:
        p.error("--base-url must be an absolute HTTPS URL")
    source = json.loads(a.source.read_text(encoding="utf-8"))
    if set(source) != set(KEYS): raise ValueError("source must contain exactly clock, date, wifi, companion")
    for key, value in source.items():
        if not isinstance(value, str) or len(value) != 7 or value[0] != "#" or any(c not in "0123456789abcdefABCDEF" for c in value[1:]):
            raise ValueError(f"{key} must be #RRGGBB")
    a.output.mkdir(parents=True, exist_ok=True)
    colors = {}
    for key in KEYS:
        filename = f"{key}.json"
        (a.output / filename).write_text(json.dumps({"schema": 1, "value": source[key]}, indent=2) + "\n", encoding="utf-8")
        colors[key] = a.base_url.rstrip("/") + "/" + filename
    (a.output / "palette.json").write_text(json.dumps({"schema": 1, "colors": colors}, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__": main()
