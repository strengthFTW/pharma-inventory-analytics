# Measurement contract

## Grain and controls

Use Sheet1 in workbook order with the first row as header. Read identifiers as strings, preserving literal NA. Normalize punctuation, case and suffix collisions including pandas-mangled duplicate sales headings. Trim retained fields and uppercase codes. Source row is Excel row number. See the [profile](../data/data_dictionary/profile.csv) for selection and counts. Keep the source separately for document-level follow-up. Omit unrelated sales, technical constants and personal user data from analytical files. Retain batch, description, vendor and entry quantity for private investigation. Do not coalesce supplier and vendor codes without master data.

Quarantine subsequent exact copies and conflicting year/document/item keys, invalid ISO posting dates, missing core keys, amounts, units or quantities and signs inconsistent with S positive or H negative. Investigate rejected rows before release. No imputation of supplier, location or batch. Never multiply already signed values by direction. Ignore entry units for base quantity. Reject new movement types and non-INR scope pending review. Amount in LC is retained as text and converted to integer paise with half-up rounding. All monetary CSV summaries except the original field and explicit ratios use paise. Variability in values.csv is sample standard deviation. Characters in private CSV fields should be imported as text in spreadsheet tools.

## Mapping evidence

[SAP movement concept](https://help.sap.com/docs/SAP_S4HANA_CLOUD/32da8359c8ee4e8b8e8c5e15cacba5aa/840b924d5a60497c8eba690bab1c5bdc.html) and [SAP supported movements](https://help.sap.com/docs/IRPA_S4HANA/18862e3cddb74ce7ac751f49e568c1e0/a99a1bcb969f4939957469ea7d251e78.html) support the receipt, issue, reversal and transfer distinctions. Local descriptions and observed direction determine scope. Confirm custom settings with the SAP owner.

* 101 S includes ordinary, account-assigned and transit receipts. 102 H offsets 101. Local 161 H is a return. All have PO references. Consumption V appears on 3,147 account-assigned receipts and three reversals. Receipt Indicator X appears on one transit receipt and six 641 legs. Neither indicator alone captures all relevant flows.
* 201 H cost center and 261 H order issues reduce inventory. 202 S reverses cost center issues. Aggregate by posting period without inventing links to original documents. If 262 appears, review it as a possible 261 reversal before extending the allowlist.
* 301 plant transfer, 309 material transfer, 311 internal location transfer, 321 quality release and 641 transit are separate from buying and use. Count both legs for workload only. Single 309 credit and asymmetric 641 directions warrant scope review. Do not manufacture balancing entries.

## KPI dictionary

|Metric|Inputs and calculation|Decision and boundary|
|---|---|---|
|Materials and activity|Distinct material, line count by document year/document/item, distinct posting months|Catalog reach and workload. A document may contain many lines|
|Net receipt quantity and value|Sum signed quantity or minor on 101,102,161|PO flow including account assignment. Group quantities by base unit. Gross uses 101 alone|
|Stock receipt proxy|Net receipt value where consumption and receipt indicator are blank|Closer comparison with issues. May include non-stock purchases|
|Net issue quantity and consumption proxy|Negative sum of quantity by base unit or minor on 201,202,261|Posted use after reversals. Includes cost centers and may miss direct consumption|
|Signed movement|Sum signed quantity by material and base unit or minor by currency across all lines|Ledger movement including transfers. Cannot infer ending balance|
|Site activity|Group lines, distinct materials and flow values by plant then storage location|Workload and responsibility. Blank locations stay separate|
|PO fragmentation|Count distinct 101 posting dates by PO, flag above one|Review split deliveries. Planned schedules unavailable|
|Procurement share|Supplier gross 101 value / gross 101 with known supplier|Exposure to receipt sources. Excludes one unknown. No invoice or contract inference|
|Dependency|Distinct known 101 suppliers by material. SQL Q8 additionally requires no missing supplier|Observed sourcing breadth only|
|ABC and Pareto|Rank positive net issue value descending by currency, break ties by material. Prior cumulative share below 80% A, below 95% B, remaining C. Nonpositive U|Crossing item stays in earlier class. Prioritize historical value, no price forecast|
|Recency and FSN|Days from last line to extract maximum. N at least 365 days. F within 90 days and active in at least six distinct months. S remainder|All movement including transfers. S includes new items. Heuristic thresholds across full period|
|ABC × FSN and review|Cross classifications. N with stock receipt proxy greater than max(net issue value,0) enters queue|Potential imbalance only. Transfers, opening positions and valuation differences may explain gaps|
|Tail flag|Absolute paise above linear 99th percentile within currency, code and base unit having at least 100 rows|Manual sample, sensitive to product mix. Never automatic rejection|

Run sensitivity checks before adopting FSN thresholds. SQL uses the published defaults. Change SQL and YAML together. The two custom material types have no verified raw-material mapping. No turnover without average inventory, aging or expiry without cohorts and expiry dates, safety stock or service metrics without lead times and demand, or carrying costs without rates and balances. Four years of aggregate issues cannot distinguish censored demand, changing mix or outages. Defer forecasting until a demand series and holdout design are agreed.
