"""Report rendering (JSON + Markdown) with a banned-claims self-scan.

The renderer scans its own Markdown output against the pre-registered
banned-claims list and raises instead of emitting a report that
contains any listed phrase.
"""
import json

from .banned_claims import find_banned
from .registry import TOKENIZERS


def _fmt(x, n=4):
    return "—" if x is None else f"{x:.{n}f}"


def _cost(x):
    return "not priced" if x is None else f"{x:.6f}"


def render_json(report):
    return json.dumps(report, ensure_ascii=False, indent=1)


def render_md(report, title="parityreckon — tokenizer premium audit"):
    out = []
    out.append(f"# {title}")
    out.append("")
    out.append(
        "Scope: fertility (tokens per whitespace-delimited word) and "
        "tokenization premium (tokens in a language / tokens in English "
        "for the same matched text), per tokenizer, over the samples "
        "named below. Dollar figures use the stated published input "
        f"prices recorded on {report['price_table_date']} (USD per 1M "
        "input tokens). Generation time scales with output token count, "
        "so the premium is also a first-order latency proxy; no latency "
        "was measured. This report covers token counts and prices only.")
    out.append("")
    out.append("Samples per language: " + ", ".join(
        f"{lang}={n}" for lang, n in report["sample_counts"].items()))
    out.append("")
    langs = [l for l in report["sample_counts"]]
    others = [l for l in langs if l != "en"]
    header = ["Tokenizer", "EN tokens", "EN fertility"]
    for lang in others:
        header += [f"{lang.upper()} fertility", f"{lang.upper()} premium",
                   f"{lang.upper()} cost USD"]
    out.append("| " + " | ".join(header) + " |")
    out.append("|" + "---|" * len(header))
    for tname, per_lang in report["cells"].items():
        en = per_lang["en"]
        row = [tname, str(en["tokens"]), _fmt(en["fertility"])]
        for lang in others:
            d = per_lang[lang]
            row += [_fmt(d["fertility"]), _fmt(d["premium"]),
                    _cost(d["cost_usd"])]
        out.append("| " + " | ".join(row) + " |")
    out.append("")
    if report["routing_recommendations"]:
        out.append("## Routing recommendations (lowest measured premium)")
        out.append("")
        for lang, rec in report["routing_recommendations"].items():
            line = (f"- {lang}: route to **{rec['recommended_tokenizer']}** "
                    f"(post-routing premium "
                    f"{_fmt(rec['post_routing_premium'])}")
            if rec["post_routing_cost_usd"] is not None:
                line += f"; post-routing cost for these samples " \
                        f"${rec['post_routing_cost_usd']:.6f}"
            line += "). The post-routing premium is the recommended " \
                    "tokenizer's own counted premium on the same samples."
            out.append(line)
        out.append("")
    if report["unmeasured_tokenizers"]:
        out.append("## Unmeasured tokenizers")
        out.append("")
        for u in report["unmeasured_tokenizers"]:
            out.append(f"- **{u['tokenizer']}** — status: {u['status']}. "
                       f"{u.get('reason', '')}")
        out.append("")
    out.append("## Limits of this report")
    out.append("")
    out.append(
        "- Token counts are exact counts from the named tokenizers over "
        "the samples as supplied; an independent direct count with the "
        "same tokenizer reproduces them.\n"
        "- Dollar figures are exact given the stated published prices; "
        "they move if the publisher's price moves.\n"
        "- A language premium is inflation set by the tokenizer: the "
        "same content priced by the token. It is not a measure of "
        "anything the traffic did wrong.\n"
        "- Latency appears only as the proxy described above.\n"
        "- A lower-premium route is a cost recommendation. What a route "
        "change does to the answers an application gives is a separate "
        "evaluation on the builder's own test set, outside this tool.")
    out.append("")
    text = "\n".join(out)
    hits = find_banned(text)
    if hits:
        raise ValueError(f"report would contain banned phrases: {hits}")
    return text


def price_table_md():
    lines = ["| Tokenizer | Route | Input price (USD / 1M) | Basis |",
             "|---|---|---|---|"]
    for name, spec in TOKENIZERS.items():
        price = spec["price_usd_per_1m_input"]
        lines.append(
            f"| {name} | {spec['route'] or '—'} | "
            f"{'not priced' if price is None else f'{price:.2f}'} | "
            f"{spec['price_basis']} |")
    return "\n".join(lines)
