# What a "thank you" costs a local model

Two models on one laptop, twenty short talks each. Every talk is a household question, the answer, "Спасибо!" and the reply to it. The energy comes from the counter inside the video card.

Article: https://agmind.ai/reports/thank-you-llm-energy/

## Why there are two runs

The first run (17 December 2026, Apple M1 Max) sampled the power ten times a second and dated the samples from the end of the recording. The track was shifted by about 0.8 seconds, so short replies got almost no energy: in `first-run/` the ten replies shorter than 0.76 seconds have between −0.02 and 0.15 joules. We published 4.7 joules from it on 18 December. A line with a floor at zero, 27.7 W × (seconds − 0.78), fits its forty records with an error of 3.5 joules and gives about 24 joules for a reply; the raw power file is gone, so an exact recount is impossible.

The second run needs no clock. NVML keeps a running total of energy; it is read before the request and three seconds after the reply. What is subtracted is the draw of the same card awake and without a request, measured for 2.5 seconds before every request and averaged over the run. The same window without a request gives a value close to zero.

An awake card matters. After a reply the card keeps drawing several times more than asleep for a while. A try the same day subtracted a sleeping card, and the short reply came out almost twice as expensive: `sleeping-baseline/`. The article says so.

## Files

- `energy.py`: the second run. `results/*.json`: every talk with tokens, seconds, joules and text; ten windows without a request; the watts of the card for half a minute after a reply, five times.
- `sleeping-baseline/`: the try that subtracted a sleeping card, and its script.
- `first-run/`: script, method and results of the run with the mistake.
- `count.py`: counts the table again and fits the line of the first run, no packages needed.
- `environment.txt`: the engine and the card of the second run.
