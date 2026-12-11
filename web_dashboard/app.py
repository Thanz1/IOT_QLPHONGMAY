import os
import json
import csv
import io
from datetime import date as date_type, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from influxdb_client import InfluxDBClient

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR.parent / ".env"
load_dotenv(ENV_PATH)

INFLUX_URL = os.getenv("INFLUX_URL")
INFLUX_TOKEN = os.getenv("INFLUX_TOKEN")
INFLUX_ORG = os.getenv("INFLUX_ORG")
INFLUX_BUCKET = os.getenv("INFLUX_BUCKET", "lab_monitoring")

DEVICES_FILE = str(BASE_DIR / "devices.json")
CONFIG_FILE = str(BASE_DIR / "config.json")

app = FastAPI(title="Multi-Device Edge-Cloud Manager")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

if not INFLUX_URL or not INFLUX_TOKEN or not INFLUX_ORG:
    raise ValueError(f"Thieu cau hinh InfluxDB (INFLUX_URL/TOKEN/ORG). Kiem tra file: {ENV_PATH}")

client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
query_api = client.query_api()

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")


def load_json(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def resolve_index_file() -> Path:
    direct_path = BASE_DIR / "index.html"
    if direct_path.is_file():
        return direct_path
    template_path = BASE_DIR / "templates" / "index.html"
    if template_path.is_file():
        return template_path
    raise FileNotFoundError(f"Khong tim thay index.html tai {direct_path} hoac {template_path}")


class ThresholdConfig(BaseModel):
    temp_max: float
    hum_max: float
    co2_max: float


class DeviceRegister(BaseModel):
    node_id: str
    display_name: str
    location: str = ""


def query_history(selected_date: date_type, node_id: str = "ALL", start_time: str = "00:00", end_time: str = "24:00"):
    # Kiểm tra khung giờ theo giờ Việt Nam; 24:00 chỉ hợp lệ ở giờ kết thúc.
    try:
        sh, sm = map(int, start_time.split(":"))
        eh, em = map(int, end_time.split(":"))
        if not (0 <= sh <= 23 and 0 <= sm <= 59):
            raise ValueError
        start_minutes = sh * 60 + sm
        if end_time == "24:00":
            end_minutes = 1440
        else:
            if not (0 <= eh <= 23 and 0 <= em <= 59):
                raise ValueError
            end_minutes = eh * 60 + em
    except (ValueError, AttributeError):
        raise HTTPException(status_code=400, detail="Giờ phải theo định dạng HH:MM; giờ kết thúc có thể là 24:00")
    if start_minutes >= end_minutes:
        raise HTTPException(status_code=400, detail="Giờ bắt đầu phải nhỏ hơn giờ kết thúc")

    # Lấy trọn ngày được chọn theo giờ Việt Nam: 00:00 ngày chọn đến 00:00 ngày kế tiếp.
    start_vn = datetime.combine(selected_date, time.min, tzinfo=VN_TZ)
    end_vn = start_vn + timedelta(days=1)

    # Chuyển sang UTC vì InfluxDB lưu timestamp theo UTC.
    start_utc = start_vn.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    end_utc = end_vn.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

    safe_node_id = node_id.replace("\\\\", "\\\\\\\\").replace('"', '\\"')
    node_filter = f'|> filter(fn: (r) => r.node_id == "{safe_node_id}")' if node_id != "ALL" else ""

    flux_query = f'''
    from(bucket: "{INFLUX_BUCKET}")
      |> range(start: time(v: "{start_utc}"), stop: time(v: "{end_utc}"))
      |> filter(fn: (r) => r._measurement == "lab_environment")
      {node_filter}
      |> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value")
      |> sort(columns: ["_time"], desc: false)
    '''

    tables = query_api.query(flux_query, org=INFLUX_ORG)
    devices = load_json(DEVICES_FILE, {})
    records = []

    for table in tables:
        for row in table.records:
            nid = row.values.get("node_id", "unknown")
            dev_info = devices.get(nid, {})
            timestamp = row.get_time()
            local_timestamp = timestamp.astimezone(VN_TZ)
            minute_of_day = local_timestamp.hour * 60 + local_timestamp.minute
            if not (start_minutes <= minute_of_day < end_minutes):
                continue
            records.append({
                "time": local_timestamp.strftime("%H:%M:%S"),
                "full_time": timestamp.isoformat(),
                "node_id": nid,
                "device_name": dev_info.get("display_name", nid),
                "alert_status": row.values.get("alert_status", "NORMAL"),
                "temperature": round(float(row.values.get("temperature") or 0), 2),
                "humidity": round(float(row.values.get("humidity") or 0), 2),
                "co2_level": round(float(row.values.get("co2_level") or 0), 1),
                "edge_latency_ms": round(float(row.values.get("edge_latency_ms") or 0), 3)
            })
    return records


def query_recent_history(node_id: str = "ALL", minutes: int = 30):
    if not 1 <= minutes <= 1440:
        raise HTTPException(status_code=400, detail="minutes phải từ 1 đến 1440")
    safe_node_id = node_id.replace("\\", "\\\\").replace('"', '\\"')
    node_filter = f'|> filter(fn: (r) => r.node_id == "{safe_node_id}")' if node_id != "ALL" else ""
    flux_query = f"""
    from(bucket: "{INFLUX_BUCKET}")
      |> range(start: -{minutes}m)
      |> filter(fn: (r) => r._measurement == "lab_environment")
      {node_filter}
      |> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value")
      |> sort(columns: ["_time"], desc: false)
    """
    tables = query_api.query(flux_query, org=INFLUX_ORG)
    devices = load_json(DEVICES_FILE, {})
    records = []
    for table in tables:
        for row in table.records:
            nid = row.values.get("node_id", "unknown")
            timestamp = row.get_time()
            local_timestamp = timestamp.astimezone(VN_TZ)
            dev_info = devices.get(nid, {})
            records.append({
                "time": local_timestamp.strftime("%H:%M:%S"),
                "full_time": timestamp.isoformat(),
                "node_id": nid,
                "device_name": dev_info.get("display_name", nid),
                "alert_status": row.values.get("alert_status", "NORMAL"),
                "temperature": round(float(row.values.get("temperature") or 0), 2),
                "humidity": round(float(row.values.get("humidity") or 0), 2),
                "co2_level": round(float(row.values.get("co2_level") or 0), 1),
                "edge_latency_ms": round(float(row.values.get("edge_latency_ms") or 0), 3)
            })
    return records


@app.get("/", response_class=HTMLResponse)
def serve_dashboard():
    try:
        index_path = resolve_index_file()
        return HTMLResponse(content=index_path.read_text(encoding="utf-8"), status_code=200)
    except Exception as exc:
        return JSONResponse(status_code=500, content={"error": str(exc)})


@app.get("/api/config")
def get_config():
    return load_json(CONFIG_FILE, {"temp_max": 30.0, "hum_max": 75.0, "co2_max": 1000.0})


@app.post("/api/config")
def update_config(cfg: ThresholdConfig):
    data = cfg.model_dump() if hasattr(cfg, "model_dump") else cfg.dict()
    save_json(CONFIG_FILE, data)
    return {"status": "updated", "config": data}


@app.get("/api/devices")
def get_devices():
    return load_json(DEVICES_FILE, {})


@app.post("/api/devices")
def register_device(dev: DeviceRegister):
    devices = load_json(DEVICES_FILE, {})
    devices[dev.node_id.strip()] = {"display_name": dev.display_name.strip(), "location": dev.location.strip()}
    save_json(DEVICES_FILE, devices)
    return {"status": "registered", "devices": devices}


@app.delete("/api/devices/{node_id}")
def delete_device(node_id: str):
    devices = load_json(DEVICES_FILE, {})
    if node_id in devices:
        del devices[node_id]
        save_json(DEVICES_FILE, devices)
    return {"status": "deleted", "devices": devices}


@app.get("/api/history")
def get_history(mode: str = "date", date: date_type | None = None, node_id: str = "ALL",
                start_time: str = "00:00", end_time: str = "24:00", minutes: int = 30):
    if mode == "recent":
        return query_recent_history(node_id, minutes)
    selected_date = date or datetime.now(VN_TZ).date()
    return query_history(selected_date, node_id, start_time, end_time)


@app.get("/api/export-csv")
def export_csv(mode: str = "date", date: date_type | None = None, node_id: str = "ALL",
               start_time: str = "00:00", end_time: str = "24:00", minutes: int = 30):
    if mode == "recent":
        data = query_recent_history(node_id, minutes)
        file_label = f"last_{minutes}_minutes"
    else:
        selected_date = date or datetime.now(VN_TZ).date()
        data = query_history(selected_date, node_id, start_time, end_time)
        file_label = f"{selected_date.isoformat()}_{start_time.replace(':', '-')}-{end_time.replace(':', '-')}"
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=[
        "full_time", "node_id", "device_name", "temperature",
        "humidity", "co2_level", "edge_latency_ms", "alert_status"
    ])
    writer.writeheader()
    writer.writerows(data)
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="cloud_report_{node_id}_{file_label}.csv"'}
    )
