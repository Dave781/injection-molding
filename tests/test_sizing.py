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

    def test_us_units_are_exact_at_the_limit(self):
        case = 'press --cavities 4 --part-in2 9.5 --runner-in2 2 --cavity-psi 4000'
        out = self.run_case(case + ' --clamp-uston 85 --part-oz 1.2 --runner-oz 0.6 --shot-range-oz 2 8')
        for field in ('40 in² (258.064 cm²)', '80 US tons (711.71546 kN)', 'spare 5 US tons',
                      '72.574779 tonnes-force', '5.4 oz', 'within range'):
            self.assertIn(field, out)
        self.assertIn('| at limit', self.run_case(case + ' --clamp-uston 80'))
        self.assertIn('SHORT 1 US tons', self.run_case(case + ' --clamp-uston 79'))

    def test_mixed_units_and_ambiguous_tons(self):
        out = self.run_case('press --mold-mm 420 360 320 --open-in 13.5 --daylight-in 26')
        self.assertIn('Required daylight: 26.098425 in (662.9 mm) vs 26 in (660.4 mm) | SHORT', out)
        out = self.run_case('press --cavities 1 --part-cm2 100 --runner-cm2 0 --cavity-bar 1690.3242'
                            ' --clamp-tonne 180')
        self.assertIn('1690.3242 kN vs 1765.197 kN | spare', out)
        self.assertIn('190 US tons, 172.3651 tonnes-force', out)
        self.assertNotIn(' in ', out)

    def test_factor_method_matches_the_worksheet(self):
        out = self.run_case('press --cavities 4 --part-in2 5 --runner-in2 2 --factor-uston-in2 3')
        self.assertIn('Clamp estimate from factor: 66 US tons', out)
        self.assertNotIn('Confirm that the factor', out)
        out = self.run_case('press --cavities 4 --part-cm2 60 --runner-cm2 10 --factor-kn-cm2 4'
                            ' --reserve-pct 10 --clamp-kn 1200')
        self.assertIn('Clamp with specified reserve: 1100 kN vs 1200 kN | spare 100 kN', out)
        self.assertIn('Confirm that the factor does not already include a reserve', out)

    def test_robot_us_units(self):
        out = self.run_case('robot --tool-lb 12 --parts 2 --part-oz 8 --runner-oz 1 --rated-lb 15'
                            ' --press-uston 300 --press-range-tonne 200 400'
                            ' --travel-in 40 15 60 --stroke-mm 1000 400 1600')
        for field in ('13.0625 lb', 'spare 1.9375 lb', '300 US tons (2668.933 kN)', 'within range',
                      'Vertical: 40 in (1016 mm) vs 39.370079 in (1000 mm) | SHORT'):
            self.assertIn(field, out)

    def test_reject_conflicting_units_and_methods(self):
        for case in ('press --cavities 2 --part-cm2 10 --part-in2 2 --runner-cm2 0',
                     MOLD + ' --cavity-bar 300 --factor-kn-cm2 3',
                     MOLD + ' --cavity-bar 300 --cavity-psi 4000',
                     MOLD + ' --cavity-bar 300 --clamp-kn 900 --clamp-uston 100',
                     'robot --parts 2 --part-g 5 --runner-g 0',
                     PICK + ' --point-mm 0 0 0 --point-in 1 1 1 --travel-mm 1 1 1',
                     PICK + ' --tool-lb 3'):
            with self.subTest(case=case):
                self.run_case(case, invalid=True)
