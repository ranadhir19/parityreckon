# DRAFT — AI Engineering course: lesson arc outline (tokenizer economics)

Status: DRAFT outline for the AI Engineering course. Not published.
Companion tool: parityreckon (this repository). Source study:
TOKENIZER_FAIRNESS_STUDY_2026-12-03. The FDE course gets one
cross-referencing field-case lesson ("the localization bill") rather
than this arc; that lesson is outlined at the end.

## Arc: "The language tax: tokenizer economics in production"

Audience: engineers who can already call a model API and read a bill.
Thread skill: measure before you argue — every claim in the arc is a
count the student reproduces live.

### Lesson 1 — The tax, measured live
- Cold open: one sentence, three languages, six tokenizers, counted on
  screen. The spread (Hindi 1.57×–4.76×, Bengali 1.70×–5.80× on
  FLORES-200) is the hook.
- Concepts: BPE vocabularies are learned from corpora; corpus mix sets
  the per-language price of a token. Fertility and premium, defined
  (Petrov et al. 2023), computed by hand on a 3-sentence corpus.
- Lab: run parityreckon on the built-in app-traffic corpus; read the
  report; find the UNMEASURED row and explain why it is there.

### Lesson 2 — Reading your own traffic by language
- Why no dashboard shows the tax: logs record tokens, not language.
- Language attribution options: existing tags, script detection for
  Devanagari/Bengali, language ID for Latin-script traffic.
- Lab: JSONL mode over a supplied synthetic traffic file; compute the
  blended premium of a mixed-language workload; price it at two routes.

### Lesson 3 — Fixes, re-measured
- Routing by tokenizer fit: the Sarvam-1 row (1.14×/1.27×) as the
  worked example; routing tables per language.
- English-anchored compact system prompts: measure the prompt-side
  premium before/after on the same samples.
- Context arithmetic: window ÷ premium; what a 128k window holds in
  Bengali on a cl100k-class tokenizer.
- Lab: change one route, re-run the identical audit, diff the reports.

### Lesson 4 — What the numbers do not tell you
- The audit's limits, from its own report: counts exact, dollars exact
  at stated prices, latency a proxy only.
- A route change is a cost recommendation; its effect on the answers
  an application gives is a separate evaluation on the builder's own
  test set. How to build that check (held-out prompts per language,
  scored before/after) without confusing it with the cost audit.
- Close: the pre-registered banned-claims list as a professional
  habit — a measurement tool that stays inside what it measures.

### Assessment
- Capstone: given a mixed-language traffic file and a price table,
  produce an audit report, a routing recommendation with counted
  post-routing premiums, and a one-paragraph limits note. Marked
  against the parityreckon reference output on the same file.

## Cross-reference (FDE course, one lesson)
"The localization bill": a working English product ships to
Hindi-first users; the bill arrives at ~the premium × the English
estimate; the discovery, the measurement, and the routing fix as a
field case. Points back to this arc for the lab work.
