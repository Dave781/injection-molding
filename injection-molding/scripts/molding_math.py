"""Process calculations. Inputs are readings, outputs are estimates."""
import argparse
import math
import statistics


def calculate(mode, values, unit=None):
    if not all(math.isfinite(x) for x in values):
        raise ValueError("All readings must be finite.")
    if mode == 'balance':
        if len(values) < 2 or min(values) < 0 or max(values) == 0:
            raise ValueError('Need at least two nonnegative cavity weights and one positive weight.')
        return {"Cavity imbalance (%)": 100 * (max(values) - min(values)) / max(values)}
    if any(x <= 0 for x in values):
        raise ValueError('Use positive readings.')
    if mode == 'ring':
        if len(values) != 10:
            raise ValueError('Use 10 fill-only shot weights including runners.')
        return {"Shot variation (%)": 100 * (max(values) - min(values)) / statistics.mean(values)}
    if len(values) != 2:
        raise ValueError('Expected two values.')
    a, b = values
    if mode == 'shrink':
        return {'Linear shrinkage (%)': 100 * (a - b) / a}
    if mode == 'rheology' and unit in ('psi', 'bar'):
        return {'Rate index (1/s)': 1 / a, f'Viscosity index ({unit} s)': a * b}
    if mode == 'clamp' and unit in ('US-ton/in2', 'kN/cm2', 'tonne-force/cm2'):
        return {f"Estimated clamp force ({unit.split('/')[0]})": a * b}
    raise ValueError('Unknown calculation or missing units.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='mode', required=True)
    for name, help_text in [
        ('balance', 'Same shot, one fill-only part weight per cavity, no gates or runners'),
        ('ring', '10 consecutive fill-only shot weights including runner'),
        ('shrink', 'Cavity dimension then part dimension in same units'),
        ('rheology', 'Fill seconds then plastic pressure at transfer'),
        ('clamp', 'Total net projected area incl. runner, then material tonnage factor')]:
        cmd = commands.add_parser(name, description=help_text, help=help_text)
        cmd.add_argument('values', nargs='+', type=float)
        if name in ('rheology', 'clamp'):
            cmd.add_argument('--unit', required=True, choices=(
                ['psi', 'bar'] if name == 'rheology' else ['US-ton/in2', 'kN/cm2', 'tonne-force/cm2']))
    a = p.parse_args()
    try:
        result = calculate(a.mode, a.values, getattr(a, 'unit', None))
        for k, v in result.items():
            if not math.isfinite(v):
                raise ValueError('Result outside numeric range.')
            print(f'{k} = {v:.8g}')
    except ValueError as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
