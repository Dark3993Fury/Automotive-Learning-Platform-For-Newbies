"""
CAN Bus Simulation
Simulates the Controller Area Network protocol for automotive communication.
"""
import time
from typing import Callable, Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum
import struct


class CANFrameType(Enum):
    """CAN Frame Types"""
    STANDARD = "standard"  # 11-bit identifier
    EXTENDED = "extended"  # 29-bit identifier


@dataclass
class CANMessage:
    """
    Represents a CAN message/frame.
    
    Attributes:
        id: CAN identifier (11-bit for standard, 29-bit for extended)
        data: Payload data (0-8 bytes)
        dlc: Data Length Code
        timestamp: Message timestamp
        channel: CAN channel name
        frame_type: Standard or Extended frame
        is_remote: Remote Transmission Request flag
    """
    id: int
    data: bytes
    dlc: int = None
    timestamp: float = None
    channel: str = "CAN1"
    frame_type: CANFrameType = CANFrameType.STANDARD
    is_remote: bool = False
    
    def __post_init__(self):
        if self.dlc is None:
            self.dlc = len(self.data)
        if self.timestamp is None:
            self.timestamp = time.time()
    
    def to_dict(self) -> dict:
        """Convert message to dictionary for JSON serialization"""
        return {
            "id": hex(self.id),
            "id_decimal": self.id,
            "data": self.data.hex().upper(),
            "data_bytes": [f"{b:02X}" for b in self.data],
            "dlc": self.dlc,
            "timestamp": self.timestamp,
            "channel": self.channel,
            "frame_type": self.frame_type.value,
            "is_remote": self.is_remote,
            "bits": self.get_bit_representation()
        }
    
    def get_bit_representation(self) -> dict:
        """
        Get the bit-level representation of the CAN frame.
        This is what would be shown in a CANoe-style trace.
        """
        # Start of Frame (1 bit)
        sof = "0"
        
        # Arbitration Field
        if self.frame_type == CANFrameType.STANDARD:
            id_bits = format(self.id, '011b')
            rtr = "1" if self.is_remote else "0"
            ide = "0"  # Standard frame
            arb_field = f"{id_bits}{rtr}{ide}"
        else:
            id_bits = format(self.id, '029b')
            srr = "1"
            ide = "1"
            rtr = "1" if self.is_remote else "0"
            arb_field = f"{id_bits[:11]}{srr}{ide}{id_bits[11:]}{rtr}"
        
        # Control Field
        r0 = "0"  # Reserved bit
        dlc_bits = format(self.dlc, '04b')
        control_field = f"{r0}{dlc_bits}"
        
        # Data Field
        data_bits = ''.join(format(b, '08b') for b in self.data)
        
        # CRC (simplified - actual CRC is 15 bits + delimiter)
        crc_placeholder = "X" * 16  # Would be calculated in real implementation
        
        # ACK Field
        ack_slot = "0"
        ack_delimiter = "1"
        
        # End of Frame (7 recessive bits)
        eof = "1111111"
        
        return {
            "sof": sof,
            "arbitration": arb_field,
            "control": control_field,
            "data": data_bits,
            "crc": crc_placeholder,
            "ack": f"{ack_slot}{ack_delimiter}",
            "eof": eof,
            "full_frame": f"SOF[{sof}] ID[{id_bits}] CTRL[{control_field}] DATA[{data_bits}] EOF[{eof}]"
        }


class CANBus:
    """
    Simulates a CAN Bus for message transmission.
    
    Supports multiple subscribers that receive messages broadcast on the bus.
    """
    
    def __init__(self, name: str = "CAN1", bitrate: int = 500000):
        self.name = name
        self.bitrate = bitrate  # bits per second
        self.subscribers: Dict[int, List[Callable]] = {}  # ID -> list of callbacks
        self.global_subscribers: List[Callable] = []  # Receive all messages
        self.message_log: List[CANMessage] = []
        self.is_active = True
        
    def subscribe(self, can_id: int, callback: Callable[[CANMessage], None]):
        """Subscribe to messages with a specific CAN ID"""
        if can_id not in self.subscribers:
            self.subscribers[can_id] = []
        self.subscribers[can_id].append(callback)
        
    def subscribe_all(self, callback: Callable[[CANMessage], None]):
        """Subscribe to all messages on the bus (like a sniffer)"""
        self.global_subscribers.append(callback)
        
    def unsubscribe(self, can_id: int, callback: Callable):
        """Unsubscribe from a specific CAN ID"""
        if can_id in self.subscribers:
            self.subscribers[can_id] = [cb for cb in self.subscribers[can_id] if cb != callback]
            
    def send(self, message: CANMessage) -> bool:
        """
        Send a message on the CAN bus.
        Returns True if message was sent successfully.
        """
        if not self.is_active:
            return False
            
        message.channel = self.name
        message.timestamp = time.time()
        
        # Log the message
        self.message_log.append(message)
        
        # Keep log size manageable
        if len(self.message_log) > 10000:
            self.message_log = self.message_log[-5000:]
        
        # Notify specific subscribers
        if message.id in self.subscribers:
            for callback in self.subscribers[message.id]:
                try:
                    callback(message)
                except Exception as e:
                    print(f"Error in CAN subscriber callback: {e}")
        
        # Notify global subscribers
        for callback in self.global_subscribers:
            try:
                callback(message)
            except Exception as e:
                print(f"Error in global CAN subscriber callback: {e}")
                
        return True
    
    def get_recent_messages(self, count: int = 100) -> List[dict]:
        """Get the most recent messages as dictionaries"""
        return [msg.to_dict() for msg in self.message_log[-count:]]
    
    def clear_log(self):
        """Clear the message log"""
        self.message_log.clear()


# Pre-defined CAN message IDs for common automotive signals
class CANMessageIDs:
    """Standard CAN message IDs used in the simulation"""
    
    # Engine ECU Messages (0x100 - 0x1FF)
    ENGINE_STATUS = 0x100
    ENGINE_RPM = 0x101
    ENGINE_TEMP = 0x102
    VEHICLE_SPEED = 0x103
    THROTTLE_POSITION = 0x104
    
    # Body Control Module Messages (0x200 - 0x2FF)
    LIGHTING_STATUS = 0x200
    TURN_SIGNALS = 0x201
    WIPER_STATUS = 0x202
    DOOR_STATUS = 0x203
    HORN_CONTROL = 0x204
    
    # Gateway Messages (0x300 - 0x3FF)
    GATEWAY_STATUS = 0x300
    DIAGNOSTIC_REQUEST = 0x7DF  # OBD-II broadcast
    DIAGNOSTIC_RESPONSE = 0x7E8  # ECU response
    
    # Sensor Messages (0x400 - 0x4FF)
    FUEL_LEVEL = 0x400
    AMBIENT_TEMP = 0x401
    BRAKE_STATUS = 0x402
    
    # Stalk Inputs (0x500 - 0x5FF)
    STALK_INPUT = 0x500
    LIGHT_SWITCH = 0x501
    WIPER_SWITCH = 0x502


def create_can_message(msg_id: int, *data_bytes) -> CANMessage:
    """Helper function to create a CAN message with variable data bytes"""
    data = bytes(data_bytes)
    return CANMessage(id=msg_id, data=data)
