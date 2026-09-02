-- Run-to-run spread of the median time-to-first-answer-token with the
-- reasoning block disabled. read_json_auto pools every listed run into one
-- table, so the filename column is what keeps the runs apart: the median is
-- taken per run file, and the value is the highest per-run median minus the
-- lowest. That is a range over the listed runs and units — not a variance,
-- not a confidence interval, and it does not separate unit-to-unit from
-- repeat-to-repeat differences.
-- Same request filter as the median sibling (ttfa-nothink.sql): only requests
-- that produced an answer token carry a ttfa_ms.
WITH per_run AS (
  SELECT filename, median(ttfa_ms) AS run_median
  FROM read_json_auto($runs, filename=true)
  WHERE ok AND ttfa_ms IS NOT NULL
  GROUP BY filename
)
SELECT max(run_median) - min(run_median) AS value
FROM per_run;
