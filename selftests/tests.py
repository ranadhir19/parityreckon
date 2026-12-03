#!/usr/bin/env python3
"""parityreckon self-tests. Run with the project venv python:

    .venv/bin/python selftests/tests.py

Covers: the probe regression set (the shipped auditor must reproduce
the probe's 36-cell table exactly), the routing verdicts, the
UNMEASURED honesty path, the cost identity, the input loaders, the
English-required rule, and the banned-claims scan over the generated
report, the README and the docs.
"""
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from parityreckon.audit import audit_samples  # noqa: E402
from parityreckon.banned_claims import find_banned  # noqa: E402
from parityreckon.cli import load_builtin_corpus, load_jsonl  # noqa: E402
from parityreckon.fetch import cache_dir, ensure_tokenizer_files  # noqa: E402
from parityreckon.registry import TOKENIZERS  # noqa: E402
from parityreckon.report import render_json, render_md  # noqa: E402

FAILURES = []


def check(label, cond, detail=""):
    print(("  ok   " if cond else "  FAIL ") + label +
          (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(label)


def close(a, b):
    return math.isclose(a, b, rel_tol=0.0, abs_tol=1e-9)


def main():
    print("== tokenizer files hash-verified in cache ==")
    ready, problems = ensure_tokenizer_files()
    check("all hf-file tokenizers fetched + verified", not problems,
          str(problems))
    check("cache holds every hf-file tokenizer",
          len(ready) == sum(1 for s in TOKENIZERS.values()
                            if s["kind"] == "hf-file"))

    expected = json.loads(
        (ROOT / "data/expected/probe_table.json").read_text(encoding="utf-8"))

    print("== probe regression: 36-cell table reproduced exactly ==")
    name_map = {"flores200-devtest": "flores", "app-traffic-11": "app11"}
    reports = {}
    for exp_corpus, builtin in name_map.items():
        samples = load_builtin_corpus(builtin)
        rep = audit_samples(samples)
        reports[exp_corpus] = rep
        exp_cells = expected["cells"][exp_corpus]
        check(f"{exp_corpus}: tokenizer set matches",
              set(rep["cells"]) == set(exp_cells),
              f"{sorted(rep['cells'])} vs {sorted(exp_cells)}")
        bad = []
        for tname, per_lang in exp_cells.items():
            for lang, exp in per_lang.items():
                got = rep["cells"][tname][lang]
                if got["tokens"] != exp["tokens"] or \
                        got["words"] != exp["words"] or \
                        not close(got["fertility"], exp["fertility"]) or \
                        not close(got["premium"], exp["premium"]) or \
                        (got["cost_usd"] is None) != (exp["cost_usd"] is None) or \
                        (exp["cost_usd"] is not None and
                         not close(got["cost_usd"], exp["cost_usd"])):
                    bad.append(f"{tname}/{lang}")
        check(f"{exp_corpus}: all cells exact (tokens, words, fertility, "
              f"premium, cost)", not bad, ", ".join(bad))
        exp_routing = expected["routing_recommendations"][exp_corpus]
        for lang, exp in exp_routing.items():
            got = rep["routing_recommendations"][lang]
            check(f"{exp_corpus}/{lang}: routing = {exp['recommended_tokenizer']}",
                  got["recommended_tokenizer"] == exp["recommended_tokenizer"]
                  and close(got["post_routing_premium"],
                            exp["post_routing_premium"]))
        un = {u["tokenizer"]: u for u in rep["unmeasured_tokenizers"]}
        check(f"{exp_corpus}: kimi-k2 reported UNMEASURED",
              "kimi-k2" in un and un["kimi-k2"]["status"] == "unmeasured")

    print("== cost identity on priced routes ==")
    rep = reports["flores200-devtest"]
    bad = []
    for tname, per_lang in rep["cells"].items():
        price = TOKENIZERS[tname]["price_usd_per_1m_input"]
        for lang, d in per_lang.items():
            want = None if price is None else d["tokens"] * price / 1_000_000
            if (want is None) != (d["cost_usd"] is None) or \
                    (want is not None and not close(d["cost_usd"], want)):
                bad.append(f"{tname}/{lang}")
    check("$ = tokens x stated price for every priced cell", not bad,
          ", ".join(bad))

    print("== input loaders + English-required rule ==")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        items = json.loads((ROOT / "data/corpora/app_traffic_11.json")
                           .read_text(encoding="utf-8"))
        jl = td / "traffic.jsonl"
        with open(jl, "w", encoding="utf-8") as f:
            for it in items:
                for lang in ("en", "hi", "bn"):
                    f.write(json.dumps({"lang": lang, "text": it[lang]},
                                       ensure_ascii=False) + "\n")
        samples = load_jsonl(jl, "lang", "text")
        check("jsonl loader groups by language",
              {k: len(v) for k, v in samples.items()} ==
              {"en": 11, "hi": 11, "bn": 11})
        try:
            audit_samples({"hi": ["नमस्ते दुनिया"]})
            check("audit without English raises", False)
        except ValueError:
            check("audit without English raises", True)

    print("== banned-claims scan: report, README, docs ==")
    md = render_md(reports["flores200-devtest"])
    check("generated report carries no banned phrases",
          not find_banned(md), str(find_banned(md)))
    check("generated JSON carries no banned phrases",
          not find_banned(render_json(reports["flores200-devtest"])))
    for path in [ROOT / "README.md", ROOT / "LINKEDIN_POST_DRAFT.md"] + \
            sorted((ROOT / "docs").glob("*.md")) + \
            sorted((ROOT / "examples").glob("*.md")):
        if path.exists():
            hits = find_banned(path.read_text(encoding="utf-8"))
            check(f"{path.relative_to(ROOT)}: no banned phrases",
                  not hits, str(hits))

    print("== CLI end-to-end (built-in app11 corpus) ==")
    with tempfile.TemporaryDirectory() as td:
        out_md, out_json = Path(td) / "r.md", Path(td) / "r.json"
        env = dict(**{k: v for k, v in __import__('os').environ.items()})
        env["PARITYRECKON_TOKENIZER_DIR"] = str(cache_dir())
        proc = subprocess.run(
            [sys.executable, "-m", "parityreckon", "audit",
             "--corpus", "app11", "--out", str(out_md),
             "--json", str(out_json)],
            cwd=ROOT, capture_output=True, text=True, timeout=600, env=env)
        check("CLI exits 0", proc.returncode == 0,
              proc.stderr[-400:] if proc.returncode else "")
        if proc.returncode == 0:
            got = json.loads(out_json.read_text(encoding="utf-8"))
            exp = expected["cells"]["app-traffic-11"]
            check("CLI JSON matches the probe table (spot: cl100k bn tokens)",
                  got["cells"]["cl100k_base"]["bn"]["tokens"] ==
                  exp["cl100k_base"]["bn"]["tokens"])

    print()
    if FAILURES:
        print(f"SELFTESTS FAIL: {len(FAILURES)} check(s) failed")
        return 1
    print("SELFTESTS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
