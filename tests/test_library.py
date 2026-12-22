from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'injection-molding/scripts/library.py'


class LocalSearch(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.docs = self.root / 'documents'
        self.docs.mkdir()
        self.cache = self.root / 'cache'
        self.env = dict(os.environ, INJECTION_MOLDING_CACHE=str(self.cache))
        self.env.pop('INJECTION_MOLDING_LIBRARY', None)

    def cli(self, *args, success=True):
        run = subprocess.run([sys.executable, str(SCRIPT), *args], env=self.env,
                             capture_output=True, text=True, cwd=self.root)
        self.assertEqual(run.returncode == 0, success, run.stderr)
        return run.stdout if success else run.stderr

    def test_no_library_or_implicit_scan(self):
        (self.root / 'notes.txt').write_text('Unrelated text')
        self.assertIn('No optional index', self.cli('status'))
        self.assertIn('Select a folder', self.cli('build', success=False))
        self.assertFalse(self.cache.exists())

    def test_local_index(self):
        folder = self.docs / 'nested'
        folder.mkdir()
        (folder / 'confidential-name.md').write_text('Compare fill time and part weight.')
        self.cli('build', self.docs)
        self.assertIn('Documents: 1.', self.cli('status'))
        result = self.cli('search','part weight')
        self.assertIn('[1 1]', result)
        self.assertNotIn('confidential-name', result)
        self.assertIn('Compare fill time', self.cli('read','1','1'))
        index = next(self.cache.glob('*.sqlite3'))
        self.assertNotIn(b'confidential-name', index.read_bytes())
        self.assertEqual(index.stat().st_mode & 0o077, 0)

    def test_search_terms_and_literal_search(self):
        (self.docs/'example.txt').write_text('Splay. Weld line. Stage transfer. Check ring.')
        self.env['INJECTION_MOLDING_LIBRARY'] = str(self.docs)
        self.cli('build')
        for term in ('silver streaks','knit lines','V/P transfer','NRV'):
            self.assertIn('[1 1]',self.cli('search',term))
        self.assertIn('No matching',self.cli('search','knit line','--phrase'))

    def test_omit_hidden_and_linked_files(self):
        (self.docs/'included.md').write_text('Use the accepted baseline.')
        outside = self.root / 'outside.txt'
        outside.write_text('Unrelated information')
        (self.docs/'alias.txt').symlink_to(outside)
        (self.docs/'.hidden.txt').write_text('Unrelated information')
        (self.docs/'parent').symlink_to(self.root, target_is_directory=True)
        self.cli('build',self.docs)
        self.assertIn('No matching',self.cli('search','unrelated'))

    def test_failed_build_keeps_previous_index(self):
        sample = self.docs/'note.md'
        sample.write_text('Original reading.')
        self.cli('build',self.docs)
        sample.write_text('')
        self.cli('build',self.docs,success=False)
        self.assertIn('Original reading',self.cli('read','1','1'))

    def test_replace_index_and_isolate_caches(self):
        sample = self.docs/'note.md'
        sample.write_text('First reading.')
        self.cli('build',self.docs)
        sample.write_text('Second reading.')
        self.cli('build',self.docs)
        self.assertIn('No matching',self.cli('search','first'))
        self.env['INJECTION_MOLDING_CACHE'] = str(self.root / 'other')
        self.assertIn('No optional index',self.cli('status'))
