# 📘 Distributed Vision-Control System (Face-Locked Servo)

A **modular, distributed system** that performs **real-time face detection** and **servo control**, with live updates on a web dashboard.  
Designed for **multi-team environments** with isolated MQTT topics, allowing multiple setups to operate on the same broker without interference.

---

## 🔧 System Architecture


[ PC - Vision Node ]
|
| MQTT (vision/<team_id>/movement)
v
[ PC - Backend (WebSocket relay) ]
|
| WebSocket (ws://localhost:9010)
v
[ Browser Dashboard ]

[ ESP8266 Edge Controller ]
|
| MQTT (vision/<team_id>/movement)
v
[ Servo Motor ]


**Golden Rule:**  
> Vision computes, devices communicate via MQTT, browsers receive updates via WebSocket, and the backend relays messages in real-time.

---

## 📂 Repository Structure


distributed-vision-control/
│
├── vision-node/
│ └── vision_node.py # PC face detection & MQTT publisher
│
├── backend/
│ └── backend.py # MQTT → WebSocket relay
│
├── esp8266/
│ └── main.py # MicroPython servo controller
│
├── dashboard/
│ └── index.html # WebSocket dashboard
│
└── README.md


---

## ⚙️ Setup Instructions (Local-Only Mode)

### 1️⃣ Install Dependencies

**Python (PC Vision Node + Backend)**

```bash
pip install opencv-python paho-mqtt websockets asyncio

ESP8266

Flash MicroPython using Thonny
 or ampy.

Mosquitto MQTT Broker

Windows: Download Mosquitto and run mosquitto.exe -v in a terminal.

Linux:

sudo apt update
sudo apt install mosquitto mosquitto-clients
sudo systemctl start mosquitto
2️⃣ Configure MQTT Topics

Each team must use a unique team ID:

TEAM_ID = "team01"
MQTT_TOPIC = f"vision/{TEAM_ID}/movement"

Vision Node: Publishes movement messages.

ESP8266: Subscribes and moves servo.

Backend: Subscribes and pushes updates to dashboard.

⚠️ Do not use wildcard topics or other teams’ topics.

3️⃣ Run the System Locally

Start MQTT broker

mosquitto -v        # Windows
sudo systemctl start mosquitto   # Linux

Start Backend WebSocket relay

cd backend
python backend.py

Run Vision Node

cd vision-node
python vision_node.py

Open Dashboard
Open dashboard/index.html in a browser. Ensure WebSocket URL matches backend:

const ws = new WebSocket("ws://localhost:9010");

Flash and Run ESP8266

Update broker IP to your PC’s local IP.

Connect servo to GPIO5 (D1).

Run main.py in MicroPython.

4️⃣ Optional: Heartbeat Messages

Publish node status to:

vision/<team_id>/heartbeat

Example payload:

{
  "node": "pc",
  "status": "ONLINE",
  "timestamp": 1730000000
}
💡 Best Practices

Use dead-zone thresholds to prevent servo jitter.

Limit message rate to 10 Hz to avoid flooding.

Smooth servo movement with small increments (2–5°).

Always test locally before moving to mechanical closed-loop tracking.

📝 Dependencies

Python 3.10+

OpenCV (opencv-python)

Paho-MQTT (paho-mqtt)

Websockets (websockets)

MicroPython on ESP8266

Mosquitto MQTT Broker

🎯 Features

Real-time face tracking and servo control

Fully distributed architecture

Topic isolation for multi-team environments

Web dashboard with live updates

Local-only mode (no VPS required)

Ready for Phase 1: open-loop tracking

Ready for Phase 2: closed-loop servo-mounted camera tracking

🏁 Running Notes

PC camera detects face → publishes MQTT → ESP moves servo → Backend updates dashboard.

Phase 1: Camera fixed.

Phase 2: Camera mounted on servo for closed-loop tracking.

Avoid direct PC ↔ ESP or Dashboard ↔ MQTT connections.

🔗 References

Gabriel Baziramwabo – ResearchGate

BenaxMedia – YouTube Channel