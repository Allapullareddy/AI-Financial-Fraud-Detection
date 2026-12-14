from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix, classification_report,
    roc_curve, precision_recall_curve)
import numpy as np

def threshold(y,s):
    p,r,t=precision_recall_curve(y,s)
    # F2 weights recall more heavily. Resolve ties toward higher recall.
    return float(t[np.argmax((5*p*r/(4*p+r+1e-15))[:-1])])

def metrics(y,s,t):
    a=s>=t
    tn,fp,fn,tp=confusion_matrix(y,a,labels=[0,1]).ravel()
    return dict(threshold=t,accuracy=accuracy_score(y,a),precision=precision_score(y,a,zero_division=0),
        recall=recall_score(y,a,zero_division=0),f1=f1_score(y,a,zero_division=0),
        roc_auc=roc_auc_score(y,s),average_precision=average_precision_score(y,s),
        f2=5*tp/max(1,5*tp+4*fn+fp),TN=tn,FP=fp,FN=fn,TP=tp)
