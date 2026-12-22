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

    def test_delivery_range_and_incomplete_runs(self):
        result = json.loads(invoke('study.py', 'delivery', DATA/'delivery.csv').stdout)
        self.assertEqual(result['shots'], 10)
        self.assertAlmostEqual(result['variation_pct'], 100 * 1.3 / 182.5)
        self.assertAlmostEqual(result['drift_g'], -0.12)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'short.csv'
            for raw in ('shot,shot_g\n' + ''.join(f'{i},100\n' for i in range(9)),
                        'shot,shot_g\n' + ''.join(f'{i},{"" if i == 4 else 100}\n' for i in range(11))):
                path.write_text(raw)
                result = study.delivery(study.load_delivery(path))
                self.assertIsNone(result['variation_pct'])
                self.assertIn('ten consecutive', result['status'])
            for raw in ('shot,weight\n1,2', 'shot,shot_g\n1,0', 'shot,shot_g\n1,5\n1,5',
                        'shot,shot_g,extra\n1,5,5'):
                path.write_text(raw)
                with self.subTest(raw=raw), self.assertRaises(ValueError):
                    study.load_delivery(path)
        self.assertIn('over 10 shots', invoke('study.py', 'delivery', DATA/'delivery.csv', '--chart').stdout)

    def test_viscosity_indices_and_limited_speeds(self):
        result = json.loads(invoke('study.py', 'viscosity', DATA/'viscosity.csv').stdout)
        points = result['points']
        self.assertEqual([p['speed'] for p in points], [10, 20, 40, 60, 80, 100, 120, 140])
        self.assertEqual(result['viscosity_index_unit'], 'bar·s')
        self.assertAlmostEqual(points[4]['viscosity_index'], 524.16)
        self.assertAlmostEqual(points[4]['rate_index'], 1 / 0.52)
        self.assertIsNone(points[0]['change_pct_from_slower'])
        self.assertAlmostEqual(points[6]['change_pct_from_slower'], 100 * (463.68 - 483.84) / 483.84)
        self.assertTrue(points[7]['pressure_limited'])
        self.assertIsNone(points[7]['change_pct_from_slower'])
        chart = invoke('study.py', 'viscosity', DATA/'viscosity.csv', '--chart').stdout
        self.assertIn('pressure-limited', chart)
        self.assertRegex(chart, r'140 +2\.941 +476\.00 +█+ \*')

    def test_viscosity_hydraulic_needs_one_ratio(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'hydraulic.csv'
            path.write_text('speed,shot,fill_s,hydraulic_psi\n20,a,1,1000\n20,b,,1000\n10,a,2,800\n')
            data = study.load_viscosity(path)
            with self.assertRaises(ValueError):
                study.viscosity(*data)
            result = study.viscosity(*data, study.value('10', 'ratio', False))
            slow, fast = result['points']
            self.assertEqual((slow['speed'], slow['plastic_pressure'], slow['viscosity_index']), (10, 8000, 16000))
            self.assertEqual((fast['n'], fast['missing'], fast['change_pct_from_slower']), (1, 1, -37.5))
            path.write_text('speed,shot,fill_s,transfer_psi\n20,a,1,1000\n')
            with self.assertRaises(ValueError):
                study.viscosity(*study.load_viscosity(path), study.value('10', 'ratio', False))
            for raw in ('speed,shot,fill_s\n1,a,1', 'speed,shot,fill_s,pressure\n1,a,1,5',
                        'speed,shot,fill_s,transfer_bar\n0,a,1,5', 'speed,shot,fill_s,transfer_bar\n1,a,0,5',
                        'speed,shot,fill_s,transfer_bar,limited\n1,a,1,5,maybe',
                        'speed,shot,fill_s,transfer_bar\n1,a,1,5\n1,a,1,5'):
                path.write_text(raw)
                with self.subTest(raw=raw), self.assertRaises(ValueError):
                    study.load_viscosity(path)
