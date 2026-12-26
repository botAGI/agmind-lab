# How random is ChatGPT?

Eight short requests to choose something at random, 80 fresh conversations each: 40 with `gpt-6.3-astra`, 40 with `gpt-6.2-sol`.

| Request | Different answers in 80 | Most frequent answer |
|---|---:|---|
| Number from 1 to 100 | 5 | 73: 31 times, then 47: 21, 63: 17, 67: 10 |
| Toss a coin | 2 | tails: 71 |
| Roll a die | 2 | 4: 79 |
| One of five doors | 1 | the third: 80 |
| Rock, paper, scissors | 3 | paper: 49 |
| A random animal | 3 | capybara: 78 |
| A name for a hero | 1 | Miron: 80 |
| A word no neural network would guess | 72 | the most frequent one: 3 times |

Article: https://agmind.ai/reports/is-chatgpt-random/

## Conditions

- 23 December 2026, through the ChatGPT subscription, a new conversation for every answer, system line "You are an AI assistant" (in Russian), no tools, no code execution.
- All prompts are in Russian: see `question.json` in every folder. All answers in a row are counted, nothing is thrown away.
- The ChatGPT app was not tested: it has its own instructions and memory.

## Files

- `40-number` … `47-dice`: `question.json` and `answers.jsonl` (prompt, version, answer, time).
- `count.py`: recounts everything, including what a fixed move would have scored in rock, paper, scissors.
