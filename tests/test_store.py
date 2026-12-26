import sqlite3, tempfile, unittest
from contextlib import closing
from pathlib import Path
from risktrace.store import import_elliptic, load_snapshot

class StoreTests(unittest.TestCase):
    def test_import_omits_labels_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/'elliptic_txs_features.csv').write_text('a,1,99\nb,1,50\n',encoding='utf-8')
            (root/'elliptic_txs_edgelist.csv').write_text('txId1,txId2\na,b\n',encoding='utf-8')
            path=root/'store.db'
            import_elliptic(root,path)
            self.assertEqual(load_snapshot(path,'a'),({'a':1,'b':1},[('a','b')]))
            with closing(sqlite3.connect(path)) as db:
                tables={row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            self.assertEqual(tables,{'transactions','flows'})
            with self.assertRaises(FileExistsError): import_elliptic(root,path)

    def test_snapshot_isolation_and_limits(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'evidence.db'
            with closing(sqlite3.connect(path)) as db:
                db.executescript('CREATE TABLE transactions(tx_id TEXT PRIMARY KEY, time_step INTEGER);'
                                 'CREATE TABLE flows(source_tx TEXT, target_tx TEXT);')
                db.executemany('INSERT INTO transactions VALUES (?,?)',[('a',1),('b',1),('c',2)])
                db.executemany('INSERT INTO flows VALUES (?,?)',[('a','b'),('a','c')])
                db.commit()
            nodes,edges=load_snapshot(path,'a')
            self.assertEqual(nodes,{'a':1,'b':1})
            self.assertEqual(edges,[('a','b')])
            with self.assertRaises(ValueError): load_snapshot(path,'a',max_rows=1)
            with self.assertRaises(KeyError): load_snapshot(path,'absent')

if __name__ == '__main__': unittest.main()

