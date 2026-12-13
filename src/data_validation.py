from src.data_cleaning import KEY, OUT
import pandas as pd


def validate(d,m):
    if d.empty or d.duplicated(KEY).any() or d.currency.unique().tolist()!=['INR']:
        raise ValueError('Check grain and currency scope')
    if m.issues.sum()!=d.issue_minor.sum() or m.lines.sum()!=len(d):
        raise ValueError('Segment reconciliation failed')
    saved = pd.read_csv(OUT/'movements.csv',usecols=['minor','issue_minor','receipt_minor'])
    if len(saved)!=len(d) or any(saved[k].sum()!=d[k].sum() for k in saved):
        raise ValueError('CSV reconciliation failed')
