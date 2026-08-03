-- Median inter-token latency (mean gap between streamed chunks per request,
-- median across valid requests) — the client-side decode-speed proxy.
SELECT median(itl_ms) AS value FROM read_json_auto($runs) WHERE ok;
