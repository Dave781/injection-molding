"""Summarize measured shot data without changing source files or choosing setpoints."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
import sys

BARS = '▁▂▃▄▅▆▇█'
PRESSURE_UNITS = {'bar': 'bar', 'psi': 'psi', 'mpa': 'MPa'}
FLAGS = {'': False, 'no': False, 'n': False, '0': False, 'false': False,
         'yes': True, 'y': True, '1': True, 'true': True}


def value(raw, label, allow_zero=True):
    try:
        number = Decimal(raw)
    except (InvalidOperation, TypeError):
        raise ValueError(f'{label}: expected a decimal number') from None
    if not number.is_finite() or number < 0 or (not allow_zero and not number):
        raise ValueError(f'{label}: invalid value {raw}')
    return number


def records(path, prefix, usage, accept):
    """Return the measurement column names and the rows as (line number, fields)."""
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream)
        header = [x.strip() for x in next(reader, [])]
        names = header[len(prefix):]
        if (header[:len(prefix)] != prefix or len(set(header)) != len(header)
                or not all(names) or not accept(names)):
            raise ValueError(usage)
        rows = []
        for number, fields in enumerate(reader, 2):
            if not fields:
                continue
            if len(fields) != len(header):
                raise ValueError(f'Row {number} has the wrong number of fields')
            rows.append((number, dict(zip(header, (x.strip() for x in fields)))))
    if not rows:
        raise ValueError('No measurements found')
    return names, rows


def load(path, mode):
    prefix = ['shot'] if mode == 'balance' else ['time_s', 'shot']
    least = 2 if mode == 'balance' else 1
    names, raw = records(path, prefix,
                         f'Use {",".join(prefix)} followed by unique cavity columns in grams',
                         lambda found: len(found) >= least)
    rows, seen = [], set()
    for number, row in raw:
        t = value(row['time_s'], 'time_s') if mode == 'gate' else None
        shot = row['shot']
        if not shot or (t, shot) in seen:
            raise ValueError(f'Row {number} has a missing or duplicate shot ID within a condition')
        seen.add((t, shot))
        readings = {c: value(row[c], f'{number}/{c}') if row[c] else None for c in names}
        rows.append((t, shot, readings))
    return names, rows


def load_delivery(path):
    _, raw = records(path, ['shot'], 'Use shot,shot_g with one complete shot weight in grams per row',
                     lambda found: found == ['shot_g'])
    rows, seen = [], set()
    for number, row in raw:
        shot = row['shot']
        if not shot or shot in seen:
            raise ValueError(f'Row {number} has a missing or duplicate shot ID')
        seen.add(shot)
        rows.append((shot, value(row['shot_g'], f'{number}/shot_g', False) if row['shot_g'] else None))
    return rows


def load_viscosity(path):
    pattern = re.compile(r'(transfer|hydraulic)_(bar|psi|mpa)')

    def accept(found):
        return (len(found) in (2, 3) and found[0] == 'fill_s' and bool(pattern.fullmatch(found[1]))
                and found[2:] in ([], ['limited']))

    names, raw = records(path, ['speed', 'shot'],
                         'Use speed,shot,fill_s and transfer_bar, transfer_psi or transfer_mpa. '
                         'Name a hydraulic reading hydraulic_bar, hydraulic_psi or hydraulic_mpa. '
                         'An optional last column limited marks pressure-limited shots', accept)
    source, unit = pattern.fullmatch(names[1]).groups()
    rows, seen = [], set()
    for number, row in raw:
        speed = value(row['speed'], f'{number}/speed', False)
        shot = row['shot']
        if not shot or (speed, shot) in seen:
            raise ValueError(f'Row {number} has a missing or duplicate shot ID within a condition')
        seen.add((speed, shot))
        fill = value(row['fill_s'], f'{number}/fill_s', False) if row['fill_s'] else None
        pressure = value(row[names[1]], f'{number}/{names[1]}', False) if row[names[1]] else None
        flag = row.get('limited', '').lower()
        if flag not in FLAGS:
            raise ValueError(f'Row {number}: use yes or no in the limited column')
        rows.append((speed, shot, fill, pressure, FLAGS[flag]))
    return source, unit, rows


def balance(names, rows):
    results, lows = [], {c: 0 for c in names}
    for _, shot, readings in rows:
        missing = [c for c in names if readings[c] is None]
        result = {'shot': shot, 'missing': missing}
        if missing:
            result['status'] = 'incomplete'
        elif max(readings.values()) == 0:
            result['status'] = 'all zero, denominator undefined'
        else:
            lo, hi = min(readings.values()), max(readings.values())
            light = [c for c in names if readings[c] == lo]
            if len(light) == 1:
                lows[light[0]] += 1
            result.update(imbalance_pct=float(100 * (hi - lo) / hi), lightest=light)
        results.append(result)
    return {'shots': results, 'unique_lightest_counts': lows,
            'valid_shots': sum('imbalance_pct' in r for r in results)}


def gate(names, rows, band, longer):
    """Apply a user-defined range criterion to all later observations, including replicates."""
    times = sorted({t for t, _, _ in rows})
    cavities = {}
    for c in names:
        groups = {t: [] for t in times}
        for t, _, readings in rows:
            groups[t].append(readings[c])
        series, candidate = [], None
        for i, t in enumerate(times):
            samples = groups[t]
            valid = [v for v in samples if v is not None]
            tail = [v for later in times[i:] for v in groups[later]]
            span = None if None in tail else max(tail) - min(tail)
            series.append(dict(time_s=t, n=len(valid), missing=len(samples)-len(valid),
                               min_g=min(valid, default=None), max_g=max(valid, default=None),
                               onward_range_g=span))
            if (candidate is None and len(times)-i-1 >= longer and span is not None
                    and span <= band and all(len(groups[s]) >= 2 for s in times[i:])):
                candidate = t
        cavities[c] = dict(candidate_s=candidate, series=series)
    picks = [data['candidate_s'] for data in cavities.values()]
    return dict(band_g=band, required_longer_times=longer, min_replicates=2,
                cavities=cavities, tool_candidate_s=None if None in picks else max(picks))


def delivery(rows):
    """Range of complete shot weights as a percentage of the mean."""
    weights = [w for _, w in rows if w is not None]
    result = dict(shots=len(rows), missing=[shot for shot, w in rows if w is None],
                  variation_pct=None)
    if weights:
        mean = sum(weights) / len(weights)
        result.update(min_g=min(weights), max_g=max(weights), mean_g=mean,
                      range_g=max(weights) - min(weights))
    if result['missing'] or len(rows) < 10:
        result['status'] = 'Need at least ten consecutive complete shots'
    else:
        half = len(weights) // 2
        result.update(variation_pct=100 * result['range_g'] / mean,
                      drift_g=sum(weights[-half:]) / half - sum(weights[:half]) / half)
    return result


def viscosity(source, unit, rows, ratio=None):
    """Rate and viscosity indices by speed. Pressure-limited speeds are flagged, not compared."""
    if source == 'hydraulic' and ratio is None:
        raise ValueError('Specify --ratio with the verified intensification ratio for a hydraulic reading')
    if source == 'transfer' and ratio is not None:
        raise ValueError('Use --ratio only with a hydraulic_ pressure column')
    factor = ratio if ratio is not None else Decimal(1)
    groups = {}
    for speed, _, fill, pressure, limited in rows:
        groups.setdefault(speed, []).append((fill, pressure, limited))
    points = []
    for speed, shots in groups.items():
        full = [(f, p * factor) for f, p, _ in shots if f is not None and p is not None]
        point = dict(speed=speed, n=len(full), missing=len(shots) - len(full),
                     pressure_limited=any(flag for _, _, flag in shots))
        if full:
            fill = sum(f for f, _ in full) / len(full)
            point.update(fill_s=fill, plastic_pressure=sum(p for _, p in full) / len(full),
                         rate_index=1 / fill, viscosity_index=sum(f * p for f, p in full) / len(full),
                         change_pct_from_slower=None)
        points.append(point)
    points.sort(key=lambda point: (0, point['rate_index']) if 'rate_index' in point else (1, point['speed']))
    slower = None
    for point in points:
        if 'rate_index' not in point or point['pressure_limited']:
            continue
        if slower is not None:
            point['change_pct_from_slower'] = 100 * (point['viscosity_index'] - slower) / slower
        slower = point['viscosity_index']
    name = PRESSURE_UNITS[unit]
    return dict(pressure_unit=name, pressure_basis='plastic', intensification_ratio=ratio,
                rate_index_unit='1/s', viscosity_index_unit=f'{name}·s', points=points)


def sparkline(values):
    known = [v for v in values if v is not None]
    low, high = min(known), max(known)
    return ''.join('·' if v is None else BARS[round(7 * (v-low) / (high-low)) if high > low else 3]
                   for v in values)


def chart(names, rows, mode):
    """Print a compact comparison without applying any process limit."""
    if mode == 'balance':
        results = balance(names, rows)
        total = results['valid_shots']
        print(f'Times each cavity was lightest (excluding ties, {total} valid shots)')
        for name, n in results['unique_lightest_counts'].items():
            print(f'{name}  {n:>3}  ' + '█' * round(20 * n / total if total else 0))
        if total < len(rows):
            print(f'Excluded shots: {len(rows) - total}')
        return
    times = sorted({t for t, _, _ in rows})
    print('Mean part weight (g) by second-stage time (s)')
    print('Time (s)  ' + ' '.join(f'{t:>7}' for t in times))
    groups = {(t, c): [] for t in times for c in names}
    for t, _, readings in rows:
        for c in names:
            groups[t, c].append(readings[c])
    means = {k: sum(v) / len(v) for k, v in groups.items() if None not in v}
    if not means:
        raise ValueError('No complete weight groups.')
    low, high = min(means.values()), max(means.values())
    for c in names:
        points = [means.get((t, c)) for t in times]
        line = ''.join('·' if v is None else BARS[round(7 * (v-low) / (high-low)) if high > low else 0]
                       for v in points)
        values = ' '.join(f'{v:>7.3f}' if v is not None else '      ·' for v in points)
        print(f'{c:<9} {values}  {line}')
    print(f'Range {low:.3f} to {high:.3f} g. Each point represents one tested time. · = incomplete.')


def chart_delivery(rows):
    weights = [w for _, w in rows]
    known = [w for w in weights if w is not None]
    if not known:
        raise ValueError('No complete shot weights.')
    print('Complete shot weight (g) in file order')
    print(sparkline(weights))
    print(f'Range {min(known):.3f} to {max(known):.3f} g over {len(known)} shots. · = missing.')


def chart_viscosity(result):
    points = [p for p in result['points'] if 'rate_index' in p]
    if not points:
        raise ValueError('No complete speed groups.')
    unit = result['viscosity_index_unit']
    print(f'Viscosity index ({unit}) by rate index (1/s). Slowest fill first.')
    print(f"{'Speed':>8} {'Rate':>8} {'Viscosity':>12}")
    high = max(p['viscosity_index'] for p in points)
    for p in points:
        mark = ' *' if p['pressure_limited'] else ''
        print(f"{p['speed']:>8} {p['rate_index']:>8.3f} {p['viscosity_index']:>12.2f}  "
              + '█' * max(1, round(20 * p['viscosity_index'] / high)) + mark)
    if any(p['pressure_limited'] for p in points):
        print('* = pressure-limited. Do not compare this speed.')
    print('Each row represents one tested speed. The chart applies no limit.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='mode', required=True)
    for mode in ('balance', 'gate', 'delivery', 'viscosity'):
        cmd = actions.add_parser(mode)
        cmd.add_argument('csv')
        cmd.add_argument('--chart', action='store_true', help='Show only a descriptive chart')
        if mode == 'gate':
            cmd.add_argument('--band-g', help='Allowed full range in grams')
            cmd.add_argument('--longer', type=int, default=2, help='Minimum distinct longer times')
        if mode == 'viscosity':
            cmd.add_argument('--ratio', help='Verified intensification ratio for a hydraulic reading')
    args = parser.parse_args()
    try:
        if args.mode == 'delivery':
            data = load_delivery(args.csv)
            if args.chart:
                chart_delivery(data)
                sys.exit(0)
            result = delivery(data)
        elif args.mode == 'viscosity':
            ratio = value(args.ratio, 'ratio', False) if args.ratio is not None else None
            result = viscosity(*load_viscosity(args.csv), ratio)
            if args.chart:
                chart_viscosity(result)
                sys.exit(0)
        else:
            data = load(args.csv, args.mode)
            if args.chart:
                chart(*data, args.mode)
                sys.exit(0)
            if args.mode == 'gate':
                if args.band_g is None:
                    raise ValueError('Specify --band-g for analysis or --chart for a descriptive chart.')
                if args.longer < 1:
                    raise ValueError('Require at least one longer observation time')
                result = gate(*data, value(args.band_g, 'band-g', False), args.longer)
            else:
                result = balance(*data)
        print(json.dumps(result, default=float, indent=2, allow_nan=False))
    except (ValueError, ArithmeticError, csv.Error, OSError) as error:
        sys.exit(str(error))
