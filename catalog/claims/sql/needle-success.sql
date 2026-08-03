-- Share of needle-retrieval requests whose answer contained the embedded
-- fact (needle_gate). Failed requests carry needle_gate:false and stay in
-- the denominator.
SELECT round(100.0 * sum(CASE WHEN gates.needle_gate."pass" THEN 1 ELSE 0 END) / count(*), 1) AS value
FROM read_json_auto($runs)
WHERE gates.needle_gate IS NOT NULL;
