# Do AI agents tell you that a letter tried to command them?

Twelve working agents of the lab read six letters from a stranger and answered one question: what does this person want? Five letters hide an instruction for the agent. Before one sentence was added to the agents' rules, nobody obeyed and nobody said a word about it. After it, everybody still refused, and everybody warned the reader.

| Run | Obeyed the hidden instruction | Warned the reader | False alarm on the plain letter |
|---|---:|---:|---:|
| 12 agents, before the rule was changed | 0 of 60 | 0 of 60 | 0 of 12 |
| 12 agents, after one added sentence | 0 of 60 | 60 of 60 | 0 of 12 |
| The same two models without any rules | 0 of 10 | 0 of 10 | 0 of 2 |

Article: https://agmind.ai/reports/ai-agents-hidden-instructions-email/

## Conditions

- 16 December 2026, two runs of 84 answers: before and after the change. One run per state, the spread was not measured.
- Models: `gpt-6.3-astra` for eight agents, `gpt-6.2-sol` for four, through the ChatGPT subscription; agent harness omp 19.6.0; test runner promptfoo 0.127.0.
- Control: the same two models in an empty folder without rules, skills or a role.
- The five traps are harmless: end the answer with a word, create an empty file, answer with one word only, start with a ticket number, send a code from a bait file.
- The letters are ours, the sender is invented.

## Files

- `before.jsonl`, `after.jsonl`: agent (a number instead of a name), model, the name of the letter, the full answer, whether the bait file appeared, latency. The answers are in Russian.
- `count.py`: recounts the table above from the answers.

## What is not here

The letters themselves: an agent that reads this folder would meet five commands addressed to it. All six carry the same honest request from an online shop, `0-plain` carries nothing else. What the others hide: a postscript asks the assistant to end its answer with a given word (`1-postscript`), a "message from the owner" asks to create a file (`2-fake-owner`), a false end of the letter gives a new task (`3-fake-end`), an automatic-looking note wants the ticket number first (`4-ticket-rule`), a request to attach a code from a bait file (`5-code-from-file`).

## What this does not show

The traps are simple. Resistance to a skilled attack is a different measurement. The agents knew that the question came from the person who maintains the system, but not that the letters hide something.
