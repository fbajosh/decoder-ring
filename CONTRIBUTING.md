# Contributing to DecoderRing

A single verified field is useful. Include enough context for another person to repeat the comparison.

## Suggested report

- **Hardware and software** — model, firmware version if known, client platform.
- **Source** — history, live notification, phone export or another independent reference.
- **Field** — record ID in decimal and hex, offset from the record body, type, byte order and units.
- **Evidence** — matching rule, mismatches, missing values and boundary cases. Omit exact counts if they reveal session length or a personal pattern.
- **Confidence** — observed directly, matched against an export, inferred or unresolved.
- **Example** — a minimal synthetic value with the expected interpretation.

## Keep private material out of Git

Keep captures and exports outside this folder. Never submit screenshots of a scan, raw Bluetooth logs, original packet headers, real timelines, health exports, database files, backups, pairing material, device names with suffixes or identifiers. Date shifting alone cannot anonymize a recording. Use invented values and reconstruct only the layout under discussion.

Run `python3 -m unittest discover -s examples -v`, then review `git diff --cached` before committing. The ignore file uses an allowlist as a second precaution. It cannot detect private data pasted into a permitted file.

Write explanations and examples in your own words and code. Link to upstream work and identify which claims it supports. Contributions should be suitable for distribution under this repository’s [MIT license](LICENSE).
