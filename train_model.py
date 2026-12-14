from config import FEATURES, SEED, logging
from preprocess import read_csv
from evaluate import metrics,threshold
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from datetime import datetime,timezone
import pandas as pd
import joblib

def candidates():
    return {
        'logistic_regression':make_pipeline(StandardScaler(),LogisticRegression(
            class_weight='balanced',max_iter=500,random_state=SEED)),
        'random_forest':make_pipeline(RandomForestClassifier(n_estimators=64,
            max_depth=15,min_samples_leaf=2,max_samples=.65,class_weight='balanced_subsample',
            n_jobs=3,random_state=SEED))}

def split(df,fraction):
    return train_test_split(df,test_size=fraction,stratify=df.Class,random_state=SEED)

def train():
    raw=read_csv('data/creditcard.csv',True)
    raw.info()
    df=raw.drop_duplicates()
    print('Raw, distinct, missing cells',len(raw),len(df),raw.isna().sum().sum())
    print(df.groupby('Class').Amount.describe())
    pool,test=split(df,.2)
    fit,val=split(pool,.2)
    version=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    runs={}
    rows=[]
    for name,pipe in candidates().items():
        print('Training',name,flush=True)
        pipe.fit(fit[FEATURES],fit.Class)
        s=pipe.predict_proba(val[FEATURES])[:,1]
        t=threshold(val.Class,s)
        rows.append(dict(model=name,split='validation',version=version,**metrics(val.Class,s,t)))
        runs[name]=dict(name=name,version=version,pipe=pipe,t=t)
    winner=max(rows,key=lambda d:(d['f2'],d['recall']))['model']
    joblib.dump(runs[winner],'models/best_model.joblib',compress=3)
    results=test[['Time','Amount','Class']].copy()
    for name,b in runs.items():
        joblib.dump(b,'models/'+name+'.joblib',compress=3)
        s=b['pipe'].predict_proba(test[FEATURES])[:,1]
        rows.append(dict(model=name,split='test',version=version,**metrics(test.Class,s,b['t'])))
        results[name]=s
    pd.DataFrame(rows).to_csv('reports/model_metrics.csv',index=False)
    results.to_csv('reports/test.csv',index=False)
    test.groupby('Class').head(10).to_csv('data/sample.csv',index=False)
    pd.Series(runs['random_forest']['pipe'][-1].feature_importances_,index=FEATURES).sort_values(
        ascending=False).to_csv('reports/importance.csv',header=['importance'])
    print(winner,pd.DataFrame(rows).to_string(index=False))
    from charts import render
    render(df,results,rows)

if __name__=='__main__':
    try:
        train()
    except Exception:
        logging.exception('Training failed')
        raise
