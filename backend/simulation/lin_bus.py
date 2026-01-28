"""
LIN Bus Simulation
Simulates the Local Interconnect Network protocol for sensor/actuator communication.
"""
import time
from typing import Callable, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum


class LINFrameType(Enum):
    """LIN Frame Types"""
    UNCONDITIONAL = "unconditional"
    EVENT_TRIGGERED = "event_triggered"
    SPORADIC = "sporadic"
    DIAGNOSTIC = "diagnostic"


@dataclass
class LINFrame:
    """
    Represents a LIN frame/message.
    
    LIN uses a single-master, multiple-slave architecture.
    The master schedules all communication.
    """
    id: int  # 6-bit identifier (0-63)
    data: bytes  # 1-8 bytes
    timestamp: float = None
    channel: str = "LIN1"
    frame_type: LINFrameType = LINFrameType.UNCONDITIONAL
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()
        # LIN ID is 6 bits (0-63)
        if self.id > 63:
            raise ValueError("LIN ID must be 0-63 (6 bits)")
    
    def to_dict(self) -> dict:
        """Convert frame to dictionary for JSON serialization"""
        return {
            "id": hex(self.id),
            "id_decimal": self.id,
            "data": self.data.hex().upper(),
            "data_bytes": [f"{b:02X}" for b in self.data],
            "length": len(self.data),
            "timestamp": self.timestamp,
            "channel": self.channel,
            "frame_type": self.frame_type.value,
            "bits": self.get_bit_representation(),
            "pid": self.calculate_pid()
        }
    
    def calculate_pid(self) -> dict:
        """
        Calculate the Protected Identifier (PID).
        PID = ID + 2 parity bits (P0 and P1)
        """
        id_bits = [(self.id >> i) & 1 for i in range(6)]
        
        # P0 = ID0 XOR ID1 XOR ID2 XOR ID4
        p0 = id_bits[0] ^ id_bits[1] ^ id_bits[2] ^ id_bits[4]
        
        # P1 = NOT(ID1 XOR ID3 XOR ID4 XOR ID5)
        p1 = 1 - (id_bits[1] ^ id_bits[3] ^ id_bits[4] ^ id_bits[5])
        
        pid = self.id | (p0 << 6) | (p1 << 7)
        
        return {
            "value": hex(pid),
            "id_bits": format(self.id, '06b'),
            "p0": p0,
            "p1": p1,
            "pid_bits": format(pid, '08b')
        }
    
    def get_bit_representation(self) -> dict:
        """Get the bit-level representation of the LIN frame"""
        # Sync Break (13+ dominant bits)
        sync_break = "0" * 13 + "1"  # + delimiter
        
        # Sync Field (0x55 = alternating bits for baud rate detection)
        sync_field = format(0x55, '08b')
        
        # Protected Identifier
        pid_info = self.calculate_pid()
        pid_field = pid_info["pid_bits"]
        
        # Data bytes
        data_bits = ''.join(format(b, '08b') for b in self.data)
        
        # Checksum (enhanced checksum includes PID)
        checksum = self._calculate_checksum()
        checksum_bits = format(checksum, '08b')
        
        return {
            "sync_break": sync_break,
            "sync_field": sync_field,
            "pid": pid_field,
            "data": data_bits,
            "checksum": checksum_bits,
            "full_frame": f"BREAK[{sync_break}] SYNC[{sync_field}] PID[{pid_field}] DATA[{data_bits}] CHK[{checksum_bits}]"
        }
    
    def _calculate_checksum(self) -> int:
        """Calculate enhanced checksum (includes PID)"""
        pid = int(self.calculate_pid()["value"], 16)
        checksum = pid
        for byte in self.data:
            checksum += byte
            if checksum > 255:
                checksum = (checksum & 0xFF) + 1
        return (~checksum) & 0xFF


class LINBus:
    """
    Simulates a LIN Bus.
    
    LIN is a single-master, multiple-slave protocol typically used for
    less critical functions like seat adjustment, window control, etc.
    """
    
    def __init__(self, name: str = "LIN1", bitrate: int = 19200):
        self.name = name
        self.bitrate = bitrate  # LIN typically runs at 19200 bps
        self.subscribers: Dict[int, List[Callable]] = {}
        self.global_subscribers: List[Callable] = []
        self.frame_log: List[LINFrame] = []
        self.is_active = True
        self.schedule_table: List[int] = []  # Frame IDs in schedule order
        
    def subscribe(self, lin_id: int, callback: Callable[[LINFrame], None]):
        """Subscribe to frames with a specific LIN ID"""
        if lin_id not in self.subscribers:
            self.subscribers[lin_id] = []
        self.subscribers[lin_id].append(callback)
        
    def subscribe_all(self, callback: Callable[[LINFrame], None]):
        """Subscribe to all frames on the bus"""
        self.global_subscribers.append(callback)
        
    def send(self, frame: LINFrame) -> bool:
        """Send a frame on the LIN bus (master initiated)"""
        if not self.is_active:
            return False
            
        frame.channel = self.name
        frame.timestamp = time.time()
        
        # Log the frame
        self.frame_log.append(frame)
        
        if len(self.frame_log) > 5000:
            self.frame_log = self.frame_log[-2500:]
        
        # Notify subscribers
        if frame.id in self.subscribers:
            for callback in self.subscribers[frame.id]:
                try:
                    callback(frame)
                except Exception as e:
                    print(f"Error in LIN subscriber callback: {e}")
        
        for callback in self.global_subscribers:
            try:
                callback(frame)
            except Exception as e:
                print(f"Error in global LIN subscriber callback: {e}")
                
        return True
    
    def get_recent_frames(self, count: int = 100) -> List[dict]:
        """Get the most recent frames as dictionaries"""
        return [frame.to_dict() for frame in self.frame_log[-count:]]


# Pre-defined LIN IDs for automotive sensors/actuators
class LINFrameIDs:
    """Standard LIN frame IDs used in the simulation"""
    
    # Rain/Light sensor
    RAIN_SENSOR = 0x10
    LIGHT_SENSOR = 0x11
    
    # Climate control
    BLOWER_MOTOR = 0x20
    TEMP_SENSOR_CABIN = 0x21
    
    # Seat control
    SEAT_POSITION = 0x30
    SEAT_HEATER = 0x31
    
    # Window control
    WINDOW_FRONT_LEFT = 0x40
    WINDOW_FRONT_RIGHT = 0x41
    
    # Mirror control
    MIRROR_LEFT = 0x38
    MIRROR_RIGHT = 0x39
    
    # Diagnostic frames
    MASTER_REQUEST = 0x3C
    SLAVE_RESPONSE = 0x3D
