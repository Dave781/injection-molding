# Trial data

Keep the original file intact. Use one row per shot. Enter weights in grams.
Keep missing values blank. Record zero only for a measured zero.
Separate different tools, materials, presses and test conditions.
Run the commands from the skill directory. Each command prints JSON. Add `--chart` for a compact chart.

| Question | Command | Columns |
|---|---|---|
| Do identical cavities fill equally? | `study.py balance` | `shot,C1,C2,C3` |
| When does the part stop gaining weight? | `study.py gate` | `time_s,shot,C1,C2` |
| Does the press deliver the same shot each cycle? | `study.py delivery` | `shot,shot_g` |
| How does the fill rate change the flow? | `study.py viscosity` | `speed,shot,fill_s,transfer_bar` |

## Cavity balance

```sh
python3 scripts/study.py balance balance.csv
```

Use one column per cavity. Weigh fill-only parts without gates or runners. Compare identical cavities at the same fill profile.
The command excludes incomplete shots and shots with zero total mass.
Report the number of valid shots and the cavity that repeatedly fills least.
Apply the specified limit before rounding. A bar chart can show a repeated difference between cavities.

For a family mold, the cavities are different. Divide each weight by the target for that part before you compare.
Report that result as a separate analysis.

## Gate seal

```sh
python3 scripts/study.py gate gate.csv --band-g 0.02 --longer 2
```

Enter the total second-stage time in seconds. Use unique shot IDs at each time.
Hold pack pressure, cooling conditions and material constant. Check scale resolution. Identify valve or hot gates.

The example uses a 0.02 g band. Use the specified band for the trial.
Without an agreed band, show the observed ranges and identify the next time to test.

1. For each cavity, plot part weight against time if the trend helps identify the plateau.
2. At each time, calculate the range across all readings from that time onward.
3. Find the first range within the band. Require complete data and at least two readings per time.
4. Check the required number of longer times. The default is two.
5. Select the latest qualifying time across cavities. If any cavity lacks a result, withhold the common time.

Do not name a seal time in these cases. Say what data is missing.

- **The weight still rises at the longest time.** Test longer times. A hot gate or an open valve gate can feed the part for the full hold time.
- **Each time has one reading.** One reading cannot separate a trend from scale noise. Repeat with at least two parts per time.
- **Readings are missing.** Report a bracket between the last rising time and the first stable time. Then fill the gap.
- **A valve gate closes on a timer.** The valve sets the seal. Compare weight against valve close time.

Check for drift and outliers. A flat curve alone cannot prove gate freeze.
Confirm the candidate at adjacent times. Verify dimensions, appearance and function in every cavity before release.

## Delivery

```sh
python3 scripts/study.py delivery delivery.csv
```

Weigh ten consecutive fill-only shots with runners. Enter one complete shot weight per row in file order.
The command divides the weight range by the mean. It needs at least ten shots with no gaps.
`drift_g` is the mean of the last half minus the mean of the first half. A large value shows a trend, not random variation.

High variation shows that delivery is unstable. It cannot identify the cause.
Compare cushion, recovery time and melt temperature for the same shots before you inspect the check ring.
More than ten shots increase the range. Compare studies with the same number of shots.

## Viscosity

```sh
python3 scripts/study.py viscosity viscosity.csv
python3 scripts/study.py viscosity hydraulic.csv --ratio 10
```

Run a series of fill speeds at equal fill-only volume. Enter the speed setpoint, the measured fill time and the pressure at transfer.
Name the pressure column by its basis and unit: `transfer_bar`, `transfer_psi` or `transfer_mpa` for plastic pressure.
For a hydraulic reading, use `hydraulic_bar`, `hydraulic_psi` or `hydraulic_mpa` and give the verified ratio with `--ratio`.
Add an optional last column `limited`. Enter `yes` for a shot that reached the pressure limit.

For each speed, the command gives the rate index and the viscosity index. See [calculations](math.md).
`change_pct_from_slower` compares each speed with the next slower speed that was not pressure-limited.

- A large negative change shows that viscosity still decreases quickly with speed.
- Small changes show the flatter region. A process in that region is less sensitive to viscosity shifts.
- A pressure-limited speed did not reach the commanded velocity. Do not compare it.

The command does not select a speed. Select a speed only if the parts also meet venting, shear and appearance requirements.
The step size changes the result. Compare studies with the same speeds.

## Simple charts

Run one command when a visual comparison helps. The chart needs no acceptance limit.

```sh
python3 scripts/study.py balance balance.csv --chart
python3 scripts/study.py gate gate.csv --chart
python3 scripts/study.py delivery delivery.csv --chart
python3 scripts/study.py viscosity viscosity.csv --chart
```

The balance bars count shots with one lightest cavity. The gate trend compares mean weights at each tested time.
Each point represents one test condition. Read the time labels for unequal intervals.
Use all individual readings for a gate decision. A chart of averages can hide variation.
