from pathlib import Path
import subprocess
import sys
import unittest

SKILL = Path(__file__).resolve().parents[1] / 'injection-molding'
sys.path.insert(0, str(SKILL / 'scripts'))
import molding_math


def cli(name, *args):
    return subprocess.check_output([sys.executable, str(SKILL / 'scripts' / (name+'.py')), *args],
                                   text=True, cwd=Path.home())


class Studies(unittest.TestCase):
    def test_balance(self):
        self.assertIn('= 10\n', cli('molding_math','balance','10','9.5','9','10'))
        self.assertEqual(molding_math.calculate('balance',[0,1])['Cavity imbalance (%)'],100)

    def test_ring(self):
        self.assertIn('= 2\n', cli('molding_math','ring','101','99',*['100']*8))

    def test_shrink(self):
        self.assertIn('= 0.5\n', cli('molding_math','shrink','100','99.5'))

    def test_clamp(self):
        self.assertIn('(US-ton) = 66', cli('molding_math','clamp','22','3','--unit','US-ton/in2'))

    def test_rheology(self):
        actual = cli('molding_math','rheology','0.8','600','--unit','bar')
        self.assertIn('1.25',actual)
        self.assertIn('(bar s) = 480',actual)

    def test_invalid_inputs(self):
        for mode, vals in [('balance',[0,0]),('balance',[2,-1]),('ring',[1,2]),
                           ('shrink',[0,1]),('rheology',[1,float('nan')]),('clamp',[2,4])]:
            with self.assertRaises(ValueError):
                molding_math.calculate(mode,vals)
