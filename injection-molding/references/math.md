# Calculations

Use the same units for all values in each ratio. Round only the result. Use the applicable part specification for acceptance.

| Study | Method |
|---|---|
| Cavity imbalance | Divide the weight range by the heaviest part. Multiply by 100. Use one fill-only shot without gates or runners. |
| Delivery variation | Divide the shot weight range by the mean. Multiply by 100. Include runners in ten consecutive fill-only shots. |
| Flow behavior | Divide 1 by fill time for the rate index. Multiply fill time by plastic transfer pressure for the viscosity index. |
| Linear shrinkage | Subtract the conditioned part dimension from the cavity dimension. Divide by the cavity dimension. Multiply by 100. |
| Clamp force estimate | Multiply total projected area by the verified material tonnage factor. Exclude shutoffs. Count the runner once. |

## Examples

```sh
python3 scripts/molding_math.py balance 10 9.5 9 10
python3 scripts/molding_math.py ring 100 101 99 100 100 100 100 100 100 100
python3 scripts/molding_math.py rheology 0.8 600 --unit bar
python3 scripts/molding_math.py shrink 100 99.5
python3 scripts/molding_math.py clamp 22 3 --unit US-ton/in2
```

Compare flow indices at equal fill volume and geometry. These indices cannot establish absolute viscosity or local shear rate.
For shrinkage, record the measurement axis, temperature, and conditioning time.

Uniform effective cavity pressure in MPa times projected area in mm² gives force in newtons.
For psi and square inches, divide the force in pounds by 2,000 for US tons.
Do not set clamp force from the press pressure limit or one local pressure peak.
