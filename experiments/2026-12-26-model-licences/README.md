# Licences of the 36 open models we ran in December 2026

What the licence field of each model page says, which base model it names, whether the repository holds a licence file, and the exact version we looked at.

| Licence field | Models |
|---|---:|
| `apache-2.0` | 18 |
| `mit` | 11 |
| `other` | 4 |
| empty | 2 |
| `gemma` | 1 |

Of the 29 models under MIT or Apache 2.0, 22 have only the field and no licence file.

The four models with `other` have four different meanings: tests only (Topqir), free below a yearly revenue of $500,000 (Drama 3), research and non-commercial with an exception for creators (Higgs TTS 3), and no text at all (kazakh-e5-rag-embedding).

Article: https://prem.agmind.dev/guides/open-model-licences-for-business/

## Conditions

- Read on 26 December 2026 from the public API of Hugging Face. Our own models are left out.
- We ran some of these models in a converted form (GGUF, MLX or another class of the same weights). The table is about the original.
- The meaning of the custom licences was read by us in their texts. It is not legal advice.

## Files

- `licences.json`: one record per model.
- `get.py`: asks the Hub again and counts; `python get.py count` only recounts the file, no network needed.
