-- Median client-side time to first token for corpus item en-32k-q1.
SELECT median(ttft_ms) AS value FROM read_json_auto($runs)
WHERE ok AND item_id = 'en-32k-q1';
