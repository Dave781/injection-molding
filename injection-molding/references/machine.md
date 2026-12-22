# Machine and controls

Use the machine manual for limits and screen names. Controller terms differ between manufacturers.

## Find the parts

| Part | What it does | What it affects |
|---|---|---|
| Hopper and dryer | Hold and dry the pellets | Moisture, feed consistency |
| Feed throat | Admits pellets to the screw. It is cooled. | Bridging if it is too warm |
| Barrel and heater bands | Contain the screw. The heaters add part of the heat. | Melt temperature, residence time |
| Screw | Conveys, compresses and melts the pellets. Then it pushes the melt forward. | Melt quality, recovery time, shot capacity |
| Check ring | Stops melt from flowing back over the screw during injection | Cushion, shot repeatability |
| Nozzle | Connects the barrel to the sprue bushing | Drool, cold slugs, pressure loss |
| Stationary platen | Holds the injection half of the mold | Locating ring fit, nozzle alignment |
| Moving platen | Holds the ejection half and opens the mold | Daylight, opening stroke |
| Tie bars | Guide the moving platen and carry the clamp force | Mold width and height limits |
| Clamp | Closes the mold and holds it against cavity pressure | Flash, vent function |
| Ejector | Pushes the part off the core | Marks, distortion, cycle time |
| Mold temperature controller | Circulates water or oil through the mold | Mold surface temperature, cooling time |

## How the screw makes a shot

1. **Recovery.** The screw rotates. Melt collects in front of it and pushes it back against the back pressure.
2. **Decompression.** The screw moves back a small distance without rotation. This relieves pressure at the nozzle.
3. **Injection.** The screw moves forward as a plunger. The check ring closes. Velocity controls this stage.
4. **Transfer.** The control changes from velocity to pressure at a set position, pressure or time.
5. **Pack and hold.** Pressure feeds the cavity until the gate seals. The plastic that remains in front of the screw is the cushion.

Friction from screw rotation supplies most of the heat. Screw speed and back pressure change the melt temperature.
Shot size and cushion are screw positions. The injected volume is the screw travel times the screw area.

## Clamp types

A toggle clamp uses links to multiply force. A hydraulic clamp uses a large cylinder. Both report a clamp force.
Mold protection closes the last distance at low force. The press stops if a part or runner remains between the halves.
Set clamp force for the mold. Excess force can crush vents and damage the parting line.

## Hydraulic and electric machines

| Item | Hydraulic | Electric |
|---|---|---|
| Drive | Pump and oil cylinders | Servo motors and ball screws |
| Pressure reading | Oil pressure. Multiply by the intensification ratio for plastic pressure. | Usually plastic pressure from a load cell. Confirm in the manual. |
| Repeatability | Changes with oil temperature and valve condition | High. Position and velocity are controlled directly. |
| Movements | Usually one at a time unless the machine has more pumps | Can overlap, for example recovery during mold opening |
| Long hold | No limit from the drive | The servo can limit hold time at high force |
| Typical checks | Oil level, temperature, leaks, filters | Ball screw lubrication, drive temperature |

Find the intensification ratio in the machine manual. It depends on the screw diameter.
A different screw on the same press changes the ratio and the shot capacity.
When you compare a hydraulic press with an electric press, convert both to plastic pressure first.

## Settings and measurements

A setting is a command. A measurement is the result. The plastic responds to the result.

| Setting | Measurement to compare |
|---|---|
| Barrel zone temperatures | Melt temperature of a purged shot, measured with a preheated probe |
| Injection velocity | Fill time and the actual velocity trace |
| Injection pressure limit | Peak pressure at transfer. Keep a margin below the limit. |
| Transfer position | Fill-only part weight and cushion |
| Hold pressure and time | Part weight, cushion and cavity pressure |
| Screw speed and back pressure | Recovery time and melt temperature |
| Mold temperature controller | Mold surface temperature on both halves, coolant flow |
| Cooling time | Part temperature at ejection, total cycle time |
| Clamp force | Actual clamp force, flash, vent condition |

If the peak pressure reaches the limit, the fill is pressure-limited. The press then cannot hold the commanded velocity.
If the cushion decreases over a run, check the check ring, the barrel and the melt temperature.
If recovery time increases, check the feed, the screw and the back pressure.
