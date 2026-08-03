-- Median time-to-first-token as conventionally measured: the first streamed
-- token of ANY kind, including a reasoning token the user cannot use.
SELECT median(ttft_ms) AS value
FROM read_json_auto($runs)
WHERE ok AND ttft_ms IS NOT NULL;
