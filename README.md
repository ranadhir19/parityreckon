# parityreckon

**An exact auditor for the tokenizer language premium.**

Commercial LLM APIs bill per token. A tokenizer's vocabulary is learned
from its training corpus, and mainstream corpora are overwhelmingly
English — so the same content, written in Hindi or Bengali, fragments
into more tokens and is billed at a multiple of the English price. The
multiple is set by the tokenizer before any model reads a word, and no
per-request log shows it, because no log records language.

parityreckon measures that multiple on *your* samples, for *each*
tokenizer you could route to:

- **fertility** — tokens per whitespace-delimited word, per language ×
  per tokenizer;
- **premium** — tokens in a language ÷ tokens in English for the same
  matched text (the definition of Petrov et al., NeurIPS 2023, computed
  on totals);
- **cost** — the samples priced at stated published input prices
  (price table dated in every report);
- **routing** — per language, the measured tokenizer with the lowest
  premium on your samples. The post-routing premium in the report is
  that tokenizer's own counted premium on the same samples — counted,
  not asserted.

Counts are exact: they come from running the named tokenizer over the
samples, and an independent direct count with the same tokenizer
reproduces them. A tokenizer that cannot be loaded is reported
**UNMEASURED**, with the reason — never estimated, never dropped
silently. On the built-in FLORES-200 set, for example, the report flags
Kimi-K2 as unmeasured (its publisher ships no `tokenizer.json` at the
standard path) while measuring six other tokenizers.

A language premium is inflation set by the tokenizer: the same content
priced by the token. parityreckon reports inflation as inflation. It
renders no judgement about how well any model answers in any language,
and its report template is scanned against a pre-registered
banned-claims list before it is emitted. (Finding spend that buys
nothing in request traffic is a different audit — that is costreckon's
job, not this tool's.)

## Install

```bash
git clone https://github.com/ranadhir19/parityreckon.git
cd parityreckon
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m parityreckon fetch   # download + SHA-256-verify tokenizer files
```

Dependencies are two pinned libraries (`tiktoken`, `tokenizers`).
Tokenizer files are fetched from each publisher's own repository and
verified against hashes recorded in `parityreckon/registry.py`; they
are used read-only and are not redistributed with this tool. No model
weights are downloaded and no API is called — the audit runs locally.

## Usage

Audit the built-in matched corpora (FLORES-200 devtest, EN/HI/BN,
1,012 sentences each; and an 11-item app-traffic set):

```bash
.venv/bin/python -m parityreckon audit --corpus flores --out report.md --json report.json
.venv/bin/python -m parityreckon audit --corpus app11
```

Audit your own samples — plain text, one sample per line, per
language:

```bash
.venv/bin/python -m parityreckon audit --lang en=en.txt --lang hi=hi.txt --lang bn=bn.txt
```

…or a JSONL traffic file with a language field and a text field on
every line:

```bash
.venv/bin/python -m parityreckon audit --jsonl traffic.jsonl
```

English (`en`) samples are required: the premium is defined against
English. See `examples/sample_report.md` for a generated report.

### What the numbers showed on the built-in corpora

Premiums (tokens ÷ English tokens, same text), FLORES-200 devtest:

| Tokenizer | Hindi | Bengali |
|---|---|---|
| o200k_base | 1.5732× | 1.6966× |
| cl100k_base | 4.7586× | 5.7989× |
| Qwen2.5 | 4.4154× | 5.0257× |
| Mistral-7B | 4.4378× | 4.7722× |
| DeepSeek-V3 | 2.7948× | 2.0166× |
| Sarvam-1 | 1.1392× | 1.2732× |

The cl100k row sits next to the published figures of Petrov et al.
(4.79× / 5.84×) on the same corpus. The Sarvam-1 row is the routing
effect: a vocabulary built for these languages brings the premium close
to 1. These figures were verified end-to-end by a frozen probe
(2026-12-03) whose independent reference counter matched the auditor in
all 36 corpus × tokenizer × language cells; the probe's table is this
repository's regression set (`data/expected/probe_table.json`), and the
self-tests reproduce it exactly.

## Verify

```bash
python3 validate.py
```

The harness bootstraps the environment, fetches and hash-verifies the
tokenizer files, runs the full self-test suite (including the probe
regression set), and scans the publication content. Exit 0 only when
every stage passes.

## Limits, printed in every report

- Token counts are exact given the samples as supplied; dollar figures
  are exact given the stated published prices, and move if a publisher
  moves a price.
- Generation time scales with output token count, so the premium is a
  first-order latency *proxy*. No latency is measured.
- A lower-premium route is a cost recommendation. What a route change
  does to the answers an application gives is a separate evaluation on
  the builder's own test set, outside this tool.

## License

MIT — see `LICENSE`. Third-party material (tokenizer files fetched at
setup, the FLORES-200 corpus files in `data/corpora/`) stays under its
own terms; see `THIRD_PARTY_NOTICES.md`. The compliance record is in
`COMPLIANCE.md` and the name check in `NAME_CHECK.md`.
