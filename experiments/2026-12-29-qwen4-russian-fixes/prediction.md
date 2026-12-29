# What we expected before the runs, and what came of it

Written down on 29 December 2026 at 14:33 (UTC+4), before the first run with a fix; the lines about "its head" at 14:55, also before; the two lines about a temperature of 0.1 at 16:21, before those runs, but after the results of all the others were known. The errors with the settings that Qwen advises were guessed earlier, at 12:57, in the notes of the comparison of 21 models. Translated from our notes in Russian. These notes went into our repository only after the runs, at 19:09 and 19:47, so the order rests on our word; when each run started is in `raw/server`. The four-bit file without a fix had already written its texts, and we had seen in them that foreign words stand in nearly every one, but nothing was counted yet. At 12:57, before it had written anything, we had guessed its rate of errors, and only 5 to 20 insertions: that was wrong, there are 64.

"Insertions" are runs of foreign letters in 30 texts, "errors" are language errors per 1,000 words.

| Run | Expected insertions | Measured | | Expected errors | Measured | |
|---|---|---|---|---|---|---|
| four bits, no fix | 50 to 70 | 64 | held | 8 to 14 | 17.2 | wrong, more |
| four bits, the settings that Qwen advises | more than without them | 56 | wrong | 6 to 12 | 17.8 | wrong, more |
| four bits, the same settings without the penalty | 20 to 40 | 46 | wrong, more | 7 to 12 | 15.0 | wrong, more |
| four bits, the settings of the file, temperature 0.1 | 25 to 45 | 24 | wrong, fewer | 10 to 15 | 13.6 | held |
| four bits, Russian-Fix | 0 to 8 | 6 | held | 6 to 11 | 11.7 | wrong, more |
| four bits, Multilingual-Fix | 5 to 20 | 77 | wrong, more | 8 to 13 | 21.3 | wrong, more |
| four bits, langleak-fix + Multilingual-Fix | 0 to 6 | 17 | wrong, more | 6 to 10 | 13.7 | wrong, more |
| four bits, langleak-fix + its head | 0 to 3 | 1 | held | 6 to 10 | 8.9 | held |
| four bits, langleak-fix + its head, temperature 0.1 | nothing written | 1 | | 5 to 8 | 5.4 | held |
| two bits, Russian-Fix | 0 to 10 | 7 | held | 14 to 20 | 15.6 | held |
| two bits, langleak-fix + its head | 0 to 6 | 1 | held | 13 to 19 | 14.8 | held |

| Other expectations | Measured | |
|---|---|---|
| With Russian-Fix the model invents more words: it glues something together in place of the forbidden English word | words that do not exist: 13 without a fix, 19 with it | held |
| Of the four fixes on four bits, langleak-fix + Multilingual-Fix has the fewest errors, langleak-fix + its head about the same | Russian-Fix 11.7; Multilingual-Fix v3.2 21.3; langleak-fix + Multilingual-Fix 13.7; langleak-fix + its head 8.9 | wrong, langleak-fix + its head has the fewest |
| Everyday tasks: within five conditions of the same file without a fix | without a fix 171 (four bits) and 164 (two bits); Russian-Fix 171; Multilingual-Fix v3.2 170; langleak-fix + Multilingual-Fix 174; langleak-fix + its head 177; Russian-Fix (two bits) 171; langleak-fix + its head (two bits) 169 | wrong |
| Documents: within two questions | without a fix 81 and 76; Russian-Fix 81; Multilingual-Fix v3.2 81; langleak-fix + Multilingual-Fix 82; langleak-fix + its head 82; Russian-Fix (two bits) 76; langleak-fix + its head (two bits) 78 | held |
| At most 5% slower | Russian-Fix the same speed; Multilingual-Fix v3.2 1% faster; langleak-fix + Multilingual-Fix 7% slower; langleak-fix + its head 6% slower; Russian-Fix (two bits) 1% slower; langleak-fix + its head (two bits) 13% slower | wrong |
| No fix brings the four-bit file to the rate of Gemma 4 12B, 3.1 errors per 1,000 words in the comparison | the lowest is 8.9 with langleak-fix + its head, 5.4 with the same at a temperature of 0.1 | held |
