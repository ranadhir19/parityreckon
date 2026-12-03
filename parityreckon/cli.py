"""parityreckon command line.

Usage:
  python3 -m parityreckon fetch
  python3 -m parityreckon audit --corpus flores|app11 [--out R.md] [--json R.json]
  python3 -m parityreckon audit --lang en=en.txt --lang hi=hi.txt [--lang bn=bn.txt]
  python3 -m parityreckon audit --jsonl traffic.jsonl [--lang-field lang] [--text-field text]

Input files for --lang are plain text, one sample per line. JSONL input
carries one object per line with a language field and a text field.
English ('en') samples are required: the premium is defined against
English.
"""
import argparse
import json
import sys
from pathlib import Path

from . import fetch
from .audit import audit_samples
from .report import render_json, render_md

DATA = Path(__file__).resolve().parent.parent / "data" / "corpora"


def _read_lines(path):
    return [ln for ln in Path(path).read_text(encoding="utf-8").splitlines()
            if ln.strip()]


def load_builtin_corpus(name):
    if name == "flores":
        return {lang: _read_lines(DATA / f"flores_{lang}.txt")
                for lang in ("en", "hi", "bn")}
    if name == "app11":
        items = json.loads((DATA / "app_traffic_11.json").read_text(
            encoding="utf-8"))
        return {lang: [it[lang] for it in items] for lang in ("en", "hi", "bn")}
    raise SystemExit(f"unknown built-in corpus: {name}")


def load_jsonl(path, lang_field, text_field):
    samples = {}
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if lang_field not in obj or text_field not in obj:
                raise SystemExit(
                    f"{path}:{i}: object lacks '{lang_field}' or "
                    f"'{text_field}' field")
            samples.setdefault(obj[lang_field], []).append(obj[text_field])
    return samples


def main(argv=None):
    ap = argparse.ArgumentParser(prog="parityreckon", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("fetch", help="download + hash-verify tokenizer files")

    a = sub.add_parser("audit", help="run a premium audit")
    a.add_argument("--corpus", choices=("flores", "app11"),
                   help="built-in matched corpus")
    a.add_argument("--lang", action="append", default=[],
                   metavar="CODE=FILE",
                   help="plain-text samples for a language (repeatable)")
    a.add_argument("--jsonl", help="JSONL file with language + text fields")
    a.add_argument("--lang-field", default="lang")
    a.add_argument("--text-field", default="text")
    a.add_argument("--tokenizers",
                   help="comma-separated registry names (default: all)")
    a.add_argument("--out", help="write the Markdown report here")
    a.add_argument("--json", help="write the JSON report here")

    args = ap.parse_args(argv)

    if args.cmd == "fetch":
        ready, problems = fetch.ensure_tokenizer_files()
        for name in sorted(ready):
            print(f"ok       {name}: {ready[name]}")
        for name, why in sorted(problems.items()):
            print(f"UNMEASURED {name}: {why}")
        return 0 if not problems else 1

    if args.corpus:
        samples = load_builtin_corpus(args.corpus)
    elif args.jsonl:
        samples = load_jsonl(args.jsonl, args.lang_field, args.text_field)
    elif args.lang:
        samples = {}
        for spec in args.lang:
            code, _, path = spec.partition("=")
            if not path:
                raise SystemExit(f"--lang expects CODE=FILE, got {spec!r}")
            samples[code] = _read_lines(path)
    else:
        raise SystemExit("audit needs --corpus, --jsonl, or --lang inputs")

    names = args.tokenizers.split(",") if args.tokenizers else None
    report = audit_samples(samples, names=names)
    md = render_md(report)
    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"markdown report: {args.out}")
    else:
        print(md)
    if args.json:
        Path(args.json).write_text(render_json(report), encoding="utf-8")
        print(f"json report: {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
