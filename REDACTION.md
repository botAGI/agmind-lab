# Redacted bundles

13 evidence bundles in `runs/` are published in a redacted edition, made in December 2026. The login name of a lab machine stood in a directory path in their manifests. It told a reader nothing about the measurement, so it was taken out. Nothing that was measured is different.

## What was changed

In every version of this repository's history, from the first one of 3 August 2026 on:

- `manifest.json` of the 13 bundles, field `command`: the login name in the mounted path is replaced by the word `REDACTED`. `/home/REDACTED/agmind-models` is a placeholder, not a directory that exists.
- `sha256sums.txt` of the same bundles: one line, the checksum of `manifest.json`.
- `README.md`: the same path, where the text quotes it.

## What was not changed

- `requests.jsonl`, `quality.jsonl`, `metrics.json` and `server.log` of these bundles, byte for byte.
- All files of all other bundles.
- The results. No run was repeated or counted again, and every published number stands on the same records as before.

## What the checksums prove now

For these 13 bundles `sha256sums.txt` proves that a copy matches the redacted edition. It is not the list the harness sealed, because one of its lines is new. The originals are kept by the lab and are not published. For all other bundles it is still the list the harness sealed.

## Older versions

Ten of the 13 bundles are in the first version of this history, all 13 from the second one on. The README and the commit messages of 3 August to 29 December 2026 were written before the redaction. Where they say that a bundle is "exactly as the harness sealed it" or that sealed bundles are "never edited retroactively", they speak about the originals.

## The bundles

- `run-20260803-end-c4-b`
- `run-20260803-v2-budget1k-b`
- `run-20260803-v2-budget1k-b-r2`
- `run-20260803-v2-budget1k-b-r3`
- `run-20260803-v2-budget4k-b`
- `run-20260803-v2-budget4k-b-r2`
- `run-20260803-v2-budget4k-b-r3`
- `run-20260803-v2-nothink-b`
- `run-20260803-v2-nothink-b-r2`
- `run-20260803-v2-nothink-b-r3`
- `run-20260805-lc-nothink-b`
- `run-20260805-lc-nothink-b-r2`
- `run-20260805-lc-nothink-b-r3`
