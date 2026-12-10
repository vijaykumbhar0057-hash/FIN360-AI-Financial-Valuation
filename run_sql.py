"""Run the bundled read-only SQL examples; no separate SQL installation required."""
from pathlib import Path
import sqlite3
from dashboard import query
p=Path(__file__).resolve().parent/'sql/queries.sql'
stmt=''
for line in p.read_text(encoding='utf-8').splitlines():
    if line.strip().startswith('--') or not line.strip():continue
    stmt+=line+'\n'
    if sqlite3.complete_statement(stmt):
        print('\n'+stmt.strip());rows=query(stmt)
        if rows:
            print(' | '.join(rows[0]));print('\n'.join(' | '.join(str(v) for v in r.values()) for r in rows))
        else:print('(no rows)')
        stmt=''
