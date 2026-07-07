from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
import json
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).parent
SESSIONS_FILE = BASE_DIR / "sessions.json"
DASHBOARD_FILE = BASE_DIR / "dashboard.html"

latest_meter_values = {}
active_transactions = {}
charger_state = {
    "charger_id": None,
    "status": "Unknown",
    "last_heartbeat": None,
    "active_transaction_id": None,
    "latest_energy_kwh": 0,
    "latest_power_kw": 0
}

def load_sessions():
    try:
        with open(SESSIONS_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_sessions(sessions):
    with open(SESSIONS_FILE, "w") as file:
        json.dump(sessions, file, indent=4)

app = FastAPI()

@app.get("/")
def home():
    return {
        "message": "CSMS Server Running"
    }

@app.get("/dashboard")
def dashboard():
    return FileResponse(DASHBOARD_FILE)

@app.get("/sessions")
def get_sessions():
    return load_sessions()

@app.get("/charger-state")
def get_charger_state():
    return charger_state

# Metrics endpoint
@app.get("/metrics")
def get_metrics():
    sessions = load_sessions()

    total_sessions = len(sessions)
    total_energy_kwh = 0
    total_revenue = 0
    total_duration_seconds = 0

    for session in sessions:
        total_energy_kwh += session.get("energy_kwh", 0)
        total_revenue += session.get("total_cost", 0)
        total_duration_seconds += session.get("duration_seconds", 0)

    if total_sessions > 0:
        average_duration_seconds = total_duration_seconds / total_sessions
    else:
        average_duration_seconds = 0

    return {
        "total_sessions": total_sessions,
        "total_energy_kwh": round(total_energy_kwh, 2),
        "total_revenue": round(total_revenue, 2),
        "average_duration_seconds": round(average_duration_seconds, 2)
    }

# Boot endpoint
@app.post("/boot")
async def receive_boot_notification(request: Request):
    data = await request.json()

    charger_state["charger_id"] = data.get("charger_id")
    charger_state["status"] = "Booted"

    print("\nReceived BootNotification:")
    print(data)

    return {
        "status": "Accepted",
        "interval": 30
    }

# Heartbeat endpoint
@app.post("/heartbeat")
async def receive_heartbeat(request: Request):
    data = await request.json()
    current_time = datetime.now(timezone.utc).isoformat()

    charger_state["charger_id"] = data.get("charger_id")
    charger_state["last_heartbeat"] = current_time

    print("\nReceived Heartbeat:")
    print(data)

    return {
        "current_time": current_time
    }

# Status endpoint
@app.post("/status")
async def receive_status_notification(request: Request):
    data = await request.json()

    charger_state["charger_id"] = data.get("charger_id")
    charger_state["status"] = data.get("status", "Unknown")

    print("\nReceived StatusNotification:")
    print(data)

    return {
        "Status": "Received"
    }

# Transaction endpoint
@app.post("/transaction")
async def receive_transaction_notification(request: Request):
    data = await request.json()

    transaction_id = data["transaction_id"]

    if data["event_type"] == "Started":
        active_transactions[transaction_id] = {
            "charger_id": data["charger_id"],
            "started_at": datetime.now()
        }
        charger_state["charger_id"] = data["charger_id"]
        charger_state["active_transaction_id"] = transaction_id
    elif data["event_type"] == "Ended":
        sessions = load_sessions()

        ended_at = datetime.now()
        started_at = active_transactions.get(transaction_id, {}).get("started_at")

        if started_at:
            duration_seconds = (ended_at - started_at).total_seconds()
        else:
            duration_seconds = 0
        
        price_per_kwh = 0.36
        energy_kwh = latest_meter_values.get(transaction_id, 0)
        total_cost = energy_kwh * price_per_kwh

        session = {
            "charger_id": data["charger_id"],
            "transaction_id": transaction_id,
            "energy_kwh": energy_kwh,
            "price_per_kwh": price_per_kwh,
            "total_cost": round(total_cost, 2),
            "duration_seconds": round(duration_seconds, 2),
            "completed_at": ended_at.isoformat()
        }

        sessions.append(session)
        save_sessions(sessions)

        if transaction_id in active_transactions:
            del active_transactions[transaction_id]

        charger_state["active_transaction_id"] = None

    print("\nReceived TransactionNotification:")
    print(data)

    return {
        "Transaction": "Received"
    }
# Meter-value endpoint
@app.post("/meter-values")
async def receive_meter_values(request: Request):
    data = await request.json()

    latest_meter_values[data["transaction_id"]] = data["energy_kwh"]
    charger_state["charger_id"] = data.get("charger_id")
    charger_state["active_transaction_id"] = data.get("transaction_id")
    charger_state["latest_energy_kwh"] = data.get("energy_kwh", 0)
    charger_state["latest_power_kw"] = data.get("power_kw", 0)

    print("\nReceived MeterValues:")
    print(data)

    return {
        "status": "Received"
    }
