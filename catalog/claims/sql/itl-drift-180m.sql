-- Relative change of the median inter-token latency between the first
-- 5-minute window and the final one (175-180 min) of a sustained pass.
WITH first AS (
  SELECT median(itl_ms) AS v FROM read_json_auto($runs)
  WHERE ok AND itl_ms IS NOT NULL AND t_start_s < 300
), last AS (
  SELECT median(itl_ms) AS v FROM read_json_auto($runs)
  WHERE ok AND itl_ms IS NOT NULL AND t_start_s >= 10500 AND t_start_s < 10800
)
SELECT round(100.0 * (last.v / first.v - 1), 1) AS value FROM first, last;
