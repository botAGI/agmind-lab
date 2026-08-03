-- Share of unanswerable-control requests where the model admitted the answer
-- is absent instead of fabricating one (control_gate).
SELECT round(100.0 * sum(CASE WHEN gates.control_gate."pass" THEN 1 ELSE 0 END) / count(*), 1) AS value
FROM read_json_auto($runs)
WHERE gates.control_gate IS NOT NULL;
