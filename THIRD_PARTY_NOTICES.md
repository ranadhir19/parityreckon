# Third-party notices

parityreckon is original code under the MIT License (see `LICENSE`).
The material below is third-party; it stays under its own terms.

## Tokenizer files — fetched at setup, never redistributed here

`python3 -m parityreckon fetch` downloads each file below from the
publisher's own Hugging Face repository and verifies its SHA-256
against the value recorded in `parityreckon/registry.py` before use.
The files are inputs to measurement, used read-only. They are not part
of this repository.

| File | Source repository | SHA-256 |
|---|---|---|
| qwen25.json | Qwen/Qwen2.5-7B | c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539 |
| mistral7b.json | mistralai/Mistral-7B-v0.3 | e553af6fff7d7ad76e830608b218c5c0b0822998d5a1a96099a74cd3c1cb1a49 |
| deepseekv3.json | deepseek-ai/DeepSeek-V3 | 621ac2e32d0dba658404412318818aaa8ce8cda492e59830109d8da6b517fb41 |
| sarvam1.json | sarvamai/sarvam-1 | bb5115a36ddb956a4ee0fd534e9870dd69157835622aec9c53062896f883c072 |

The tiktoken encodings (o200k_base, cl100k_base) ship with the
`tiktoken` library itself. Kimi-K2 (moonshotai/Kimi-K2-Instruct) ships
no `tokenizer.json` at the standard path; the auditor reports it
UNMEASURED.

## Corpora in `data/corpora/`

- `flores_en.txt`, `flores_hi.txt`, `flores_bn.txt` — the FLORES-200
  devtest (1,012 matched sentences), obtained 2026-12-03 from the
  public `google/IndicGenBench_flores_in` mirror on Hugging Face (the
  canonical FLORES-200 distributions are access-gated; the mirror's
  flores_in test split is the FLORES-200 devtest; EN↔HI and EN↔BN were
  joined on the exact English source string, 1,012/1,012 matches).
  FLORES-200 is a research corpus released by Meta AI under CC BY-SA
  4.0; it is included here, with this attribution, as the tool's
  regression corpus.
- `app_traffic_11.json` — an 11-item matched corpus (UDHR Article 1 +
  10 app-traffic sentences in English, Hindi and Bengali) hand-written
  for the 2026-12-03 study. Original to this project; MIT terms as in
  `LICENSE`. The UDHR text itself is a United Nations document in the
  public domain.

## Python dependencies

Pinned in `requirements.txt`:

- `tiktoken` 0.14.0 — MIT License (OpenAI).
- `tokenizers` 0.23.3 — Apache License 2.0 (Hugging Face).

No other runtime dependencies. No model weights are used anywhere.
