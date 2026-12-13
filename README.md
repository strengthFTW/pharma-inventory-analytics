# Pharmaceutical Inventory & Supply Chain Analytics

Which materials should a planner check before placing another order?

I analyzed **61,567 inventory postings across six plants** from April 2020 to March 2024. Of 10,548 materials, 638 met the criteria for a balance review. **Eight stood out** because they also ranked in the highest tier for historical consumption value.

[Power BI report](dashboard/Inventory.pbix) · [17 SQL queries](sql/05_business_analysis.sql) · [Python pipeline](run_pipeline.py) · [Business findings](reports/business_insights.md)

## Power BI dashboard

[![Power BI dashboard showing monthly receipts and issues, material activity and the review queue by consumption class](dashboard/Dashboard_Preview.png)](dashboard/Dashboard_Preview.png)

The left panel compares monthly receipt and issue values in millions of rupees. The right panel shows material activity across the full four years. The panels filter independently, so selecting a month keeps the long-term classifications in view.

## How I narrowed the review list

| Screen | Materials | What it tells a planner |
|---|---:|---|
| Any recorded movement | 10,548 | The full set of materials in the extract |
| No movement for at least 365 days | 4,778 | Which materials had gone quiet by the last posting date |
| Inactive with a positive receipt gap | 638 | Where receipts may warrant a balance check |
| Also in consumption class A | 8 | Where to start the review |

For the receipt gap, I excluded account-assigned and transit receipts, then compared the remaining net receipt value with net issues. Class A covers the materials that together accounted for roughly 80% of positive net issue value.

**My recommendation** is to check the eight priority materials against current balances, reservations and upcoming production orders. Transfers and price changes can explain a gap, so the screen alone cannot establish excess stock or savings.

## Procurement findings

- **One supplier accounted for 44.51%** of gross receipt value where a supplier was recorded. I would check whether critical materials from that supplier have qualified alternatives.
- **1,549 of 8,934 purchase orders** had receipts on multiple dates. Comparing those dates with agreed delivery schedules would help separate planned deliveries from avoidable receiving work.

## How I checked the data

The original cleaned workbook contained only the first 1,000 rows of an unsorted extract. I verified the match across all nine retained fields and rebuilt the analysis from the complete workbook.

- **Python and pandas** checked document keys, preserved signed reversals and kept quantities separate by unit of measure.
- **PostgreSQL** independently calculated monthly flows and material classifications from the cleaned postings. Results matched Python across all 48 months and 10,548 materials.
- **Power BI** uses five DAX measures over two aggregate tables. The [dashboard guide](dashboard/README.md) explains the measures and filter behavior.

[Data quality report](reports/data_quality_report.md) · [KPI definitions and assumptions](reports/methodology.md) · [Source field profile](data/data_dictionary/profile.csv)

## Running the analysis

You can open the dashboard in Power BI Desktop without the source workbook. The report contains a fixed snapshot. The raw workbook and transaction-level exports are excluded for confidentiality.

<details>
<summary>Rebuild the analysis with authorized access to the workbook</summary>

Use Python 3.14 in a virtual environment. Place the original workbook at <code>data/raw/Data Set.xlsx</code> and run these commands from the repository root.

```bash
python -m pip install -r requirements.txt
python run_pipeline.py
python -m unittest discover -s tests
```

For PostgreSQL, set the connection variables shown in [.env.example](.env.example) in your shell. Use a dedicated database because the loader replaces the contents of the <code>pharma_case.posting</code> table.

```bash
python -m src.database
```

The pipeline writes local CSV files and charts. It does not update the embedded Power BI snapshot.

</details>
