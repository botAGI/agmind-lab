-- 95th percentile of time-to-first-answer-token with the reasoning block
-- disabled, pooled over every request of every run listed in the claim.
-- quantile_cont interpolates between the two neighbouring sorted values
-- instead of snapping to a single request, so a 16-item corpus does not make
-- the result flip between two exact records from one repeat to the next.
-- Same request filter as the median sibling (ttfa-nothink.sql): only requests
-- that produced an answer token carry a ttfa_ms, so failed requests cannot
-- enter a latency statistic. They are accounted for by the completion-share
-- claim on the same runs — the two are meant to be read together.
SELECT quantile_cont(ttfa_ms, 0.95) AS value
FROM read_json_auto($runs)
WHERE ok AND ttfa_ms IS NOT NULL;
