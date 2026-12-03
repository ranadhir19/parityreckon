# IP / legal compliance record — parityreckon

Recorded 2026-12-03, before publication, per the standing compliance
gate for Ranadhir Ghosh's deliverables.

## Name

`parityreckon` is an original name for this project. Collision-checked
registry-direct on 2026-12-03: PyPI 404, npm 404, zero GitHub
repositories with the name. Full record: `NAME_CHECK.md`.

## Originality of code and copy

All code in `parityreckon/` and `selftests/`, the harness
(`validate.py`), and all documentation were written for this project.
The measurement definitions (fertility; premium on corpus totals) are
the published definitions of Petrov et al. (NeurIPS 2023), cited in
the README and the study; definitions and published comparison figures
are credited, not copied — no third-party code, text, or data tables
are reproduced. The idea came from a social-media reel about tokenizer
bias; the reel's story, numbers and phrasing appear nowhere in this
repository (idea only, per the standing reference rule).

## License

Original code and documentation are released under the MIT License —
see `LICENSE` at the repository root.

## Dependencies and third-party material

Runtime dependencies are two pinned libraries: `tiktoken` 0.14.0
(MIT) and `tokenizers` 0.23.3 (Apache License 2.0). Tokenizer files
are fetched at setup from the publishers' own repositories,
SHA-256-verified, used read-only, and never redistributed with this
tool. Corpus provenance (FLORES-200 devtest via the IndicGenBench
mirror, CC BY-SA 4.0 with attribution; the hand-written app-traffic
corpus, original) is recorded in `THIRD_PARTY_NOTICES.md`, including
every file hash. No model weights are downloaded or used; no API is
called at audit time.

## Asset provenance

- Probe corpora and verdicts: produced by the frozen probe of
  2026-12-03 (`PROBE_RECORD_2026-12-03`, verdict PASS on all four
  prongs); the probe's 36-cell table is the regression set in
  `data/expected/probe_table.json`, with corpus hashes matching the
  frozen design record.
- Published prices: stated list prices recorded on 2026-12-03 in the
  probe design record; the price table is dated in the registry and in
  every generated report. Routes without a verified published price
  are reported "not priced", never estimated.

## Secrets scan

No credentials are used by this tool (no accounts, no API keys, local
execution only). `validate.py` includes a secrets scan stage over the
publication content (private-key headers, common token shapes,
assigned key/secret literals): run 2026-12-03, no candidates found.
The reference-integrity scan stage in the same harness reported 0
candidate hits on the exact publication content.

## Claim discipline

The tool measures token counts and prices only. Its report template
carries a pre-registered banned-claims list (`parityreckon/
banned_claims.py`); the renderer scans its own output and refuses to
emit a report containing a listed phrase, and the self-tests scan the
README and docs against the same list. Language inflation is reported
as inflation, never under the vocabulary of the separate costreckon
audit.
