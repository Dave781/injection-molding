"""Package only the skill's distributable files."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
if len(sys.argv) != 3:
    sys.exit('Usage: export_skill.py ANTHROPIC_SKILL_CREATOR_DIR OUTPUT_DIR')
creator, out = (Path(arg).expanduser().resolve() for arg in sys.argv[1:])
skill = root / 'injection-molding'
with tempfile.TemporaryDirectory() as tmp:
    stage = Path(tmp) / skill.name
    for relative in ('LICENSE', 'SKILL.md', 'agents/openai.yaml', 'scripts/library.py',
                     'scripts/sizing.py', 'references/press-sizing.md',
                     'references/robot-sizing.md', 'references/fundamentals.md',
                     'scripts/molding_math.py', 'scripts/study.py', 'references/defects.md',
                     'references/design.md', 'references/math.md', 'references/process.md',
                     'references/sources.md', 'references/studies.md', 'references/machine.md',
                     'references/materials.md', 'references/setup.md', 'references/prints.md',
                     'references/vision-inspection.md'):
        source = skill / relative
        if source.is_symlink() or not source.resolve().is_relative_to(skill):
            sys.exit('Package files must be inside the skill directory.')
        target = stage / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    subprocess.run([sys.executable, '-m', 'scripts.package_skill', str(stage), str(out)],
                   cwd=creator, check=True)
