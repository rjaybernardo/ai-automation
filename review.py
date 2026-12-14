"""Offline invoice practice. Use fictional data only."""
import csv
import re
import sys
from datetime import date
from pathlib import Path

def cents(text: str) -> int:
    if not re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,2})?', text):
        raise ValueError
    whole, _, fraction = text.partition('.')
    amount = int(whole) * 100 + int(fraction.ljust(2, '0'))
    if amount <= 0:
        raise ValueError
    return amount

def review(row: dict[str, str], seen: set[tuple[str, str]]) -> tuple[str, str]:
    key = row['supplier'].strip(), row['id'].strip()
    if not all(key):
        return 'Hold', 'missing identity'
    if key in seen:
        return 'Hold', 'duplicate'
    seen.add(key)
    if row['currency'] != 'PHP':
        return 'Hold', 'check currency'
    try:
        if date.fromisoformat(row['due']).isoformat() != row['due']:
            raise ValueError
    except ValueError:
        return 'Hold', 'check date'
    try:
        total = cents(row['total'])
        agreed = cents(row['agreed'])
        items = sum(cents(x) for x in row['lines'].split('|'))
    except ValueError:
        return 'Hold', 'check amount'
    if items != total:
        return 'Hold', 'line mismatch'
    if agreed != total:
        return 'Hold', 'order mismatch'
    return ('Manager' if total > 500000 else 'Clerk'), 'matched'

if __name__ == '__main__':
    output = csv.writer(sys.stdout, lineterminator='\n')
    output.writerow(['row','supplier','id','total','route','reason'])
    seen: set[tuple[str, str]] = set()
    with Path(__file__).with_name('cases.csv').open(newline='') as source:
        for number, row in enumerate(csv.DictReader(source), 2):
            output.writerow([number,row['supplier'],row['id'],row['total'],*review(row,seen)])
