"""Isolated integration experiment: real Edge callbacks and SQLite, simulated Cloud outage."""
import argparse
import csv
import json
import sys
import tempfile
import time
import uuid
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from edge_gateway import edge_service as edge, sync_worker as sync


class SimulatedCloud:
    def __init__(self):
        self.online = False
        self.points = []

    def write(self, **kwargs):
        if not self.online:
            raise ConnectionError('Simulated cloud outage')
        self.points.extend(kwargs['record'])


def run(count):
    import sqlite3
    from statistics import mean
    cloud = SimulatedCloud()
    old_paths = edge.DB_PATH, sync.DB_PATH
    old_filters = dict(edge.node_filters)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            edge.DB_PATH = sync.DB_PATH = str(Path(tmp) / 'test.db')
            edge.node_filters.clear()
            edge.khoi_tao_db()
            for i in range(count):
                data = dict(event_id=str(uuid.uuid4()), node_id='test_lam',
                            temperature=32, humidity=80, co2_level=1200,
                            timestamp=datetime.now(timezone.utc).isoformat())
                msg = SimpleNamespace(payload=json.dumps(data).encode())
                edge.on_message(None, None, msg)
                if i == 0:
                    edge.on_message(None, None, msg)  # duplicate delivery
            sync.dong_bo_len_cloud(cloud)
            with closing(sqlite3.connect(edge.DB_PATH)) as db:
                pending = db.execute('SELECT COUNT(*) FROM sensor_logs WHERE sync_status=0').fetchone()[0]
            cloud.online = True
            start = time.perf_counter()
            for _ in range((count + sync.BATCH_SIZE - 1) // sync.BATCH_SIZE):
                sync.dong_bo_len_cloud(cloud)
            elapsed = time.perf_counter() - start
            with closing(sqlite3.connect(edge.DB_PATH)) as db:
                rows = db.execute('SELECT sync_status, latency_ms FROM sensor_logs').fetchall()
            synced = sum(r[0] == 1 for r in rows)
            latencies = sorted(r[1] for r in rows)
            import math
            result = dict(mode='simulated_cloud_outage', sent_unique=count,
                          sent_duplicate=1, stored=len(rows), pending_offline=pending,
                          synced=synced, cloud_points=len(cloud.points),
                          loss_pct=100 * (count - synced) / count,
                          recovery_seconds=round(elapsed, 6),
                          latency_mean_ms=mean(latencies) if latencies else None,
                          latency_p95_ms=latencies[math.ceil(len(latencies)*.95)-1] if latencies else None,
                          passed=pending == len(rows) == synced == len(cloud.points) == count)
            return result
    finally:
        edge.DB_PATH, sync.DB_PATH = old_paths
        edge.node_filters.clear()
        edge.node_filters.update(old_filters)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--count', type=int, default=60)
    parser.add_argument('--csv', type=Path)
    args = parser.parse_args()
    if args.count < 1:
        parser.error('--count must be positive')
    result = run(args.count)
    print(json.dumps(result, indent=2))
    if args.csv:
        with args.csv.open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=list(result))
            writer.writeheader()
            writer.writerow(result)
    sys.exit(0 if result['passed'] else 1)
