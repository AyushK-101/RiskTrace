import unittest
from risktrace.verifier import verify_report
class VerifierTests(unittest.TestCase):
    def test_known_reference(self):
        report={'transaction_id':'a','recommendation':'MANUAL_REVIEW','observations':[{'statement':'A flow exists.','evidence_ids':['flow:a:b']}]}
        self.assertEqual(verify_report(report,{'flow:a:b'},'a'),[])
        self.assertTrue(verify_report(report,set(),'a'))
        self.assertTrue(verify_report(report,{'flow:a:b'},'other'))
    def test_empty_report_abstains(self):
        report={'transaction_id':'a','recommendation':'MANUAL_REVIEW','observations':[]}
        self.assertTrue(verify_report(report,set(),'a'))
        report['recommendation']='INSUFFICIENT_EVIDENCE'
        self.assertEqual(verify_report(report,set(),'a'),[])
    def test_malformed_reference(self):
        r={'transaction_id':'a','recommendation':'MANUAL_REVIEW','observations':[{'statement':'x','evidence_ids':[{}]}]}
        self.assertTrue(verify_report(r,set(),'a'))
if __name__=='__main__': unittest.main()

