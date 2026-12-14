import joblib
from preprocess import validate, FEATURES
from risk_analysis import risk

def load(name='best_model'):
    try:
        return joblib.load('models/'+name+'.joblib')
    except FileNotFoundError as e:
        raise ValueError('Missing model. Run python train_model.py') from e

def score(df,b):
    out=validate(df)
    s=b['pipe'].predict_proba(out[FEATURES])[:,1]
    out['Probability']=s
    out['Predicted']=(s>=b['t']).astype(int)
    out['Risk']=risk(s)
    out['Model']=b['name']
    out['Version']=b['version']
    return out
