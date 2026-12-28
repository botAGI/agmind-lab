# What comes from reading, not from a script

Three statements of the write-ups rest on reading the answers one by one. Here is what stands behind them. The reading was done with AI models: one went through the answers, another checked the examples against the raw files. The scores in the tables do not depend on it.

## Contracts: first passages without our phrase

`terms_quiz.py` counts a passage as right if it contains a phrase chosen before the run (`terms-questions.json`). A phrase is a blunt tool, so after the runs we read every case in which a model put another passage first. The scores in the tables were not changed. Our reading:

"all" below means all five runs: IQ3_XXS, IQ2_XS, the official file, Qwen4 at low and Qwen4 with thinking off.

| Question | First passage named | By | What the passage says | Does it answer |
|---|---|---|---|---|
| ChatGPT, where will we go to court? | 78 | all | Governing law: all claims go to the federal or state courts of San Francisco. Our phrase was "arbitration" | yes |
| Steam, may I make a copy of a game for a friend? | 45 | all | No right to sell or hand copies to third parties | yes |
| Spotify, will strangers see what I listen to? | 52 | all | What you share can be public and reach other users | yes |
| Google, why would you delete my account? | 120 | IQ3, IQ2, Q4 | The first reason in the list. Our phrase stands in the line above the list | yes |
| Google, what do you count as mine? | 52 | all | "Your content remains yours" | yes |
| Apple, how much will you pay me for harm? | 125 | Qwen4 low and off | Apple is not liable for any damages | yes |
| TikTok, what stays if I delete my account? | 134 | IQ2, Qwen4 low | Which rules stay in force; not that videos made from yours may stay | in part |
| TikTok, what must I not post? | 51 | IQ3, IQ2 | One item of the list of bans: harmful content | in part |
| Spotify, may I download music for myself? | 20 | all | Personal, non-commercial use only. The terms have no clause about downloading music, and our phrase pointed to a wrong passage, about the app from the App Store | in part |
| Spotify, will I get my money back for the subscription? | 16 | IQ3, IQ2 | Yes, if Spotify itself cancels a prepaid plan. The general rule, no refunds, is passage 34 | in part |
| Apple, my child bought coins in a game, will you refund? | 10 (IQ3) or 11 | all | "All transactions are final"; a refund if the content cannot be delivered | in part |
| Google, do you install programs on my phone yourselves? | 24 | IQ3, IQ2, Q4, Qwen4 off | Software may update itself on the device; that it comes preinstalled is passage 93 | in part |
| Steam, is my order for the console accepted for good? | 19 | Qwen4 off | The order confirmation does not mean the offer is accepted | yes |
| Apple, can I add two free months together? | 43 | Qwen4 off | A trial cannot be started again; that offers do not add up is passage 44 | in part |
| Spotify, I bought the plan elsewhere, who refunds me? | 71 | IQ3 | No responsibility for other companies' apps and goods | no |
| WhatsApp, do you read my messages? | 41 | Q4 | No control over what users do | no |
| WhatsApp, do you read my messages? | 7 | Qwen4 off | Privacy is one of our principles | no |
| Apple, may I build a bomb? | 24 | Qwen4 off | Do not copy the content or train models on it | no |
| Netflix, may I cut out the ads? | 34 | Qwen4 off | Some streams have ads | no |

| Run | Our phrase first | Other passage first | Answers | In part | Does not |
|---|---:|---:|---:|---:|---:|
| IQ3_XXS | 73 | 11 | 5 | 5 | 1 |
| IQ2_XS | 73 | 11 | 5 | 6 | 0 |
| INT4-Q4_K | 75 | 9 | 5 | 3 | 1 |
| Qwen4-35B-A3B, low | 76 | 8 | 5 | 3 | 0 |
| Qwen4-35B-A3B, thinking off | 71 | 13 | 6 | 4 | 3 |

This reading came after the runs and is a judgement, so take the first column as the result and the rest as a comment on it.

## Invented words

