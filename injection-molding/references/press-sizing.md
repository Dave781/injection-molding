# Size a press for a mold

Start with the first constraint that rules out a press. Give the shortfall and the next measurement.
If the user has only a mold drawing, check fit first. If the user has only part data, estimate force and shot mass separately.

**First question for a new user**

Can you share the mold layout and the press specification sheet? The layout shows how many parts the mold makes at once.

## 1. Check the physical fit

Read width, height and closed thickness along the installed axes. Use the largest envelope, including slides and fittings.
Compare it with the available tie-bar opening and installation route. A total gap of 30 mm leaves 15 mm per side only if centered.
Check platen support, fastening points, nozzle radius, locating ring, total mold weight and moving-half load with the supplier.
Check allowed thickness, ejector pattern, stroke and force.

Opening stroke is how far the mold opens. Daylight is the distance between the platen faces when open.
For a direct-mounted mold, required daylight equals closed thickness plus required opening.
Include adapters in the installed thickness. Determine opening from the complete release and removal path.
Check the opening available at this thickness. A catalog maximum stroke may be unavailable with a thick mold.

## 2. Estimate clamp force

The clamp holds the mold closed against pressure. Look along the opening axis to measure the pressure-loaded footprint.
Use net projected area from the layout. Exclude through shutoffs. Count overlapping regions only once on a common plane.
For identical cavities on one parting plane, multiply the area per part by the active count. Add the projected feed area once.

- Multiply total cm² by effective cavity pressure in bar and divide by 100 for kN.
- For US units, multiply in² by psi and divide by 2,000 for US short tons. One US short ton-force is about 8.89644 kN. One metric tonne-force is 9.80665 kN.
- Use the area-weighted pressure at maximum separating force from validated data or a filling and packing analysis. A nozzle reading, a machine limit or a local peak cannot substitute.
- If only an approved material factor is available, use the [factor calculation](math.md). Do not add a margin twice.
- Apply only a specified reserve. The calculator adds a percentage of estimated load. It does not set operating clamp force.

For mixed cavities, sum each footprint and resin mass separately. Use a common pressure only if justified.
Refer stack molds, multiple parting planes, significant off-center loads and unusual side actions to the toolmaker for load analysis.

## 3. Check the injection unit

Shot mass is the resin consumed per cycle. Multiply resin mass per part by cavity count. Add the cold runner and sprue once.
Exclude inserts and resin retained in a hot manifold. Enter zero explicitly for a verified zero feed contribution.
Use the validated shot range for this resin and screw. A polystyrene nameplate weight does not establish that range for another resin.
Check available plastic pressure at the required flow, cushion, screw recovery time, residence time and cooling capacity.
A shot below the usable minimum can also rule out a machine.

## 4. Compare a candidate

Run from the skill directory. Use only the input groups you know. The example values are illustrative.

```sh
python3 scripts/sizing.py press --cavities 4 --part-cm2 60 --runner-cm2 10 \
  --cavity-bar 400 --reserve-pct 10 --clamp-kn 1200 \
  --part-g 40 --runner-g 20 --shot-range-g 75 240 \
  --mold-mm 420 360 320 --tie-gap-mm 450 400 --thickness-range-mm 200 450 \
  --open-mm 350 --stroke-mm 380 --daylight-mm 650
```

**Reject this layout. It needs 20 mm more daylight.** A larger clamp rating alone will not resolve that gap.

| Check | Job | Press |
|---|---:|---:|
| Projected area | 250 cm² | |
| Clamp with specified 10% reserve | 1,100 kN | 1,200 kN |
| Shot | 180 g | 75 to 240 g |
| Opening stroke | 350 mm | 380 mm maximum |
| Daylight | 670 mm | 650 mm maximum |

Ask for the supplier's installation drawing and the [loaded robot path](robot-sizing.md) before selecting another press.
Use the [Autodesk clamp definition](https://help.autodesk.com/cloudhelp/2014/ENU/MoldflowComm/files/GUID-F7F4FEB9-F3D3-4EFF-ABBB-F6EB9157DACD.htm) and a [sample machine data sheet](https://shibaura-machine.com/media/v2ej3v1o/ec310sxiii_spec-sheet_03-26-2020.pdf) to identify the relevant fields.
