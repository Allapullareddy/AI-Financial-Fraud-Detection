import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from evaluate import roc_curve,precision_recall_curve,classification_report

def save(name):
    plt.tight_layout()
    plt.savefig('reports/'+name+'.png',dpi=130)
    plt.close()

def render(df,test,rows):
    sns.set_theme(style='whitegrid')
    _,axes=plt.subplots(1,2,figsize=(10,4))
    for ax,r in zip(axes,rows[2:]):
        sns.heatmap([[r['TN'],r['FP']],[r['FN'],r['TP']]],annot=True,fmt='d',cmap='Blues',ax=ax)
        ax.set(title=r['model'],xlabel='Predicted',ylabel='Actual')
    save('confusion_matrix')
    _,axes=plt.subplots(1,2,figsize=(11,5))
    with open('reports/classification.txt','w') as f:
        for r in rows[2:]:
            name=r['model']
            y,s=test.Class,test[name]
            print(name,classification_report(y,s>=r['threshold'],digits=5,zero_division=0),file=f)
            x,z,_=roc_curve(y,s)
            axes[0].plot(x,z,label=name)
            p,rec,_=precision_recall_curve(y,s)
            axes[1].plot(rec,p,label=name)
    for ax,x,y in zip(axes,['False positive rate','Recall'],['True positive rate','Precision']):
        ax.set(xlabel=x,ylabel=y)
        ax.legend()
    save('model_comparison')
    plt.figure(figsize=(12,10))
    sns.heatmap(df.corr(),center=0,cmap='vlag',vmin=-1,vmax=1)
    save('correlation')
    _,a=plt.subplots(2,2,figsize=(11,8))
    counts=df.Class.value_counts()
    counts.plot.bar(ax=a[0,0],logy=True,title=f'Counts (log) • fraud {100*df.Class.mean():.3f}%')
    for k,g in df.groupby('Class'):
        for ax,v,label in [(a[0,1],np.log1p(g.Amount),'log(1 + amount)'),(a[1,0],g.Time/3600,'Elapsed hours')]:
            ax.hist(v,bins=40,density=True,alpha=.55,label=str(k))
            ax.set_xlabel(label)
            ax.legend()
    sns.boxplot(data=df,x='Class',y='Amount',showfliers=False,ax=a[1,1])
    save('patterns')
