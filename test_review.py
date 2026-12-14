import csv
from pathlib import Path
import unittest

if __package__:
    from .review import review, cents
else:
    from review import review, cents

class InvoiceTests(unittest.TestCase):
    def test_routes(self):
        seen: set[tuple[str, str]] = set()
        with Path(__file__).with_name('cases.csv').open(newline='') as source:
            results = [review(row, seen) for row in csv.DictReader(source)]
        self.assertEqual(results, [
            ('Clerk','matched'), ('Clerk','matched'), ('Manager','matched'),
            ('Hold','check date'), ('Hold','line mismatch'), ('Hold','order mismatch'),
            ('Hold','duplicate'), ('Clerk','matched'), ('Hold','check currency'),
            ('Hold','check amount')])

    def test_bad_amounts(self):
        for value in ['','0','-1','2.001','abc','NaN']:
            with self.assertRaises(ValueError):
                _ = cents(value)

    def test_fraction(self):
        self.assertEqual(cents('5000.01'),500001)
