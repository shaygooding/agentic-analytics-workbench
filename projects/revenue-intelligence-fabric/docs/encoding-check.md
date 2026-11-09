# Encoding check (step 6e)

**Date:** 2026-11-08
**Script:** `analysis/02_check_encoding.py`

## Question
The raw profile showed "Â£" in some descriptions, which suggests a decoding
mismatch (UTF-8 text read as Latin-1). The bronze DQ check found 0 cases.
Is an encoding fix needed in silver?

## Result (bronze_online_retail)
| Check | Rows |
|---|---:|
| Descriptions with a clean '£' | 79 |
| Descriptions with a stray 'Â' | 0 |

All examples are gift voucher descriptions (e.g. "Dotcomgiftshop Gift Voucher £20.00").

## Decision
No encoding fix is needed. The "Â£" came from how the profile script read the file,
not from the data. The bronze loader reads the CSV correctly.
Cleaning rule "fix Â£ → £" is marked **not needed**.