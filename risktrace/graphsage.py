"""Snapshot-isolated, directed GraphSAGE experiment using only PyTorch.

Run only after examining the data audit and confirming feature positions. Edges
crossing time steps are excluded. Unknown nodes can transmit features but their
labels are never used in loss or metrics.
"""
import argparse, json, random
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from torch import nn
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, precision_recall_curve, precision_score, recall_score, f1_score, roc_auc_score, brier_score_loss, confusion_matrix
from risktrace.audit import audit, FILES
from risktrace.metrics import per_time_step

class MeanSAGE(nn.Module):
    def __init__(self, n_in, n_out):
        super().__init__(); self.self_linear=nn.Linear(n_in,n_out); self.neighbor_linear=nn.Linear(n_in,n_out,bias=False)
    def forward(self, x, edges):
        source, target=edges
        aggregate=torch.zeros_like(x); aggregate.index_add_(0,target,x[source])
        count=x.new_zeros((len(x),1)); count.index_add_(0,target,x.new_ones((len(target),1)))
        return self.self_linear(x)+self.neighbor_linear(aggregate/count.clamp(min=1))

class RiskSAGE(nn.Module):
    def __init__(self, n_features, hidden=32):
        super().__init__(); self.first=MeanSAGE(n_features,hidden); self.second=MeanSAGE(hidden,hidden); self.head=nn.Linear(hidden,1); self.dropout=nn.Dropout(.2)
    def forward(self,x,edges):
        x=self.dropout(torch.relu(self.first(x,edges))); x=torch.relu(self.second(x,edges)); return self.head(x).squeeze(-1)

def load_snapshots(folder, feature_count):
    audit(folder)
    f=pd.read_csv(folder / FILES['features'],header=None,dtype={0:str}); c=pd.read_csv(folder / FILES['classes'],dtype=str); c.columns=['id','label']
    f=f.merge(c,left_on=0,right_on='id',validate='one_to_one'); feature_cols=list(range(2,2+feature_count)); values=f[feature_cols].apply(pd.to_numeric,errors='raise').to_numpy(dtype=np.float32)
    train=(f[1].to_numpy()<=30) & f.label.isin(['1','2']).to_numpy(); imputer=SimpleImputer(strategy='median'); scaler=StandardScaler(); scaler.fit(imputer.fit_transform(values[train])); values=scaler.transform(imputer.transform(values)).astype(np.float32)
    edges=pd.read_csv(folder / FILES['edges'],dtype=str); edges.columns=['source','target']; times=f.set_index(0)[1]; edges=edges[edges.source.map(times).eq(edges.target.map(times))]
    snapshots=[]
    for t,part in f.groupby(1,sort=True):
        ids=part[0].tolist(); mapping={v:i for i,v in enumerate(ids)}; e=edges[edges.source.map(times).eq(t)]; pairs=[(mapping[a],mapping[b]) for a,b in zip(e.source,e.target)]
        edge_index=torch.tensor(pairs,dtype=torch.long).reshape(-1,2).T.contiguous(); labels=part.label.map({'1':1,'2':0}).fillna(-1).to_numpy(dtype=np.float32)
        snapshots.append((int(t),torch.tensor(values[part.index.to_numpy()],dtype=torch.float32),edge_index,torch.tensor(labels)))
    return snapshots

def collect(model, snapshots, lo, hi):
    targets=[]; scores=[]; model.eval()
    with torch.no_grad():
        for t,x,e,y in snapshots:
            if lo<=t<=hi:
                mask=y>=0; targets.extend(y[mask].tolist()); scores.extend(torch.sigmoid(model(x,e)[mask]).tolist())
    return np.asarray(targets),np.asarray(scores)

def run(folder, output, feature_count, epochs=30, seed=42):
    if not 1<=feature_count<=20: raise ValueError('Pilot permits at most 20 features to avoid known future-information ranges')
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    snapshots=load_snapshots(folder,feature_count); y_train=torch.cat([y[y>=0] for t,x,e,y in snapshots if t<=30]); positives=int((y_train==1).sum()); negatives=int((y_train==0).sum())
    if not positives or not negatives: raise ValueError('Training split must contain both classes')
    for lo,hi in [(31,34),(35,49)]:
        labels=torch.cat([y[y>=0] for t,x,e,y in snapshots if lo<=t<=hi]);
        if len(torch.unique(labels))!=2: raise ValueError('Each validation/test split must contain both classes')
    model=RiskSAGE(feature_count); optimizer=torch.optim.Adam(model.parameters(),lr=.001); criterion=nn.BCEWithLogitsLoss(pos_weight=torch.tensor(negatives/positives)); best=-1.; best_state=None; patience=0
    for epoch in range(epochs):
        model.train()
        for t,x,e,y in snapshots:
            if t>30: continue
            mask=y>=0
            if not mask.any(): continue
            optimizer.zero_grad(); loss=criterion(model(x,e)[mask],y[mask]); loss.backward(); optimizer.step()
        truth,score=collect(model,snapshots,31,34); ap=average_precision_score(truth,score)
        if ap>best: best=ap; best_state={k:v.detach().clone() for k,v in model.state_dict().items()}; patience=0
        else:
            patience+=1
            if patience>=5: break
    model.load_state_dict(best_state); truth,score=collect(model,snapshots,31,34); p,r,thresholds=precision_recall_curve(truth,score); fs=2*p[:-1]*r[:-1]/np.maximum(p[:-1]+r[:-1],1e-12); threshold=float(thresholds[np.argmax(fs)]) if len(thresholds) else .5
    truth,score=collect(model,snapshots,35,49); pred=score>=threshold
    result={'model':'directed mean GraphSAGE','seed':seed,'feature_count':feature_count,'epochs_run':epoch+1,'best_validation_ap':float(best),'threshold_selected_on_validation':threshold,'test_count':len(truth),'average_precision':float(average_precision_score(truth,score)),'precision':float(precision_score(truth,pred,zero_division=0)),'recall':float(recall_score(truth,pred,zero_division=0)),'f1':float(f1_score(truth,pred,zero_division=0)),'roc_auc':float(roc_auc_score(truth,score)),'brier':float(brier_score_loss(truth,score)),'confusion_matrix':confusion_matrix(truth,pred).tolist(),'per_time_step':per_time_step(truth,score,np.concatenate([np.full(int((y>=0).sum()),t) for t,x,e,y in snapshots if 35<=t<=49])),'preprocessing':'median imputer and standard scaler fit on labeled training nodes only','cross_time_edges':'excluded','observation_model':'retrospective within each time step'}
    output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(result,indent=2),encoding='utf8')

def main():
    p=argparse.ArgumentParser(); p.add_argument('input',type=Path); p.add_argument('--local-feature-count',type=int,required=True); p.add_argument('--output',type=Path,required=True); p.add_argument('--epochs',type=int,default=30); p.add_argument('--seed',type=int,default=42); a=p.parse_args(); run(a.input,a.output,a.local_feature_count,a.epochs,a.seed)
if __name__=='__main__': main()



