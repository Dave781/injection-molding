from pathlib import Path
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'injection-molding'


class Package(unittest.TestCase):
    def test_license_matches_repository(self):
        with ZipFile(ROOT / 'injection-molding.skill') as package:
            self.assertEqual(package.read('injection-molding/LICENSE'),
                             (ROOT / 'LICENSE').read_bytes())

    def test_package_matches_source(self):
        sources = {
            path.relative_to(ROOT).as_posix(): path
            for path in SKILL.rglob('*')
            if path.is_file() and '__pycache__' not in path.parts
            and path.name != '.DS_Store' and path.suffix != '.pyc'
        }
        with ZipFile(ROOT / 'injection-molding.skill') as package:
            self.assertCountEqual(package.namelist(), sources.keys())
            for name, path in sources.items():
                with self.subTest(file=name):
                    self.assertTrue(package.read(name) == path.read_bytes(),
                                    f'Rebuild the package to update {name}')
