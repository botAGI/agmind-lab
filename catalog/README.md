# Catalog

Canonical data layer of AGmind Systems Lab (07_DATA_EVIDENCE_AND_CLAIMS).
Every published number on the site derives from records here — never from
text typed into a page.

## Layout

```text
systems/    commercial SKU + physical unit + firmware fingerprint (public alias, never serials)
runtimes/   project + exact commit/version + build digest + backend
models/     repository + revision + artifact SHA-256 + tokenizer/template
workloads/  workload identity: revision, corpus hashes, metric contract, invalid-claim list
runs/       one measurement: system × runtime × model × workload × cell × timestamp
claims/     derived statements: run refs + DuckDB query + scope + limitations
claims/sql/ the derivation queries (one .sql per claim)
cards/      reviewed interpretation of claims for one tested configuration
```

Schemas live in `../schemas/` (JSON Schema 2020-12). Gate: `npm run audit:catalog`
— schema validation, referential integrity, hash requirements, measurement-grade
rules for active claims, comparison-class enforcement. Invalid mini-catalogs in
`../tests/fixtures/invalid/` must each be rejected, proving the gate bites.

## Discipline

- `draft` records may have null hashes/fingerprints — but every gap is explicit
  (`evidence_gaps`), never guessed.
- `active`/`released` records require full identity (hashes, digests, fingerprints).
- Runs are immutable: a repeat gets a new ID; `invalid`/`failed` runs stay.
- 13 node-b bundles are published in a redacted edition under the same run IDs:
  a login name in the launch command of the manifest is replaced by `REDACTED`.
  Nothing was measured again. The `notes` of these runs say so, and
  `REDACTION.md` in agmind-lab lists them.
- An active claim references only measurement-grade runs and exactly one
  workload@revision; cross-system aggregation requires a `comparison_class`.
- Nothing here is deleted to hide a result — states are `superseded`/`retracted`.
