import unittest
from risktrace.assistant import run_assistant

class Provider:
    def __init__(self, messages): self.messages=iter(messages)
    def chat(self, messages, tools): return next(self.messages)

def call(name='get_neighborhood', arguments=None):
    return {'tool_calls':[{'function':{'name':name, 'arguments':arguments or {}}}]}

class AssistantTests(unittest.TestCase):
    def setUp(self):
        self.nodes={'a':1,'b':1,'outside':2,'empty':1}
        self.edges=[('a','b'),('a','outside')]
    def test_retrieval_and_case_scope(self):
        result=run_assistant('a',self.nodes,self.edges,Provider([call(),{}]))
        self.assertEqual(result['recommendation'],'MANUAL_REVIEW')
        self.assertEqual(result['observations'][0]['evidence_ids'],['flow:a:b'])
        self.assertEqual(len(result['observations']),1)
    def test_isolated_and_no_tool_abstain(self):
        for case, responses in [('empty',[call(),{}]),('a',[{}])]:
            self.assertEqual(run_assistant(case,self.nodes,self.edges,Provider(responses))['recommendation'],'INSUFFICIENT_EVIDENCE')
    def test_wrong_tool_and_scope_fail_closed(self):
        for attempt in [call('execute_sql'), call(arguments={'case_id':'outside'})]:
            report=run_assistant('a',self.nodes,self.edges,Provider([attempt]))
            self.assertEqual(report['recommendation'],'INSUFFICIENT_EVIDENCE')
            self.assertEqual(report['failure'],'ValueError')
    def test_unavailable_provider_abstains(self):
        class Broken:
            def chat(self,*args): raise TimeoutError()
        report=run_assistant('a',self.nodes,self.edges,Broken())
        self.assertEqual(report['failure'],'TimeoutError')
        self.assertEqual(report['recommendation'],'INSUFFICIENT_EVIDENCE')
    def test_model_prose_is_not_used_as_fact(self):
        result=run_assistant('a',self.nodes,self.edges,Provider([call(),{'content':'This is a criminal.'}]))
        self.assertNotIn('criminal',str(result))

if __name__ == '__main__': unittest.main()

