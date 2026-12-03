# parityreckon — tokenizer premium audit

Scope: fertility (tokens per whitespace-delimited word) and tokenization premium (tokens in a language / tokens in English for the same matched text), per tokenizer, over the samples named below. Dollar figures use the stated published input prices recorded on 2026-12-03 (USD per 1M input tokens). Generation time scales with output token count, so the premium is also a first-order latency proxy; no latency was measured. This report covers token counts and prices only.

Samples per language: en=11, hi=11, bn=11

| Tokenizer | EN tokens | EN fertility | HI fertility | HI premium | HI cost USD | BN fertility | BN premium | BN cost USD |
|---|---|---|---|---|---|---|---|---|
| o200k_base | 174 | 1.0807 | 1.4746 | 1.5000 | 0.000652 | 2.1367 | 1.7069 | 0.000742 |
| cl100k_base | 175 | 1.0870 | 5.0734 | 5.1314 | 0.026940 | 8.1295 | 6.4571 | 0.033900 |
| qwen2.5 | 175 | 1.0870 | 4.7232 | 4.7771 | 0.000669 | 7.0647 | 5.6114 | 0.000786 |
| mistral-7b | 193 | 1.1988 | 5.3729 | 4.9275 | not priced | 7.4964 | 5.3990 | not priced |
| deepseek-v3 | 174 | 1.0807 | 2.8475 | 2.8966 | 0.000136 | 2.7626 | 2.2069 | 0.000104 |
| sarvam-1 | 206 | 1.2795 | 1.3220 | 1.1359 | not priced | 1.7626 | 1.1893 | not priced |

## Routing recommendations (lowest measured premium)

- hi: route to **sarvam-1** (post-routing premium 1.1359). The post-routing premium is the recommended tokenizer's own counted premium on the same samples.
- bn: route to **sarvam-1** (post-routing premium 1.1893). The post-routing premium is the recommended tokenizer's own counted premium on the same samples.

## Unmeasured tokenizers

- **kimi-k2** — status: unmeasured. the publisher's repository ships no tokenizer.json at the standard path (HTTP 404, verified 2026-12-03), so there is no standard file to load

## Limits of this report

- Token counts are exact counts from the named tokenizers over the samples as supplied; an independent direct count with the same tokenizer reproduces them.
- Dollar figures are exact given the stated published prices; they move if the publisher's price moves.
- A language premium is inflation set by the tokenizer: the same content priced by the token. It is not a measure of anything the traffic did wrong.
- Latency appears only as the proxy described above.
- A lower-premium route is a cost recommendation. What a route change does to the answers an application gives is a separate evaluation on the builder's own test set, outside this tool.
