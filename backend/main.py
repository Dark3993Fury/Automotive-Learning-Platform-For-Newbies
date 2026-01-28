"""
Automotive Learning Platform - Backend Server

FastAPI server with WebSocket support for real-time communication
with the frontend simulation interface.
"""
import asyncio
import json
import time
from typing import Dict, List, Set
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import simulation modules
from simulation.can_bus import CANBus, CANMessage, CANMessageIDs
from simulation.lin_bus import LINBus, LINFrame
from simulation.ethernet_layer import EthernetLayer, DoIPMessage, DoIPPayloadType, LogicalAddresses
from simulation.ecu_simulator import EngineECU, BodyControlModule, GatewayECU
from inputs.stalk_modules import StalkController, TurnSignalPosition, WiperPosition, LightPosition
from inputs.sensors import SpeedSensor, TemperatureSensor, FuelSensor
from inputs.actuators import Headlights, TailLights, WiperMotor, Horn
from uds.uds_handler import UDSHandler, UDSService


# ==================== Models ====================

class StalkInput(BaseModel):
    """Input for stalk controls"""
    control: str  # "turn_signal", "wiper", "light", "hazard"
    value: int | str | bool


class UDSRequest(BaseModel):
    """UDS request from frontend"""
    service: str
    data: List[int] = []


class SensorUpdate(BaseModel):
    """Sensor value update"""
    sensor: str
    value: float


class VehicleCommand(BaseModel):
    """Vehicle command (engine, speed, etc.)"""
    command: str
    value: float | bool | str = None


# ==================== Simulation State ====================

