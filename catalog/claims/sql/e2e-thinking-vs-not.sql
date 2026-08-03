-- Median end-to-end completion time for the referenced runs.
SELECT median(e2e_ms) AS value
FROM read_json_auto($runs)
WHERE ok;
