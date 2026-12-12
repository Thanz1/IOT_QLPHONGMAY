"""Regression test: interleaved hot and normal nodes must not share filters."""
import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from edge_gateway import edge_service as edge


class NodeFilterTest(unittest.TestCase):
    def test_interleaved_nodes(self):
        old_path = edge.DB_PATH
        old_filters = dict(edge.node_filters)
        try:
            with tempfile.TemporaryDirectory() as tmp:
                edge.DB_PATH = str(Path(tmp) / 'test.db')
                edge.node_filters.clear()
                edge.khoi_tao_db()
                for i in range(6):
                    for node, temp, humidity, co2 in [('hot', 36, 85, 1500), ('normal', 25, 60, 500)]:
                        data = dict(event_id=f'{node}-{i}', node_id=node, temperature=temp,
                                    humidity=humidity, co2_level=co2, timestamp='2026-12-12T00:00:00Z')
                        edge.on_message(None, None, SimpleNamespace(payload=json.dumps(data).encode()))
                with closing(sqlite3.connect(edge.DB_PATH)) as db:
                    rows = db.execute('SELECT node_id, alert_status, COUNT(*) FROM sensor_logs GROUP BY node_id, alert_status ORDER BY node_id').fetchall()
                self.assertEqual(rows, [('hot', 'Bat thuong', 6), ('normal', 'Binh thuong', 6)])
        finally:
            edge.DB_PATH = old_path
            edge.node_filters.clear()
            edge.node_filters.update(old_filters)


if __name__ == '__main__':
    unittest.main()
