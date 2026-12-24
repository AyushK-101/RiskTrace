import unittest
from risktrace.metrics import per_time_step
class MetricsTests(unittest.TestCase):
    def test_missing_class_and_slice_counts(self):
        r=per_time_step([1,0,0],[.9,.1,.3],[35,35,36])
        self.assertEqual(r[0]['average_precision'],1.0)
        self.assertIsNone(r[1]['average_precision'])
        self.assertEqual(r[1]['count'],1)
    def test_inconsistent_lengths(self):
        with self.assertRaises(ValueError): per_time_step([1],[],[35])
if __name__=='__main__': unittest.main()

