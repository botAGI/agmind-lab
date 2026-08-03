-- Median time-to-first-ANSWER-token, thinking enabled, 1024-token budget.
-- Reads the per-request records of every run listed in the claim.
-- Failed requests have no answer token and are excluded from the latency
-- statistic itself, but they are counted by the answerless claim below —
-- the two must be read together.
SELECT median(ttfa_ms) AS value
FROM read_json_auto($runs)
WHERE ok AND ttfa_ms IS NOT NULL;
