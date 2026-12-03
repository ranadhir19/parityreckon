# DRAFT — LinkedIn post (do not publish from this file)

Status: DRAFT, written 2026-12-03 per the post policy (why first;
what is next and how it helps; simple explanation; results and their
meaning; public reference linked). The repository link becomes the
public reference once the repo is live. Suggested media: a bar chart
of the premium table below (graphical post, per policy).

---

Your Hindi users pay more for the same product than your English
users — and the charge is set before the model reads a single word.

Every LLM API bills per token. A tokenizer's vocabulary is learned
from its training corpus, and those corpora are mostly English, so
Hindi and Bengali text breaks into far more tokens than the same
content in English. Same meaning, more tokens, bigger bill — and no
dashboard shows it, because no log records language.

So I built a small auditor to measure it exactly, and a probe to check
the auditor before I trusted it.

**parityreckon** takes language-attributed samples, counts tokens per
language per tokenizer, and reports the premium: tokens in a language
divided by tokens in English for the same text. It prices the samples
at published rates and recommends, per language, the route with the
lowest counted premium. A tokenizer it cannot load is reported
UNMEASURED, never estimated.

On FLORES-200 (1,012 matched sentences), the premiums for Hindi /
Bengali:

- cl100k_base: 4.76× / 5.80× (Petrov et al. published 4.79× / 5.84×)
- Qwen2.5: 4.42× / 5.03×
- o200k_base: 1.57× / 1.70×
- DeepSeek-V3: 2.79× / 2.02×
- Sarvam-1: 1.14× / 1.27×

Before publishing any of this, the auditor itself had to pass a
frozen probe: an independently written counter re-counted every one
of the 36 corpus × tokenizer × language cells. It matched to the
token. The routing picks matched the counted minimum in every cell.
The one tokenizer with no loadable file is flagged in the report, not
filled in.

What this means in practice: the premium is a routing decision you
already made without knowing it. Routing Hindi traffic from a
cl100k-class tokenizer to an Indic-fit vocabulary cuts its token count
roughly fourfold — counted, not promised. What a route change does to
the answers your app gives is a separate evaluation on your own test
set; this tool measures cost, and its report template refuses to say
more than that.

What I am looking for next: builders serving Hindi- or Bengali-first
users on per-token APIs, willing to run the audit on their own traffic
samples and share what their blended premium turns out to be. That
number — per app, per route — is the dataset this topic is missing.

Code, probe record and regression set: https://github.com/ranadhir19/parityreckon
