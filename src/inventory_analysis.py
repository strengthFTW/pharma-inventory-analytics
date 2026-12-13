from src.data_cleaning import OUT,ROOT
import pandas as pd


def analyze(d,m,n):
    d.to_csv(OUT/'movements.csv',index=False)
    m.to_csv(OUT/'materials.csv',index=False)
    d[d['tail']].to_csv(OUT/'review.csv',index=False)
    for key in ['month','quarter','plant',['plant','storage_location'],'material_type',
                ['movement_type','movement_type_text','debit_credit_ind'],'base_unit_of_measure']:
        keys = [key] if isinstance(key,str) else key
        d.groupby(['currency']+keys,dropna=False).agg(
            lines=('material','size'),materials=('material','nunique'),signed=('minor','sum'),
            receipts=('receipt_minor','sum'),stock_proxy=('stock_proxy_minor','sum'),
            issues=('issue_minor','sum'),flags=('tail','sum')).to_csv(OUT/('_'.join(keys)+'.csv'))
    d.groupby(['base_unit_of_measure','movement_type']).quantity.describe().to_csv(OUT/'quantities.csv')
    d.groupby(['currency','movement_type']).minor.describe(percentiles=[.25,.5,.75,.99]).to_csv(OUT/'values.csv')
    d.groupby(['base_unit_of_measure','material','plant'])[['quantity','issue_qty','receipt_qty']].sum().to_csv(OUT/'units.csv')
    m.groupby(['abc','fsn']).agg(materials=('material','size'),issues=('issues','sum'),review=('review','sum')).to_csv(OUT/'matrix.csv')
    gr = d[(d.movement_type=='101') & d.supplier.notna()]
    s = gr.groupby('supplier').agg(gross=('minor','sum'),orders=('purchase_order','nunique')).sort_values('gross',ascending=False)
    s['share']=s.gross/s.gross.sum()
    s.to_csv(OUT/'suppliers.csv')
    gr.groupby('material').agg(suppliers=('supplier','nunique'),gross=('minor','sum')).to_csv(OUT/'dependency.csv')
    (ROOT/'reports/data_quality_report.md').write_text(f"""# Run reconciliation

{n:,} input lines → {len(d):,} accepted × {len(d.columns)} columns, {n-len(d)} quarantined. See private rejected.csv for raw values and reason codes (zero-based index). See [all source fields](../data/data_dictionary/profile.csv) for blank and distinct counts including blank as a category.

{d.posting_date.min():%F} to {d.posting_date.max():%F}. {d.quantity.lt(0).sum():,} negative quantities, {d.minor.eq(0).sum():,} zero amounts, {d.unit_of_entry.ne(d.base_unit_of_measure).sum()} different unit labels, {d.storage_location.isna().sum():,} missing locations, {d['tail'].sum()} upper-tail flags retained. {d.movement_type.isin(['102','202']).sum()} reversal lines retained. {d.supplier.isna().sum():,} blank suppliers across all flows, {d.loc[d.movement_type=='101','supplier'].isna().sum()} on gross receipts. Amounts rounded to paise per line. No currency conversion.
""",encoding='utf8')
