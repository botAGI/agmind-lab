-- Median share of the generated output spent on the reasoning block rather
-- than on the visible answer, counted in characters, reasoning enabled at the
-- 4096-token budget. Per request: 100 * reasoning_chars / (reasoning_chars +
-- chars); the value is the median of that share over the pooled requests of
-- every listed run.
-- Only requests that produced an answer enter the statistic. A request whose
-- reasoning consumed the whole budget has no answer, is marked not ok, and is
-- counted by the answerless claim at the same budget, which reads the same
-- runs — keeping it here would pin the share at its ceiling and double-count
-- the failure. The denominator guard keeps a degenerate record with no output
-- at all from dividing by zero.
SELECT median(100.0 * reasoning_chars / (reasoning_chars + chars)) AS value
FROM read_json_auto($runs)
WHERE ok
  AND reasoning_chars IS NOT NULL
  AND chars IS NOT NULL
  AND reasoning_chars + chars > 0;
