import unittest
from risktrace.graph import neighborhood

class GraphTests(unittest.TestCase):
    def test_direction_and_snapshot_scope(self):
        nodes={'a':1,'b':1,'c':1,'future':2}
        graph=neighborhood('b',nodes,[('a','b'),('b','c'),('b','future')])
        self.assertEqual(graph['nodes'],['a','b','c'])
        self.assertEqual([(x['source'],x['target']) for x in graph['edges']],[('a','b'),('b','c')])
    def test_limits_and_isolated(self):
        self.assertEqual(neighborhood('a',{'a':1},[])['edges'],[])
        g=neighborhood('a',{'a':1,'b':1,'c':1},[('a','b'),('a','c')],max_nodes=2)
        self.assertTrue(g['truncated']); self.assertEqual(g['nodes'],['a','b'])
    def test_bad_scope_and_limits(self):
        with self.assertRaises(KeyError): neighborhood('no',{'a':1},[])
        with self.assertRaises(ValueError): neighborhood('a',{'a':1},[],max_hops=3)
    def test_edge_limit(self):
        g=neighborhood('a',{'a':1,'b':1},[('a','b'),('b','a')],max_edges=1)
        self.assertTrue(g['truncated']); self.assertEqual(len(g['edges']),1)
if __name__ == '__main__': unittest.main()
