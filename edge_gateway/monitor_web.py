"""Local-only Edge monitoring dashboard; run with uvicorn on port 8001."""
import csv
import io
import sqlite3
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, Response
from edge_gateway.edge_monitor import metrics

BASE = Path(__file__).resolve().parent
app = FastAPI(title='Edge Gateway Monitor')


@app.get('/')
def home():
    return HTMLResponse((BASE / 'monitor.html').read_text(encoding='utf-8'))


@app.get('/api/metrics')
def get_metrics():
    try:
        return metrics(BASE / 'edge_buffer.db')
    except sqlite3.Error:
        raise HTTPException(503, 'SQLite buffer unavailable')


@app.get('/api/export')
def export():
    data = get_metrics()
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(data))
    writer.writeheader()
    writer.writerow(data)
    return Response(out.getvalue(), media_type='text/csv', headers={'Content-Disposition': 'attachment; filename=edge_metrics.csv'})
