# Process control and transfer

Identify the target and the last accepted run. Separate machine settings from measured outputs.
Use one record per shot and cavity. Label units. Exclude overlapping time when you add cycle intervals.

| Stage | Compare |
|---|---|
| Material and recovery | Grade, lot, regrind, drying, moisture, melt temperature, recovery time, and back pressure |
| Fill | Screw velocity, fill time, fill-only weights, pressure at transfer, pressure limit, and transfer trigger |
| Pack and hold | Pressure, cushion, stage times, part weight, and cavity pressure |
| Cooling | Mold surface temperatures, coolant flow, inlet and outlet temperatures, and part temperature at ejection |
| Clamp and ejection | Clamp force, timing, witness marks, and critical dimensions |

## Interpret pressure

- Identify the sensor, pressure units, cavity, zero, and time reference. Align traces at the same event.
- Convert hydraulic pressure with the verified intensification ratio. Apply the ratio only once.
- Measure cavity pressure at the specified location. A screw pressure reading cannot establish local cavity pressure.
- If screw velocity drops at the pressure limit, check for a restriction or a change in material or transfer.
- Compare arrival time, peak, decay, and pressure integral over equal intervals. Check alarms against good and bad parts.
- In Decoupled II, velocity controls fill. Pressure controls pack and hold.
- In Decoupled III, a lower velocity controls pack before pressure controls hold. Verify the trigger and backup limits.

## Select a trial

1. **Unstable delivery.** Compare ten consecutive fill-only shot weights with runners. Variation alone cannot identify a failed check ring.
2. **Uneven fill.** Compare identical cavities without runners at each rate. For different parts, compare each weight with its own target.
3. **Flow sensitivity.** Compare equal fill volumes at approved rates. Flag pressure limits and transfer changes before comparing viscosity indices.
4. **Gate seal.** Check the [weight curve](studies.md) at constant pack pressure. Account for valve closure and hot gates.
5. **Cycle time.** Compare dimensions after equal conditioning. Check ejection and distortion. Confirm the total cycle time decreased.
6. **Transfer.** Compare press capacity, screw geometry, control timing, sensors, and utilities. Match plastic conditions. Verify function in each cavity.

Keep the approved baseline. Change one factor per diagnostic trial. Repeat the measurements after the process stabilizes.
Record the change, the result, and any remaining qualification checks.
