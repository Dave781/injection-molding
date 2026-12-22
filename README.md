# Injection Molding

Use a master molder’s approach to diagnose part defects and check process changes. The skill recommends the next measurement in Simplified Technical English. It uses simple charts when a trend helps you decide.

[Download injection-molding.skill](https://github.com/Dave781/injection-molding/raw/refs/heads/main/injection-molding.skill) · [Read the skill](injection-molding/SKILL.md)

## License

**Noncommercial use is free. Commercial use requires a paid license.**

Use the skill for personal study, hobby projects, or noncommercial research under the [noncommercial license](LICENSE).
Get a paid license before using it in business operations, paid consulting, or a commercial product or service. This includes internal use.

[Request a commercial license](https://github.com/Dave781/injection-molding/issues/new?title=Commercial%20license%20request). Describe the use in general terms. GitHub issues are public. Keep customer details and process data private.

## Ask a question

Use `$injection-molding` or ask directly.

- “One cavity flashes after a mold change. What do I check first?”
- “Plot part weight against hold time. Can I reduce hold time to four seconds?”
- “The weld line behind a boss cracks during assembly. How do I isolate the cause?”
- “Compare the pressure traces from these two presses.”

## Local setup

Use Python 3.10 or later for the calculators. To install from a new checkout, run these commands from the repository root.

```sh
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD/injection-molding" "$HOME/.agents/skills/injection-molding"
```

No library is required. To search your own documents, follow the [optional setup](injection-molding/references/sources.md).

## Analyze trial data

Use [these sample files](evals/files) to check the [calculations](injection-molding/references/studies.md).
Keep missing weights blank. The commands leave the input files unchanged.

```sh
python3 injection-molding/scripts/study.py balance evals/files/balance.csv
python3 injection-molding/scripts/study.py gate evals/files/gate.csv --band-g 0.02 --longer 2
```

Cavity 2 weighs least on all four complete shots. The gate study gives a trial time of 4 seconds.
Add `--chart` to either command for a compact chart.
The example uses a 0.02 g band. Use the approved limits for your process.

## Rebuild the package

Set `SKILL_CREATOR_DIR` to the directory that contains `scripts/package_skill.py`. Run these commands from the repository root.

```sh
uv run --with pyyaml tools/export_skill.py "$SKILL_CREATOR_DIR" .
python3 -m unittest discover -s tests -v
```

Commit the [package](injection-molding.skill) with the skill files. The tests compare the package with those files.
