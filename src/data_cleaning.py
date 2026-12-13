import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/processed'
KEY = ['material_doc_year','material_document','material_doc_item']
FIELDS = """material material_description material_type plant storage_location movement_type
movement_type_text posting_date quantity base_unit_of_measure qty_in_un_of_entry unit_of_entry
amount_in_lc currency supplier vendor_code purchase_order batch debit_credit_ind receipt_indicator
consumption""".split() + KEY


def headers(names):
    result = []
    for name in names:
        base = re.sub('[^a-z0-9]+','_',name.lower()).strip('_')
        candidate = base
        i = 2
        while candidate in result:
            candidate = f'{base}_{i}'
            i += 1
        result.append(candidate)
    return result


def cents(value):
    try:
        return int((Decimal(value)*100).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    except (InvalidOperation, ValueError, OverflowError):
        return None


def clean(raw):
    raw = raw.copy(deep=False)
    raw.columns = headers(raw.columns)
    d = raw[FIELDS].copy()
    for col in d:
        d[col] = d[col].str.strip().replace('',pd.NA)
        if col not in ['material_description','movement_type_text']:
            d[col] = d[col].str.upper()
    d['source_row'] = range(2,len(d)+2)
    d['posting_date'] = pd.to_datetime(d.posting_date,format='ISO8601',errors='coerce')
    d['minor'] = d.amount_in_lc.map(cents).astype('Int64')
    for col in ['quantity','qty_in_un_of_entry']:
        d[col] = pd.to_numeric(d[col],errors='coerce').replace([float('inf'),float('-inf')],None)
    reason = pd.Series('',index=d.index)
    required = KEY + 'material plant posting_date minor currency quantity base_unit_of_measure movement_type'.split()
    reason[d[required].isna().any(axis=1)] += 'missing_or_invalid;'
    reason[raw.duplicated()] += 'duplicate;'
    conflict = raw.drop_duplicates().duplicated(KEY,keep=False)
    reason.loc[conflict[conflict].index] += 'key_conflict;'
    reason[d.duplicated(KEY,False) & ~raw.duplicated(keep=False)] += 'normalized_collision;'
    direction = d.debit_credit_ind.map({'H':-1,'S':1})
    reason[direction.isna() | (direction*d.quantity<0) | (direction*d.minor<0)] += 'sign;'
    return d[reason.eq('')].copy(), raw[reason.ne('')].assign(reason=reason)


def load():
    raw = pd.read_excel(ROOT/'data/raw/Data Set.xlsx',dtype=str,keep_default_na=False)
    names = headers(raw.columns)
    pd.DataFrame(dict(source=raw.columns,field=names,missing=raw.eq('').sum().values,
                      distinct=raw.nunique().values,selected=[n in FIELDS for n in names])).to_csv(
                      ROOT/'data/data_dictionary/profile.csv',index=False)
    d,bad = clean(raw)
    bad.to_csv(OUT/'rejected.csv',index_label='source_index')
    return d,len(raw)
