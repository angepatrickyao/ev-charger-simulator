from fastapi import FastAPI, Request
import json
from datetime import datetime

SESSIONS_FILE = "sessions.json"
latest_meter_values = {}
active_transactions = {}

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

@app.get("/sessions")
def get_sessions():
    return load_sessions()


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

    print("\nReceived Heartbeat:")
    print(data)

    return {
        "current_time": "2026-05-20T15:30:00Z"
    }

# Status endpoint
@app.post("/status")
async def receive_status_notification(request: Request):
    data = await request.json()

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

    print("\nReceived MeterValues:")
    print(data)

    return {
        "status": "Received"
    }