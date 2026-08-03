-- Share of all issued requests whose answer parsed as strict JSON and matched
-- the item's ground truth per required key (json_gate). Failed requests carry
-- json_gate:false in quality records, so they stay in the denominator.
SELECT round(100.0 * sum(CASE WHEN gates.json_gate."pass" THEN 1 ELSE 0 END) / count(*), 1) AS value
FROM read_json_auto($runs);
