# Size a take-out robot for a press

If the user gives only press tonnage, ask for the machine model and mold-open layout.
Use the robot supplier's press range to shortlist models. Confirm whether catalog tons are US or metric.
Use the press nameplate rating for this check. The mold's calculated separating force serves a different purpose.

## 1. Weigh the complete load

The end-of-arm tool (EOAT) is the gripper assembly on the robot wrist.
Add the tool, coupler, sensors, moving accessories, inserts and all parts and runners carried at once. Count each item once.
Use the heaviest simultaneous combination. For example, a robot may hold the last shot and the next inserts together.
Use finished part mass with inserts here. The [press calculation](press-sizing.md) uses resin mass only.

Compare the total with the allowed payload at the actual center of gravity, orientation, acceleration and duty cycle.
Check wrist moments and inertia for each axis with the supplier. For a static gravity check only, multiply kg by 9.81 and the perpendicular offset in meters for N·m.
A mass rating alone cannot establish dynamic capacity. Verify grip security and the response to loss of vacuum or power.

## 2. Trace the path

For a top-entry Cartesian robot, mark each position on the installed layout using one coordinate origin.
Record approach, pickup, release from the cores, clear, rotate, drop and return. Include clearance extremes.
Use this axis order throughout, regardless of supplier axis names.

| Motion | What sets the span |
|---|---|
| Vertical | Highest clear position through the deepest pick or drop |
| Extraction or kick | Pull off the core and clear ejectors, slides and both mold halves |
| Traverse | Reach from the pickup position across the guard to the farthest drop |

For each axis, subtract the lowest coordinate from the highest. Use the entire path, including intermediate positions.
Compare each extreme with the actual mounted travel limits. A sufficient span can still be in the wrong location.
Verify the swept volume of the loaded tool, hoses and arm against the mold opening, tie bars, guards, ceiling and conveyor.
Check mounting pattern, support loads and utilities. For side entry, remap the axes to the installation.
For an articulated robot, use the supplier's pose, joint, load and collision simulation instead of the Cartesian span test.

## 3. Check time and integration

Compare loaded entry through confirmed mold clear with the available take-out window.
Include ejector synchronization, grip confirmation, release from the core and signal delays.
Compare the complete robot sequence, including placement and return to ready, with the molding cycle.
Check each distinct task sequence. Allow only verified overlap. Request a loaded simulation or measured cycle.

Confirm the exact press and robot interfaces, mold access signals and safety functions with a qualified integrator.
Require a risk assessment, guarding, interlocks and a validated safe stop before operation. Never bypass a safeguard.

## 4. Compare a candidate

Run from the skill directory. These example points represent travel extremes, not a motion program.

```sh
python3 scripts/sizing.py robot --press-kn 1200 --press-range-kn 800 1800 \
  --tool-kg 3.5 --parts 4 --part-g 40 --runner-g 20 --rated-kg 5 \
  --point-mm 0 0 0 --point-mm 920 300 0 --point-mm 400 0 1500 \
  --stroke-mm 900 350 1600 --pick-s 1.7 --open-window-s 2 --loop-s 11 --cycle-s 12
```

**Select at least 920 mm of usable vertical travel for this layout.** The candidate is 20 mm short.
The 3.68 kg load fits the stated 5 kg allowance. Check the mounted endpoints before accepting a longer arm.

Use `--travel-mm 920 300 1500` instead of the points if required spans are already known.
For US input, use `--tool-lb`, `--extra-lb`, `--rated-lb`, `--part-oz`, `--runner-oz`, `--point-in`, `--travel-in` and `--stroke-in`.
For the press rating, use `--press-kn`, `--press-uston` or `--press-tonne`. Each line then shows US units first.
Use `--extra-kg` for other carried mass. Set `--runner-g 0` if the robot leaves the runner behind.

See [Yushin's selection guide](https://www.yushinamerica.com/feeds/blog/molding-machine-robot), [tool integration guidance](https://www.universal-robots.com/developer/integrating-end-of-arm-tools/) and [OSHA's molding cell safety overview](https://www.osha.gov/etools/machine-guarding/plastics-machinery/horizontal-injection-molding-machines/safety-tour-view-1).
