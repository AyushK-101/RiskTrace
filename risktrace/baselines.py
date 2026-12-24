"""Temporal baseline experiment. Local feature positions must be explicitly confirmed."""
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve, precision_score, recall_score, f1_score, roc_auc_score, brier_score_loss, confusion_matrix
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from risktrace.audit import audit, FILES
from risktrace.metrics import per_time_step

def main():
    p=argparse.ArgumentParser(); p.add_argument('input',type=Path); p.add_argument('--local-feature-count',type=int,required=True,help='Number of local features confirmed in release documentation'); p.add_argument('--output',type=Path,required=True); p.add_argument('--seed',type=int,default=42); a=p.parse_args()
    if not 1 <= a.local_feature_count <= 20: p.error('pilot permits at most 20 features to avoid known future-information ranges')
    data_audit=audit(a.input)
    f=pd.read_csv(a.input / FILES['features'],header=None,dtype={0:str}); c=pd.read_csv(a.input / FILES['classes'],dtype=str); c.columns=['id','label']; f=f.merge(c,left_on=0,right_on='id',validate='one_to_one')
    f=f[f.label.isin(['1','2'])].copy(); y=(f.label=='1').astype(int).to_numpy(); t=f[1].to_numpy(); X=f[list(range(2,2+a.local_feature_count))].apply(pd.to_numeric,errors='raise').to_numpy()
    train=t<=30; val=(t>=31)&(t<=34); test=t>=35
    for name,mask in [('train',train),('validation',val),('test',test)]:
        if len(np.unique(y[mask])) != 2: raise ValueError(f'{name} must contain both classes; revise and document split before evaluation')
    models={'dummy':DummyClassifier(strategy='prior'),'logistic':make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),LogisticRegression(class_weight='balanced',max_iter=1000,random_state=a.seed)),'random_forest':make_pipeline(SimpleImputer(strategy='median'),RandomForestClassifier(n_estimators=200,class_weight='balanced',random_state=a.seed,n_jobs=-1))}
    results={}
    for name,model in models.items():
        model.fit(X[train],y[train]); vs=model.predict_proba(X[val])[:,1]; ps,rs,thresholds=precision_recall_curve(y[val],vs); f1=2*ps[:-1]*rs[:-1]/np.maximum(ps[:-1]+rs[:-1],1e-12); threshold=float(thresholds[np.argmax(f1)]) if len(thresholds) else 0.5
        score=model.predict_proba(X[test])[:,1]; pred=(score>=threshold).astype(int); truth=y[test]
        results[name]={'per_time_step':per_time_step(truth,score,t[test]),'threshold_selected_on_validation':threshold,'test_count':int(test.sum()),'test_prevalence':float(truth.mean()),'average_precision':float(average_precision_score(truth,score)),'precision':float(precision_score(truth,pred,zero_division=0)),'recall':float(recall_score(truth,pred,zero_division=0)),'f1':float(f1_score(truth,pred,zero_division=0)),'roc_auc':float(roc_auc_score(truth,score)),'brier':float(brier_score_loss(truth,score)),'confusion_matrix':confusion_matrix(truth,pred).tolist()}
    a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps({'protocol':'retrospective temporal split 1-30 / 31-34 / 35-49','local_feature_count':a.local_feature_count,'seed':a.seed,'audit':data_audit,'models':results},indent=2),encoding='utf8')
if __name__=='__main__': main()



