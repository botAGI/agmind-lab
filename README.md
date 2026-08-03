# agmind-lab — evidence archive

The raw evidence behind every number published at [agmind.ai](https://agmind.ai/).

Each directory under `runs/` is one measurement run's **evidence bundle**,
exactly as the harness sealed it:

```text
runs/<run-id>/
  manifest.json     full cell identity: system, runtime digest, model hash,
                    workload@revision, operating settings, launch command
  requests.jsonl    one record per request, including failures
  quality.jsonl     per-request quality-gate outcomes
  metrics.json      aggregates computed by the harness
  server.log        runtime output for the run
  sha256sums.txt    checksums of the files above
```

`catalog/` is the registry that ties bundles to published numbers: systems,
runtimes, models, workloads (with frozen corpus hashes), runs, claims and
tested-configuration cards. Every claim names its run IDs and a DuckDB SQL
query; re-running the query against the named runs' `requests.jsonl` or
`quality.jsonl` must reproduce the published value exactly. The site's CI
fails when it does not.

## Verify a number yourself

```sh
# pick a claim, e.g. catalog/claims/strix.qwen36.docsession.c1.ttft-q2-32k-cache.json
# it names run_ids and a sql file; run the SQL over those runs' records:
duckdb -c "SELECT median(ttft_ms) FROM read_json_auto(['runs/run-20260803-ds-cache-a/requests.jsonl', 'runs/run-20260803-ds-cache-a-r2/requests.jsonl', 'runs/run-20260803-ds-cache-a-r3/requests.jsonl']) WHERE ok AND item_id='en-32k-q2'"
```

## Honesty notes

- **Invalid and failed runs are preserved**, marked with their reason —
  never deleted. A rerun gets a new run ID.
- Checksums prove a bundle has not changed since publication here. They do
  not prove the operator ran the test honestly — that is what the open
  harness and external reproduction are for:
  [agmind-bench](https://github.com/botAGI/agmind-bench).
- Manifests record the exact launch commands, including local filesystem
  paths on the lab machines. That is provenance, not configuration advice.

## License

Data and metadata: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Attribute as "AGmind Systems Lab, agmind.ai".
