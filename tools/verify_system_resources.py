#!/usr/bin/env python3
"""Validate the official system-resource manifest and timezone schema."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "system-resources"


def main() -> None:
    manifest = json.loads((ROOT / "manifest.json").read_text())
    assert manifest.get("schema") == 1
    assert isinstance(manifest.get("version"), str) and manifest["version"]
    resources = manifest.get("resources")
    assert isinstance(resources, dict) and resources

    actual = {
        path.relative_to(ROOT).as_posix()
        for path in ROOT.rglob("*")
        if path.is_file() and path.name != "manifest.json"
    }
    assert actual == set(resources), (actual - set(resources), set(resources) - actual)
    for name, entry in resources.items():
        path = ROOT / name
        payload = path.read_bytes()
        assert entry == {
            "sha256": hashlib.sha256(payload).hexdigest(),
            "size": len(payload),
        }, name

    zones = json.loads((ROOT / "timezone-rules.json").read_text())
    assert zones["schema"] == 1 and zones["version"]
    assert isinstance(zones["zones"], list) and zones["zones"]
    names: set[str] = set()
    for zone in zones["zones"]:
        name, rule = zone["name"], zone["posix"]
        assert re.fullmatch(r"[A-Za-z0-9_+./-]{1,63}", name), name
        assert re.fullmatch(r"[A-Za-z0-9,+:./<>-]{1,127}", rule), (name, rule)
        assert name not in names, name
        names.add(name)

    for path in (ROOT / "error-screens").glob("*.rgb565be"):
        assert path.stat().st_size == 240 * 240 * 2, path
    print(f"Verified {len(resources)} official resources and {len(names)} timezone rules.")


if __name__ == "__main__":
    main()
