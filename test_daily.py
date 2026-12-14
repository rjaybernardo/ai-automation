import tempfile, unittest, subprocess, sys, shutil, zipfile
from pathlib import Path
from typing import override
from functools import cached_property

class DailyTests(unittest.TestCase):
    @cached_property
    def root(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        _ = shutil.copy(Path(__file__).with_name('daily.py'), root)
        return root

    @property
    def lab(self) -> Path:
        return self.root / 'DailyLab'

    @override
    def setUp(self) -> None:
        _ = self.call('init')

    def call(self, *args: str, ok: bool = True) -> str:
        r=subprocess.run([sys.executable,'daily.py',*args],cwd=self.root,text=True,capture_output=True)
        self.assertEqual(r.returncode==0,ok,r.stdout+r.stderr)
        return r.stdout
    def test_snapshot(self):
        p=self.lab/'Notes/Tasks.md'
        _ = p.write_text(''.join('- [ ] item%d\n'%i for i in range(4)))
        self.assertEqual(self.call('preview').count('item'),3)
        _ = self.call('day')
        self.assertIn('Already exists',self.call('day'))
        _ = p.write_text('')
        self.assertIn('No open tasks',self.call('preview'))
    def test_copy(self):
        dest=self.lab/'Sorted/Reading/example.txt'
        _ = self.call('organize')
        self.assertFalse(dest.exists())
        _ = self.call('organize','DailyLab/Inbox','--apply')
        self.assertTrue(dest.exists())
        self.assertIn('Skip',self.call('organize'))
    def test_ledger(self):
        _ = self.call('expense','food1','2.75')
        _ = self.call('expense','food1','2.75',ok=False)
        _ = self.call('expense','food2','0',ok=False)
        self.assertEqual(len((self.lab/'expenses.csv').read_text().splitlines()),2)
    def test_restore(self):
        _ = self.call('backup')
        with zipfile.ZipFile(next((self.lab/'Backups').glob('*.zip'))) as z:
            self.assertEqual(z.read('Tasks.md'),(self.lab/'Notes/Tasks.md').read_bytes())
    def test_search(self):
        self.assertIn('Returns.md',self.call('ask','returns'))
        self.assertIn('No evidence',self.call('ask','warranty'))
    def test_templates(self):
        for flag in ('lesson','design','product'):
            self.assertIn('Created',self.call(flag))
