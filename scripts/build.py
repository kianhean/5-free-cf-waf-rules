#!/usr/bin/env python3
"""Build rules.json from the files in rules/ and check them against free-plan limits.

Run from the repo root:  python3 scripts/build.py
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAX_LEN = 4096  # Cloudflare's maximum rule expression length
FORBIDDEN = [" matches ", " ~ ", "regex_replace("]  # regex needs Business or higher

RULES = [
    ("1-block-secret-and-backup-files.txt", "Block secret and backup files", "block"),
    ("2-block-cms-and-admin-probes.txt", "Block CMS and admin-panel probes", "block"),
    ("3-block-scanner-tools-and-unused-methods.txt", "Block scanner tools and unused methods", "block"),
    ("4-challenge-cloud-servers.txt", "Challenge cloud servers", "managed_challenge"),
    ("5-block-attack-strings-in-url.txt", "Block attack strings in the URL", "block"),
]


def brackets_balance(expr: str) -> bool:
    """Check ( and ) outside quoted strings."""
    depth, in_str, escaped = 0, False, False
    for ch in expr:
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0 and not in_str


def main() -> int:
    ok = True
    out = []
    for i, (name, description, action) in enumerate(RULES, start=1):
        expr = (ROOT / "rules" / name).read_text().strip()
        if len(expr) > MAX_LEN:
            print(f"Rule {i}: {len(expr)} characters, over the {MAX_LEN} limit")
            ok = False
        for bad in FORBIDDEN:
            if bad in f" {expr} ":
                print(f"Rule {i}: uses {bad.strip()!r}, which the free plan doesn't support")
                ok = False
        if not brackets_balance(expr):
            print(f"Rule {i}: brackets don't balance")
            ok = False
        print(f"Rule {i}: {len(expr)} characters, action {action}")
        out.append({
            "ref": f"free_waf_rule_{i}",
            "description": description,
            "expression": expr,
            "action": action,
            "enabled": True,
        })
    (ROOT / "rules.json").write_text(json.dumps({"rules": out}, indent=2) + "\n")
    print("Wrote rules.json" if ok else "Wrote rules.json, but fix the problems above first")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
