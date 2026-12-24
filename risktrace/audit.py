"""Audit an Elliptic CSV release without redistributing its contents."""
import argparse, hashlib, json
from pathlib import Path
import pandas as pd

FILES = {'features':'elliptic_txs_features.csv','edges':'elliptic_txs_edgelist.csv','classes':'elliptic_txs_classes.csv'}
def checksum(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def audit(folder):
    paths = {k: Path(folder) / v for k,v in FILES.items()}
    features = pd.read_csv(paths['features'], header=None, dtype={0:str})
    edges = pd.read_csv(paths['edges'], dtype=str)
    classes = pd.read_csv(paths['classes'], dtype=str)
    if features.shape[1] != 167 or edges.shape[1] != 2 or classes.shape[1] != 2:
        raise ValueError('Unexpected schema: inspect the release documentation before proceeding')
    features.columns = ['tx_id','time_step'] + [f'feature_{i}' for i in range(1,166)]
    edges.columns = ['source','target']; classes.columns = ['tx_id','class']
    if features.tx_id.isna().any() or features.tx_id.duplicated().any() or classes.tx_id.isna().any() or classes.tx_id.duplicated().any():
        raise ValueError('Missing or duplicate transaction IDs')
    if set(classes['class'].dropna()) - {'1','2','unknown'} or classes['class'].isna().any():
        raise ValueError('Unexpected or missing class values')
    if set(features.tx_id) != set(classes.tx_id):
        raise ValueError('Feature and label IDs do not match')
    if edges.isna().any().any() or not set(edges.source).union(edges.target).issubset(set(features.tx_id)):
        raise ValueError('Missing edge endpoint')
    features.time_step = pd.to_numeric(features.time_step, errors='raise')
    if features.time_step.isna().any() or not features.time_step.between(1,49).all() or not (features.time_step % 1 == 0).all():
        raise ValueError('Invalid time step')
    times = features.set_index('tx_id').time_step
    merged = features[['tx_id','time_step']].merge(classes,on='tx_id',validate='one_to_one')
    merged['partition'] = pd.cut(merged.time_step,[0,30,34,49],labels=['train','validation','test'])
    return {'sha256':{k:checksum(p) for k,p in paths.items()},'features_shape':list(features.shape),'edge_count':len(edges),'duplicate_edges':int(edges.duplicated().sum()),'self_loops':int((edges.source == edges.target).sum()),'cross_time_edges':int((edges.source.map(times).to_numpy()!=edges.target.map(times).to_numpy()).sum()),'missing_values':int(features.isna().sum().sum()),'label_counts':{str(p):g['class'].value_counts().to_dict() for p,g in merged.groupby('partition',observed=True)}}

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('input',type=Path); parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args(); result=audit(args.input); args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(json.dumps(result,indent=2),encoding='utf8'); print(json.dumps(result,indent=2))
if __name__ == '__main__': main()