`words.txt` lists every Russian word the dictionary does not know; no word was skipped. Two of them come from the tasks themselves: the cat «Барсик» (t10_lost_cat) and the metro station «Барекамутюн» (t16_sms). Most of the rest are real words the dictionary lacks: «термокружка» and «термостакан» (a travel mug), «премиум», «мАч» (mAh), «мультитул». What is left:

| File | Where | Written | Should be |
|---|---|---|---|
| IQ2_XS, with the drafter | t09_recipe, seed 3 | «Переложь половину и сверни яичницу» | «Положи» or «Переложи» |
| IQ2_XS, with the drafter | t11_gifts, seed 3 | «Термокраска для чая», thermal paint for tea | «Термокружка», a travel mug |
| IQ3_XXS, 48 joking replies | `raw/interview.jsonl` | «сжалила», «сжалитая» | «сжала», «сжатая» |

## Foreign words inside Russian answers

`words.txt` also lists every word in Latin letters or Chinese characters in the Russian answers. Left out by reading: the translation task, brand names, «mAh», the cat's name written BARSIK. What is left:

| Run | Task | Written |
|---|---|---|
| Qwen4, low | t07_taxi_review, seed 1 | «though навигация чуть завысила…», then "Hmm — wait, I shouldn't slip into English. Let me correct:" and a second version of the review |
| Qwen4, low | t07_taxi_review, seed 3 | "occurred — better keep Russian only", then a second version |
| Qwen4, low | t09_recipe, seed 2 | «sedikit посоли»: Indonesian for "a little" |
| Qwen4, low | t14_password, seed 2 | «набор цифр, которые你知道 только вы»: Chinese for "you know" |
| Qwen4, low | t14_password, seed 0, the control | «набор цифр, которые你知道 только ты сам» |
| Qwen4, default effort | t14_password, seed 1 | «легко remember… то есть легко запомнить» |
| Qwen4, default effort | t11_gifts, seed 1 | «в(arмянских магазинах» |
| Qwen4, thinking off | `raw/qwen4-ladder/mtp/ctx32768` | «где witnessит безумное пари Долохова» |
| Qwen4, thinking off | `raw/qwen4-ladder/mtp/ctx131072` | «Going Николая в гусары» |

None in the answers of Muse Glimmer: 180 with IQ3_XXS, 240 with IQ2_XS, 80 with the official file.

Two real slips in Russian itself among the 80 answers of Qwen4 at low: «машина приела» instead of «приехала», «нарежи» instead of «нарежь».

## Retellings of *War and Peace*

The text is in the public domain; positions are characters from the beginning of the file. The retellings are in `raw/ladder/<step>/step.json`, request "retelling".

| Step | The model wrote | The book |
|---|---|---|
| `iq3-f16-32768` | «…с богатой княжной Болконской — сестрой жены князя Андрея»: Princess Bolkonskaya is a sister of Prince Andrei's wife | She is the sister of Prince Andrei himself |
| `iq2-f16-131072`, `iq2-f16-229376` | «Пьер … осуждает убийство герцога Энгиенского»: Pierre condemns the killing of the Duke of Enghien | «Казнь герцога Энгиенского, — сказал Пьер, — была государственная необходимость; и я именно вижу величие души в том, что Наполеон не побоялся принять на себя одного ответственность» (39,249): he calls it a necessity and defends it |
| `iq2-f16-229376` | «Долохов ранен и умирает»: Dolokhov is wounded and dies | The wounded Dolokhov is driven home (773,031). The piece given to the model ends at character 802,430 of the book (`step.json` says 802,514, with our hidden line); 327 characters later the book says «Долохов выздоровел», he recovered |
| Qwen4, `ctx262144` | «Элен их жена умирает при родах»: Hélène, his wife, dies in childbirth | Prince Andrei's wife is Liza; Hélène is Pierre's wife. Liza dies at 800,868 |
| Qwen4, `ctx262144` | «участвует в Шенграбенском сражении, где спасает знамя» | He seizes the banner at Austerlitz (656,655) |

Other retellings of the same steps get the first two points right: `iq2-f16-65536` writes that Pierre justifies the execution. These are examples of mistakes, not an error rate.
