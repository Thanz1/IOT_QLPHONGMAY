"""Read-only local SQLite monitoring and CSV export."""
import argparse
import csv
import json
import math
import sqlite3
from contextlib import closing
from pathlib import Path
from statistics import mean


def metrics(path):
    uri = Path(path).resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        rows = db.execute('SELECT sync_status, latency_ms, alert_status FROM sensor_logs').fetchall()
    values = sorted(r[1] for r in rows if r[1] is not None)
    return dict(total=len(rows), synced=sum(r[0] == 1 for r in rows),
                pending=sum(r[0] == 0 for r in rows),
                alerts=sum(r[2] == 'Bat thuong' for r in rows),
                latency_min_ms=min(values) if values else None,
                latency_max_ms=max(values) if values else None,
                latency_mean_ms=mean(values) if values else None,
                latency_p95_ms=values[math.ceil(len(values)*.95)-1] if values else None)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=Path(__file__).with_name('edge_buffer.db'))
    parser.add_argument('--csv', type=Path)
    args = parser.parse_args()
    try:
        result = metrics(args.db)
    except sqlite3.Error as exc:
        parser.exit(1, f'Cannot read database: {exc}\n')
    print(json.dumps(result, indent=2))
    if args.csv:
        with args.csv.open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=list(result))
            writer.writeheader()
            writer.writerow(result)
