# Injection Molding

Work alongside a master molder to learn the cycle, choose equipment, troubleshoot a defect or compare production runs. Ask in plain English. The skill gives the next check first and uses a short table or chart when it helps.

[Download injection-molding.skill](https://github.com/Dave781/injection-molding/raw/refs/heads/main/injection-molding.skill) · [Read the skill](injection-molding/SKILL.md)

## License

**Noncommercial use is free. Commercial use requires a paid license.**

Use the skill for personal study, hobby projects, or noncommercial research under the [noncommercial license](LICENSE).
Get a paid license before using it in business operations, paid consulting, or a commercial product or service. This includes internal use.

[Request a commercial license](https://github.com/Dave781/injection-molding/issues/new?title=Commercial%20license%20request). Describe the use in general terms. GitHub issues are public. Keep customer details and process data private.

## Start with your job

In Codex, use `$injection-molding`. In Claude Code, use `/injection-molding`. You can also ask directly.

| If you are… | Try asking |
|---|---|
| Learning at the press | “Walk me through one shot. Where does filling end and packing start?” |
| Opening a factory | “I have a four-cavity mold and two press quotes. Which dimensions should I check first?” |
| Setting up automation | “Can this robot clear the mold and reach the conveyor before the next shot?” |
| Running production | “Only cavity 3 flashes. What should I check before changing the clamp force?” |
| Validating a process | “Compare these eDART traces at transfer. Which measured difference could explain the weight shift?” |
| Sending a photo | “This line runs from the boss to the edge. What do I check before I change a setting?” |
| Planning inspection | “Which of these defects can a camera catch at the press?” |

## What you can learn and do

### 1. Understand the machine and the cycle

- [Follow one shot](injection-molding/references/fundamentals.md) from clamp close through filling, packing, holding, cooling, recovery and ejection. Learn the first terms an operator hears.
- [Identify the machine parts](injection-molding/references/machine.md): hopper, barrel, screw, check ring, nozzle, platens, clamp and ejectors. Explain how each affects the part.
- Compare hydraulic and electric machines. Separate controller settings from measured screw motion, plastic pressure and cavity pressure.

### 2. Select and prepare plastics

- [Compare resin grades](injection-molding/references/materials.md) for load, temperature, chemical exposure, stiffness, impact, creep and shrinkage.
- Distinguish bulk, solid and melt density. Review material lots, regrind, colorant, contamination and changeover risks.
- Review dryer temperature, time, airflow and dew point. Calculate the residence time. Check pellet moisture against the material specification.

### 3. Read a drawing and design the part

- [Read a print](injection-molding/references/prints.md) for units, datums, tolerances, feature control frames, finish and critical dimensions. Plan the measurement.
- [Review the part](injection-molding/references/design.md). Plan prototype tests. Check walls, ribs, bosses, draft, weld lines and stress concentrations.
- Review screws, press fits, snap fits, welding and adhesive joints. Choose how to verify fit and strength.

### 4. Review the mold and the flow path

- [Compare tooling layouts](injection-molding/references/design.md) for two-plate, three-plate and hot-runner molds.
- Trace flow through sprues, runners and gates. Identify likely weld lines, air traps, restrictions and vent locations.
- Check slides, lifters, shutoffs, ejection, cooling and plate support. Discuss machining, steel, heat treatment, wear and repair with the toolmaker.

### 5. Size the press and take-out robot

- [Size a press](injection-molding/references/press-sizing.md) from cavity count, projected area, effective cavity pressure or a tonnage factor, and shot mass. Check the screw and resin operating range.
- Work in metric or US units. The calculator converts and separates US short tons from metric tonnes.
- Compare mold dimensions with tie-bar spacing, platen support, closed thickness, opening stroke and daylight.
- [Size a robot](injection-molding/references/robot-sizing.md) from the press layout, loaded gripper, pick and drop positions, axis travel and cycle time.
- Compare candidate limits. Flag shortfalls and unresolved checks before requesting a supplier review.

### 6. Plan setup and maintenance

- [Prepare a setup and startup review](injection-molding/references/setup.md) for the press, mold, utilities, material, changeover and automation.
- Review purge compatibility, mold protection, storage, maintenance records, wear and recurring drift.
- Identify checks that require a qualified technician or safety integrator.

### 7. Establish a scientific molding process

- [Separate fill, pack and hold](injection-molding/references/process.md). Compare Decoupled II and III, velocity control, pressure limits and transfer triggers.
- Check recovery, back pressure, cushion, melt temperature, cooling and ejection conditions.
- Plan controlled trials with fixed conditions, acceptance limits and a return to the last good setup.

### 8. Calculate and analyze trial results

- [Calculate](injection-molding/references/math.md) clamp force, shrinkage, cavity imbalance, shot variation and relative flow and viscosity indices.
- [Analyze CSV files](injection-molding/references/studies.md) for cavity balance, gate seal, shot delivery and viscosity. Identify repeated light cavities, missing readings, false weight plateaus, drift and pressure-limited speeds.
- Plot part weight against hold time. Show which cavity determines the next trial. Compare complete cycle times without double-counting overlapping steps.

### 9. Troubleshoot defects

- [Choose the first diagnostic check](injection-molding/references/defects.md) for short shots, flash, sinks, voids, burns, splay and blisters. See what each result means.
- Describe a photo of the part. The skill separates what is visible from what needs a measurement.
- Trace flow marks, jetting, gate blush, poor surface detail, color streaks and delamination.
- Investigate warp, dimensional drift, sticking, ejector marks, crazing and cracks at weld or knit lines.
- Separate molding, ejection and assembly failures. Verify the fix by cavity against an accepted part.

### 10. Control, document and transfer production

- [Compare pressure traces](injection-molding/references/process.md) by sensor position, arrival time, peak, decay and pressure integral. Check alarms against good and bad parts.
- Evaluate machine delivery, mold balance and process stability separately. Match measured conditions across presses.
- Draft a setup record, trial report, sampling plan and handoff checklist. Specify what remains to qualify each cavity.

### 11. Plan camera inspection

- [Sort defects by what a camera can see](injection-molding/references/vision-inspection.md). Short shots and flash are visible. Internal voids and weld strength are not.
- Define limit samples, defect size and part presentation before selecting equipment. Connect rejects to the process by cavity.

Equipment estimates support preliminary selection. Confirm the installation, operating limits and safeguards with the manufacturers and a qualified integrator.

## Local setup

Use Python 3.10 or later for the calculators. To install from a new checkout, run these commands from the repository root.

```sh
mkdir -p "$HOME/.agents/skills" "$HOME/.claude/skills"
ln -s "$PWD/injection-molding" "$HOME/.agents/skills/injection-molding"
ln -s "$PWD/injection-molding" "$HOME/.claude/skills/injection-molding"
```

Codex reads `~/.agents/skills`. Claude Code reads `~/.claude/skills`. Use one line or both.
In the Claude apps, add the downloaded `injection-molding.skill` as a custom skill.

The skill works without a reference library. Use [optional local search](injection-molding/references/sources.md) to index your own PDFs, Word documents, Markdown and text files. Search for a phrase and review a matching page or section. Store the index outside the repo.

## Try the sizing calculators

Run from the repository root. The first example needs 670 mm of daylight. The second needs 920 mm of vertical travel.
Both candidates fall short by 20 mm. See the guides above for the complete inputs.

```sh
python3 injection-molding/scripts/sizing.py press --mold-mm 420 360 320 --open-mm 350 --daylight-mm 650
python3 injection-molding/scripts/sizing.py robot --tool-kg 3.5 --parts 4 --part-g 40 --runner-g 20 --travel-mm 920 300 1500 --stroke-mm 900 350 1600
```

Give each value in metric or US units. This US example needs 80 US tons and has 5 US tons spare.

```sh
python3 injection-molding/scripts/sizing.py press --cavities 4 --part-in2 9.5 --runner-in2 2 --cavity-psi 4000 --clamp-uston 85
```

## Analyze trial data

Use [these sample files](evals/files) to check the [calculations](injection-molding/references/studies.md).
Keep missing weights blank. The commands leave the input files unchanged.

```sh
python3 injection-molding/scripts/study.py balance evals/files/balance.csv
python3 injection-molding/scripts/study.py gate evals/files/gate.csv --band-g 0.02 --longer 2
python3 injection-molding/scripts/study.py delivery evals/files/delivery.csv
python3 injection-molding/scripts/study.py viscosity evals/files/viscosity.csv
```

Cavity 2 weighs least on all four complete shots. The gate study gives a trial time of 4 seconds.
The ten shots vary by 0.71% of the mean. The viscosity index changes by 4% from 100 to 120, and the 140 speed is pressure-limited.
Add `--chart` to any command for a compact chart.
The example uses a 0.02 g band. Use the approved limits for your process.

## Rebuild the package

Set `SKILL_CREATOR_DIR` to the directory that contains `scripts/package_skill.py`. Run these commands from the repository root.

```sh
uv run --with pyyaml tools/export_skill.py "$SKILL_CREATOR_DIR" .
python3 -m unittest discover -s tests -v
```

Commit the [package](injection-molding.skill) with the skill files. The tests compare the package with those files.

## Check a change to the skill

[evals/evals.json](evals/evals.json) holds 20 test conversations with the points a correct answer must contain.
Several cases are traps: US tons against metric tonnes, a hot runner with no cold runner, a family mold, a gate that never seals.
Use them with Anthropic's Skill Creator. Compare answers with the skill, with the previous version and with no skill.
[evals/trigger-evals.json](evals/trigger-evals.json) lists requests that should and should not load the skill.
