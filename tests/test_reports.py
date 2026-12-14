import unittest
import pandas as pd
from evaluate import metrics
from predict import load
from unittest.mock import patch
import database

class Reports(unittest.TestCase):
    def test_published_results(self):
        test=pd.read_csv('reports/test.csv',float_precision='round_trip')
        m=pd.read_csv('reports/model_metrics.csv',float_precision='round_trip')
        self.assertEqual(m[m.split=='validation'].sort_values(['f2','recall']).iloc[-1].model,load()['name'])
        for r in m[m.split=='test'].itertuples():
            actual=metrics(test.Class,test[r.model],r.threshold)
            for k,v in actual.items():
                self.assertAlmostEqual(v,getattr(r,k))

    def test_offline(self):
        with patch.dict('os.environ',DB_PASSWORD=''):
            with self.assertRaisesRegex(RuntimeError,'Storage unavailable'):
                database.register()
