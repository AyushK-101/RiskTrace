import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import pandas as pd
from risktrace.audit import audit

class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name)
        rows=[]; labels=[]
        for t in [1, 31, 35]:
            for i in range(6):
                ident=f'{t}-{i}'
                rows.append([ident,t] + [float((i+j)%3) for j in range(165)])
                labels.append([ident, 'unknown' if i==5 else ('1' if i%2 else '2')])
        pd.DataFrame(rows).to_csv(self.path/'elliptic_txs_features.csv',header=False,index=False)
        pd.DataFrame(labels,columns=['txId','class']).to_csv(self.path/'elliptic_txs_classes.csv',index=False)
        pd.DataFrame([['1-0','1-1'],['1-1','31-0']],columns=['txId1','txId2']).to_csv(self.path/'elliptic_txs_edgelist.csv',index=False)
    def tearDown(self): self.tmp.cleanup()
    def test_audit_and_temporal_baselines(self):
        report=audit(self.path)
        self.assertEqual(report['cross_time_edges'],1)
        self.assertEqual(report['label_counts']['test']['unknown'],1)
        result=self.path/'results.json'
        subprocess.run([sys.executable,'-m','risktrace.baselines',str(self.path),'--local-feature-count','3','--output',str(result)],check=True)
        data=json.loads(result.read_text(encoding='utf8'))
        self.assertEqual(set(data['models']), {'dummy','logistic','random_forest'})
        for value in data['models'].values():
            self.assertEqual(value['test_count'],5)
            self.assertEqual(sum(map(sum,value['confusion_matrix'])),5)
    def test_unknown_edge_rejected(self):
        pd.DataFrame([['missing','1-1']],columns=['txId1','txId2']).to_csv(self.path/'elliptic_txs_edgelist.csv',index=False)
        with self.assertRaisesRegex(ValueError,'endpoint'): audit(self.path)
    def test_unknown_class_rejected(self):
        p=self.path/'elliptic_txs_classes.csv'; c=pd.read_csv(p); c.loc[0,'class']='bad'; c.to_csv(p,index=False)
        with self.assertRaisesRegex(ValueError,'class'): audit(self.path)
if __name__ == '__main__': unittest.main()