class SimulationState:
    """Global simulation state"""
    
    def __init__(self):
        # Communication buses
        self.can_bus = CANBus("CAN1", 500000)
        self.lin_bus = LINBus("LIN1", 19200)
        self.ethernet = EthernetLayer("ETH1")
        
        # ECUs
        self.engine_ecu = EngineECU(self.can_bus)
        self.bcm = BodyControlModule(self.can_bus)
        self.gateway = GatewayECU(self.can_bus, self.lin_bus, self.ethernet)
        
        # Input controllers
        self.stalk_controller = StalkController()
        
        # Sensors
        self.speed_sensor = SpeedSensor()
        self.temp_sensor = TemperatureSensor("Engine Coolant")
        self.fuel_sensor = FuelSensor(80)
        
        # Actuators
        self.headlights = Headlights()
        self.tail_lights = TailLights()
        self.wiper_motor = WiperMotor()
        self.horn = Horn()
        
        # UDS handler
        self.uds_handler = UDSHandler()
        
        # Start ECUs
        self.engine_ecu.start()
        self.bcm.start()
        self.gateway.start()
        
        # Message log for console
        self.message_log: List[dict] = []
        self._max_log_size = 500
        
        # Register callbacks
        self._setup_callbacks()
        
    def _setup_callbacks(self):
        """Setup message logging callbacks"""
        def log_can(msg: CANMessage):
            entry = {
                "type": "CAN",
                "channel": msg.channel,
                **msg.to_dict()
            }
            self.message_log.append(entry)
            if len(self.message_log) > self._max_log_size:
                self.message_log = self.message_log[-self._max_log_size//2:]
                
        def log_lin(frame: LINFrame):
            entry = {
                "type": "LIN",
                "channel": frame.channel,
                **frame.to_dict()
            }
            self.message_log.append(entry)
            if len(self.message_log) > self._max_log_size:
                self.message_log = self.message_log[-self._max_log_size//2:]
                
        def log_doip(msg: DoIPMessage):
            entry = {
                "type": "DoIP",
                **msg.to_dict()
            }
            self.message_log.append(entry)
            if len(self.message_log) > self._max_log_size:
                self.message_log = self.message_log[-self._max_log_size//2:]
        
        self.can_bus.subscribe_all(log_can)
        self.lin_bus.subscribe_all(log_lin)
        self.ethernet.subscribe_all(log_doip)
        
    def get_full_state(self) -> dict:
        """Get complete simulation state for frontend"""
        # Update blinker state
        blinker_on = self.bcm.update_blinker()
        
        return {
            "timestamp": time.time(),
            "ecus": {
                "engine": self.engine_ecu.to_dict(),
                "bcm": self.bcm.to_dict(),
                "gateway": self.gateway.to_dict()
            },
            "stalks": self.stalk_controller.to_dict(),
            "sensors": {
                "speed": self.speed_sensor.to_dict(),
                "temperature": self.temp_sensor.to_dict(),
                "fuel": self.fuel_sensor.to_dict()
            },
            "actuators": {
                "headlights": self.headlights.to_dict(),
                "tail_lights": self.tail_lights.to_dict(),
                "wiper_motor": self.wiper_motor.to_dict(),
                "horn": self.horn.to_dict()
            },
            "uds": self.uds_handler.get_state(),
            "animation": {
                "blinker_on": blinker_on,
                "left_turn": self.bcm.signals["left_turn"].value,
                "right_turn": self.bcm.signals["right_turn"].value,
                "hazard": self.bcm.signals["hazard"].value,
                "headlights": self.bcm.signals["headlights"].value,
                "wiper_position": self.wiper_motor.position,
                "speed": self.speed_sensor.current_value,
                "engine_running": self.engine_ecu.signals["engine_running"].value
            }
        }


# ==================== WebSocket Manager ====================

class ConnectionManager:
    """Manage WebSocket connections"""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        
    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
        
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        dead_connections = set()
        # Copy to avoid "set changed size during iteration" error
        connections = list(self.active_connections)
        for connection in connections:
            try:
                await connection.send_json(message)
            except:
                dead_connections.add(connection)
        
        # Clean up dead connections
        self.active_connections -= dead_connections
        
    async def send_personal(self, websocket: WebSocket, message: dict):
        """Send message to specific client"""
        try:
            await websocket.send_json(message)
        except:
            pass


# ==================== Application Setup ====================

# Global state
simulation = SimulationState()
manager = ConnectionManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Start background tasks
    broadcast_task = asyncio.create_task(broadcast_state_loop())
    yield
    # Cleanup
    broadcast_task.cancel()


app = FastAPI(
    title="Automotive Learning Platform",
    description="Interactive learning platform for automotive protocols (CAN, LIN, Ethernet, UDS)",
    version="1.0.0",
    lifespan=lifespan
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def broadcast_state_loop():
    """Periodically broadcast state to all clients"""
    tick_count = 0
    while True:
        try:
            # Generate periodic CAN messages if engine is running
            if simulation.engine_ecu.signals["engine_running"].value:
                tick_count += 1
                
                # Broadcast engine status every 100ms
                simulation.engine_ecu._broadcast_status()
                
                # Broadcast lighting status every 200ms
                if tick_count % 2 == 0:
                    simulation.bcm._broadcast_lighting_status()
                
                # Broadcast wiper status every 300ms
                if tick_count % 3 == 0:
                    simulation.bcm._broadcast_wiper_status()
                    simulation.wiper_motor.update()
                
                # Generate LIN messages every 500ms
                if tick_count % 5 == 0:
                    # Rain sensor on LIN
                    from simulation.lin_bus import LINFrame
                    rain_frame = LINFrame(
                        id=0x20,
                        data=bytes([int(simulation.speed_sensor.current_value / 2), 0x00])
                    )
                    simulation.lin_bus.send(rain_frame)
                    
                    # Interior light sensor on LIN
                    light_frame = LINFrame(
                        id=0x21,
                        data=bytes([0x80 if simulation.bcm.signals["headlights"].value != "off" else 0x00])
                    )
                    simulation.lin_bus.send(light_frame)
            
            state = simulation.get_full_state()
            # Include recent messages in the state
            state["messages"] = simulation.message_log[-100:]
            
            await manager.broadcast({
                "type": "state_update",
                "data": state
            })
            await asyncio.sleep(0.1)  # 10 Hz update rate
        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"Broadcast error: {e}")
            await asyncio.sleep(1)


# ==================== REST Endpoints ====================

@app.get("/")
async def root():
    """API root"""
    return {
        "name": "Automotive Learning Platform API",
        "version": "1.0.0",
        "endpoints": {
            "state": "/api/state",
            "ecus": "/api/ecus",
            "messages": "/api/messages",
            "uds": "/api/uds/state",
            "websocket": "/ws"
        }
    }


@app.get("/api/state")
async def get_state():
    """Get full simulation state"""
    return simulation.get_full_state()


@app.get("/api/ecus")
async def get_ecus():
    """Get ECU states"""
    return {
        "engine": simulation.engine_ecu.to_dict(),
        "bcm": simulation.bcm.to_dict(),
        "gateway": simulation.gateway.to_dict()
    }


@app.get("/api/messages")
async def get_messages(limit: int = 100):
    """Get recent bus messages"""
    return {
        "messages": simulation.message_log[-limit:],
        "total": len(simulation.message_log)
    }


@app.post("/api/stalk")
async def control_stalk(input: StalkInput):
    """Control stalk inputs"""
    try:
        if input.control == "turn_signal":
            position = TurnSignalPosition(int(input.value))
            simulation.stalk_controller.turn_signal.set_position(position)
            simulation.bcm.set_turn_signal(int(input.value))
            
        elif input.control == "wiper":
            position = WiperPosition(int(input.value))
            simulation.stalk_controller.wiper.set_position(position)
            simulation.bcm.set_wiper_mode(int(input.value))
            # Map wiper position to WiperMotor.Speed enum
            wiper_speeds = {
                0: simulation.wiper_motor.Speed.OFF,
                1: simulation.wiper_motor.Speed.INTERMITTENT,
                2: simulation.wiper_motor.Speed.INTERMITTENT,
                3: simulation.wiper_motor.Speed.INTERMITTENT,
                4: simulation.wiper_motor.Speed.LOW,
                5: simulation.wiper_motor.Speed.HIGH
            }
            simulation.wiper_motor.set_speed(wiper_speeds.get(int(input.value), simulation.wiper_motor.Speed.OFF))
            
        elif input.control == "light":
            position = LightPosition(int(input.value))
            simulation.stalk_controller.light.set_position(position)
            simulation.bcm.set_headlights(["off", "parking", "low", "high", "auto"][min(int(input.value), 4)])
            mode = simulation.headlights.Mode(["OFF", "PARKING", "LOW_BEAM", "HIGH_BEAM"][min(int(input.value), 3)])
            simulation.headlights.set_mode(mode)
            simulation.tail_lights.set_tail_lights(int(input.value) > 0)
            
        elif input.control == "hazard":
            simulation.stalk_controller.toggle_hazard()
            simulation.bcm.set_turn_signal(3 if simulation.stalk_controller.hazard_active else 0)
            
        elif input.control == "horn":
            if input.value:
                simulation.horn.honk()
                simulation.bcm.toggle_horn(True)
            else:
                simulation.horn.release()
                simulation.bcm.toggle_horn(False)
        
        return {"status": "ok", "state": simulation.stalk_controller.to_dict()}
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/vehicle")
async def vehicle_command(cmd: VehicleCommand):
    """Vehicle control commands"""
    try:
        if cmd.command == "start_engine":
            simulation.engine_ecu.start_engine()
            simulation.temp_sensor.set_target(90)  # Normal operating temp
            
        elif cmd.command == "stop_engine":
            simulation.engine_ecu.stop_engine()
            simulation.temp_sensor.set_target(20)  # Ambient
            
        elif cmd.command == "set_speed":
            simulation.speed_sensor.set_value(float(cmd.value))
            simulation.engine_ecu.set_speed(float(cmd.value))
            
        elif cmd.command == "set_throttle":
            throttle = float(cmd.value)
            simulation.engine_ecu.set_signal_value("throttle", throttle)
            
        elif cmd.command == "brake":
            simulation.tail_lights.set_brake_lights(bool(cmd.value))
            
        return {"status": "ok"}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/uds/request")
async def send_uds_request(request: UDSRequest):
    """Send UDS diagnostic request"""
    try:
        # Map service names to SIDs
        service_map = {
            "session_control": 0x10,
            "ecu_reset": 0x11,
            "security_access": 0x27,
            "read_did": 0x22,
            "write_did": 0x2E,
            "tester_present": 0x3E,
            "request_download": 0x34,
            "transfer_data": 0x36,
            "transfer_exit": 0x37
        }
        
        sid = service_map.get(request.service, int(request.service, 16) if request.service.startswith("0x") else None)
        
        if sid is None:
            raise HTTPException(status_code=400, detail=f"Unknown service: {request.service}")
        
        raw_data = bytes([sid] + request.data)
        response = simulation.uds_handler.handle_request(raw_data)
        
        # Also send via DoIP
        simulation.ethernet.send_diagnostic(
            LogicalAddresses.TESTER,
            LogicalAddresses.ENGINE_ECU,
            raw_data
        )
        
        return {
            "request": raw_data.hex().upper(),
            "response": response.to_dict()
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/uds/state")
async def get_uds_state():
    """Get UDS handler state"""
    return simulation.uds_handler.get_state()


@app.get("/api/uds/log")
async def get_uds_log(limit: int = 50):
    """Get UDS service log"""
    return simulation.uds_handler.get_service_log(limit)


@app.post("/api/can/send")
async def send_can_message(msg_id: int, data: List[int]):
    """Manually send a CAN message"""
    try:
        msg = CANMessage(id=msg_id, data=bytes(data))
        simulation.can_bus.send(msg)
        return {"status": "ok", "message": msg.to_dict()}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ==================== WebSocket Endpoint ====================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket for real-time bidirectional communication"""
    await manager.connect(websocket)
    
    # Send initial state
    await manager.send_personal(websocket, {
        "type": "initial_state",
        "data": simulation.get_full_state()
    })
    
    try:
        while True:
            data = await websocket.receive_json()
            
            # Handle different message types
            msg_type = data.get("type")
            payload = data.get("data", {})
            
            if msg_type == "stalk_control":
                # Handle stalk input
                input = StalkInput(**payload)
                await control_stalk(input)
                
            elif msg_type == "vehicle_command":
                cmd = VehicleCommand(**payload)
                await vehicle_command(cmd)
                
            elif msg_type == "uds_request":
                req = UDSRequest(**payload)
                result = await send_uds_request(req)
                await manager.send_personal(websocket, {
                    "type": "uds_response",
                    "data": result
                })
                
            elif msg_type == "get_messages":
                limit = payload.get("limit", 100)
                await manager.send_personal(websocket, {
                    "type": "messages",
                    "data": simulation.message_log[-limit:]
                })
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket)


# ==================== Main ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
