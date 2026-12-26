"""Small public synthetic smoke benchmark; not an independent agent evaluation."""
import argparse
import json
from .assistant import LocalOllama, run_assistant

CASES = [
    ('linked', {'a': 1, 'b': 1}, [('a', 'b')], 'a', {'flow:a:b'}),
    ('two_hops', {'a': 1, 'b': 1, 'c': 1}, [('a', 'b'), ('b', 'c')], 'a', {'flow:a:b', 'flow:b:c'}),
    ('isolated', {'a': 1, 'b': 2}, [('a', 'b')], 'a', set()),
]

class Baseline:
    def __init__(self, retrieve):
        self.retrieve = retrieve
        self.called = False

    def chat(self, messages, tools):
        if self.retrieve and not self.called:
            self.called = True
            return {'tool_calls': [{'function': {'name': 'get_neighborhood', 'arguments': {}}}]}
        return {}

def evaluate(factory):
    rows = []
    for name, nodes, edges, case, expected in CASES:
        report = run_assistant(case, nodes, edges, factory())
        actual = {eid for item in report['observations'] for eid in item['evidence_ids']}
        rows.append({'case': name, 'expected_count': len(expected), 'returned_count': len(actual),
                     'exact_evidence_match': actual == expected and report['failure'] is None,
                     'appropriate_abstention': not expected and report['recommendation'] == 'INSUFFICIENT_EVIDENCE' and report['failure'] is None,
                     'failure': report['failure'], 'elapsed_seconds': report['elapsed_seconds']})
    return rows

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True, help='Locally installed Ollama model')
    args = parser.parse_args()
    result = {'scope': 'public synthetic smoke cases, not independent validation', 'model': args.model,
              'deterministic': evaluate(lambda: Baseline(True)),
              'no_evidence': evaluate(lambda: Baseline(False)),
              'local_model': evaluate(lambda: LocalOllama(args.model))}
    print(json.dumps(result, indent=2))
    if any(row['failure'] for row in result['local_model']):
        raise SystemExit('Model errors occurred; do not interpret as a successful evaluation.')

if __name__ == '__main__':
    main()

