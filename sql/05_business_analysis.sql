-- 01 Which months had the largest receipt versus issue gap?
SELECT *,stock_proxy-issues AS gap FROM kpis ORDER BY gap DESC;
-- 02 How did quarterly activity change?
SELECT currency,date_trunc('quarter',period),sum(lines),sum(receipts),sum(issues) FROM kpis GROUP BY 1,2 ORDER BY 1,2;
-- 03 Which plants account for the most net issues?
SELECT currency,plant,sum(gi),dense_rank() OVER (PARTITION BY currency ORDER BY sum(gi) DESC) FROM flows GROUP BY currency,plant;
-- 04 Where are transfer legs concentrated?
SELECT plant,storage_location,count(*) FROM flows WHERE movement_type='311' GROUP BY 1,2 ORDER BY 3 DESC;
-- 05 What quantities moved by material and unit?
SELECT material,base_unit_of_measure,sum(quantity),sum(quantity) FILTER (WHERE movement_type IN ('101','102','161')) AS gr_qty,-sum(quantity) FILTER (WHERE movement_type IN ('201','202','261')) AS gi_qty FROM flows GROUP BY 1,2;
-- 06 How much do reversals offset receipts?
SELECT currency,period,sum(gr) FILTER (WHERE movement_type='101') AS gross,-sum(gr) FILTER (WHERE movement_type='102') AS reversed FROM flows GROUP BY 1,2;
-- 07 How concentrated are attributed gross receipts?
WITH s AS (SELECT currency,supplier,sum(minor) AS v FROM flows WHERE movement_type='101' AND supplier IS NOT NULL GROUP BY 1,2)
SELECT *,100*v/nullif(sum(v) OVER (PARTITION BY currency),0) AS pct FROM s ORDER BY v DESC;
-- 08 Which materials have one known source and no unattributed receipts?
SELECT currency,material,sum(minor) FROM flows WHERE movement_type='101' GROUP BY 1,2 HAVING count(DISTINCT supplier)=1 AND count(supplier)=count(*) ORDER BY 3 DESC;
-- 09 Which POs span multiple receipt days?
SELECT purchase_order,count(DISTINCT posting_date) FROM flows WHERE movement_type='101' AND purchase_order IS NOT NULL GROUP BY 1 HAVING count(DISTINCT posting_date)>1 ORDER BY 2 DESC;
-- 10 Which materials drive positive consumption?
SELECT currency,material,issues,abc,running/nullif(positive,0) AS cumulative FROM segments WHERE issues>0 ORDER BY issues DESC,material;
-- 11 How many items fall in each segment?
SELECT currency,abc,fsn,count(*),sum(issues) FROM segments GROUP BY 1,2,3;
-- 12 Which inactive items warrant balance verification?
SELECT material,currency,days,receipts-issues AS gap FROM segments WHERE fsn='N' AND receipts>greatest(issues,0) ORDER BY gap DESC;
-- 13 Where did historically high-value inactive items move?
SELECT f.currency,plant,count(DISTINCT material),sum(gi) FROM flows f JOIN segments USING(currency,material) WHERE abc='A' AND fsn='N' GROUP BY 1,2;
-- 14 Which movements explain zero-value activity?
SELECT movement_type,count(*) FILTER (WHERE minor=0),count(*) FROM flows GROUP BY 1;
-- 15 Do location transfers balance by document and material?
SELECT material_doc_year,material_document,material,base_unit_of_measure,sum(quantity) FROM flows WHERE movement_type='311' GROUP BY 1,2,3,4 HAVING sum(quantity)<>0;
-- 16 What value is account assigned at receipt?
SELECT currency,period,sum(gr) FROM flows WHERE consumption='V' GROUP BY 1,2 ORDER BY 2;
-- 17 How much posted value lacks location detail?
SELECT currency,movement_type,count(*),sum(minor) FROM flows WHERE storage_location IS NULL GROUP BY 1,2;
