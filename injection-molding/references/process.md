# Process control and transfer

## Start with the decision

Identify the constraint: rejects, cycle time, dimensional spread or a press transfer.
Define the accepted part, the test method, the target and the last accepted run.
For a stable process, work on the measured bottleneck. For drift or a new defect, compare the current process with the standard first.
Separate machine settings from measured outputs. Use one record per shot and cavity. Label units in the column headers.
Exclude overlapping time when you add cycle intervals. Recovery and cooling usually run at the same time.

| Stage | Record and compare | Question it answers |
|---|---|---|
| Material and recovery | Grade, lot, regrind, drying, moisture, melt temperature, recovery time, back pressure | Has the material that enters the mold changed? |
| Fill | Actual screw velocity, fill time, fill-only weight by cavity, plastic pressure at transfer, pressure limit, transfer trigger | Does the press reach the commanded velocity? Did transfer occur for the expected reason? |
| Pack and hold | Pressure basis, cushion, stage times, part weight, cavity pressure | Does more plastic reach the cavity before the gate seals? |
| Cooling | Mold surface temperature by side, coolant flow, inlet and outlet temperatures, part temperature at ejection | Does a local temperature difference cause distortion or sticking? |
| Clamp and ejection | Clamp force, opening and ejection timing, witness marks, critical dimensions | Does the part change during release? |

## Interpret pressure

Three pressures have different meanings. Hydraulic pressure acts on the injection cylinder.
Plastic pressure acts on the melt in front of the screw. Cavity pressure acts at one sensor location in the mold.

- Identify the sensor, pressure units, cavity, zero and time reference. Align traces at the same event.
- Convert hydraulic pressure with the verified intensification ratio. Apply the ratio only once.
- Do not apply the ratio to a display that already shows plastic pressure. An electric press usually reports plastic pressure.
- Measure cavity pressure at the specified location. A screw pressure reading cannot establish local cavity pressure.
- A sensor near the gate shows packing and gate seal. A sensor at the end of fill shows whether the cavity fills and packs out.
- The pressure limit during fill is a ceiling. If the pressure reaches it, the press cannot hold the commanded velocity.
- If screw velocity drops at the limit, check for a restriction or a change in material or transfer before you change a setting.
- Back pressure acts during recovery. Pack and hold pressure act after fill. Do not compare one with the other.
- Compare arrival time, rise, peak, decay and pressure integral over equal intervals. Check alarms against good and bad parts.
- In Decoupled II, velocity controls fill. Pressure controls pack and hold.
- In Decoupled III, velocity controls fill, a lower velocity controls pack, and pressure controls hold. Verify the trigger and backup limits.
- A percentage full by weight is different from a percentage full by volume. State the basis.

## Select a trial

Use existing records first. Keep other conditions stable. Use replicates. Measure after the process stabilizes.

1. **Unstable delivery.** Compare ten consecutive fill-only shot weights with runners. Use the [delivery study](studies.md). High variation alone cannot identify a failed check ring.
2. **Uneven fill.** Compare identical cavities without runners at each rate. Record which cavities lead and lag. For a family mold, divide each weight by the target for that part.
3. **Flow sensitivity.** Compare equal fill volumes at approved rates. Use the [viscosity study](studies.md). Flag pressure-limited shots and transfer changes before you compare indices.
4. **Gate seal.** Check the [weight curve](studies.md) at constant pack pressure. Account for valve closure and hot gates.
5. **Cooling and cycle time.** Compare dimensions after equal conditioning. Check ejection and distortion. Confirm that the total cycle time decreased. Check recovery and part handling for a new bottleneck.
6. **Transfer.** Compare press capacity, pressure basis, screw geometry, control timing, sensors and utilities. Match the plastic conditions. Verify function in each cavity.

Keep the approved baseline. Change one factor per diagnostic trial.
Record the change, the result and any remaining qualification checks.

## Match a process on another press

Match what the plastic experiences. Do not copy the setpoints.

| Plastic condition | Match with |
|---|---|
| Melt temperature | Measured melt temperature |
| Fill rate | Fill time and fill-only weight |
| Pressure at transfer | Plastic pressure on the same basis |
| Packing | Plastic hold pressure, hold time and part weight |
| Cooling | Mold surface temperatures, coolant flow and cooling time |

One matching value cannot qualify a transfer. Verify appearance, dimensions and function in every cavity before release.

## Document the process

Keep one setup record for each approved combination of part, mold, material, press, screw and automation.
Record the revision, actual measurements, sensor locations, limits, alarms, sampling plan and accepted parts by cavity.
For each trial, write the question, the single change, the fixed conditions, the results, the decision and the return point.
For recurring drift, compare maintenance history and wear indicators with process records before you assign a cause.
