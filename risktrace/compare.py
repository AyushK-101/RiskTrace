"""Run a fixed, exploratory seed comparison; do not tune on these results."""
import argparse, json, subprocess, sys
from pathlib import Path
from statistics import mean

def main():
    p=argparse.ArgumentParser(); p.add_argument('input',type=Path); p.add_argument('--output',type=Path,required=True); p.add_argument('--seeds',type=int,nargs='+',default=[11,23,42]); p.add_argument('--epochs',type=int,default=20); a=p.parse_args()
    if not a.seeds or len(a.seeds)!=len(set(a.seeds)): p.error('seeds must be unique')
    a.output.mkdir(parents=True,exist_ok=True); runs=[]
    for seed in a.seeds:
        for module in ('baselines','graphsage'):
            path=a.output / f'{module}-seed-{seed}.json'
            cmd=[sys.executable,'-m',f'risktrace.{module}',str(a.input),'--local-feature-count','20','--seed',str(seed),'--output',str(path)]
            if module=='graphsage': cmd.extend(['--epochs',str(a.epochs)])
            subprocess.run(cmd,check=True)
            runs.append({'module':module,'seed':seed,'artifact':path.name,'result':json.loads(path.read_text(encoding='utf8'))})
    groups={}
    for run in runs:
        results=run['result']['models'] if run['module']=='baselines' else {'graphsage':run['result']}
        for name,metrics in results.items(): groups.setdefault(name,[]).append({'seed':run['seed'],'test_ap':metrics['average_precision']})
    summary={name:{'runs':data,'mean_test_ap':mean(x['test_ap'] for x in data),'min_test_ap':min(x['test_ap'] for x in data),'max_test_ap':max(x['test_ap'] for x in data)} for name,data in groups.items()}
    (a.output/'summary.json').write_text(json.dumps({'warning':'Exploratory: test split already inspected; no independent holdout','seeds':a.seeds,'models':summary},indent=2),encoding='utf8')
if __name__=='__main__': main()

