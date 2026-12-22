from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'injection-molding/scripts/sizing.py'
PICK = 'robot --tool-kg 3.5 --parts 4 --part-g 40 --runner-g 20'
MOLD = 'press --cavities 4 --part-cm2 60 --runner-cm2 10'


class Sizing(unittest.TestCase):
    def run_case(self, args, invalid=False):
        result = subprocess.run([sys.executable, str(SCRIPT), *args.split()],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 2 if invalid else 0, result.stderr)
        if invalid:
            self.assertNotIn('Traceback', result.stderr)
            self.assertFalse(result.stdout)
        else:
            self.assertIn('Preliminary only', result.stdout)
        return result.stdout

    def test_force_and_mass_count_runner_once(self):
        out = self.run_case(MOLD + ' --cavity-bar 400 --reserve-pct 10 --clamp-kn 1200'
                            ' --part-g 40 --runner-g 20 --shot-range-g 75 240')
        for field in ('250 cm²', '1000 kN', '1100 kN', 'spare 100 kN', '123.64', '180 g'):
            self.assertIn(field, out)

    def test_zero_feed_no_assumed_reserve(self):
        out = self.run_case('press --cavities 2 --part-cm2 50 --runner-cm2 0'
                            ' --cavity-bar 300 --clamp-kn 299')
        self.assertIn('without reserve: 300 kN', out)
        self.assertIn('SHORT 1 kN', out)

    def test_missing_pressure(self):
        out = self.run_case(MOLD)
        self.assertIn('Clamp unknown', out)
        self.assertNotIn('US tons', out)

    def test_shot_window_both_limits(self):
        for mass, status in [(10, 'BELOW by 5 g'), (30, 'at limit'), (40, 'ABOVE by 10 g')]:
            with self.subTest(mass=mass):
                out = self.run_case(f'press --cavities 1 --part-g {mass} --runner-g 0 --shot-range-g 15 30')
                self.assertIn(status, out)

    def test_opening_and_daylight_are_separate(self):
        out = self.run_case('press --mold-mm 420 360 320 --tie-gap-mm 450 340'
                            ' --thickness-range-mm 330 400 --open-mm 350 --stroke-mm 380 --daylight-mm 650')
        self.assertIn('Envelope height: 360 mm vs 340 mm | SHORT 20 mm', out)
        self.assertIn('BELOW by 10 mm', out)
        self.assertIn('Opening stroke: 350 mm vs 380 mm | spare 30 mm', out)
        self.assertIn('Required daylight: 670 mm vs 650 mm | SHORT 20 mm', out)

    def test_load_includes_everything(self):
        out = self.run_case(PICK + ' --extra-kg 0.4 --rated-kg 4 --press-kn 1200 --press-range-kn 800 1800')
        self.assertIn('4.08 kg vs 4 kg | SHORT 0.08 kg', out)
        self.assertIn('within range', out)

    def test_robot_range_and_timing(self):
        out = self.run_case(PICK + ' --press-kn 1900 --press-range-kn 800 1800'
                            ' --pick-s 1.7 --open-window-s 2 --loop-s 12.5 --cycle-s 12')
        for field in ('ABOVE by 100 kN', 'spare 0.3 s', 'SHORT 0.5 s'):
            self.assertIn(field, out)

    def test_extremes_not_endpoint_difference(self):
        out = self.run_case(PICK + ' --point-mm -20 0 0 --point-mm 900 -300 0'
                            ' --point-mm 400 0 1500 --stroke-mm 900 350 1600')
        spans = self.run_case(PICK + ' --travel-mm 920 300 1500 --stroke-mm 900 350 1600')
        self.assertEqual(out, spans)
        self.assertIn('Vertical: 920 mm vs 900 mm | SHORT 20 mm', out)
        self.assertIn('Extraction: 300 mm', out)
        self.assertIn('Traverse: 1500 mm', out)

    def test_reject_incomplete_or_invalid_inputs(self):
        for case in ('press --cavities 0', 'press --cavities 2 --part-g 5',
                     'press --cavities 1 --part-cm2 10 --cavity-bar 30',
                     'press --daylight-mm 500', MOLD + ' --clamp-kn 900',
                     PICK + ' --rated-kg nan', PICK + ' --extra-kg -1',
                     PICK + ' --press-kn 100 --press-range-kn 200 100',
                     PICK + ' --point-mm 0 1 2', PICK + ' --stroke-mm 100 200 300',
                     PICK + ' --travel-mm 0 0 0', PICK + ' --pick-s 4 --loop-s 3'):
            with self.subTest(case=case):
                self.run_case(case, invalid=True)
