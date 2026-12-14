import unittest,os
from datetime import date,timedelta
from predict import score,load
from preprocess import read_csv,validate,FEATURES
from train_model import candidates
from evaluate import metrics
from risk_analysis import risk
from streamlit.testing.v1 import AppTest
import database as db

class System(unittest.TestCase):
    def setUp(self):
        self.df=read_csv('data/sample.csv')

    def test_validation(self):
        for bad in [self.df.drop(columns='V1'),self.df.assign(Time=-1),
                    self.df.assign(V2=float('nan')),self.df.assign(Class=5),self.df.assign(Amount='x')]:
            with self.assertRaises(ValueError):
                validate(bad)

    def test_bands(self):
        self.assertEqual(list(risk([0,.299,.30,.699,.70,1])),['Low','Low','Medium','Medium','High','High'])

    def test_training(self):
        for pipe in candidates().values():
            pipe.fit(self.df[FEATURES],self.df.Class)
            self.assertEqual(pipe.predict_proba(self.df[FEATURES]).shape,(20,2))

    def test_metrics(self):
        m=metrics([0,1,0,1],__import__('numpy').array([0,.9,.7,.2]),.5)
        self.assertEqual(m['f1'],.5)
        self.assertEqual(m['FN'],1)

    def test_saved_batch(self):
        for name in ['best_model',*candidates()]:
            b=load(name)
            out=score(self.df.drop(columns='Class'),b)
            self.assertTrue(out.Probability.between(0,1).all())
            self.assertEqual(out.Predicted.iloc[0],score(self.df.head(1),b).Predicted.iloc[0])

    def test_dashboard(self):
        app=AppTest.from_file('app.py',default_timeout=30).run()
        self.assertEqual(len(app.metric),8)
        for page in app.radio[0].options:
            app.radio[0].set_value(page).run()
            self.assertFalse(app.exception)
            if page!='Transaction History' or os.getenv('LIVE_DB'):
                self.assertFalse(app.error,[x.value for x in app.error])
            if page=='Transaction Prediction':
                app.button[0].click().run()
                self.assertTrue(app.subheader)
                self.assertFalse(app.error)

    @unittest.skipUnless(os.getenv('LIVE_DB')=='1','Requires configured MySQL')
    def test_mysql(self):
        db.register()
        ids=db.save(score(self.df.head(2),load()),'integration-test')
        today=date.today()
        self.assertEqual(len(db.history(today-timedelta(days=2),today+timedelta(days=2),ids[0])),1)
