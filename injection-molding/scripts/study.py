"""Summarize measured shot data without changing source files or choosing setpoints."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import sys


def value(raw, label, allow_zero=True):
    try:
        number = Decimal(raw)
    except (InvalidOperation, TypeError):
        raise ValueError(f'{label}: expected a decimal number') from None
    if not number.is_finite() or number < 0 or (not allow_zero and not number):
        raise ValueError(f'{label}: invalid value {raw}')
    return number


def load(path, mode):
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream)
        header = [x.strip() for x in next(reader, [])]
        prefix = ['shot'] if mode == 'balance' else ['time_s', 'shot']
        names = header[len(prefix):]
        if (header[:len(prefix)] != prefix or len(names) < (2 if mode == 'balance' else 1)
                or len(set(header)) != len(header) or not all(names)):
            raise ValueError(f'Use {",".join(prefix)} followed by unique cavity columns in grams')
        rows, seen = [], set()
        for number, fields in enumerate(reader, 2):
            if not fields:
                continue
            if len(fields) != len(header):
                raise ValueError(f'Row {number} has the wrong number of fields')
            row = dict(zip(header, (x.strip() for x in fields)))
            t = value(row['time_s'], 'time_s') if mode == 'gate' else None
            shot = row['shot']
            if not shot or (t, shot) in seen:
                raise ValueError(f'Row {number} has a missing or duplicate shot ID within a condition')
            seen.add((t, shot))
            readings = {c: value(row[c], f'{number}/{c}') if row[c] else None for c in names}
            rows.append((t, shot, readings))
        if not rows:
            raise ValueError('No measurements found')
        return names, rows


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
        line = ''.join('·' if v is None else '▁▂▃▄▅▆▇█'[round(7 * (v-low) / (high-low)) if high > low else 0]
                       for v in points)
        values = ' '.join(f'{v:>7.3f}' if v is not None else '      ·' for v in points)
        print(f'{c:<9} {values}  {line}')
    print(f'Range {low:.3f} to {high:.3f} g. Each point represents one tested time. · = incomplete.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='mode', required=True)
    for mode in ('balance', 'gate'):
        cmd = actions.add_parser(mode)
        cmd.add_argument('csv')
        cmd.add_argument('--chart', action='store_true', help='Show only a descriptive chart')
        if mode == 'gate':
            cmd.add_argument('--band-g', help='Allowed full range in grams')
            cmd.add_argument('--longer', type=int, default=2, help='Minimum distinct longer times')
    args = parser.parse_args()
    try:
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
