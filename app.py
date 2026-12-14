from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date,timedelta
from config import FEATURES,logging
from predict import load,score,risk
from preprocess import read_csv
import database as db

st.set_page_config(page_title='Fraud analytics',layout='wide')
st.sidebar.title('Risk desk')
pages=['Overview','Transaction Prediction','Batch Fraud Detection','Data Analytics',
       'Model Performance','Transaction History','Risk and Compliance']
page=st.sidebar.radio('Workspace',pages)
st.sidebar.caption('Educational use only • Local session\n\nScores are uncalibrated. Review alerts manually.')
st.caption('AI Financial Fraud Detection & Risk Analytics')
st.title(page)
colors={'Low':'#138779','Medium':'#e69935','High':'#cf455a'}

def distribution(df):
    left,right=st.columns(2)
    counts=df.Class.map({0:'Legitimate',1:'Fraud'}).value_counts().reset_index()
    left.plotly_chart(px.bar(counts,x='Class',y='count',text_auto=True,log_y=True,
        title='Actual labels · logarithmic scale',color_discrete_sequence=['#176b87']),width='stretch')
    right.plotly_chart(px.pie(df,names='Risk',color='Risk',color_discrete_map=colors,
        hole=.68,title='Review bands'),width='stretch')

def export(df):
    st.dataframe(df,width='stretch',hide_index=True)
    st.download_button('Download visible rows',df.to_csv(index=False).encode(),'transactions.csv','text/csv')

def cases(batch):
    name=st.selectbox('Scoring pipeline',['best_model','logistic_regression','random_forest'])
    b=load(name)
    st.caption(f"{b['name']}  ·  {b['version']}  ·  alert threshold {b['t']:.9f}")
    if batch:
        upload=st.file_uploader('CSV with Time, V1–V28, Amount and optional Class',type='csv')
        st.download_button('Download labelled example',Path('data/sample.csv').read_bytes(),'sample.csv')
        if upload is None:
            return
        df=read_csv(upload)
        st.write(f'{len(df)} valid rows • {df.duplicated().sum()} exact repeats retained')
        st.dataframe(df.head())
    else:
        sample=read_csv('data/sample.csv')
        i=st.selectbox('Test example • edits remove the original label',range(len(sample)))
        df=st.data_editor(sample.loc[[i],FEATURES],key=f'edit{i}')
        if df.equals(sample.loc[[i],FEATURES]):
            df=sample.loc[[i]]
    key=(page,b['name'],b['version'],df.to_csv(index=False))
    if st.button('Run prediction',type='primary'):
        st.session_state.result=(key,score(df,b))
        st.session_state.saved=False
    old,out=st.session_state.get('result',(None,None))
    if old!=key:
        return
    if batch:
        view=out
        if st.checkbox('Alerts only'):
            view=view[view.Predicted==1]
        band=st.selectbox('Risk band',['All',*colors])
        if band!='All':
            view=view[view.Risk==band]
        export(view.sort_values('Probability',ascending=False))
    else:
        r=out.iloc[0]
        st.subheader('Suspicious • review' if r.Predicted else 'No model alert')
        st.write(f'Score {r.Probability:.6%} • {r.Risk} risk')
    st.caption('Risk bands and the learned classification threshold are independent.')
    if st.button(f'Save all {len(out)} predictions to MySQL',disabled=st.session_state.saved):
        ids=db.save(out,'batch' if batch else 'single')
        st.session_state.saved=True
        st.success(f'Saved {len(ids)}. First ID {ids[0]}')

def history():
    a,b,c=st.columns(3)
    start=a.date_input('From UTC',date.today()-timedelta(days=30))
    end=b.date_input('Through UTC',date.today()+timedelta(days=1))
    key=c.text_input('Transaction ID contains')
    flag=a.selectbox('Predicted',['All',0,1])
    band=b.selectbox('Risk',['All',*colors])
    actual=c.selectbox('Actual',['All',0,1])
    st.caption('Latest 10,000 matching predictions. Narrow the dates for larger histories.')
    df=db.history(start,end,key,flag,band,actual)
    export(df)
    st.subheader('Labelled monitoring • filtered records')
    d=df.dropna(subset=['actual']).copy()
    if len(d):
        d['missed']=(d.actual==1)&(d.predicted==0)
        d['false_alert']=(d.actual==0)&(d.predicted==1)
        st.dataframe(d.groupby(['model','version'])[['actual','predicted','missed','false_alert']].sum())
    else:
        st.info('No labelled outcomes in this view.')
    st.subheader('Registered test results')
    st.dataframe(db.query('SELECT * FROM model_performance ORDER BY training_date DESC'))

def main():
    if page in pages[1:3]:
        return cases(page==pages[2])
    if page==pages[5]:
        return history()
    if page==pages[6]:
        st.markdown(Path('CONTROLS.md').read_text(encoding='utf8'))
        return
    b=load()
    m=pd.read_csv('reports/model_metrics.csv')
    if set(m.version)!={b['version']}:
        raise ValueError('Reports and models differ. Finish retraining and restart.')
    if page==pages[4]:
        st.write(f"Selected {b['name']} by maximum validation F2, which emphasizes recall. Test labels were held back.")
        st.dataframe(m,width='stretch')
        st.download_button('Full metrics CSV',m.to_csv(index=False),'metrics.csv')
        for chart in ['confusion_matrix','model_comparison']:
            st.image('reports/'+chart+'.png')
        st.subheader('Random Forest • impurity importance')
        st.bar_chart(pd.read_csv('reports/importance.csv',index_col=0).head(12))
        if st.button('Register test results in MySQL'):
            db.register()
            st.success('Registered')
        return
    d=pd.read_csv('reports/test.csv')
    s=d[b['name']]
    d['Risk']=risk(s)
    st.caption('Held-out benchmark • saved user predictions appear in Transaction History')
    if page==pages[0]:
        f=m[(m.model==b['name'])&(m.split=='test')].iloc[0]
        cards=[('Transactions',len(d)),('Actual fraud',d.Class.sum()),('Predicted fraud',(s>=b['t']).sum()),
               ('Actual legitimate',(d.Class==0).sum()),('High risk',(d.Risk=='High').sum()),
               ('Fraud rate',f'{d.Class.mean():.3%}'),('Model',b['name'].replace('_',' ').title()),('Test F1',f'{f.f1:.4f}')]
        for i in (0,4):
            for col,(title,value) in zip(st.columns(4),cards[i:i+4]):
                col.metric(title,value,border=True)
    distribution(d)
    if page==pages[3]:
        st.line_chart(d.groupby((d.Time//3600).rename('Elapsed hour')).Class.sum(),y_label='Fraud count')
        st.dataframe(d.groupby('Class').Amount.describe())
        st.subheader('Full deduplicated benchmark')
        st.image('reports/patterns.png')
        st.image('reports/correlation.png')

try:
    main()
except Exception as e:
    logging.error('%s failed (%s)',page,type(e).__name__)
    st.error(f'{page} failed • {e}')
