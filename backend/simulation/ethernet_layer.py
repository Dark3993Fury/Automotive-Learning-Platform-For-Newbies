"""
Ethernet/DoIP Layer Simulation
Simulates Diagnostics over IP for vehicle diagnostics.
"""
import time
from typing import Callable, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import struct


class DoIPPayloadType(Enum):
    """DoIP Payload Types as per ISO 13400-2"""
    # Vehicle identification
    VEHICLE_IDENTIFICATION_REQUEST = 0x0001
    VEHICLE_IDENTIFICATION_RESPONSE = 0x0004
    
    # Routing activation
    ROUTING_ACTIVATION_REQUEST = 0x0005
    ROUTING_ACTIVATION_RESPONSE = 0x0006
    
    # Diagnostic messages
    DIAGNOSTIC_MESSAGE = 0x8001
    DIAGNOSTIC_MESSAGE_POSITIVE_ACK = 0x8002
    DIAGNOSTIC_MESSAGE_NEGATIVE_ACK = 0x8003
    
    # Alive check
    ALIVE_CHECK_REQUEST = 0x0007
    ALIVE_CHECK_RESPONSE = 0x0008


class DoIPNegativeAckCode(Enum):
    """DoIP Negative Acknowledgment Codes"""
    INVALID_SOURCE_ADDRESS = 0x02
    UNKNOWN_TARGET_ADDRESS = 0x03
    DIAGNOSTIC_MESSAGE_TOO_LARGE = 0x04
    OUT_OF_MEMORY = 0x05
    TARGET_UNREACHABLE = 0x06
    UNKNOWN_NETWORK = 0x07
    TRANSPORT_PROTOCOL_ERROR = 0x08


@dataclass
class DoIPMessage:
    """
    Represents a DoIP message.
    
    DoIP is used for high-speed diagnostics over Ethernet in modern vehicles.
    """
    payload_type: DoIPPayloadType
    source_address: int  # 16-bit logical address
    target_address: int  # 16-bit logical address
    user_data: bytes  # Payload data (e.g., UDS message)
    timestamp: float = None
    
    # DoIP Header constants
    PROTOCOL_VERSION = 0x02
    INVERSE_VERSION = 0xFD
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()
    
    def to_bytes(self) -> bytes:
        """Serialize the DoIP message to bytes"""
        # Generic header (8 bytes)
        # Version (1) + Inverse Version (1) + Payload Type (2) + Payload Length (4)
        
        # Payload: Source Address (2) + Target Address (2) + User Data
        payload = struct.pack(">HH", self.source_address, self.target_address) + self.user_data
        payload_length = len(payload)
        
        header = struct.pack(
            ">BBHI",
            self.PROTOCOL_VERSION,
            self.INVERSE_VERSION,
            self.payload_type.value,
            payload_length
        )
        
        return header + payload
    
    @classmethod
    def from_bytes(cls, data: bytes) -> 'DoIPMessage':
        """Deserialize a DoIP message from bytes"""
        if len(data) < 12:  # Minimum: 8 byte header + 4 byte addresses
            raise ValueError("DoIP message too short")
        
        version, inv_version, payload_type, payload_length = struct.unpack(">BBHI", data[:8])
        
        if version != cls.PROTOCOL_VERSION:
            raise ValueError(f"Unsupported DoIP version: {version}")
        
        source_address, target_address = struct.unpack(">HH", data[8:12])
        user_data = data[12:8+payload_length]
        
        return cls(
            payload_type=DoIPPayloadType(payload_type),
            source_address=source_address,
            target_address=target_address,
            user_data=user_data
        )
    
    def to_dict(self) -> dict:
        """Convert message to dictionary for JSON serialization"""
        return {
            "payload_type": self.payload_type.name,
            "payload_type_hex": hex(self.payload_type.value),
            "source_address": hex(self.source_address),
            "target_address": hex(self.target_address),
            "user_data": self.user_data.hex().upper(),
            "user_data_bytes": [f"{b:02X}" for b in self.user_data],
            "timestamp": self.timestamp,
            "protocol_version": hex(self.PROTOCOL_VERSION),
            "total_length": 8 + 4 + len(self.user_data),
            "header_breakdown": self.get_header_breakdown()
        }
    
    def get_header_breakdown(self) -> dict:
        """Get detailed header breakdown for learning purposes"""
        raw_bytes = self.to_bytes()
        return {
            "version": f"{raw_bytes[0]:02X}",
            "inverse_version": f"{raw_bytes[1]:02X}",
            "payload_type": f"{raw_bytes[2]:02X}{raw_bytes[3]:02X}",
            "payload_length": f"{raw_bytes[4]:02X}{raw_bytes[5]:02X}{raw_bytes[6]:02X}{raw_bytes[7]:02X}",
            "source_address": f"{raw_bytes[8]:02X}{raw_bytes[9]:02X}",
            "target_address": f"{raw_bytes[10]:02X}{raw_bytes[11]:02X}",
            "full_header_hex": raw_bytes[:12].hex().upper()
        }


