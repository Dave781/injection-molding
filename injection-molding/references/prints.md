# Read a print and plan the measurement

Use the drawing standard named on the print. The print has priority over this guide.

## Read in this order

1. **Title block.** Confirm the part number, revision, units, projection method, scale, material and finish.
2. **Notes.** Read the general tolerances, the conditioning requirement and the cosmetic requirements.
3. **Views.** Identify the main views, sections and details. Find the parting line, gate and ejector locations if they are shown.
4. **Functional features.** Mark the surfaces that mate, seal, slide or snap.
5. **Datums.** Find the datum features and their order.
6. **Tolerances.** List the tight and critical dimensions. Calculate their limits.

A dimension in parentheses is for reference. Do not inspect it.
A dimension in a box is basic. It is exact, and the tolerance comes from a feature control frame.

## Calculate limits

For 25.00 ±0.10 mm, the limits are 24.90 mm and 25.10 mm.
For 25.00 +0.20/−0.00 mm, the limits are 25.00 mm and 25.20 mm.
Evaluate size tolerances and geometric tolerances separately.

## Read a feature control frame

Read the frame from left to right.

| Position | Content | Example |
|---|---|---|
| First | The characteristic | Position |
| Second | The tolerance zone. A diameter symbol means a cylindrical zone. A modifier can follow. | Ø0.10 at maximum material condition |
| Third and later | The datums in order: primary, secondary, tertiary | A, B, C |

The datum order tells you how to hold the part. Seat the primary datum first, then the secondary, then the tertiary.

| Group | Characteristics | Datums |
|---|---|---|
| Form | Flatness, straightness, circularity, cylindricity | None |
| Orientation | Perpendicularity, parallelism, angularity | Required |
| Location | Position | Required |
| Profile | Profile of a line, profile of a surface | Usually required |
| Runout | Circular runout, total runout | Required |

With a maximum material condition modifier, the tolerance increases as the feature moves away from that condition.
Example: a hole is 5.00 to 5.20 mm with a position tolerance of Ø0.10 at maximum material condition.
At 5.00 mm the tolerance is Ø0.10. At 5.20 mm it is Ø0.30.

## Features of a molded part

- **Draft.** Find which end of a drafted feature the dimension applies to.
- **Parting line.** Find the permitted mismatch and flash.
- **Gate.** Find the permitted gate location and vestige height.
- **Ejector marks.** Find where marks are permitted and how deep.
- **Sink and cosmetic zones.** Find the class of each surface.
- **Warp.** Check if the part is measured free or restrained. A flatness callout needs this.

## Plan the measurement

1. Agree on the fixture, the method and the time after molding. Plastic parts continue to shrink for hours.
2. Condition the parts as the print specifies. Nylon dimensions change with moisture.
3. Record the cavity number and shot for each sample. Keep the cavities separate in the data.
4. Check that the gauge variation is small compared with the tolerance.
5. Use the same setup for every comparison between runs.

To size a cavity for a target dimension, use the shrinkage calculation in [calculations](math.md).
Shrinkage along the flow can differ from shrinkage across it. Confirm both on measured parts.
For a new tool, leave critical features steel-safe. Then the correction removes steel.
