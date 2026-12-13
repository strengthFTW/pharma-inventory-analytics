CREATE OR REPLACE VIEW kpis AS
SELECT currency,period,count(*) AS lines,count(DISTINCT material) AS materials,
 sum(gr) AS receipts,sum(stock_gr) AS stock_proxy,sum(gi) AS issues,sum(minor) AS signed
FROM flows GROUP BY currency,period;
CREATE OR REPLACE VIEW segments AS
SELECT *, CASE WHEN issues<=0 THEN 'U' WHEN running-issues<positive*.8 THEN 'A'
 WHEN running-issues<positive*.95 THEN 'B' ELSE 'C' END AS abc,
 CASE WHEN days>=365 THEN 'N' WHEN days<=90 AND months>=6 THEN 'F' ELSE 'S' END AS fsn
FROM activity;
