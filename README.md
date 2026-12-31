# agmind-lab — evidence archive

The raw evidence behind every number published at [agmind.ai](https://agmind.ai/).

Each directory under `runs/` is one measurement run's **evidence bundle**,
exactly as the harness sealed it. 13 bundles are an exception: they are
published in a redacted edition, with a login name taken out of a path
([REDACTION.md](REDACTION.md)). A bundle holds:

```text
runs/<run-id>/
  manifest.json     cell identity: system, runtime image tag, model path,
                    workload@revision, operating settings, launch command.
                    Runtime image DIGESTS and model artifact SHA-256 are
                    pinned in catalog/runtimes/ and catalog/models/ — the
                    bundle names them by catalog id.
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


## Small experiments

[`experiments/`](experiments) holds the small ones: one folder is one question, with the raw records, a script that counts the
published table again and the limits of the run. They are not sealed runs and not in the claim registry. A few to start with:

- [Five embedding models in 122 languages](https://agmind.ai/reports/embedding-models-122-languages/), the place of the right passage for every question
- [Seven rerankers on Russian questions](https://agmind.ai/reports/russian-rerankers-test/), every score saved
- [A small search model for your own language](https://agmind.ai/reports/train-search-model-any-language/): one script, trained on one laptop
- [Do multilingual-e5 models need their prefixes?](https://agmind.ai/reports/multilingual-e5-query-passage-prefix/)
- [Which ready GGUF files of multilingual-e5-small work](https://agmind.ai/reports/multilingual-e5-small-gguf-llama-cpp/), and which load without an error and find nothing

[The whole list](experiments/README.md)

## Headline results (from the sealed evidence)

Measured on **AMD Ryzen AI Max+ 395 / Radeon 8060S (gfx1151, Strix Halo)**, llama.cpp pinned by image digest, Qwen3.6-35B-A3B pinned by artifact hash — every number re-derived from raw run records in CI:

| Question | Measured answer |
| --- | --- |
| llama.cpp **Vulkan vs ROCm** decode | 15.9 vs 18.7 ms/token ([claim](https://agmind.ai/compare/llamacpp-vulkan-vs-rocm-strix-halo/)) |
| **Prompt cache**: 2nd question over a 32k doc | 860 ms vs 33,728 ms cache off ([claim](https://agmind.ai/compare/prompt-cache-on-vs-off-doc-session/)) |
| **Reasoning on vs off**, time to first answer token | 20,191 ms vs 210 ms at equal task success ([claim](https://agmind.ai/compare/thinking-vs-no-thinking-qwen36/)) |
| **Concurrency ladder** c1/c4/c8, first answer token | 210 / 338 / 865 ms, 100% completion ([report](https://agmind.ai/reports/concurrency-capacity-strix-halo/)) |

Full table of all 46 claims: [RESULTS.md](RESULTS.md) · machine-readable: [claims.json](https://agmind.ai/claims.json)

## Verify a number yourself

The published values themselves are snapshotted in [`claims.json`](claims.json)
(same content as https://agmind.ai/claims.json), so verification closes offline:
derive, then compare against the snapshot. In the SQL files, the `$runs`
placeholder stands for the DuckDB `read_json_auto([...])` list of the claim's
run records — `requests.jsonl` per run, or `quality.jsonl` when the claim's
query declares `"source": "quality"`.

```sh
# pick a claim, e.g. catalog/claims/strix.qwen36.docsession.c1.ttft-q2-32k-cache.json
# it names run_ids and a sql file; run the SQL over those runs' records:
duckdb -c "SELECT median(ttft_ms) FROM read_json_auto(['runs/run-20260803-ds-cache-a/requests.jsonl', 'runs/run-20260803-ds-cache-a-r2/requests.jsonl', 'runs/run-20260803-ds-cache-a-r3/requests.jsonl']) WHERE ok AND item_id='en-32k-q2'"
```

## Honesty notes

- **Invalid and failed runs are preserved**, marked with their reason —
  never deleted. A rerun gets a new run ID.
- Checksums prove that a bundle matches the edition published here. For the 13
  redacted bundles that is the redacted edition, not the original. They do
  not prove the operator ran the test honestly — that is what the open
  harness and external reproduction are for:
  [agmind-bench](https://github.com/botAGI/agmind-bench).
- Manifests record the launch commands, including local filesystem paths on
  the lab machines. That is provenance, not configuration advice. The node-a
  runs use the neutral `/var/lib/agmind/models`; the 13 node-b manifests show
  `/home/REDACTED/agmind-models`, where `REDACTED` stands for a login name
  that was taken out.
- Sealed bundles are not edited after publication, with that one exception.
  The 13 bundles are a redacted edition of December 2026: the login name in
  the launch command and the checksum of that manifest changed, in every
  version of this history. Records, metrics, logs and published numbers did
  not. [REDACTION.md](REDACTION.md) lists the bundles.

## License

Data and metadata: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Attribute as "AGmind Systems Lab, agmind.ai".