class EthernetLayer:
    """
    Simulates the Ethernet/DoIP layer for vehicle diagnostics.
    """
    
    def __init__(self, name: str = "ETH1"):
        self.name = name
        self.message_log: List[DoIPMessage] = []
        self.is_active = True
        self.routing_active = False
        self.subscribers: Dict[int, List[Callable]] = {}  # target address -> callbacks
        self.global_subscribers: List[Callable] = []
        
        # Logical addresses
        self.tester_address = 0x0E80  # Typical tester address
        self.gateway_address = 0x1001  # Gateway ECU
        
    def activate_routing(self, source_address: int) -> DoIPMessage:
        """
        Send routing activation request and get response.
        This is required before diagnostic communication.
        """
        request = DoIPMessage(
            payload_type=DoIPPayloadType.ROUTING_ACTIVATION_REQUEST,
            source_address=source_address,
            target_address=0x0000,  # N/A for routing activation
            user_data=bytes([0x00, 0x00, 0x00, 0x00])  # Activation type + reserved
        )
        
        self.message_log.append(request)
        self.routing_active = True
        
        # Generate response
        response = DoIPMessage(
            payload_type=DoIPPayloadType.ROUTING_ACTIVATION_RESPONSE,
            source_address=self.gateway_address,
            target_address=source_address,
            user_data=bytes([0x10])  # Routing activated successfully
        )
        
        self.message_log.append(response)
        return response
    
    def subscribe(self, target_address: int, callback: Callable[[DoIPMessage], None]):
        """Subscribe to messages for a specific target address"""
        if target_address not in self.subscribers:
            self.subscribers[target_address] = []
        self.subscribers[target_address].append(callback)
        
    def subscribe_all(self, callback: Callable[[DoIPMessage], None]):
        """Subscribe to all messages"""
        self.global_subscribers.append(callback)
        
    def send(self, message: DoIPMessage) -> bool:
        """Send a DoIP message"""
        if not self.is_active:
            return False
            
        message.timestamp = time.time()
        self.message_log.append(message)
        
        if len(self.message_log) > 5000:
            self.message_log = self.message_log[-2500:]
        
        # Notify subscribers
        if message.target_address in self.subscribers:
            for callback in self.subscribers[message.target_address]:
                try:
                    callback(message)
                except Exception as e:
                    print(f"Error in DoIP subscriber callback: {e}")
        
        for callback in self.global_subscribers:
            try:
                callback(message)
            except Exception as e:
                print(f"Error in global DoIP subscriber callback: {e}")
                
        return True
    
    def send_diagnostic(self, source: int, target: int, uds_data: bytes) -> bool:
        """
        Send a diagnostic message (wraps UDS data in DoIP).
        """
        if not self.routing_active:
            self.activate_routing(source)
            
        message = DoIPMessage(
            payload_type=DoIPPayloadType.DIAGNOSTIC_MESSAGE,
            source_address=source,
            target_address=target,
            user_data=uds_data
        )
        return self.send(message)
    
    def get_recent_messages(self, count: int = 100) -> List[dict]:
        """Get the most recent messages as dictionaries"""
        return [msg.to_dict() for msg in self.message_log[-count:]]


# Common logical addresses
class LogicalAddresses:
    """Common ECU logical addresses for DoIP"""
    TESTER = 0x0E80
    GATEWAY = 0x1001
    ENGINE_ECU = 0x1010
    BCM = 0x1020
    TCU = 0x1030  # Telematics Control Unit
    BROADCAST = 0xFFFF
