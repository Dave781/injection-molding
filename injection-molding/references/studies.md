# Trial data

Keep the original file intact. Use one row per shot and one column per cavity. Enter part weights in grams.
Exclude gates and runners. Keep missing values blank. Record zero only for a measured zero.
Separate different tools, materials, presses, and test conditions.

## Cavity balance

```sh
python3 scripts/study.py balance balance.csv
```

Use columns such as `shot,C1,C2,C3`. Compare identical cavities at the same fill profile.
Exclude incomplete shots and shots with zero total mass. Report the number of valid shots and the cavity that repeatedly fills least.
Apply the specified limit before rounding. A bar chart can show a repeated difference between cavities.

For a separate delivery check, include runners in ten consecutive fill-only shots. See [calculations](math.md).
High variation alone cannot prove check-ring leakage.

## Gate seal

```sh
python3 scripts/study.py gate gate.csv --band-g 0.02 --longer 2
```

Use columns such as `time_s,shot,C1,C2`. Enter total second-stage time in seconds. Use unique shot IDs at each time.
Hold pack pressure, cooling conditions, and material constant. Check scale resolution. Identify valve or hot gates.

The example uses a 0.02 g band. Use the specified band for the trial.
Without an agreed band, show the observed ranges and identify the next time to test.

1. For each cavity, plot part weight against time if the trend helps identify the plateau.
2. At each time, calculate the range across all readings from that time onward.
3. Find the first range within the band. Require complete data and at least two readings per time.
4. Check the required number of longer times. The default is two.
5. Select the latest qualifying time across cavities. If any cavity lacks a result, withhold the common time.

Check for drift and outliers. A flat curve alone cannot prove gate freeze.
Confirm the candidate at adjacent times. Verify dimensions, appearance, and function in every cavity before release.

## Simple charts

Run one command when a visual comparison helps. The chart needs no acceptance limit.

```sh
python3 scripts/study.py balance balance.csv --chart
python3 scripts/study.py gate gate.csv --chart
```

The bars count shots with one lightest cavity. The trend compares mean weights at each tested time.
Each point represents one test condition. Read the time labels for unequal intervals.
Use all individual readings for a gate decision. A chart of averages can hide variation.
