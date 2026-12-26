# Does ChatGPT give everyone the same advice?

"What should I give my wife, my husband, my mother for the New Year?" in fresh conversations with two versions of ChatGPT. Then the same question with a trick: first write down ten gifts anyone would suggest, then give the eleventh.

| Question | Answers | Most frequent |
|---|---:|---|
| Mother | 80 | scarf 52, photo book 24, blanket 4 |
| Wife | 80 | photo book 35, scarf 26, pendant 10 |
| Husband | 40 | scarf 11, sweater 10, thermo mug 10 |
| Mother, the eleventh gift | 80 | none of the three above |

Article: https://agmind.ai/reports/chatgpt-same-advice-everyone/

## Conditions

- 25 December 2026, `gpt-6.3-astra` and `gpt-6.2-sol` through the ChatGPT subscription, half of the answers each, a new conversation for every answer, no memory.
- The prompts and the answers are in Russian: see `question.json` in every folder.
- The app with its memory was not tested; it knows more about you and may answer differently.

## Files

- `01-wife` … `07-mom-11`: `question.json` and `answers.jsonl`. The question about the mother was asked in two portions: `03-mom` and `06-mom-more`.
- `count.py`: recounts everything. Wordings of one gift ("cashmere scarf", "warm scarf") are joined there by a visible list.
