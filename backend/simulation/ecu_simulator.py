"""
ECU Simulator
Simulates various Electronic Control Units found in vehicles.
"""
import time
import random
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
from .can_bus import CANBus, CANMessage, CANMessageIDs, create_can_message


class ECUState(Enum):
    """ECU operational states"""
    OFF = "off"
    INITIALIZING = "initializing"
    RUNNING = "running"
    SLEEP = "sleep"
    ERROR = "error"


@dataclass
class Signal:
    """Represents a signal within an ECU"""
    name: str
    value: Any
    unit: str = ""
    min_value: float = 0
    max_value: float = 100
    description: str = ""
    
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "value": self.value,
            "unit": self.unit,
            "min": self.min_value,
            "max": self.max_value,
            "description": self.description
        }


class ECU:
    """Base class for all ECU simulators"""
    
    def __init__(self, name: str, ecu_id: int, can_bus: CANBus = None):
        self.name = name
        self.ecu_id = ecu_id
        self.state = ECUState.OFF
        self.can_bus = can_bus
        self.signals: Dict[str, Signal] = {}
        self.message_handlers: Dict[int, Callable] = {}
        self.update_callbacks: List[Callable] = []
        self.last_update = time.time()
        
    def start(self):
        """Start the ECU"""
        self.state = ECUState.INITIALIZING
        time.sleep(0.1)  # Simulate boot time
        self.state = ECUState.RUNNING
        if self.can_bus:
            self._register_handlers()
            
    def stop(self):
        """Stop the ECU"""
        self.state = ECUState.OFF
        
    def _register_handlers(self):
        """Register CAN message handlers - override in subclasses"""
        pass
    
    def add_signal(self, signal: Signal):
        """Add a signal to the ECU"""
        self.signals[signal.name] = signal
        
    def get_signal(self, name: str) -> Optional[Signal]:
        """Get a signal by name"""
        return self.signals.get(name)
    
    def set_signal_value(self, name: str, value: Any):
        """Set a signal value"""
        if name in self.signals:
            self.signals[name].value = value
            self._notify_update(name, value)
            
    def _notify_update(self, signal_name: str, value: Any):
        """Notify callbacks of signal update"""
        for callback in self.update_callbacks:
            try:
                callback(self.name, signal_name, value)
            except Exception as e:
                print(f"Error in ECU update callback: {e}")
                
    def on_update(self, callback: Callable):
        """Register a callback for signal updates"""
        self.update_callbacks.append(callback)
        
    def send_can_message(self, msg_id: int, data: bytes):
        """Send a CAN message from this ECU"""
        if self.can_bus and self.state == ECUState.RUNNING:
            msg = CANMessage(id=msg_id, data=data)
            self.can_bus.send(msg)
            
    def to_dict(self) -> dict:
        """Convert ECU state to dictionary"""
        return {
            "name": self.name,
            "ecu_id": hex(self.ecu_id),
            "state": self.state.value,
            "signals": {name: sig.to_dict() for name, sig in self.signals.items()},
            "last_update": self.last_update
        }


