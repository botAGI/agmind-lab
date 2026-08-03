-- Median time-to-first-answer-token with the reasoning block disabled.
SELECT median(ttfa_ms) AS value
FROM read_json_auto($runs)
WHERE ok AND ttfa_ms IS NOT NULL;
