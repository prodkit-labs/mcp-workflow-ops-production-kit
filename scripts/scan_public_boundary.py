from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_EXTENSIONS = {".md", ".py", ".toml", ".yml", ".yaml", ".json", ".jsonl", ".example", ".txt"}
BLOCKED_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"affiliate strategy",
        r"opportunity[- ]pool",
        r"\brevenue\b",
        r"internal commercial governance",
        r"/Users/zerator",
        r"github-affiliate",
        r"AFFILIATE_PROGRAM_REGISTRY",
        r"customer data",
        r"sales script",
        r"pricing script",
    ]
]
SKIP_DIRS = {".git", ".venv", ".pytest_cache", ".ruff_cache", "dist", "build"}


def should_scan(path: Path) -> bool:
    if any(part in SKIP_DIRS for part in path.parts):
        return False
    if path.name == "scan_public_boundary.py":
        return False
    return path.suffix in TEXT_EXTENSIONS or path.name in {"LICENSE", "CHANGELOG"}


def main() -> int:
    failures: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or not should_scan(path):
            continue
        text = path.read_text(encoding="utf-8")
        for pattern in BLOCKED_PATTERNS:
            if pattern.search(text):
                failures.append(f"{path.relative_to(ROOT)}: {pattern.pattern}")
    if failures:
        print("Boundary scan failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print("Boundary scan passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
