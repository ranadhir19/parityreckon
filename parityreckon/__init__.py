"""parityreckon — an exact auditor for tokenizer language premiums.

Measures fertility and the tokenization premium per language x per
tokenizer over language-attributed samples, prices the samples at
stated published prices, and recommends the lowest-premium measured
route per language, with the post-routing premium counted on the same
samples. Counts only; a tokenizer that cannot be loaded is reported
UNMEASURED, never estimated.
"""

__version__ = "1.0.0"
