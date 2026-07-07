# EV Charger Simulator and CSMS Dashboard

This project is a beginner-friendly EV charger simulator with a small FastAPI
CSMS server and browser dashboard.

## What it does

- Receives BootNotification messages
- Receives Heartbeat messages
- Tracks charger status
- Starts and ends simulated charging transactions
- Receives MeterValues
- Calculates charging session cost
- Saves completed sessions in `sessions.json`
- Shows metrics and session history at `/dashboard`

## Install

```bash
cd Projects/ev_charger_simulator
source venv/bin/activate
pip install -r requirements.txt
```

## Run the CSMS server

```bash
cd Projects/ev_charger_simulator
source venv/bin/activate
uvicorn csms_server:app --reload
```

Open the dashboard:

```text
http://127.0.0.1:8000/dashboard
```

## Run the charger simulator

Open a second terminal:

```bash
cd Projects/ev_charger_simulator
source venv/bin/activate
python charger_sim.py
```

If port `8000` is busy and you run the server on another port, point the
simulator at that server:

```bash
SERVER_URL=http://127.0.0.1:8010 python charger_sim.py
```

## Useful API URLs

```text
http://127.0.0.1:8000/
http://127.0.0.1:8000/docs
http://127.0.0.1:8000/charger-state
http://127.0.0.1:8000/metrics
http://127.0.0.1:8000/sessions
```
