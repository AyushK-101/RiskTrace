"""Read-only SQLite evidence store for user-supplied historical graphs.

The schema deliberately contains no labels or model features. Do not point this
research prototype at sensitive or production financial data.
"""
import csv
import sqlite3
from contextlib import closing
from pathlib import Path
from urllib.parse import quote

def open_store(path):
    resolved = Path(path).resolve(strict=True)
    connection = sqlite3.connect('file:' + quote(resolved.as_posix(), safe='/:') + '?mode=ro', uri=True)
    connection.execute('PRAGMA query_only = ON')
    return connection

def load_snapshot(path, case_id, *, max_rows=250000):
    """Return one case's snapshot; refuse oversized snapshots instead of truncating silently."""
    if not isinstance(case_id, str) or not case_id or len(case_id) > 128:
        raise ValueError('Invalid case ID')
    if not isinstance(max_rows, int) or not 1 <= max_rows <= 250000:
        raise ValueError('Invalid row limit')
    with closing(open_store(path)) as db:
        row = db.execute('SELECT time_step FROM transactions WHERE tx_id = ?', (case_id,)).fetchone()
        if row is None: raise KeyError('Unknown or inaccessible case')
        step = row[0]
        nodes = db.execute('SELECT tx_id, time_step FROM transactions WHERE time_step = ? LIMIT ?',
                           (step, max_rows + 1)).fetchall()
        if len(nodes) > max_rows: raise ValueError('Snapshot exceeds node limit')
        edges = db.execute('SELECT f.source_tx, f.target_tx FROM flows f '
                           'JOIN transactions a ON a.tx_id=f.source_tx '
                           'JOIN transactions b ON b.tx_id=f.target_tx '
                           'WHERE a.time_step=? AND b.time_step=? LIMIT ?',
                           (step, step, max_rows + 1)).fetchall()
        if len(edges) > max_rows: raise ValueError('Snapshot exceeds edge limit')
    return dict(nodes), edges

def import_elliptic(input_dir, output):
    """Create a label-free store from locally obtained Elliptic CSVs.

    Refuses to overwrite any existing file; the data is not redistributed.
    """
    root, target = Path(input_dir), Path(output)
    features = root / 'elliptic_txs_features.csv'
    flows = root / 'elliptic_txs_edgelist.csv'
    if not features.is_file() or not flows.is_file():
        raise FileNotFoundError('Expected Elliptic feature and edge CSV files')
    # Exclusive creation ensures an existing user's store is never replaced.
    with target.open('xb'):
        pass
    with closing(sqlite3.connect(target)) as db:
        db.executescript('CREATE TABLE transactions(tx_id TEXT PRIMARY KEY, time_step INTEGER NOT NULL);'
                         'CREATE TABLE flows(source_tx TEXT NOT NULL, target_tx TEXT NOT NULL);')
        with features.open(newline='', encoding='utf-8') as source:
            db.executemany('INSERT INTO transactions VALUES (?,?)',
                           ((row[0], int(row[1])) for row in csv.reader(source)))
        with flows.open(newline='', encoding='utf-8') as source:
            reader = csv.reader(source)
            next(reader)
            db.executemany('INSERT INTO flows VALUES (?,?)', ((row[0],row[1]) for row in reader))
        db.executescript('CREATE INDEX flow_source ON flows(source_tx);'
                         'CREATE INDEX flow_target ON flows(target_tx);'
                         'CREATE INDEX transaction_step ON transactions(time_step);')
        db.commit()

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Create a label-free SQLite Elliptic evidence store')
    parser.add_argument('input_dir'); parser.add_argument('output')
    args = parser.parse_args()
    import_elliptic(args.input_dir, args.output)