class EngineECU(ECU):
    """
    Engine ECU Simulator
    Manages engine-related signals: RPM, speed, temperature, throttle
    """
    
    def __init__(self, can_bus: CANBus = None):
        super().__init__("Engine ECU", 0x10, can_bus)
        
        # Initialize engine signals
        self.add_signal(Signal("rpm", 0, "RPM", 0, 8000, "Engine speed in revolutions per minute"))
        self.add_signal(Signal("vehicle_speed", 0, "km/h", 0, 250, "Vehicle speed"))
        self.add_signal(Signal("engine_temp", 20, "°C", -40, 150, "Engine coolant temperature"))
        self.add_signal(Signal("throttle", 0, "%", 0, 100, "Throttle position"))
        self.add_signal(Signal("fuel_pressure", 0, "bar", 0, 10, "Fuel rail pressure"))
        self.add_signal(Signal("engine_running", False, "", 0, 1, "Engine running status"))
        
    def _register_handlers(self):
        """Register for throttle input messages"""
        if self.can_bus:
            self.can_bus.subscribe(CANMessageIDs.THROTTLE_POSITION, self._handle_throttle)
    
    def _handle_throttle(self, msg: CANMessage):
        """Handle throttle position input"""
        if len(msg.data) >= 1:
            throttle = msg.data[0] / 2.55  # Convert 0-255 to 0-100%
            self.set_signal_value("throttle", round(throttle, 1))
            self._update_rpm()
            
    def _update_rpm(self):
        """Update RPM based on throttle position"""
        throttle = self.signals["throttle"].value
        engine_running = self.signals["engine_running"].value
        
        if engine_running:
            # Simulate RPM response to throttle
            target_rpm = 800 + (throttle * 70)  # Idle 800, max ~7800
            current_rpm = self.signals["rpm"].value
            # Smooth transition
            new_rpm = current_rpm + (target_rpm - current_rpm) * 0.1
            self.set_signal_value("rpm", round(new_rpm))
        else:
            self.set_signal_value("rpm", 0)
            
    def start_engine(self):
        """Start the engine"""
        self.set_signal_value("engine_running", True)
        self.set_signal_value("rpm", 800)  # Idle RPM
        self._broadcast_status()
        
    def stop_engine(self):
        """Stop the engine"""
        self.set_signal_value("engine_running", False)
        self.set_signal_value("rpm", 0)
        self.set_signal_value("vehicle_speed", 0)
        self._broadcast_status()
        
    def set_speed(self, speed: float):
        """Set vehicle speed (simulates sensor input)"""
        self.set_signal_value("vehicle_speed", min(250, max(0, speed)))
        self._broadcast_status()
        
    def _broadcast_status(self):
        """Broadcast engine status on CAN"""
        # Engine status message
        rpm = int(self.signals["rpm"].value)
        speed = int(self.signals["vehicle_speed"].value)
        temp = int(self.signals["engine_temp"].value + 40)  # Offset for negative temps
        throttle = int(self.signals["throttle"].value * 2.55)
        running = 1 if self.signals["engine_running"].value else 0
        
        # Pack into CAN message
        data = bytes([
            rpm >> 8, rpm & 0xFF,  # RPM (2 bytes)
            speed,                  # Speed (1 byte)
            temp,                   # Temperature (1 byte, offset)
            throttle,               # Throttle (1 byte)
            running,                # Running status (1 byte)
            0, 0                    # Reserved
        ])
        
        self.send_can_message(CANMessageIDs.ENGINE_STATUS, data)


class BodyControlModule(ECU):
    """
    Body Control Module (BCM) Simulator
    Manages lighting, wipers, doors, and other body functions
    """
    
    def __init__(self, can_bus: CANBus = None):
        super().__init__("Body Control Module", 0x20, can_bus)
        
        # Lighting signals
        self.add_signal(Signal("headlights", "off", "", 0, 3, "Headlight state: off/parking/low/high"))
        self.add_signal(Signal("left_turn", False, "", 0, 1, "Left turn signal"))
        self.add_signal(Signal("right_turn", False, "", 0, 1, "Right turn signal"))
        self.add_signal(Signal("hazard", False, "", 0, 1, "Hazard lights"))
        self.add_signal(Signal("brake_lights", False, "", 0, 1, "Brake lights"))
        
        # Wiper signals
        self.add_signal(Signal("wiper_mode", "off", "", 0, 4, "Wiper mode: off/int/low/high"))
        self.add_signal(Signal("wiper_position", 0, "deg", 0, 180, "Wiper arm position"))
        
        # Door signals
        self.add_signal(Signal("door_fl", False, "", 0, 1, "Front left door open"))
        self.add_signal(Signal("door_fr", False, "", 0, 1, "Front right door open"))
        self.add_signal(Signal("door_rl", False, "", 0, 1, "Rear left door open"))
        self.add_signal(Signal("door_rr", False, "", 0, 1, "Rear right door open"))
        
        # Horn
        self.add_signal(Signal("horn", False, "", 0, 1, "Horn active"))
        
        # Blinker timing
        self._blinker_state = False
        self._last_blink = time.time()
        
    def _register_handlers(self):
        """Register for stalk input messages"""
        if self.can_bus:
            self.can_bus.subscribe(CANMessageIDs.STALK_INPUT, self._handle_stalk)
            self.can_bus.subscribe(CANMessageIDs.LIGHT_SWITCH, self._handle_light_switch)
            self.can_bus.subscribe(CANMessageIDs.WIPER_SWITCH, self._handle_wiper_switch)
            
    def _handle_stalk(self, msg: CANMessage):
        """Handle stalk input"""
        if len(msg.data) >= 2:
            turn_signal = msg.data[0]  # 0=off, 1=left, 2=right, 3=hazard
            wiper = msg.data[1]  # 0=off, 1=int, 2=low, 3=high
            
            self.set_turn_signal(turn_signal)
            self.set_wiper_mode(wiper)
            
    def _handle_light_switch(self, msg: CANMessage):
        """Handle light switch input"""
        if len(msg.data) >= 1:
            mode = msg.data[0]
            modes = ["off", "parking", "low", "high"]
            if mode < len(modes):
                self.set_signal_value("headlights", modes[mode])
                self._broadcast_lighting_status()
                
    def _handle_wiper_switch(self, msg: CANMessage):
        """Handle wiper switch input"""
        if len(msg.data) >= 1:
            self.set_wiper_mode(msg.data[0])
            
    def set_turn_signal(self, mode: int):
        """Set turn signal: 0=off, 1=left, 2=right, 3=hazard"""
        self.set_signal_value("left_turn", mode == 1 or mode == 3)
        self.set_signal_value("right_turn", mode == 2 or mode == 3)
        self.set_signal_value("hazard", mode == 3)
        self._broadcast_lighting_status()
        
    def set_headlights(self, mode: str):
        """Set headlight mode: off, parking, low, high"""
        if mode in ["off", "parking", "low", "high"]:
            self.set_signal_value("headlights", mode)
            self._broadcast_lighting_status()
            
    def set_wiper_mode(self, mode: int):
        """Set wiper mode: 0=off, 1=intermittent, 2=low, 3=high"""
        modes = ["off", "intermittent", "low", "high"]
        if mode < len(modes):
            self.set_signal_value("wiper_mode", modes[mode])
            self._broadcast_wiper_status()
            
    def toggle_horn(self, active: bool):
        """Toggle horn"""
        self.set_signal_value("horn", active)
        
        horn_data = bytes([0x01 if active else 0x00])
        self.send_can_message(CANMessageIDs.HORN_CONTROL, horn_data)
        
    def update_blinker(self) -> bool:
        """Update blinker state for animation - returns current blinker state"""
        current_time = time.time()
        if current_time - self._last_blink >= 0.5:  # 0.5 second interval
            self._blinker_state = not self._blinker_state
            self._last_blink = current_time
        return self._blinker_state
        
    def _broadcast_lighting_status(self):
        """Broadcast lighting status on CAN"""
        headlight_map = {"off": 0, "parking": 1, "low": 2, "high": 3}
        headlight_val = headlight_map.get(self.signals["headlights"].value, 0)
        
        data = bytes([
            headlight_val,
            0x01 if self.signals["left_turn"].value else 0x00,
            0x01 if self.signals["right_turn"].value else 0x00,
            0x01 if self.signals["hazard"].value else 0x00,
            0x01 if self.signals["brake_lights"].value else 0x00,
            0, 0, 0
        ])
        
        self.send_can_message(CANMessageIDs.LIGHTING_STATUS, data)
        
    def _broadcast_wiper_status(self):
        """Broadcast wiper status on CAN"""
        mode_map = {"off": 0, "intermittent": 1, "low": 2, "high": 3}
        mode_val = mode_map.get(self.signals["wiper_mode"].value, 0)
        position = int(self.signals["wiper_position"].value)
        
        data = bytes([mode_val, position, 0, 0, 0, 0, 0, 0])
        self.send_can_message(CANMessageIDs.WIPER_STATUS, data)


