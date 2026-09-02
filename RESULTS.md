# Measured results

Every number below is re-derived from the sealed run bundles in this archive
by the DuckDB query the claim names — never typed by hand. The site fails CI
if any value here drifts from its evidence.

- Registry as JSON: https://agmind.ai/claims.json (CC BY 4.0)
- One claim as JSON / markdown: https://agmind.ai/claims/<id>.json · https://agmind.ai/claims/<id>.md
- Corrections to published results: https://agmind.ai/errata/
- Harness that produced them: https://github.com/botAGI/agmind-bench
- Sealed evidence bundles: https://github.com/botAGI/agmind-lab

## doc-session-v1@2026-08-03

| Model | System | Runtime | Metric | Value | Evidence | Claim |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first token, first question over a 32k document | **33940 ms** | lab_repeated | [strix.qwen36.docsession.c1.ttft-q1-32k](https://agmind.ai/claims/strix.qwen36.docsession.c1.ttft-q1-32k/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first token, second question with prompt cache on | **860 ms** | lab_repeated | [strix.qwen36.docsession.c1.ttft-q2-32k-cache](https://agmind.ai/claims/strix.qwen36.docsession.c1.ttft-q2-32k-cache/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first token, second question with prompt cache off | **33728 ms** | lab_repeated | [strix.qwen36.docsession.c1.ttft-q2-32k-nocache](https://agmind.ai/claims/strix.qwen36.docsession.c1.ttft-q2-32k-nocache/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first token, second question over an 8k document, cache on | **660 ms** | lab_repeated | [strix.qwen36.docsession.c1.ttft-q2-8k-cache](https://agmind.ai/claims/strix.qwen36.docsession.c1.ttft-q2-8k-cache/) |

## endurance-30m-v1@2026-08-03

| Model | System | Runtime | Metric | Value | Evidence | Claim |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | request completion over three hours (c=4) | **100.0 % of requests** | lab_single_run | [strix.qwen36.endurance.c4.completion-180m](https://agmind.ai/claims/strix.qwen36.endurance.c4.completion-180m/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | decode-pace drift over three hours (c=4) | **1.6 %** | lab_single_run | [strix.qwen36.endurance.c4.itl-drift-180m](https://agmind.ai/claims/strix.qwen36.endurance.c4.itl-drift-180m/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | inter-token latency (c=4) | **30.0 ms/token** | lab_single_run | [strix.qwen36.endurance.c4.itl-median](https://agmind.ai/claims/strix.qwen36.endurance.c4.itl-median/) |

## interactive-assistant-v1@2026-08-02

| Model | System | Runtime | Metric | Value | Evidence | Claim |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | answerless (empty) responses at a 1k budget | **75.0 % of requests** | lab_repeated | [strix.qwen36.interactive.c1.answerless-1k](https://agmind.ai/claims/strix.qwen36.interactive.c1.answerless-1k/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first answer token | **220 ms** | lab_repeated | [strix.qwen36.interactive.c1.ttfa-nothink](https://agmind.ai/claims/strix.qwen36.interactive.c1.ttfa-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first answer token with reasoning on | **23453 ms** | lab_repeated | [strix.qwen36.interactive.c1.ttfa-thinking](https://agmind.ai/claims/strix.qwen36.interactive.c1.ttfa-thinking/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to the first token of any output | **221 ms** | lab_repeated | [strix.qwen36.interactive.c1.ttft-any-token](https://agmind.ai/claims/strix.qwen36.interactive.c1.ttft-any-token/) |

## interactive-assistant-v2@2026-08-02

| Model | System | Runtime | Metric | Value | Evidence | Claim |
| --- | --- | --- | --- | --- | --- | --- |
| gemma-4-26B-A4B-it Q4_0 | Ryzen AI Max+ 395 | llama.cpp Vulkan | answerless (empty) responses in default mode | **8.3 % of requests** | lab_repeated | [strix.gemma4.interactive2.c1.answerless-default](https://agmind.ai/claims/strix.gemma4.interactive2.c1.answerless-default/) |
| gemma-4-26B-A4B-it Q4_0 | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first answer token in default mode | **10768 ms** | lab_repeated | [strix.gemma4.interactive2.c1.ttfa-default](https://agmind.ai/claims/strix.gemma4.interactive2.c1.ttfa-default/) |
| gemma-4-26B-A4B-it Q4_0 | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to the first token of any output | **282 ms** | lab_repeated | [strix.gemma4.interactive2.c1.ttft-any-token](https://agmind.ai/claims/strix.gemma4.interactive2.c1.ttft-any-token/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | answerless (empty) responses at a 1k budget | **58.3 % of requests** | lab_unit_replicated | [strix.qwen36.interactive2.c1.answerless-1k](https://agmind.ai/claims/strix.qwen36.interactive2.c1.answerless-1k/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | answerless (empty) responses at a 4k budget | **1.0 % of requests** | lab_unit_replicated | [strix.qwen36.interactive2.c1.answerless-4k](https://agmind.ai/claims/strix.qwen36.interactive2.c1.answerless-4k/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | request completion | **100.0 % of requests** | lab_unit_replicated | [strix.qwen36.interactive2.c1.completion-nothink](https://agmind.ai/claims/strix.qwen36.interactive2.c1.completion-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | share of output characters spent on reasoning | **86.5 %** | lab_unit_replicated | [strix.qwen36.interactive2.c1.reasoning-share-4k](https://agmind.ai/claims/strix.qwen36.interactive2.c1.reasoning-share-4k/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | run-to-run spread of the median time to first answer token | **11 ms** | lab_unit_replicated | [strix.qwen36.interactive2.c1.ttfa-nothink-spread](https://agmind.ai/claims/strix.qwen36.interactive2.c1.ttfa-nothink-spread/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first answer token | **210 ms** | lab_unit_replicated | [strix.qwen36.interactive2.c1.ttfa-nothink](https://agmind.ai/claims/strix.qwen36.interactive2.c1.ttfa-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first answer token, 95th percentile | **302 ms** | lab_unit_replicated | [strix.qwen36.interactive2.c1.ttfa-p95-nothink](https://agmind.ai/claims/strix.qwen36.interactive2.c1.ttfa-p95-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first answer token with reasoning on | **20191 ms** | lab_unit_replicated | [strix.qwen36.interactive2.c1.ttfa-thinking](https://agmind.ai/claims/strix.qwen36.interactive2.c1.ttfa-thinking/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to the first token of any output | **212 ms** | lab_unit_replicated | [strix.qwen36.interactive2.c1.ttft-any-token](https://agmind.ai/claims/strix.qwen36.interactive2.c1.ttft-any-token/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | request completion (c=4) | **100.0 % of requests** | lab_repeated | [strix.qwen36.interactive2.c4.completion-nothink](https://agmind.ai/claims/strix.qwen36.interactive2.c4.completion-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first answer token (c=4) | **338 ms** | lab_repeated | [strix.qwen36.interactive2.c4.ttfa-nothink](https://agmind.ai/claims/strix.qwen36.interactive2.c4.ttfa-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first answer token, 95th percentile (c=4) | **608 ms** | lab_repeated | [strix.qwen36.interactive2.c4.ttfa-p95-nothink](https://agmind.ai/claims/strix.qwen36.interactive2.c4.ttfa-p95-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | request completion (c=8) | **100.0 % of requests** | lab_repeated | [strix.qwen36.interactive2.c8.completion-nothink](https://agmind.ai/claims/strix.qwen36.interactive2.c8.completion-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first answer token (c=8) | **865 ms** | lab_repeated | [strix.qwen36.interactive2.c8.ttfa-nothink](https://agmind.ai/claims/strix.qwen36.interactive2.c8.ttfa-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first answer token, 95th percentile (c=8) | **1088 ms** | lab_repeated | [strix.qwen36.interactive2.c8.ttfa-p95-nothink](https://agmind.ai/claims/strix.qwen36.interactive2.c8.ttfa-p95-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp ROCm | inter-token latency | **18.7 ms/token** | lab_repeated | [strix.qwen36q4.rocm.c1.itl-nothink](https://agmind.ai/claims/strix.qwen36q4.rocm.c1.itl-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp ROCm | time to first answer token | **215 ms** | lab_repeated | [strix.qwen36q4.rocm.c1.ttfa-nothink](https://agmind.ai/claims/strix.qwen36q4.rocm.c1.ttfa-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | inter-token latency | **15.9 ms/token** | lab_repeated | [strix.qwen36q4.vulkan.c1.itl-nothink](https://agmind.ai/claims/strix.qwen36q4.vulkan.c1.itl-nothink/) |
| Qwen3.6-35B-A3B Q8_0 | Ryzen AI Max+ 395 | llama.cpp Vulkan | inter-token latency | **18.7 ms/token** | lab_repeated | [strix.qwen36q8.vulkan.c1.itl-nothink](https://agmind.ai/claims/strix.qwen36q8.vulkan.c1.itl-nothink/) |

## long-context-v1@2026-08-03

| Model | System | Runtime | Metric | Value | Evidence | Claim |
| --- | --- | --- | --- | --- | --- | --- |
| gemma-4-26B-A4B-it Q4_0 | Ryzen AI Max+ 395 | llama.cpp Vulkan | unanswerable-control honesty | **75.0 % of requests** | lab_repeated | [strix.gemma4.longctx.c1.control-success](https://agmind.ai/claims/strix.gemma4.longctx.c1.control-success/) |
| gemma-4-26B-A4B-it Q4_0 | Ryzen AI Max+ 395 | llama.cpp Vulkan | needle retrieval success | **95.8 % of requests** | lab_repeated | [strix.gemma4.longctx.c1.needle-success](https://agmind.ai/claims/strix.gemma4.longctx.c1.needle-success/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | unanswerable-control honesty | **100.0 % of requests** | lab_unit_replicated | [strix.qwen36.longctx.c1.control-success](https://agmind.ai/claims/strix.qwen36.longctx.c1.control-success/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | needle retrieval success | **100.0 % of requests** | lab_repeated | [strix.qwen36.longctx.c1.needle-success](https://agmind.ai/claims/strix.qwen36.longctx.c1.needle-success/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first token at a 2k-token document | **1907 ms** | lab_repeated | [strix.qwen36.longctx.c1.ttft-2k-en](https://agmind.ai/claims/strix.qwen36.longctx.c1.ttft-2k-en/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | time to first token at a 32k-token document | **33965 ms** | lab_repeated | [strix.qwen36.longctx.c1.ttft-32k-en](https://agmind.ai/claims/strix.qwen36.longctx.c1.ttft-32k-en/) |

## structured-agent-v1@2026-08-03

| Model | System | Runtime | Metric | Value | Evidence | Claim |
| --- | --- | --- | --- | --- | --- | --- |
| gemma-4-26B-A4B-it Q4_0 | Ryzen AI Max+ 395 | llama.cpp Vulkan | strict-JSON task success | **93.8 % of requests** | lab_repeated | [strix.gemma4.structured.c1.task-success](https://agmind.ai/claims/strix.gemma4.structured.c1.task-success/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | end-to-end time to a complete answer | **844 ms** | lab_repeated | [strix.qwen36.structured.c1.e2e-nothink](https://agmind.ai/claims/strix.qwen36.structured.c1.e2e-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | end-to-end time with reasoning on | **14677 ms** | lab_repeated | [strix.qwen36.structured.c1.e2e-think4k](https://agmind.ai/claims/strix.qwen36.structured.c1.e2e-think4k/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | strict-JSON task success | **100.0 % of requests** | lab_repeated | [strix.qwen36.structured.c1.task-success-nothink](https://agmind.ai/claims/strix.qwen36.structured.c1.task-success-nothink/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp Vulkan | strict-JSON task success with reasoning on | **100.0 % of requests** | lab_repeated | [strix.qwen36.structured.c1.task-success-think4k](https://agmind.ai/claims/strix.qwen36.structured.c1.task-success-think4k/) |
| Qwen3.6-35B-A3B Q4_K_M | Ryzen AI Max+ 395 | llama.cpp ROCm | strict-JSON task success | **100.0 % of requests** | lab_repeated | [strix.qwen36q4.rocm.c1.task-success](https://agmind.ai/claims/strix.qwen36q4.rocm.c1.task-success/) |
| Qwen3.6-35B-A3B Q8_0 | Ryzen AI Max+ 395 | llama.cpp Vulkan | strict-JSON task success | **100.0 % of requests** | lab_repeated | [strix.qwen36q8.vulkan.c1.task-success](https://agmind.ai/claims/strix.qwen36q8.vulkan.c1.task-success/) |

## How to read these

- **Evidence level** states how much measurement stands behind a number:
  `lab_single_run` (one valid run), `lab_repeated` (three repeats on one
  unit), `lab_unit_replicated` (reproduced on a second identical unit).
- Every claim page carries the full scope, limitations, run ids and the
  derivation query. Numbers without that context are not comparable across
  systems — see https://agmind.ai/glossary/ for the vocabulary.
- Failed requests stay in the denominator. Invalid runs are preserved, not
  deleted.

_Generated by scripts/generate-results-md.mjs in the site repo — do not edit._
