-- Share of issued requests that completed with a non-empty answer.
SELECT round(100.0 * count(*) FILTER (WHERE ok) / count(*), 1) AS value
FROM read_json_auto($runs);
