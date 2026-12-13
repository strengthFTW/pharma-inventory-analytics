import pandas as pd


def enrich(d):
    t = d.movement_type
    d['flow'] = t.map({'101':'receipt','102':'receipt reversal','161':'return',
                       '201':'issue','261':'issue','202':'issue reversal',
                       '301':'transfer','309':'transfer','311':'transfer','321':'status','641':'transit'})
    if d.flow.isna().any():
        raise ValueError('Review new movement codes')
    receipt = t.isin(['101','102','161'])
    issue = t.isin(['201','202','261'])
    d['receipt_minor'] = d.minor.where(receipt,0)
    d['issue_minor'] = -d.minor.where(issue,0)
    d['stock_proxy_minor'] = d.minor.where(receipt & d.consumption.isna() & d.receipt_indicator.isna(),0)
    d['receipt_qty'] = d.quantity.where(receipt,0)
    d['issue_qty'] = -d.quantity.where(issue,0)
    d['month'] = d.posting_date.dt.strftime('%Y-%m')
    d['quarter'] = d.posting_date.dt.to_period('Q').astype(str)
    d['absolute_minor'] = d.minor.abs()
    g = d.groupby(['currency','movement_type','base_unit_of_measure']).absolute_minor
    d['tail'] = (g.transform('size')>=100) & (d.absolute_minor>g.transform('quantile',q=.99))
    return d


def segment(d,cfg):
    m = d.groupby(['currency','material'],as_index=False).agg(
        lines=('material','size'),months=('month','nunique'),last=('posting_date','max'),
        issues=('issue_minor','sum'),receipts=('stock_proxy_minor','sum'))
    m['days'] = (d.posting_date.max()-m['last']).dt.days
    m['fsn'] = 'S'
    m.loc[(m.days<=cfg['fast_days']) & (m.months>=cfg['fast_months']),'fsn']='F'
    m.loc[m.days>=cfg['nonmoving_days'],'fsn']='N'
    m = m.sort_values(['currency','issues','material'],ascending=[True,False,True])
    positive = m.issues.clip(lower=0)
    total = positive.groupby(m.currency).transform('sum')
    m['cumulative'] = positive.groupby(m.currency).cumsum()/total
    prior = m.cumulative-positive/total
    m['abc']='C'
    m.loc[prior<.95,'abc']='B'
    m.loc[prior<.80,'abc']='A'
    m.loc[m.issues<=0,'abc']='U'
    m['review'] = (m.fsn=='N') & (m.receipts>m.issues.clip(lower=0))
    return m
