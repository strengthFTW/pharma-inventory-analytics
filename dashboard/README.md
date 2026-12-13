# Inventory overview

[Open the preview](Dashboard_Preview.png) or download [Inventory.pbix](Inventory.pbix) and open it in Power BI Desktop.

The report contains two independent tables. Monthly selections filter the posting measures. Activity and consumption class selections filter the material measures. The cards round large numbers for display.

| Measure | Full-period value | Calculation |
|---|---:|---|
| Posting lines | 61,567 | Count of document lines across 48 months |
| Receipt proxy | ₹2,331.66 million | Net receipts excluding account-assigned and indicated transit lines |
| Net issues | ₹2,146.70 million | Cost center and order issues after reversals |
| Materials | 10,548 | Sum of material counts across 12 mutually exclusive groups |
| For review | 638 | Inactive materials with a positive receipt gap |

Select class A in the review chart to focus on the eight priority cases. Class U means no positive net issues. The [classification rules](../reports/methodology.md) explain how activity and consumption value are measured.
