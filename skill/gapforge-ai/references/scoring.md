# Scoring reference

GapForge groups signals by token overlap and assigns a bounded 1–100 score.
The score increases with occurrence count, distinct source count, and signal
strength. Missing-capability language, product demand, corrections, failures,
and automation requests receive different weights.

Estimated coverage compares opportunity tokens with installed skill names and
descriptions. Coverage reduces the opportunity score because an existing skill
may already address the request.

Limitations:

- Token overlap is deterministic, not semantic understanding.
- Chinese text is approximated with short character n-grams.
- Export formats vary and some messages may not be extracted.
- Rankings do not measure willingness to pay.
- Deterministic redaction cannot identify every confidential business fact.
