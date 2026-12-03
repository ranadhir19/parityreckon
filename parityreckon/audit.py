"""parityreckon audit engine.

Measures, per language x per tokenizer, over language-attributed text
samples:

  - tokens and words (whitespace-delimited word convention),
  - fertility  = total tokens / total words,
  - premium    = total tokens in a language / total tokens in English
                 for the same samples (Petrov et al. 2023 definition,
                 computed on totals),
  - cost in USD at the stated published input prices in the registry.

Counts are exact: they are produced by running the named tokenizer over
the samples, and any independent direct count with the same tokenizer
reproduces them. A tokenizer that cannot be loaded is reported as
UNMEASURED with a reason. Routing recommendations name, per language,
the measured tokenizer with the lowest premium on these samples; the
post-routing premium is that tokenizer's own measured premium on the
same samples — counted, not asserted.
"""
from . import fetch
from .registry import MEASURED_ORDER, PRICE_TABLE_DATE, TOKENIZERS

REFERENCE_LANG = "en"


def _word_total(sentences):
    return sum(len(s.split()) for s in sentences)


def load_encoders(names=None, tokenizer_dir=None):
    """Return (encoders, unmeasured). encoders maps name -> callable
    text -> token count. unmeasured is a list of dicts with the reason
    each remaining registry tokenizer could not be measured."""
    import tiktoken
    from tokenizers import Tokenizer

    wanted = list(names) if names else list(MEASURED_ORDER)
    encoders, unmeasured = {}, []

    ready, problems = fetch.ensure_tokenizer_files(
        names=set(wanted), dest=tokenizer_dir)

    for name in wanted:
        spec = TOKENIZERS.get(name)
        if spec is None:
            unmeasured.append({"tokenizer": name, "status": "unmeasured",
                               "reason": "not in the parityreckon registry"})
            continue
        if spec["kind"] == "tiktoken":
            enc = tiktoken.get_encoding(spec["encoding"])
            encoders[name] = lambda text, e=enc: len(e.encode(text))
        elif spec["kind"] == "hf-file":
            if name in problems:
                unmeasured.append({"tokenizer": name, "status": "unmeasured",
                                   "reason": problems[name]})
                continue
            try:
                tok = Tokenizer.from_file(str(ready[name]))
                encoders[name] = lambda text, t=tok: len(t.encode(text).ids)
            except Exception as exc:
                unmeasured.append({
                    "tokenizer": name, "status": "unmeasured",
                    "reason": f"tokenizer file failed to load ({type(exc).__name__})"})
        elif spec["kind"] == "unavailable":
            unmeasured.append({"tokenizer": name, "status": "unmeasured",
                               "reason": spec["unmeasured_reason"]})

    # Registry tokenizers the caller did not ask for are not silently
    # dropped from the honesty section either, when they are known to
    # be unloadable.
    if names is None:
        for name, spec in TOKENIZERS.items():
            if name not in encoders and \
                    all(u["tokenizer"] != name for u in unmeasured):
                unmeasured.append({"tokenizer": name, "status": "unmeasured",
                                   "reason": spec.get(
                                       "unmeasured_reason",
                                       "not measured in this run")})
    return encoders, unmeasured


def audit_samples(samples, names=None, tokenizer_dir=None):
    """samples: {lang_code: [text, ...]}. English (REFERENCE_LANG) must
    be present — the premium is undefined without it."""
    if REFERENCE_LANG not in samples or not samples[REFERENCE_LANG]:
        raise ValueError(
            "samples must include English ('en'): the premium is tokens "
            "in a language divided by tokens in English for matched text")
    encoders, unmeasured = load_encoders(names, tokenizer_dir)

    cells = {}
    for tname, encode in encoders.items():
        per_lang = {}
        for lang, texts in samples.items():
            toks = sum(encode(s) for s in texts)
            per_lang[lang] = {"tokens": toks, "words": _word_total(texts)}
        en_tokens = per_lang[REFERENCE_LANG]["tokens"]
        price = TOKENIZERS[tname]["price_usd_per_1m_input"]
        for lang, d in per_lang.items():
            d["fertility"] = d["tokens"] / d["words"] if d["words"] else 0.0
            d["premium"] = d["tokens"] / en_tokens if en_tokens else 0.0
            d["cost_usd"] = (d["tokens"] * price / 1_000_000) \
                if price is not None else None
        cells[tname] = per_lang

    routing = {}
    for lang in samples:
        if lang == REFERENCE_LANG:
            continue
        best_name, best_premium = None, None
        for tname, per_lang in cells.items():
            p = per_lang[lang]["premium"]
            if best_premium is None or p < best_premium:
                best_name, best_premium = tname, p
        if best_name is not None:
            routing[lang] = {
                "recommended_tokenizer": best_name,
                "post_routing_premium": best_premium,
                "post_routing_cost_usd": cells[best_name][lang]["cost_usd"],
            }

    return {
        "tool": "parityreckon",
        "price_table_date": PRICE_TABLE_DATE,
        "sample_counts": {lang: len(t) for lang, t in samples.items()},
        "prices_usd_per_1m_input": {
            n: TOKENIZERS[n]["price_usd_per_1m_input"] for n in cells},
        "cells": cells,
        "routing_recommendations": routing,
        "unmeasured_tokenizers": unmeasured,
    }
