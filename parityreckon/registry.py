"""Tokenizer registry: what parityreckon can measure, where each
tokenizer file comes from, and the stated published prices.

Tokenizer files are never vendored in this repository. They are fetched
from the publisher's own repository at setup time and verified against
the SHA-256 recorded here (the same hashes recorded in the probe design
record, 2026-12-03). A tokenizer whose file cannot be fetched or loaded
is reported UNMEASURED by the auditor — never estimated, never dropped
silently.
"""

# Stated published input prices, USD per 1M tokens, as recorded on
# 2026-12-03 in the probe design record (section 4). A price of None
# means no verified published per-token price for a directly
# corresponding hosted route was found on that date; the auditor then
# reports counts and premiums only and marks the route "not priced".
PRICE_TABLE_DATE = "2026-12-03"

TOKENIZERS = {
    "o200k_base": {
        "kind": "tiktoken",
        "encoding": "o200k_base",
        "route": "GPT-4o (OpenAI)",
        "price_usd_per_1m_input": 2.50,
        "price_basis": "OpenAI list price for GPT-4o input, recorded 2026-12-03",
    },
    "cl100k_base": {
        "kind": "tiktoken",
        "encoding": "cl100k_base",
        "route": "GPT-4 (OpenAI, legacy)",
        "price_usd_per_1m_input": 30.00,
        "price_basis": "OpenAI legacy list price for GPT-4 input, recorded 2026-12-03",
    },
    "qwen2.5": {
        "kind": "hf-file",
        "file": "qwen25.json",
        "url": "https://huggingface.co/Qwen/Qwen2.5-7B/resolve/main/tokenizer.json",
        "sha256": "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
        "source_repo": "Qwen/Qwen2.5-7B",
        "route": "Groq hosted Qwen",
        "price_usd_per_1m_input": 0.80,
        "price_basis": "Groq published input price for its hosted Qwen model, recorded 2026-12-03",
    },
    "mistral-7b": {
        "kind": "hf-file",
        "file": "mistral7b.json",
        "url": "https://huggingface.co/mistralai/Mistral-7B-v0.3/resolve/main/tokenizer.json",
        "sha256": "e553af6fff7d7ad76e830608b218c5c0b0822998d5a1a96099a74cd3c1cb1a49",
        "source_repo": "mistralai/Mistral-7B-v0.3",
        "route": None,
        "price_usd_per_1m_input": None,
        "price_basis": "not priced: no verified published per-token price for a directly corresponding hosted route found on 2026-12-03",
    },
    "deepseek-v3": {
        "kind": "hf-file",
        "file": "deepseekv3.json",
        "url": "https://huggingface.co/deepseek-ai/DeepSeek-V3/resolve/main/tokenizer.json",
        "sha256": "621ac2e32d0dba658404412318818aaa8ce8cda492e59830109d8da6b517fb41",
        "source_repo": "deepseek-ai/DeepSeek-V3",
        "route": "DeepSeek API",
        "price_usd_per_1m_input": 0.27,
        "price_basis": "DeepSeek official list, cache-miss input, recorded 2026-12-03",
    },
    "sarvam-1": {
        "kind": "hf-file",
        "file": "sarvam1.json",
        "url": "https://huggingface.co/sarvamai/sarvam-1/resolve/main/tokenizer.json",
        "sha256": "bb5115a36ddb956a4ee0fd534e9870dd69157835622aec9c53062896f883c072",
        "source_repo": "sarvamai/sarvam-1",
        "route": None,
        "price_usd_per_1m_input": None,
        "price_basis": "not priced: no verified published per-token price for a directly corresponding hosted route found on 2026-12-03",
    },
    "kimi-k2": {
        "kind": "unavailable",
        "source_repo": "moonshotai/Kimi-K2-Instruct",
        "route": None,
        "price_usd_per_1m_input": None,
        "price_basis": "not priced",
        "unmeasured_reason": (
            "the publisher's repository ships no tokenizer.json at the "
            "standard path (HTTP 404, verified 2026-12-03), so there is "
            "no standard file to load"
        ),
    },
}

MEASURED_ORDER = ("o200k_base", "cl100k_base", "qwen2.5", "mistral-7b",
                  "deepseek-v3", "sarvam-1")
