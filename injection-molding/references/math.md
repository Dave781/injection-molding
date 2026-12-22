# Calculations

Use the same units for all values in each ratio. Round only the result.
Show which readings belong to the same shot or condition. Give the inputs, the arithmetic, the result and what it can establish.
These calculations screen a hypothesis. Acceptance limits come from the applicable specification.

| Study | Method | Worked example |
|---|---|---|
| Cavity imbalance | Divide the weight range by the heaviest part. Multiply by 100. Use one fill-only shot without gates or runners. | Weights of 10, 9.5, 9 and 10 g give 10%. |
| Delivery variation | Divide the shot weight range by the mean. Multiply by 100. Include runners in ten consecutive fill-only shots. | A range of 2 g on a mean of 100 g gives 2%. |
| Flow behavior | Divide 1 by fill time for the rate index. Multiply fill time by plastic transfer pressure for the viscosity index. | 0.8 s and 600 bar give 1.25 per second and 480 bar·s. |
| Linear shrinkage | Subtract the conditioned part dimension from the cavity dimension. Divide by the cavity dimension. Multiply by 100. | A 100 mm cavity and a 99.5 mm part give 0.5%. |
| Cavity dimension | Divide the target part dimension by 1 minus the shrinkage fraction. | A 100 mm part at 0.5% needs a 100.50 mm cavity. |
| Clamp force from a factor | Multiply total projected area by the verified material tonnage factor. Exclude shutoffs. Count the runner once. | 22 in² at 3 US tons per in² gives 66 US tons. |
| Clamp force from pressure | Multiply total projected area by effective cavity pressure. | 250 cm² at 400 bar gives 1,000 kN. 40 in² at 4,000 psi gives 80 US tons. |
| Dryer residence time | Divide the resin mass in the hopper by the throughput. | 180 g every 30 s is 21.6 kg per hour. A 100 kg hopper gives 4.6 hours. |

## Commands

```sh
python3 scripts/molding_math.py balance 10 9.5 9 10
python3 scripts/molding_math.py ring 100 101 99 100 100 100 100 100 100 100
python3 scripts/molding_math.py rheology 0.8 600 --unit bar
python3 scripts/molding_math.py shrink 100 99.5
python3 scripts/molding_math.py clamp 22 3 --unit US-ton/in2
```

For clamp force with a press comparison, use `scripts/sizing.py press`. It accepts a pressure or a factor in metric or US units.
See [press sizing](press-sizing.md). For CSV files, use [trial data](studies.md).

## Limits of each result

- The imbalance formula applies to identical cavities. For a family mold, divide each weight by the target for that part first.
- The delivery percentage is a range statistic. It is different from a standard deviation.
- Compare flow indices at equal fill volume and geometry. The indices cannot establish absolute viscosity or local shear rate.
- For shrinkage, record the measurement axis, temperature and conditioning time. Shrinkage along the flow can differ from shrinkage across it.
- A tonnage factor is a supplier estimate. A pressure reading is a measurement. Do not mix them. Do not add a reserve twice.
- Actual cavity pressure changes over area and time. A press pressure limit or one local peak cannot give the opening load.
- A fixed hold-time equation cannot locate gate seal. Use the measured weight curve.

## Unit conversions

| From | To | Multiply by |
|---|---|---|
| US short ton-force | kN | 8.89644 |
| Metric tonne-force | kN | 9.80665 |
| psi | bar | 0.0689476 |
| MPa | bar | 10 |
| in² | cm² | 6.4516 |
| inch | mm | 25.4 |
| ounce | gram | 28.3495 |
| pound | kilogram | 0.453592 |

A quote that gives only "tons" is ambiguous. One metric tonne-force is about 1.10 US short tons-force.
Ask for the rating in kN.
