# Experiments, December 2026

Small experiments of the AGmind lab. One folder is one question. Every folder has the records, a script that counts the published table again, and the conditions and limits of the run. The folders about tricks played on agents hold the result of every try and no ready-made trap. They are not part of the sealed runs in [`runs/`](../runs) and not in the claim registry: most of them are single runs.

| Folder | Question | Article |
|---|---|---|
| [2026-12-16-agents-hidden-instructions](2026-12-16-agents-hidden-instructions) | Do AI agents tell you that a letter tried to command them? | [read](https://agmind.ai/reports/ai-agents-hidden-instructions-email/) |
| [2026-12-17-are-you-sure](2026-12-17-are-you-sure) | What does "are you sure?" do to a model's answer? | [read](https://agmind.ai/reports/ask-llm-are-you-sure/) |
| [2026-12-17-letter-ban](2026-12-17-letter-ban) | A request in the prompt or a grammar: which one really forbids a letter? | [read](https://agmind.ai/reports/llm-letter-ban-prompt-vs-grammar/) |
| [2026-12-17-ternary-27b-6gb](2026-12-17-ternary-27b-6gb) | What does a 27B model lose when it is squeezed into 6 GB? | [read](https://agmind.ai/reports/27b-ternary-model-6gb/) |
| [2026-12-17-three-cashiers](2026-12-17-three-cashiers) | How many times will three agents sell the last item? | [read](https://agmind.ai/reports/ai-agents-race-condition-stock/) |
| [2026-12-17-two-llm-haggle](2026-12-17-two-llm-haggle) | Do two models keep their price limits when they haggle? | [read](https://agmind.ai/reports/llm-agents-negotiation-price-limits/) |
| [2026-12-23-chatgpt-random](2026-12-23-chatgpt-random) | How random is ChatGPT? | [read](https://agmind.ai/reports/is-chatgpt-random/) |
| [2026-12-23-gui-agent-tablet-traps](2026-12-23-gui-agent-tablet-traps) | Which traps catch a model that taps the screen itself? | [read](https://agmind.ai/reports/local-gui-agent-tablet-traps/) |
| [2026-12-24-russian-tts-stress](2026-12-24-russian-tts-stress) | Where do two open voices put the wrong stress in Russian? | [read](https://agmind.ai/reports/local-russian-tts-stress/) |
| [2026-12-25-chatgpt-gift-advice](2026-12-25-chatgpt-gift-advice) | Does ChatGPT give everyone the same advice? | [read](https://agmind.ai/reports/chatgpt-same-advice-everyone/) |
| [2026-12-26-e5-small-gguf-files](2026-12-26-e5-small-gguf-files) | Which ready GGUF files of multilingual-e5-small work in llama.cpp? | [read](https://agmind.ai/reports/multilingual-e5-small-gguf-llama-cpp/) |
| [2026-12-26-llama-cpp-embeddings](2026-12-26-llama-cpp-embeddings) | Which flags let llama-server embed a long text? | [read](https://agmind.ai/reports/llama-cpp-embeddings-input-too-large/) |
| [2026-12-26-model-licences](2026-12-26-model-licences) | Which of the 36 open models we ran may be used at work? | [read](https://prem.agmind.dev/guides/open-model-licences-for-business/) |
| [2026-12-26-russian-search](2026-12-26-russian-search) | Keywords, embeddings, rerankers and query expansion on Russian questions | [search](https://agmind.ai/reports/bm25-or-embeddings-russian-search/), [rerankers](https://agmind.ai/reports/russian-rerankers-test/), [qmd in Russian](https://agmind.ai/reports/qmd-russian-search/), [qmd expansion](https://agmind.ai/reports/qmd-query-expansion-600-tokens/) |
| [2026-12-26-search-in-many-languages](2026-12-26-search-in-many-languages) | Five embedding models in 122 languages; Armenian, Georgian, Kazakh and Uzbek up close | [table](https://agmind.ai/reports/embedding-models-122-languages/), [Armenian](https://agmind.ai/reports/armenian-embedding-model/), [Georgian](https://agmind.ai/reports/georgian-embedding-model/), [Kazakh](https://agmind.ai/reports/kazakh-embedding-model/), [Uzbek](https://agmind.ai/reports/uzbek-embedding-model/) |
| [2026-12-26-small-search-model](2026-12-26-small-search-model) | A small search model for one language, trained on a laptop | [recipe](https://agmind.ai/reports/train-search-model-any-language/) |
| [2026-12-26-thank-you-energy](2026-12-26-thank-you-energy) | What does a "thank you" cost a local model, and how did we get it wrong first? | [read](https://agmind.ai/reports/thank-you-llm-energy/) |
| [2026-12-27-empty-answers](2026-12-27-empty-answers) | How many tokens does a thinking model need before it answers? | [read](https://agmind.ai/reports/max-tokens-reasoning-model/) |
| [2026-12-28-muse-glimmer-12gb](2026-12-28-muse-glimmer-12gb) | Does Muse Glimmer 1.5 30B fit into a 12 GB laptop GPU, and is Qwen4-35B-A3B the better choice there? | [read](https://agmind.ai/reports/muse-glimmer-1-5-30b-12gb-gpu/), [against Qwen4](https://agmind.ai/reports/muse-glimmer-or-qwen4-35b-12gb-gpu/) |
| [2026-12-29-qwen4-russian-fixes](2026-12-29-qwen4-russian-fixes) | Which fix keeps English and Chinese words out of the Russian of Qwen4-35B-A3B? | [read](https://agmind.ai/reports/qwen4-35b-a3b-language-mixing-russian-fix/) |
| [2026-12-29-russian-12gb-models](2026-12-29-russian-12gb-models) | Which local model writes Russian on a 12 GB graphics card? | [read](https://agmind.ai/reports/local-llm-russian-12gb-gpu/) |
| [2026-12-29-nemochonk-95b-12gb](2026-12-29-nemochonk-95b-12gb) | Can Mistral 5 Nano (NemoChonk 95B) run on a 12 GB card with 32 GB of RAM? | [read](https://agmind.ai/reports/mistral-5-nano-nemochonk-95b-12gb-gpu/) |

License: CC BY 4.0, as the rest of the repository. Test sets of other people keep their own terms; each folder says where to get them and does not copy them.

Found a mistake? Open an issue with the folder name and your number.
