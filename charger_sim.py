import requests
import time

def create_boot_notification(charger_id):
    message = {
        "message_type": "BootNotification",
        "charger_id": charger_id,
        "model": "PythonSim-L2",
        "vendor": "AngeEV"
    }

    return message

def create_heartbeat(charger_id):
    return {
        "message_type": "Heartbeat",
        "charger_id": charger_id
    }

def create_status_notification(charger_id, status):
    return {
        "message_type": "StatusNotification",
        "charger_id": charger_id,
        "connector_id": 1,
        "status": status
    }

def create_transaction_event(charger_id, transaction_id, event_type):
    return {
        "message_type": "TransactionEvent",
        "charger_id": charger_id,
        "connector_id": 1,
        "transaction_id": transaction_id,
        "event_type": event_type
    }

def create_meter_values(charger_id, transaction_id, energy_kwh, power_kw):
    return {
        "message_type": "MeterValues",
        "charger_id": charger_id,
        "connector_id": 1,
        "transaction_id": transaction_id,
        "energy_kwh": energy_kwh,
        "power_kw": power_kw
    }

def send_status(charger_id, status):
    status_message = create_status_notification(charger_id, status)

    response = requests.post(
        "http://127.0.0.1:8000/status",
        json=status_message
    )

    print(f"{status} response:")
    print(response.json())

def send_transaction_event(charger_id, transaction_id, event_type):
    transaction_message = create_transaction_event(charger_id, transaction_id, event_type)

    response = requests.post(
        "http://127.0.0.1:8000/transaction",
        json=transaction_message
    )

    print(f"Transaction {event_type} response:")
    print(response.json())

def send_meter_values(charger_id, transaction_id, energy_kwh, power_kw):
    meter_values_message = create_meter_values(
        charger_id,
        transaction_id,
        energy_kwh,
        power_kw
    )
    
    response = requests.post(
        "http://127.0.0.1:8000/meter-values",
        json=meter_values_message
    )

    print("MeterValues response:")
    print(response.json())


charger_id = "CHARGER_001"

# BootMessage
boot_message = create_boot_notification(charger_id)

response = requests.post(
    "http://127.0.0.1:8000/boot", 
    json=boot_message
)

print("Server response:")
print(response.json())


# HeartbeatMessage
heartbeat_message = create_heartbeat(charger_id)

heartbeat_response = requests.post(
    "http://127.0.0.1:8000/heartbeat",
    json=heartbeat_message
)

print("Heartbeat response:")
print(heartbeat_response.json())


# StatusMessage
status_message = create_status_notification(charger_id, "Available")

status_response = requests.post(
    "http://127.0.0.1:8000/status",
    json=status_message
)

print("Status response:")
print(status_response.json())

#TransactionMessage
transaction_id = "TXN_1001"

send_status(charger_id, "Preparing")
time.sleep(2)

send_transaction_event(charger_id, transaction_id, "Started")
send_status(charger_id, "Charging")

power_kw = 7.2
energy_kwh = 0.0

for _ in range(5):
    energy_kwh += 0.4
    send_meter_values(charger_id, transaction_id, round(energy_kwh, 2), power_kw)
    time.sleep(2)

send_status(charger_id, "Finishing")
send_transaction_event(charger_id, transaction_id, "Ended")
time.sleep(2)

send_status(charger_id, "Available")