# 🚚 Automotive Learning Platform

An **interactive web-based learning platform** designed for fresher automotive engineers to understand vehicle communication protocols, ECU simulation, and diagnostic services through hands-on experimentation.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-green.svg)
![React](https://img.shields.io/badge/react-18+-blue.svg)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Communication Protocols](#communication-protocols)
- [Getting Started](#getting-started)
- [Usage Guide](#usage-guide)
- [Project Structure](#project-structure)
- [API Reference](#api-reference)
- [Learning Resources](#learning-resources)
- [Contributing](#contributing)

---

## 🎯 Overview

This platform simulates a complete vehicle electronic system, allowing engineers to:

- **Visualize** real-time CAN, LIN, and Ethernet/DoIP communication
- **Interact** with virtual stalk controls (turn signals, wipers, lights)
- **Observe** ECU behavior and signal processing
- **Learn** UDS diagnostic protocols (ISO 14229)
- **Understand** bit-level frame structures

Perfect for automotive software engineers, embedded systems developers, and anyone wanting to understand how modern vehicles communicate internally.

---

## ✨ Features

### 🔌 Communication Protocols

| Protocol | Implementation | Use Case |
|----------|---------------|----------|
| **CAN Bus** | 500 kbps, 11/29-bit IDs | Primary ECU communication |
| **LIN Bus** | 19.2 kbps, 6-bit IDs | Sensor/actuator networks |
| **Ethernet/DoIP** | 100 Mbps | Diagnostics over IP |

### 🖥️ ECU Simulation

| ECU | Address | Functions |
|-----|---------|-----------|
| **Engine ECU** | 0x10 | RPM, speed, temperature, throttle, engine start/stop |
| **Body Control Module** | 0x20 | Lights, turn signals, wipers, doors, horn |
| **Gateway ECU** | 0x01 | Message routing between buses, bus load monitoring |

### 🎮 Interactive Controls

- **Turn Signal Stalk** - Left, Right, Hazard with realistic 0.5s blink timing
- **Light Switch** - Off, Parking, Low Beam, High Beam
- **Wiper Stalk** - Off, Intermittent, Low, High speed with position tracking
- **Horn** - Press and hold functionality
- **Speed Control** - Adjustable vehicle speed slider

### 📊 Visualization

- **CANoe-Style Message Console** - Real-time trace with filtering
- **Bit-Level Frame View** - SOF, Arbitration, Control, Data, CRC, EOF breakdown
- **Network Topology Diagram** - Interactive ECU/bus relationship view
- **Animated Truck** - Visual feedback for lights, wipers, speed

### 🔧 UDS Diagnostics (ISO 14229)

| Service | SID | Description |
|---------|-----|-------------|
| Diagnostic Session Control | 0x10 | Switch between Default/Programming/Extended sessions |
| ECU Reset | 0x11 | Hard reset, Key Off/On, Soft reset |
| Security Access | 0x27 | Seed/Key authentication for protected functions |
| Read Data By Identifier | 0x22 | Read VIN, SW version, manufacturer info |
| Write Data By Identifier | 0x2E | Write configuration data |
| Request Download | 0x34 | Initiate software download |
| Transfer Data | 0x36 | Transfer software blocks |
| Request Transfer Exit | 0x37 | Complete download sequence |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     React Frontend                           │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────────────────┐│
│  │ Stalk   │ │  Truck  │ │   UDS   │ │   Message Console   ││
│  │ Panel   │ │Animation│ │  Panel  │ │   (CAN/LIN/DoIP)    ││
│  └────┬────┘ └────┬────┘ └────┬────┘ └──────────┬──────────┘│
│       │           │           │                  │           │
│       └───────────┴───────────┴──────────────────┘           │
│                           │                                   │
│                    WebSocket (Real-time)                      │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────┐
│                   Python FastAPI Backend                     │
│  ┌─────────────────────────────────────────────────────────┐│
│  │                   Simulation Engine                      ││
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐              ││
│  │  │Engine ECU│  │   BCM    │  │ Gateway  │              ││
│  │  │  0x10    │  │   0x20   │  │   0x01   │              ││
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘              ││
│  │       │             │             │                     ││
│  │  ┌────┴─────────────┴─────────────┴────┐               ││
│  │  │            CAN Bus (500 kbps)        │               ││
│  │  └─────────────────┬───────────────────┘               ││
│  │                    │                                    ││
│  │  ┌─────────────────┴───────────────────┐               ││
│  │  │         LIN Bus (19.2 kbps)          │               ││
│  │  │   Rain Sensor │ Light Sensor         │               ││
│  │  └─────────────────────────────────────┘               ││
│  └─────────────────────────────────────────────────────────┘│
│  ┌─────────────────────────────────────────────────────────┐│
│  │                    UDS Handler                           ││
│  │         ISO 14229 Diagnostic Services                    ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

---

## 🔬 Communication Protocols

### CAN Bus Implementation

The Controller Area Network (CAN) simulation includes:

**Message Structure:**
```
┌─────┬─────────────┬─────────┬──────────┬─────┬─────┬─────┐
│ SOF │ Arbitration │ Control │   Data   │ CRC │ ACK │ EOF │
│ 1b  │   12/32b    │   6b    │  0-64b   │ 16b │ 2b  │ 7b  │
└─────┴─────────────┴─────────┴──────────┴─────┴─────┴─────┘
```

**Implemented Message IDs:**

| ID Range | Category | Example Messages |
|----------|----------|------------------|
| 0x100-0x1FF | Engine ECU | Engine status (0x100), RPM (0x101), Speed (0x103) |
| 0x200-0x2FF | Body Control | Lighting (0x200), Turn signals (0x201), Wipers (0x202) |
| 0x300-0x3FF | Gateway | Gateway status (0x300) |
| 0x7DF/0x7E8 | Diagnostics | OBD-II request/response |

**Bit-Level Visualization:**
- Start of Frame (SOF) - 1 dominant bit
- Arbitration Field - 11-bit ID + RTR + IDE (standard) or 29-bit (extended)
- Control Field - Reserved bit + 4-bit DLC
- Data Field - 0-8 bytes payload
- CRC Field - 15-bit CRC + delimiter
- ACK Field - Acknowledgement slot + delimiter
- End of Frame - 7 recessive bits

### LIN Bus Implementation

Local Interconnect Network for low-cost sensor/actuator networks:

**Frame Structure:**
```
┌────────────┬───────────┬─────┬──────────┬──────────┐
│ Sync Break │ Sync Field│ PID │   Data   │ Checksum │
│   13+ bits │   0x55    │ 8b  │  1-8 B   │    8b    │
└────────────┴───────────┴─────┴──────────┴──────────┘
```

**Implemented Frame IDs:**

| ID | Sensor/Actuator | Data |
|----|-----------------|------|
| 0x20 | Rain Sensor | Intensity level |
| 0x21 | Light Sensor | Ambient light level |

**Protected Identifier (PID) Calculation:**
- P0 = ID0 ⊕ ID1 ⊕ ID2 ⊕ ID4
- P1 = ¬(ID1 ⊕ ID3 ⊕ ID4 ⊕ ID5)
- PID = ID[5:0] + P0 + P1

### Ethernet/DoIP Implementation

Diagnostics over IP for high-speed communication:

**Payload Types:**
| Type | Code | Description |
|------|------|-------------|
| Vehicle Identification Request | 0x0001 | Request vehicle info |
| Diagnostic Message | 0x8001 | UDS over IP |
| Diagnostic Message ACK | 0x8002 | Positive acknowledgement |

---

## 🚀 Getting Started

### Prerequisites

- **Python** 3.9 or higher
- **Node.js** 18 or higher
- **npm** or **yarn**

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the server
python main.py
```

The backend runs on **http://localhost:8080**

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend runs on **http://localhost:5173**

### Quick Start

1. Start the backend server first
2. Start the frontend development server
3. Open http://localhost:5173 in your browser
4. Click "Start Engine" to begin the simulation
5. Use the stalk controls to interact with the vehicle
6. Observe CAN/LIN messages in the message console

---

## 📖 Usage Guide

### Dashboard View

1. **Start Engine** - Click to activate ECU communication
2. **Turn Signals** - Select Left/Off/Right or toggle Hazard
3. **Light Switch** - Choose Off/Parking/Low/High beam
4. **Wiper Control** - Select Off/Intermittent/Low/High speed
5. **Speed Slider** - Adjust vehicle speed (affects animations)

### Message Console

- **Filter Buttons** - Toggle CAN/LIN/DoIP message visibility
- **Pause/Play** - Freeze or resume message scrolling
- **Click Message** - View bit-level frame breakdown

### UDS Diagnostics

1. Navigate to the **UDS** tab
2. Click a service button (e.g., Session Control)
3. Select a sub-function (e.g., Extended Session)
4. Observe the response in the console
5. Follow the Software Download sequence for a complete flow

### Network Topology

- View the relationship between ECUs and buses
- Animated data flow indicators show active communication
- Color-coded buses (Blue=CAN, Green=LIN, Purple=Ethernet)

---

## 📁 Project Structure

```
Automotive/
├── README.md
├── backend/
│   ├── main.py                      # FastAPI server, WebSocket, REST API
│   ├── requirements.txt             # Python dependencies
│   ├── simulation/
│   │   ├── can_bus.py               # CAN protocol, message framing
│   │   ├── lin_bus.py               # LIN protocol, PID calculation
│   │   ├── ethernet_layer.py        # DoIP implementation
│   │   └── ecu_simulator.py         # ECU classes (Engine, BCM, Gateway)
│   ├── uds/
│   │   └── uds_handler.py           # UDS services implementation
│   └── inputs/
│       ├── stalk_modules.py         # Turn signal, wiper, light stalks
│       ├── sensors.py               # Speed, temperature, fuel sensors
│       └── actuators.py             # Headlights, wipers, horn
│
└── frontend/
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.jsx                  # Main application, WebSocket
        ├── index.css                # Dark theme styling
        └── components/
            ├── StalkPanel.jsx       # Control inputs
            ├── ECUPanel.jsx         # Gauges, ECU status
            ├── MessageConsole.jsx   # CANoe-style trace
            ├── TruckAnimation.jsx   # SVG truck visualization
            ├── UDSPanel.jsx         # Diagnostic interface
            └── NetworkTopology.jsx  # Bus topology diagram
```

---

## 🔌 API Reference

### REST Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/state` | Full simulation state |
| GET | `/api/ecus` | ECU states |
| GET | `/api/messages` | Recent bus messages |
| POST | `/api/stalk` | Control stalk inputs |
| POST | `/api/vehicle` | Vehicle commands |
| POST | `/api/uds/request` | Send UDS request |
| GET | `/api/uds/state` | UDS handler state |

### WebSocket

Connect to `/ws` for real-time communication.

**Message Types (Client → Server):**
```json
{ "type": "stalk_control", "data": { "control": "turn_signal", "value": 1 } }
{ "type": "vehicle_command", "data": { "command": "start_engine" } }
{ "type": "uds_request", "data": { "service": "read_did", "data": [0xF1, 0x90] } }
```

**Message Types (Server → Client):**
```json
{ "type": "state_update", "data": { ... } }
{ "type": "messages", "data": [ ... ] }
{ "type": "uds_response", "data": { ... } }
```

---

## 📚 Learning Resources

### Understanding CAN Bus
1. Start the engine and observe CAN messages (0x100, 0x200, 0x202)
2. Click on a message to see the bit-level breakdown
3. Toggle turn signals and watch message ID 0x201 change

### Understanding LIN Bus
1. LIN messages appear every 500ms (0x20, 0x21)
2. Note the simpler frame structure vs CAN
3. Observe the PID calculation with parity bits

### Understanding UDS
1. Start with Session Control (0x10) → Extended Session
2. Try Read DID (0x22) to read the VIN
3. Follow the complete Software Download sequence
4. Positive responses = SID + 0x40, Negative = 0x7F + SID + NRC

---

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- [ ] Add more ECU types (ADAS, Infotainment)
- [ ] Implement CAN FD (Flexible Data-rate)
- [ ] Add XCP/CCP calibration protocol
- [ ] Create guided tutorials with progress tracking
- [ ] Add DBC file import for signal definitions
- [ ] Implement SOME/IP for service-oriented communication

---

## 📄 License

MIT License - Built for educational purposes.

---

## 👨‍💻 Author

Built as a learning tool for automotive software engineers.

---

**Happy Learning! 🚗💨**
