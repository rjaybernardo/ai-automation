import unittest,sqlite3,csv
from contextlib import redirect_stdout
from io import StringIO
from collections.abc import Callable
from functools import cached_property

if __package__:
    from .support import ROOT,evaluate,route,classify
else:
    from support import ROOT,evaluate,route,classify

class SupportTests(unittest.TestCase):
    @cached_property
    def db(self) -> sqlite3.Connection:
        connection = sqlite3.connect(':memory:')
        self.addCleanup(connection.close)
        return connection

    @cached_property
    def rows(self) -> list[dict[str, str]]:
        with (ROOT / 'tickets.csv').open(newline='') as f:
            return list(csv.DictReader(f))

    def run_case(self, fn: Callable[[str], str]) -> tuple[int, int, int, int, int]:
        with redirect_stdout(StringIO()):return evaluate(self.db,self.rows,fn)
    def test_replay(self):
        self.assertEqual(self.run_case(classify),(11,1,10,10,0))
        self.assertEqual(self.run_case(classify),(0,12,0,0,0))
    def test_routes(self):
        self.assertEqual(route('','tracking'),'request order ID')
        self.assertEqual(route('A','return'),'manual review')
        self.assertEqual(route('A','damage'),'damage specialist')
    def test_unavailable(self):
        def offline(_msg: str) -> str:raise TimeoutError()
        self.assertEqual(self.run_case(offline)[4],11)
        self.assertEqual(self.db.execute("SELECT count(*) FROM inbox WHERE queue='draft tracking reply'").fetchone()[0],0)
    def test_conflict(self):
        self.rows[-1]['event']='E01'
        with self.assertRaises(ValueError): _ = self.run_case(classify)
