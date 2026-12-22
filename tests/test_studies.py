import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'injection-molding/scripts'
DATA = ROOT / 'evals/files'
sys.path.insert(0, str(SCRIPTS))
import study


def invoke(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args],
                          text=True, capture_output=True, check=True)


class ShotStudies(unittest.TestCase):
    def read(self, raw, mode='balance'):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'measurements.csv'
            path.write_text(raw, encoding='utf-8-sig')
            return study.load(path, mode)

    def test_shot_level_missing_values_and_reference(self):
        result = json.loads(invoke('study.py', 'balance', DATA/'balance.csv').stdout)
        self.assertEqual(result['valid_shots'], 4)
        self.assertEqual(result['unique_lightest_counts'], {'C1': 0, 'C2': 4, 'C3': 0})
        self.assertEqual(result['shots'][2]['missing'], ['C2'])
        self.assertNotIn('imbalance_pct', result['shots'][2])
        self.assertEqual([round(r['imbalance_pct'], 2) for r in result['shots']
                          if 'imbalance_pct' in r], [6, 5.94, 7.84, 7])

    def test_no_invented_lag_with_ties(self):
        result = study.balance(*self.read('shot,A,B,C\n1,0,0,0\n2,1,1,2\n3,1,0,1'))
        self.assertEqual(result['valid_shots'], 2)
        self.assertEqual(result['shots'][1]['lightest'], ['A','B'])
        self.assertEqual(result['shots'][2]['imbalance_pct'], 100)
        self.assertEqual(result['unique_lightest_counts'], {'A': 0,'B': 1,'C': 0})

    def test_reject_bad_csv(self):
        for raw in ('shot,A,A\n1,1,2', 'shot,A,B\n1,3,-1', 'shot,A,B\n1,NaN,1',
                    'shot,A,B\n1,1,1\n1,2,2', 'shot,A,B\n1,1', 'shot,A,B\n,1,2'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                self.read(raw)

    def test_false_plateau_and_inclusive_boundary(self):
        result = json.loads(invoke('study.py','gate',DATA/'gate.csv','--band-g','0.02').stdout)
        a,b = result['cavities'].values()
        self.assertEqual([a['candidate_s'],b['candidate_s'],result['tool_candidate_s']],[2,4,4])
        self.assertEqual(b['series'][1]['onward_range_g'], 0.09)
        self.assertEqual(b['series'][3]['onward_range_g'], 0.02)

    def test_defer_until_replicated_and_complete(self):
        for last in ('', '3,b,2,', '3,b,2,2.8'):
            data = self.read('time_s,shot,A,B\n1,a,2,2\n1,b,2,2\n2,a,2,2\n'
                             '2,b,2,2\n3,a,2,2\n'+last, 'gate')
            self.assertIsNone(study.gate(*data,study.value('0.1','band'),2)['tool_candidate_s'])

    def test_zero_time_and_unsorted_rows(self):
        data = self.read('time_s,shot,A\n1,x,2\n0,x,2\n1,y,2\n0,y,2','gate')
        self.assertEqual(study.gate(*data,study.value('0.01','band'),1)['tool_candidate_s'],0)
        self.assertIsNone(study.gate(*data,study.value('0.01','band'),2)['tool_candidate_s'])

    def test_chart_needs_no_band(self):
        output = invoke('study.py','gate',DATA/'gate.csv','--chart').stdout
        self.assertIn('8.145', output)
        self.assertIn('8.215', output)
        self.assertIn('Time (s)',output)
        self.assertNotIn('candidate', output)

    def test_balance_chart(self):
        output = invoke('study.py','balance',DATA/'balance.csv','--chart').stdout
        self.assertIn('4 valid shots', output)
        self.assertRegex(output, r'C2 +4 +█')
        self.assertIn('Excluded shots: 1',output)
