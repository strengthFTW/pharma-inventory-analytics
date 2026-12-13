import unittest
import pandas as pd
from src.data_cleaning import clean, headers, FIELDS, cents, OUT
from src.feature_engineering import enrich,segment


class Checks(unittest.TestCase):
    def test_headers(self):
        self.assertEqual(headers(['A.','A','a']),['a','a_2','a_3'])

    def test_rounding(self):
        self.assertEqual(cents('-1.005'),-101)
        self.assertIsNone(cents('bad'))

    def test_quarantine(self):
        row = dict.fromkeys(FIELDS,'1')
        row.update(posting_date='2024-03-01',debit_credit_ind='S')
        raw = pd.DataFrame([row,row,dict(row,material_document='2',quantity='-1'),
                            dict(row,material_document='3',posting_date='invalid')])
        good,bad = clean(raw)
        self.assertEqual((len(good),len(bad)),(1,3))

    def test_reversals(self):
        d = pd.DataFrame(dict(movement_type=['101','102','201','202','311'],
                              quantity=[1,-1,-1,1,1],minor=[20,-20,-10,10,0],
                              consumption=None,receipt_indicator=None,currency='INR',
                              base_unit_of_measure='KG',posting_date=pd.Timestamp('2024-01-01')))
        enrich(d)
        self.assertEqual(d.issue_minor.tolist(),[0,0,10,-10,0])
        self.assertEqual(d.receipt_minor.tolist(),[20,-20,0,0,0])

    def test_snapshot(self):
        m = pd.read_csv(OUT/'materials.csv')
        self.assertEqual((m.lines.sum(),m.issues.sum(),m.review.sum()),(61567,214669697400,638))
        self.assertEqual(len(m[m.abc=='A']),384)
