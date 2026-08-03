-- Share of requests that returned HTTP 200 with an empty answer because the
-- reasoning block consumed the whole token budget. Denominator is every
-- request issued in the referenced runs — failures are never dropped.
SELECT 100.0 * count(*) FILTER (WHERE error = 'empty_answer_reasoning_only')
       / count(*) AS value
FROM read_json_auto($runs);
