"""Screen a conventional mold and press or a Cartesian take-out robot.

Give each value in metric or US units. Mixed input is permitted.
"""
import argparse
from decimal import Decimal, InvalidOperation
from fractions import Fraction

# Exact conversions to the units used for every comparison: mm, cm², bar, kN, g and kg.
LBF_N = Fraction('4.4482216152605')
IN2_CM2 = Fraction('6.4516')
INCH = Fraction('25.4')
PSI = LBF_N / IN2_CM2 / 10
MPA = Fraction(10)
US_TON = 2 * LBF_N
TONNE = Fraction('9.80665')
OUNCE = Fraction('28.349523125')
POUND = Fraction('0.45359237')
US_UNITS = {'cm²': ('in²', IN2_CM2), 'kN': ('US tons', US_TON), 'g': ('oz', OUNCE),
            'kg': ('lb', POUND), 'mm': ('in', INCH)}


def coordinate(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise argparse.ArgumentTypeError("Enter a number.") from None
    if not value.is_finite() or abs(value) > 10**12:
        raise argparse.ArgumentTypeError("Use a finite engineering value within ±1e12.")
    return Fraction(value)


def number(text):
    value = coordinate(text)
    if value < 0:
        raise argparse.ArgumentTypeError("Use a nonnegative value.")
    return value


def positive(text):
    value = number(text)
    if not value:
        raise argparse.ArgumentTypeError("Use a positive value.")
    return value


def count(text):
    value = int(text)
    if value <= 0:
        raise argparse.ArgumentTypeError("Enter a positive whole count.")
    return value


def fmt(value):
    return f"{float(value):.8g}"


class Convert(argparse.Action):
    """Store a value in base units. Reject the same value given twice."""

    def __init__(self, option_strings, dest, factor=1, us=False, repeat=False, **kwargs):
        self.factor, self.us, self.repeat = Fraction(factor), us, repeat
        super().__init__(option_strings, dest, **kwargs)

    def __call__(self, parser, namespace, values, option_string=None):
        many = isinstance(values, list)
        converted = [v * self.factor for v in values] if many else values * self.factor
        current = getattr(namespace, self.dest, None)
        if self.repeat:
            converted = [*(current or []), converted]
        elif current is not None:
            parser.error(f"{option_string}: give this value once, in one unit.")
        setattr(namespace, self.dest, converted)
        if self.us:
            namespace.us = True


class Report:
    """Collect result lines. Show US units first when any US input was given."""

    def __init__(self, us):
        self.us, self.rows = us, []

    def amount(self, value, unit):
        text = f"{fmt(value)} {unit}"
        if self.us and unit in US_UNITS:
            name, factor = US_UNITS[unit]
            return f"{fmt(value / factor)} {name} ({text})"
        return text

    def note(self, text):
        self.rows.append(text)

    def compare(self, label, required, unit, limit=None):
        line = f"{label}: {self.amount(required, unit)}"
        if limit is not None:
            margin = limit - required
            status = "SHORT" if margin < 0 else "spare" if margin > 0 else "at limit"
            line += f" vs {self.amount(limit, unit)} | {status} {self.amount(abs(margin), unit)}"
        self.rows.append(line)

    def window(self, label, value, unit, limits):
        if limits is None:
            return self.compare(label, value, unit)
        low, high = limits
        if low > high:
            raise ValueError(f"{label} range must run from low to high.")
        status = "within range"
        if value < low:
            status = f"BELOW by {self.amount(low - value, unit)}"
        elif value > high:
            status = f"ABOVE by {self.amount(value - high, unit)}"
        elif value in limits:
            status = "at limit"
        self.rows.append(f"{label}: {self.amount(value, unit)} vs {self.amount(low, unit)}"
                         f" to {self.amount(high, unit)} | {status}")


def press(a, out):
    if a.cavity_bar is not None and a.factor is not None:
        raise ValueError("Use an effective cavity pressure or a tonnage factor, not both.")
    loaded = a.cavity_bar is not None or a.factor is not None
    if (a.part_cm2 is not None or a.runner_cm2 is not None or loaded
            or a.clamp_kn is not None or a.reserve_pct is not None):
        if not (a.cavities and a.part_cm2 and a.runner_cm2 is not None):
            raise ValueError("Supply --cavities, the projected area per part and the runner area (0 if none).")
        area = a.cavities * a.part_cm2 + a.runner_cm2
        out.compare("Total projected area", area, "cm²")
        if loaded:
            if a.factor is not None:
                force = area * a.factor
                out.compare("Clamp estimate from factor", force, "kN")
            else:
                # 1 bar acting on 1 cm² gives 10 N.
                force = area * a.cavity_bar / 100
                out.compare("Estimated separating force", force, "kN")
            target = force * (100 + (a.reserve_pct or 0)) / 100
            label = "Clamp with specified reserve" if a.reserve_pct else "Clamp without reserve"
            out.compare(label, target, "kN", a.clamp_kn)
            other = f"{fmt(target / TONNE)} tonnes-force"
            out.note(f"Equivalent clamp: {other}" if out.us else
                     f"Equivalent clamp: {fmt(target / US_TON)} US tons, {other}")
            if a.factor is not None and a.reserve_pct:
                out.note("Confirm that the factor does not already include a reserve.")
        elif a.clamp_kn is not None or a.reserve_pct is not None:
            raise ValueError("Supply an effective cavity pressure or a tonnage factor to compare clamp force.")
        else:
            out.note("Clamp unknown. Obtain the effective cavity pressure or an approved tonnage factor.")
    if a.part_g is not None or a.runner_g is not None or a.shot_range_g:
        if not (a.cavities and a.part_g and a.runner_g is not None):
            raise ValueError("Supply --cavities, the resin mass per part and the feed mass (0 if none).")
        shot = a.cavities * a.part_g + a.runner_g
        out.window("Shot mass", shot, "g", a.shot_range_g)
    if a.mold_mm:
        width, height, thickness = a.mold_mm
        gap_w, gap_h = a.tie_gap_mm or (None, None)
        out.compare("Envelope width", width, "mm", gap_w)
        out.compare("Envelope height", height, "mm", gap_h)
        out.window("Closed mold thickness", thickness, "mm", a.thickness_range_mm)
    elif a.tie_gap_mm or a.thickness_range_mm or a.daylight_mm:
        raise ValueError("Supply the mold dimensions to check mold fit or daylight.")
    if a.open_mm:
        out.compare("Opening stroke", a.open_mm, "mm", a.stroke_mm)
        if a.mold_mm:
            out.compare("Required daylight", a.mold_mm[2] + a.open_mm, "mm", a.daylight_mm)
    elif a.stroke_mm or a.daylight_mm:
        raise ValueError("Supply the required mold opening.")
    if not out.rows:
        raise ValueError("Supply projected area, shot weights, mold dimensions or opening.")


def robot(a, out):
    if a.tool_kg is None or a.parts is None or a.part_g is None or a.runner_g is None:
        raise ValueError("Supply the tool mass, --parts, the part mass and the runner mass (0 if none).")
    payload = a.tool_kg + (a.parts * a.part_g + a.runner_g) / 1000 + (a.extra_kg or 0)
    out.compare("Carried load", payload, "kg", a.rated_kg)
    if a.press_kn:
        out.window("Press clamp class", a.press_kn, "kN", a.press_range_kn)
    elif a.press_range_kn:
        raise ValueError("Supply the press clamp rating to compare the robot's press range.")
    if a.point_mm and a.travel_mm is not None:
        raise ValueError("Use path points or required spans, not both.")
    travel_mm = a.travel_mm
    if a.point_mm:
        if len(a.point_mm) < 2:
            raise ValueError("Supply at least two path points from one mounting datum.")
        travel_mm = [max(axis) - min(axis) for axis in zip(*a.point_mm)]
    if travel_mm is not None:
        if not any(travel_mm):
            raise ValueError("The path must include motion.")
        limits = a.stroke_mm or (None, None, None)
        for axis, travel, limit in zip(("Vertical", "Extraction", "Traverse"), travel_mm, limits):
            out.compare(axis, travel, "mm", limit)
    elif a.stroke_mm:
        raise ValueError("Supply the required spans or path points for the full required path.")
    if a.pick_s:
        out.compare("Mold occupied", a.pick_s, "s", a.open_window_s)
    elif a.open_window_s:
        raise ValueError("Supply --pick-s for the loaded take-out sequence.")
    if a.loop_s:
        if a.pick_s and a.loop_s < a.pick_s:
            raise ValueError("The full robot loop must include the take-out sequence.")
        out.compare("Full robot loop", a.loop_s, "s", a.cycle_s)
    elif a.cycle_s:
        raise ValueError("Supply --loop-s for the full robot loop.")


def add(parser, dest, options, kind=positive, **kwargs):
    """Add one value that the user can give in any of the listed units."""
    for option, factor, us in options:
        parser.add_argument(option, dest=dest, action=Convert, factor=factor, us=us,
                            type=kind, **kwargs)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="mode", required=True)
    p = commands.add_parser("press", help="Size a press for a single parting plane", allow_abbrev=False)
    p.add_argument("--cavities", type=count, help="Identical active cavities")
    add(p, "part_cm2", [("--part-cm2", 1, False), ("--part-in2", IN2_CM2, True)],
        help="Net projected area per cavity")
    add(p, "runner_cm2", [("--runner-cm2", 1, False), ("--runner-in2", IN2_CM2, True)], number,
        help="Total additional projected feed area")
    add(p, "cavity_bar", [("--cavity-bar", 1, False), ("--cavity-mpa", MPA, False),
                          ("--cavity-psi", PSI, True)],
        help="Effective area-average pressure at peak force")
    add(p, "factor", [("--factor-kn-cm2", 1, False), ("--factor-tonne-cm2", TONNE, False),
                      ("--factor-uston-in2", US_TON / IN2_CM2, True)],
        help="Verified material tonnage factor, instead of a pressure")
    p.add_argument("--reserve-pct", type=number, help="Approved percent added to the estimate")
    add(p, "clamp_kn", [("--clamp-kn", 1, False), ("--clamp-tonne", TONNE, False),
                        ("--clamp-uston", US_TON, True)],
        help="Available clamp force for this mold")
    add(p, "part_g", [("--part-g", 1, False), ("--part-oz", OUNCE, True)],
        help="Injected resin mass per part")
    add(p, "runner_g", [("--runner-g", 1, False), ("--runner-oz", OUNCE, True)], number,
        help="Total feed mass consumed per shot")
    add(p, "shot_range_g", [("--shot-range-g", 1, False), ("--shot-range-oz", OUNCE, True)],
        nargs=2, metavar=("MIN", "MAX"), help="Validated shot window for this resin and screw")
    add(p, "mold_mm", [("--mold-mm", 1, False), ("--mold-in", INCH, True)],
        nargs=3, metavar=("WIDTH", "HEIGHT", "CLOSED"), help="Largest mold envelope")
    add(p, "tie_gap_mm", [("--tie-gap-mm", 1, False), ("--tie-gap-in", INCH, True)],
        nargs=2, metavar=("WIDTH", "HEIGHT"), help="Clear distance between tie bars")
    add(p, "thickness_range_mm", [("--thickness-range-mm", 1, False),
                                  ("--thickness-range-in", INCH, True)],
        nargs=2, metavar=("MIN", "MAX"), help="Permitted closed mold thickness")
    add(p, "open_mm", [("--open-mm", 1, False), ("--open-in", INCH, True)],
        help="Required mold separation including take-out")
    add(p, "stroke_mm", [("--stroke-mm", 1, False), ("--stroke-in", INCH, True)],
        help="Available opening stroke")
    add(p, "daylight_mm", [("--daylight-mm", 1, False), ("--daylight-in", INCH, True)],
        help="Maximum platen separation")
    r = commands.add_parser("robot", help="Size a Cartesian take-out robot", allow_abbrev=False)
    add(r, "tool_kg", [("--tool-kg", 1, False), ("--tool-lb", POUND, True)],
        help="Complete gripper assembly")
    r.add_argument("--parts", type=count, help="Parts carried simultaneously")
    add(r, "part_g", [("--part-g", 1, False), ("--part-oz", OUNCE, True)], help="Mass per carried part")
    add(r, "runner_g", [("--runner-g", 1, False), ("--runner-oz", OUNCE, True)], number,
        help="Total carried runner mass, 0 if none")
    add(r, "extra_kg", [("--extra-kg", 1, False), ("--extra-lb", POUND, True)], number,
        help="Other carried mass")
    add(r, "rated_kg", [("--rated-kg", 1, False), ("--rated-lb", POUND, True)],
        help="Permitted load for actual motion and offset")
    add(r, "press_kn", [("--press-kn", 1, False), ("--press-tonne", TONNE, False),
                        ("--press-uston", US_TON, True)], help="Machine clamp rating")
    add(r, "press_range_kn", [("--press-range-kn", 1, False), ("--press-range-tonne", TONNE, False),
                              ("--press-range-uston", US_TON, True)],
        nargs=2, metavar=("MIN", "MAX"), help="Robot supplier's press class range")
    axes = ("VERTICAL", "EXTRACTION", "TRAVERSE")
    add(r, "point_mm", [("--point-mm", 1, False), ("--point-in", INCH, True)], coordinate,
        nargs=3, metavar=axes, repeat=True,
        help="Repeat for all positions and clearance extremes from one datum")
    add(r, "travel_mm", [("--travel-mm", 1, False), ("--travel-in", INCH, True)], number,
        nargs=3, metavar=axes, help="Required spans including clearance")
    add(r, "stroke_mm", [("--stroke-mm", 1, False), ("--stroke-in", INCH, True)],
        nargs=3, metavar=axes, help="Usable robot strokes")
    r.add_argument("--pick-s", type=positive, help="Loaded entry through confirmed mold clear")
    r.add_argument("--open-window-s", type=positive, help="Time allocated to take-out")
    r.add_argument("--loop-s", type=positive, help="Loaded entry through ready for next cycle")
    r.add_argument("--cycle-s", type=positive, help="Target molding cycle")
    parser.set_defaults(us=False)
    args = parser.parse_args()
    out = Report(args.us)
    try:
        press(args, out) if args.mode == "press" else robot(args, out)
    except ValueError as exc:
        parser.error(str(exc))
    print("\n".join(out.rows))
    print("Preliminary only. Omitted checks remain unknown. Verify the layout and supplier limits.")


if __name__ == "__main__":
    main()
