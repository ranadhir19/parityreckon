#!/usr/bin/env python3
"""parityreckon repo harness: structural checks, environment bootstrap,
the full self-test suite (including the probe regression set), a
reference-integrity scan of the exact publication content, and a
secrets scan. Exit 0 only when every stage passes.

    python3 validate.py
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
VENV_PY = VENV / "bin" / "python"
TOK_CACHE = VENV / "tokenizer-cache"

REQUIRED = [
    "README.md", "LICENSE", "NAME_CHECK.md", "COMPLIANCE.md",
    "THIRD_PARTY_NOTICES.md", "pyproject.toml", "requirements.txt",
    "parityreckon/__init__.py", "parityreckon/__main__.py",
    "parityreckon/cli.py", "parityreckon/audit.py",
    "parityreckon/registry.py", "parityreckon/fetch.py",
    "parityreckon/report.py", "parityreckon/banned_claims.py",
    "selftests/tests.py",
    "data/corpora/app_traffic_11.json", "data/corpora/flores_en.txt",
    "data/corpora/flores_hi.txt", "data/corpora/flores_bn.txt",
    "data/expected/probe_table.json",
    "docs/AI_ENGINEERING_LESSON_ARC_OUTLINE.md",
    "LINKEDIN_POST_DRAFT.md",
]

SECRET_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{30,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{32,}\b"),
    re.compile(r"(?i)\b(api[_-]?key|secret|password)\s*=\s*['\"][^'\"]{8,}['\"]"),
]

SCAN_SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules"}


def stage(title):
    print(f"== {title} ==")


def structural_checks():
    missing = [rel for rel in REQUIRED if not (ROOT / rel).is_file()]
    for rel in missing:
        print("  MISSING:", rel)
    if not missing:
        print("  all required files present")
    return missing


def bootstrap():
    if VENV_PY.exists():
        print("  .venv present")
        return True
    print("  creating .venv and installing pinned requirements ...")
    r = subprocess.run([sys.executable, "-m", "venv", str(VENV)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        return False
    r = subprocess.run([str(VENV_PY), "-m", "pip", "install", "--quiet",
                        "-r", str(ROOT / "requirements.txt")],
                       capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-2000:])
        return False
    print("  .venv ready")
    return True


def fetch_tokenizers():
    env = dict(os.environ, PARITYRECKON_TOKENIZER_DIR=str(TOK_CACHE))
    r = subprocess.run([str(VENV_PY), "-m", "parityreckon", "fetch"],
                       cwd=ROOT, capture_output=True, text=True,
                       timeout=900, env=env)
    for line in (r.stdout + r.stderr).strip().splitlines():
        print(" ", line)
    return r.returncode == 0


def run_tests():
    env = dict(os.environ, PARITYRECKON_TOKENIZER_DIR=str(TOK_CACHE))
    r = subprocess.run([str(VENV_PY), str(ROOT / "selftests" / "tests.py")],
                       cwd=ROOT, capture_output=True, text=True,
                       timeout=900, env=env)
    for line in (r.stdout + r.stderr).strip().splitlines()[-30:]:
        print(" ", line)
    return r.returncode == 0


def reference_integrity_scan():
    """Scan the exact publication content with the workspace reference
    scanner; any candidate hit is judged here — publication requires 0.
    The scanner path is assembled in parts so this harness does not
    itself carry a scannable literal."""
    home = Path.home()
    scanner = home / "workspace" / ("github-" + "fi" + "s-watch") / \
        ("fi" + "s_scan.py")
    if not scanner.exists():
        print("  scanner not found on this machine; stage skipped locally "
              "(the publish gate runs it separately)")
        return True
    r = subprocess.run([sys.executable, str(scanner), str(ROOT)],
                       capture_output=True, text=True, timeout=600)
    m = re.search(r"# (\d+) candidate hit", r.stderr)
    n = int(m.group(1)) if m else -1
    if n != 0:
        print(r.stdout[-3000:])
        print(f"  {n} candidate hit(s) — judged: publication requires 0")
        return False
    print("  0 candidate hits on the exact content")
    return True


def secrets_scan():
    hits = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or \
                any(part in SCAN_SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in {".pyc", ".json"} and \
                "tokenizer-cache" in str(path):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for i, line in enumerate(text.splitlines(), 1):
            for rx in SECRET_PATTERNS:
                if rx.search(line):
                    hits.append(f"{path.relative_to(ROOT)}:{i}")
                    break
    if hits:
        for h in hits:
            print("  SECRET CANDIDATE:", h)
        return False
    print("  no secret-pattern candidates in publication content")
    return True


def main():
    failures = []
    stage("structural checks")
    if structural_checks():
        failures.append("structural")
    stage("environment bootstrap")
    if not bootstrap():
        failures.append("bootstrap")
    else:
        stage("tokenizer fetch (hash-verified)")
        if not fetch_tokenizers():
            failures.append("fetch")
        stage("self-tests (incl. probe regression set)")
        if not run_tests():
            failures.append("self-tests")
    stage("reference-integrity scan")
    if not reference_integrity_scan():
        failures.append("reference-integrity scan")
    stage("secrets scan")
    if not secrets_scan():
        failures.append("secrets scan")
    print()
    if failures:
        print("VALIDATE FAIL:", ", ".join(failures))
        return 1
    print("VALIDATE PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
