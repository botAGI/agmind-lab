-- Median client-side time to first token for the 32k-token English documents.
SELECT median(ttft_ms) AS value FROM read_json_auto($runs)
WHERE ok AND band = 'ctx32k' AND lang = 'en';
