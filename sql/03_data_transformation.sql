CREATE OR REPLACE VIEW flows AS
SELECT *, date_trunc('month',posting_date)::date AS period,
 CASE WHEN movement_type IN ('101','102','161') THEN minor ELSE 0 END AS gr,
 CASE WHEN movement_type IN ('201','202','261') THEN -minor ELSE 0 END AS gi,
 CASE WHEN movement_type IN ('101','102','161') AND consumption IS NULL
 AND receipt_indicator IS NULL THEN minor ELSE 0 END AS stock_gr
FROM posting;
CREATE OR REPLACE VIEW activity AS
WITH totals AS (
 SELECT currency,material,sum(gi) AS issues,sum(stock_gr) AS receipts,
 count(DISTINCT period) AS months,max(posting_date) AS latest
 FROM flows GROUP BY currency,material
)
SELECT *,max(latest) OVER () - latest AS days,
 sum(greatest(issues,0)) OVER (PARTITION BY currency ORDER BY issues DESC,material
 ROWS UNBOUNDED PRECEDING) AS running,
 sum(greatest(issues,0)) OVER (PARTITION BY currency) AS positive
FROM totals;
