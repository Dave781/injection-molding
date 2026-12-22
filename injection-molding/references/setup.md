# Mold setup, startup and maintenance

Site procedures and the machine manual have priority. Leave lifting, mold installation, purging, repairs and energy isolation to trained personnel.
Never bypass a gate, interlock or other safeguard. Stop and escalate an unsafe condition.

## Before the mold goes in

Check these items against the setup record and the mold drawing. Each mismatch stops the setup.

| Item | Compare |
|---|---|
| Fit | Mold envelope, closed thickness and opening against the press. See [press sizing](press-sizing.md). |
| Mass | Total mold mass and the moving-half load against the crane, lifting points and platen limits |
| Nozzle | Nozzle tip radius and orifice against the sprue bushing. A mismatch leaks or traps a cold slug. |
| Locating ring | Ring diameter against the platen bore |
| Ejection | Knockout pattern, rod length, stroke and force |
| Water | Circuit diagram, connector sizes, required flow and temperature |
| Hot runner | Zone count, connector type, thermocouple type and controller capacity |
| Actions | Core pulls, slides and limit switches, with their sequence |
| Material | Grade, lot, dryer status and measured moisture. See [materials](materials.md). |
| Automation | Robot program, gripper and mold-open signal for this mold |

## Install and connect

1. Clean the platens and the mold clamp faces. Check for damage and rust.
2. Hang the mold with the halves locked together. Seat the locating ring. Clamp the stationary half.
3. Close the press at low speed and low force. Clamp the moving half. Remove the lock.
4. Set the opening stroke, ejector stroke and mold protection. Test mold protection with the specified method.
5. Connect each water circuit to the diagram. Confirm flow in every circuit. A crossed or blocked circuit causes warp and long cycles.
6. Connect the hot runner. Heat it for the specified soak time. Check that every zone reaches temperature.
7. Cycle the mold without plastic. Check slides, core pulls, ejection and the robot path.

## Start the process

1. Confirm barrel and mold temperatures. Allow time for the mold steel to stabilize.
2. Purge until the melt is clean and free of bubbles. Measure the melt temperature.
3. Start with reduced pack and hold if the procedure permits. A full shot into a cold or unknown mold can flash or stick.
4. Bring the settings to the setup record. Then compare the measured outputs with the record.
5. Compare fill time, peak pressure at transfer, cushion, recovery time, part weight and cycle time.
6. Discard startup parts until the outputs are stable. Then do the first-article inspection by cavity.

If an output does not match the record, find the cause. Do not change a different setting to compensate.
See [process](process.md) for the stage records and [defects](defects.md) for a startup defect.

## Stop and store

- Follow the material procedure for the barrel. Some resins must be purged before the heat is lowered.
- Keep the last shot and its runner with the mold. They show the tool condition to the toolroom.
- Clean the vents and the parting line. Apply rust preventive to the cavity surfaces if the mold will stand.
- Blow the water from the circuits before storage. Close the mold without clamp force.
- Record the cycle count and any open defect.

## Maintain the mold

| Check | Why |
|---|---|
| Vents and parting line | Deposits close the vents and cause burns and shorts. |
| Leader pins, ejector pins, slides and lifters | Wear and low lubrication cause galling and flash. |
| Water circuits | Scale reduces flow. Compare the flow and the temperature rise with the last record. |
| Gates and shutoffs | Wear changes fill balance and causes flash. |
| Hot runner heaters and thermocouples | A weak zone changes the fill of its cavities. |
| Cycle count | It sets the interval for planned maintenance. |

## Maintain the machine

| Sign in the process | Possible wear point | Check |
|---|---|---|
| Cushion decreases or varies | Check ring, barrel | Delivery study. See [trial data](studies.md). |
| Recovery time increases | Screw, feed throat, heater bands | Feed, zone temperatures, screw condition |
| Flash on one side | Tie-bar balance, platen parallelism | Tie-bar strain or a platen measurement |
| Pressure or speed drifts on a hydraulic press | Oil temperature, valves, filters | Oil level, temperature and filter condition |
| Temperature zone hunts | Heater band, thermocouple | Zone current and sensor seat |
| Nozzle drool or leak | Nozzle tip, seat, decompression | Tip condition and contact force |

Calibrate pressure, position and temperature sensors on the planned interval.
For recurring drift, compare the maintenance history with the process records before you assign a cause.
A clean, labeled workplace makes a missing tool or a leak visible.