class GatewayECU(ECU):
    """
    Gateway ECU Simulator
    Routes messages between different bus systems (CAN, LIN, Ethernet)
    """
    
    def __init__(self, can_bus: CANBus = None, lin_bus=None, ethernet=None):
        super().__init__("Gateway", 0x01, can_bus)
        self.lin_bus = lin_bus
        self.ethernet = ethernet
        
        # Gateway status signals
        self.add_signal(Signal("bus_load_can", 0, "%", 0, 100, "CAN bus load"))
        self.add_signal(Signal("bus_load_lin", 0, "%", 0, 100, "LIN bus load"))
        self.add_signal(Signal("messages_routed", 0, "", 0, 1000000, "Total messages routed"))
        self.add_signal(Signal("errors", 0, "", 0, 1000, "Routing errors"))
        
        self._message_count = 0
        self._routing_table: Dict[int, List[str]] = {}  # CAN ID -> destination buses
        
    def add_routing_rule(self, can_id: int, destinations: List[str]):
        """Add a routing rule for a CAN ID"""
        self._routing_table[can_id] = destinations
        
    def _register_handlers(self):
        """Register to sniff all CAN messages for routing"""
        if self.can_bus:
            self.can_bus.subscribe_all(self._handle_message)
            
    def _handle_message(self, msg: CANMessage):
        """Route message based on routing table"""
        self._message_count += 1
        self.set_signal_value("messages_routed", self._message_count)
        
        # Check if message needs routing
        if msg.id in self._routing_table:
            destinations = self._routing_table[msg.id]
            for dest in destinations:
                self._route_to(dest, msg)
                
    def _route_to(self, destination: str, msg: CANMessage):
        """Route a message to a destination bus"""
        # In a real implementation, this would translate and forward the message
        pass
    
    def get_statistics(self) -> dict:
        """Get gateway statistics"""
        return {
            "messages_routed": self._message_count,
            "can_bus_load": self.signals["bus_load_can"].value,
            "lin_bus_load": self.signals["bus_load_lin"].value,
            "errors": self.signals["errors"].value,
            "routing_rules": len(self._routing_table)
        }
