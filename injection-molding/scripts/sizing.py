"""Screen a conventional mold and press or a Cartesian take-out robot."""
import argparse
from decimal import Decimal, InvalidOperation


def coordinate(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise argparse.ArgumentTypeError("Enter a number.") from None
    if not value.is_finite() or abs(value) > 10**12:
        raise argparse.ArgumentTypeError("Use a finite engineering value within ±1e12.")
    return value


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
    return f"{value:.8g}"


def compare(label, required, unit, limit=None):
    line = f"{label}: {fmt(required)} {unit}"
    if limit is not None:
        margin = limit - required
        status = "SHORT" if margin < 0 else "spare" if margin > 0 else "at limit"
        line += f" vs {fmt(limit)} {unit} | {status} {fmt(abs(margin))} {unit}"
    return line


def window(label, value, unit, limits):
    if limits is None:
        return compare(label, value, unit)
    low, high = limits
    if low > high:
        raise ValueError(f"{label} range must run from low to high.")
    status = "within range"
    if value < low:
        status = f"BELOW by {fmt(low - value)} {unit}"
    elif value > high:
        status = f"ABOVE by {fmt(value - high)} {unit}"
    elif value in limits:
        status = "at limit"
    return f"{label}: {fmt(value)} {unit} vs {fmt(low)} to {fmt(high)} {unit} | {status}"


def press(a):
    rows = []
    if a.part_cm2 or a.runner_cm2 is not None or a.cavity_bar or a.clamp_kn or a.reserve_pct is not None:
        if not (a.cavities and a.part_cm2 and a.runner_cm2 is not None):
            raise ValueError("Supply --cavities, --part-cm2 and --runner-cm2 (0 if none).")
        area = a.cavities * a.part_cm2 + a.runner_cm2
        rows.append(compare("Total projected area", area, "cm²"))
        if a.cavity_bar:
            # 1 bar acting on 1 cm² gives 10 N.
            force = area * a.cavity_bar / 100
            rows.append(compare("Estimated separating force", force, "kN"))
            target = force * (100 + (a.reserve_pct or 0)) / 100
            label = "Clamp with specified reserve" if a.reserve_pct else "Clamp without reserve"
            rows.append(compare(label, target, "kN", a.clamp_kn))
            rows.append(compare("Equivalent clamp", target / Decimal("8.896443230521"), "US tons"))
        elif a.clamp_kn or a.reserve_pct is not None:
            raise ValueError("Supply --cavity-bar to compare clamp force.")
        else:
            rows.append("Clamp unknown. Obtain effective cavity pressure in bar.")
    if a.part_g or a.runner_g is not None or a.shot_range_g:
        if not (a.cavities and a.part_g and a.runner_g is not None):
            raise ValueError("Supply --cavities, --part-g and --runner-g (0 if none).")
        shot = a.cavities * a.part_g + a.runner_g
        rows.append(window("Shot mass", shot, "g", a.shot_range_g))
    if a.mold_mm:
        width, height, thickness = a.mold_mm
        gap_w, gap_h = a.tie_gap_mm or (None, None)
        rows.extend([compare("Envelope width", width, "mm", gap_w),
                     compare("Envelope height", height, "mm", gap_h),
                     window("Closed mold thickness", thickness, "mm", a.thickness_range_mm)])
    elif a.tie_gap_mm or a.thickness_range_mm or a.daylight_mm:
        raise ValueError("Supply --mold-mm to check mold fit or daylight.")
    if a.open_mm:
        rows.append(compare("Opening stroke", a.open_mm, "mm", a.stroke_mm))
        if a.mold_mm:
            rows.append(compare("Required daylight", a.mold_mm[2] + a.open_mm, "mm", a.daylight_mm))
    elif a.stroke_mm or a.daylight_mm:
        raise ValueError("Supply --open-mm for required mold separation.")
    if not rows:
        raise ValueError("Supply projected area, shot weights, mold dimensions or opening.")
    return rows


def robot(a):
    payload = a.tool_kg + (a.parts * a.part_g + a.runner_g) / 1000 + a.extra_kg
    rows = [compare("Carried load", payload, "kg", a.rated_kg)]
    if a.press_kn:
        rows.append(window("Press clamp class", a.press_kn, "kN", a.press_range_kn))
    elif a.press_range_kn:
        raise ValueError("Supply --press-kn to compare the robot's press range.")
    travel_mm = a.travel_mm
    if a.point_mm:
        if len(a.point_mm) < 2:
            raise ValueError("Supply at least two --point-mm positions from one mounting datum.")
        travel_mm = [max(axis) - min(axis) for axis in zip(*a.point_mm)]
    if travel_mm is not None:
        if not any(travel_mm):
            raise ValueError("The path must include motion.")
        limits = a.stroke_mm or (None, None, None)
        for axis, travel, limit in zip(("Vertical", "Extraction", "Traverse"), travel_mm, limits):
            rows.append(compare(axis, travel, "mm", limit))
    elif a.stroke_mm:
        raise ValueError("Supply --travel-mm or repeated --point-mm for the full required path.")
    if a.pick_s:
        rows.append(compare("Mold occupied", a.pick_s, "s", a.open_window_s))
    elif a.open_window_s:
        raise ValueError("Supply --pick-s for the loaded take-out sequence.")
    if a.loop_s:
        if a.pick_s and a.loop_s < a.pick_s:
            raise ValueError("The full robot loop must include the take-out sequence.")
        rows.append(compare("Full robot loop", a.loop_s, "s", a.cycle_s))
    elif a.cycle_s:
        raise ValueError("Supply --loop-s for the full robot loop.")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="mode", required=True)
    p = commands.add_parser("press", help="Size a press for a single parting plane", allow_abbrev=False)
    p.add_argument("--cavities", type=count, help="Identical active cavities")
    p.add_argument("--part-cm2", type=positive, help="Net projected area per cavity")
    p.add_argument("--runner-cm2", type=number, help="Total additional projected feed area")
    p.add_argument("--cavity-bar", type=positive, help="Effective area-average pressure at peak force")
    p.add_argument("--reserve-pct", type=number, help="Approved percent added to separating force")
    p.add_argument("--clamp-kn", type=positive, help="Available clamp force for this mold")
    p.add_argument("--part-g", type=positive, help="Injected resin mass per part")
    p.add_argument("--runner-g", type=number, help="Total feed mass consumed per shot")
    p.add_argument("--shot-range-g", type=positive, nargs=2, metavar=("MIN", "MAX"),
                   help="Validated shot window for this resin and screw")
    p.add_argument("--mold-mm", type=positive, nargs=3, metavar=("WIDTH", "HEIGHT", "CLOSED"))
    p.add_argument("--tie-gap-mm", type=positive, nargs=2, metavar=("WIDTH", "HEIGHT"))
    p.add_argument("--thickness-range-mm", type=positive, nargs=2, metavar=("MIN", "MAX"))
    p.add_argument("--open-mm", type=positive, help="Required mold separation including take-out")
    p.add_argument("--stroke-mm", type=positive, help="Available opening stroke")
    p.add_argument("--daylight-mm", type=positive, help="Maximum platen separation")
    r = commands.add_parser("robot", help="Size a Cartesian take-out robot", allow_abbrev=False)
    r.add_argument("--tool-kg", required=True, type=positive, help="Complete gripper assembly")
    r.add_argument("--parts", required=True, type=count, help="Parts carried simultaneously")
    r.add_argument("--part-g", required=True, type=positive, help="Mass per carried part")
    r.add_argument("--runner-g", required=True, type=number, help="Total carried runner mass, 0 if none")
    r.add_argument("--extra-kg", type=number, default=0, help="Other carried mass")
    r.add_argument("--rated-kg", type=positive, help="Permitted load for actual motion and offset")
    r.add_argument("--press-kn", type=positive, help="Machine clamp rating")
    r.add_argument("--press-range-kn", type=positive, nargs=2, metavar=("MIN", "MAX"),
                   help="Robot supplier's press class range")
    axes = ("VERTICAL", "EXTRACTION", "TRAVERSE")
    path = r.add_mutually_exclusive_group()
    path.add_argument("--point-mm", type=coordinate, nargs=3, action="append", metavar=axes,
                      help="Repeat for all positions and clearance extremes from one datum")
    path.add_argument("--travel-mm", type=number, nargs=3, metavar=axes, help="Required spans including clearance")
    r.add_argument("--stroke-mm", type=positive, nargs=3, metavar=axes, help="Usable robot strokes")
    r.add_argument("--pick-s", type=positive, help="Loaded entry through confirmed mold clear")
    r.add_argument("--open-window-s", type=positive, help="Time allocated to take-out")
    r.add_argument("--loop-s", type=positive, help="Loaded entry through ready for next cycle")
    r.add_argument("--cycle-s", type=positive, help="Target molding cycle")
    args = parser.parse_args()
    try:
        rows = press(args) if args.mode == "press" else robot(args)
    except ValueError as exc:
        parser.error(str(exc))
    print("\n".join(rows))
    print("Preliminary only. Omitted checks remain unknown. Verify the layout and supplier limits.")


if __name__ == "__main__":
    main()
