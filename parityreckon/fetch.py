"""Fetch the registry's Hugging Face tokenizer files into a local cache,
verifying each file's SHA-256 against the registry before use.

Files are downloaded from the publisher's own repository, are used
read-only by the auditor, and are never redistributed with this tool.
"""
import hashlib
import os
import urllib.request
from pathlib import Path

from .registry import TOKENIZERS


def cache_dir():
    env = os.environ.get("PARITYRECKON_TOKENIZER_DIR")
    if env:
        return Path(env)
    return Path.home() / ".cache" / "parityreckon" / "tokenizers"


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_tokenizer_files(names=None, dest=None):
    """Make sure the tokenizer file for each named hf-file tokenizer is
    present in the cache and hash-verified. Returns (ready, problems):
    ready maps name -> Path; problems maps name -> reason string."""
    dest = Path(dest) if dest else cache_dir()
    dest.mkdir(parents=True, exist_ok=True)
    ready, problems = {}, {}
    for name, spec in TOKENIZERS.items():
        if spec["kind"] != "hf-file":
            continue
        if names is not None and name not in names:
            continue
        path = dest / spec["file"]
        if path.exists() and _sha256(path) == spec["sha256"]:
            ready[name] = path
            continue
        try:
            req = urllib.request.Request(
                spec["url"], headers={"User-Agent": "parityreckon-fetch"})
            with urllib.request.urlopen(req, timeout=300) as r, \
                    open(path, "wb") as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
        except Exception as exc:  # network or HTTP failure -> unmeasured
            problems[name] = f"download failed ({type(exc).__name__}: {exc})"
            if path.exists():
                path.unlink()
            continue
        if _sha256(path) != spec["sha256"]:
            problems[name] = "downloaded file failed SHA-256 verification"
            path.unlink()
            continue
        ready[name] = path
    return ready, problems
