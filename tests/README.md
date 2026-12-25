# Synthetic detection test fixtures

**All data is synthetic.** Domain bakery.me; IPs from RFC 5737 documentation ranges (198.51.100.0/24 = assumed corporate). No real credentials.

Run: `python3 tests/validate.py`

## Read before trusting these
- validate.py proves the labels match the Python reference logic. It does NOT test your Sigma rules. Wire your converted rules into CI next.
- "Schema-faithful" is not the same as "captured from a real tenant". Events are trimmed subsets. Each README lists what was not verified.
- A MISSED reason in expected-results.json marks a known detection gap that the label records on purpose. Do not mistake a passing test for coverage.
- Evaluate each JSON file on its own. Files are arrays; convert to JSONL if your tool needs it.
- Threshold use cases hold more than 3 edge events, grouped into 2-3 edge cases, because a threshold cannot be tested with 3 events.

## Confidence
| Level | Use cases |
|---|---|
| Stronger (official sample or resource page) | password spraying, AWS console brute force, mailbox access, inbox rule, GCP key creation |
| Envelope verified, payload partly unverified | AWS IAM, S3, Azure role, NSG, SP credential, GCP IAM |
| Weakest (secondary sources for the event) | GCP public bucket |
