"""
UDS (Unified Diagnostic Services) Protocol Handler
Implements ISO 14229 UDS services for vehicle diagnostics.
"""
import time
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum


class UDSService(Enum):
    """UDS Service Identifiers (SID)"""
    # Diagnostic and Communication Management
    DIAGNOSTIC_SESSION_CONTROL = 0x10
    ECU_RESET = 0x11
    SECURITY_ACCESS = 0x27
    COMMUNICATION_CONTROL = 0x28
    TESTER_PRESENT = 0x3E
    ACCESS_TIMING_PARAMETERS = 0x83
    SECURED_DATA_TRANSMISSION = 0x84
    CONTROL_DTC_SETTING = 0x85
    RESPONSE_ON_EVENT = 0x86
    LINK_CONTROL = 0x87
    
    # Data Transmission
    READ_DATA_BY_IDENTIFIER = 0x22
    READ_MEMORY_BY_ADDRESS = 0x23
    READ_SCALING_DATA_BY_IDENTIFIER = 0x24
    READ_DATA_BY_PERIODIC_IDENTIFIER = 0x2A
    DYNAMICALLY_DEFINE_DATA_IDENTIFIER = 0x2C
    WRITE_DATA_BY_IDENTIFIER = 0x2E
    WRITE_MEMORY_BY_ADDRESS = 0x3D
    
    # Stored Data Transmission
    CLEAR_DIAGNOSTIC_INFORMATION = 0x14
    READ_DTC_INFORMATION = 0x19
    
    # Input/Output Control
    INPUT_OUTPUT_CONTROL_BY_IDENTIFIER = 0x2F
    
    # Routine Control
    ROUTINE_CONTROL = 0x31
    
    # Upload/Download
    REQUEST_DOWNLOAD = 0x34
    REQUEST_UPLOAD = 0x35
    TRANSFER_DATA = 0x36
    REQUEST_TRANSFER_EXIT = 0x37
    REQUEST_FILE_TRANSFER = 0x38


class DiagnosticSession(Enum):
    """Diagnostic Session Types"""
    DEFAULT = 0x01
    PROGRAMMING = 0x02
    EXTENDED = 0x03


class NegativeResponseCode(Enum):
    """UDS Negative Response Codes (NRC)"""
    GENERAL_REJECT = 0x10
    SERVICE_NOT_SUPPORTED = 0x11
    SUB_FUNCTION_NOT_SUPPORTED = 0x12
    INCORRECT_MESSAGE_LENGTH = 0x13
    RESPONSE_TOO_LONG = 0x14
    BUSY_REPEAT_REQUEST = 0x21
    CONDITIONS_NOT_CORRECT = 0x22
    REQUEST_SEQUENCE_ERROR = 0x24
    NO_RESPONSE_FROM_SUBNET = 0x25
    FAILURE_PREVENTS_EXECUTION = 0x26
    REQUEST_OUT_OF_RANGE = 0x31
    SECURITY_ACCESS_DENIED = 0x33
    INVALID_KEY = 0x35
    EXCEEDED_NUMBER_OF_ATTEMPTS = 0x36
    REQUIRED_TIME_DELAY_NOT_EXPIRED = 0x37
    UPLOAD_DOWNLOAD_NOT_ACCEPTED = 0x70
    TRANSFER_DATA_SUSPENDED = 0x71
    GENERAL_PROGRAMMING_FAILURE = 0x72
    WRONG_BLOCK_SEQUENCE_COUNTER = 0x73
    REQUEST_CORRECTLY_RECEIVED_RESPONSE_PENDING = 0x78
    SUB_FUNCTION_NOT_SUPPORTED_IN_ACTIVE_SESSION = 0x7E
    SERVICE_NOT_SUPPORTED_IN_ACTIVE_SESSION = 0x7F


@dataclass
class UDSRequest:
    """Represents a UDS request"""
    service_id: int
    sub_function: Optional[int] = None
    data: bytes = field(default_factory=bytes)
    timestamp: float = field(default_factory=time.time)
    
    def to_bytes(self) -> bytes:
        """Convert request to raw bytes"""
        result = bytes([self.service_id])
        if self.sub_function is not None:
            result += bytes([self.sub_function])
        result += self.data
        return result
    
    def to_dict(self) -> dict:
        return {
            "service_id": f"0x{self.service_id:02X}",
            "service_name": self._get_service_name(),
            "sub_function": f"0x{self.sub_function:02X}" if self.sub_function else None,
            "data": self.data.hex().upper(),
            "data_bytes": [f"0x{b:02X}" for b in self.data],
            "timestamp": self.timestamp,
            "raw": self.to_bytes().hex().upper()
        }
    
    def _get_service_name(self) -> str:
        try:
            return UDSService(self.service_id).name
        except ValueError:
            return "UNKNOWN"


@dataclass
class UDSResponse:
    """Represents a UDS response"""
    service_id: int
    is_positive: bool
    data: bytes = field(default_factory=bytes)
    nrc: Optional[NegativeResponseCode] = None
    timestamp: float = field(default_factory=time.time)
    
    def to_bytes(self) -> bytes:
        """Convert response to raw bytes"""
        if self.is_positive:
            # Positive response: SID + 0x40
            result = bytes([self.service_id + 0x40])
        else:
            # Negative response: 0x7F + SID + NRC
            result = bytes([0x7F, self.service_id, self.nrc.value if self.nrc else 0x10])
        result += self.data
        return result
    
    def to_dict(self) -> dict:
        return {
            "service_id": f"0x{self.service_id:02X}",
            "is_positive": self.is_positive,
            "response_sid": f"0x{(self.service_id + 0x40) if self.is_positive else 0x7F:02X}",
            "nrc": self.nrc.name if self.nrc else None,
            "nrc_code": f"0x{self.nrc.value:02X}" if self.nrc else None,
            "data": self.data.hex().upper(),
            "data_bytes": [f"0x{b:02X}" for b in self.data],
            "timestamp": self.timestamp,
            "raw": self.to_bytes().hex().upper()
        }


class UDSHandler:
    """
    Handles UDS protocol for ECU diagnostics.
    
    Implements key services for learning purposes:
    - Session Control (0x10)
    - ECU Reset (0x11)
    - Security Access (0x27)
    - Read/Write Data by Identifier (0x22, 0x2E)
    - Software Download (0x34, 0x36, 0x37)
    """
    
    def __init__(self):
        self.current_session = DiagnosticSession.DEFAULT
        self.security_unlocked = False
        self.security_level = 0
        self._security_seed = None
        self._security_attempts = 0
        self._max_security_attempts = 3
        
        # Data identifiers (DIDs) - simulated data
        self.data_identifiers: Dict[int, bytes] = {
            0xF186: bytes([0x01]),  # Active diagnostic session
            0xF187: b"BOSCH_ECU_001",  # ECU manufacturer
            0xF188: bytes([0x01, 0x00, 0x00]),  # ECU software version
            0xF189: bytes([0x02, 0x01]),  # ECU hardware version
            0xF18A: b"VW_GOLF_MK8",  # System supplier
            0xF18B: b"2024-01-15",  # ECU manufacturing date
            0xF18C: b"1234567890SERIAL",  # ECU serial number
            0xF190: b"WVWZZZ1KZWP000001",  # VIN
            0xF191: bytes([0x48, 0x00, 0x00, 0x00]),  # ECU hardware part number
            0xF192: bytes([0x53, 0x57, 0x30, 0x31]),  # ECU software part number
        }
        
        # Download state
        self._download_active = False
        self._download_address = 0
        self._download_size = 0
        self._download_received = 0
        self._download_block_counter = 1
        
        # Service log
        self.service_log: List[dict] = []
        
        # Callbacks
        self._response_callbacks: List[Callable] = []
        
    def on_response(self, callback: Callable[[UDSRequest, UDSResponse], None]):
        """Register callback for UDS responses"""
        self._response_callbacks.append(callback)
        
    def _notify_response(self, request: UDSRequest, response: UDSResponse):
        """Notify callbacks of response"""
        for callback in self._response_callbacks:
            try:
                callback(request, response)
            except Exception as e:
                print(f"Error in UDS response callback: {e}")
    
    def handle_request(self, raw_data: bytes) -> UDSResponse:
        """
        Handle a raw UDS request and return response.
        """
        if len(raw_data) < 1:
            return self._negative_response(0x00, NegativeResponseCode.INCORRECT_MESSAGE_LENGTH)
        
        service_id = raw_data[0]
        sub_function = raw_data[1] if len(raw_data) > 1 else None
        data = raw_data[2:] if len(raw_data) > 2 else bytes()
        
        request = UDSRequest(service_id=service_id, sub_function=sub_function, data=data)
        
        # Route to appropriate handler
        handlers = {
            UDSService.DIAGNOSTIC_SESSION_CONTROL.value: self._handle_session_control,
            UDSService.ECU_RESET.value: self._handle_ecu_reset,
            UDSService.SECURITY_ACCESS.value: self._handle_security_access,
            UDSService.READ_DATA_BY_IDENTIFIER.value: self._handle_read_did,
            UDSService.WRITE_DATA_BY_IDENTIFIER.value: self._handle_write_did,
            UDSService.TESTER_PRESENT.value: self._handle_tester_present,
            UDSService.REQUEST_DOWNLOAD.value: self._handle_request_download,
            UDSService.TRANSFER_DATA.value: self._handle_transfer_data,
            UDSService.REQUEST_TRANSFER_EXIT.value: self._handle_transfer_exit,
        }
        
        handler = handlers.get(service_id)
        if handler:
            response = handler(request)
        else:
            response = self._negative_response(service_id, NegativeResponseCode.SERVICE_NOT_SUPPORTED)
        
        # Log the transaction
        self.service_log.append({
            "request": request.to_dict(),
            "response": response.to_dict()
        })
        
        # Keep log manageable
        if len(self.service_log) > 1000:
            self.service_log = self.service_log[-500:]
        
        self._notify_response(request, response)
        return response
    
    def _positive_response(self, service_id: int, data: bytes = bytes()) -> UDSResponse:
        """Create a positive response"""
        return UDSResponse(service_id=service_id, is_positive=True, data=data)
    
    def _negative_response(self, service_id: int, nrc: NegativeResponseCode) -> UDSResponse:
        """Create a negative response"""
        return UDSResponse(service_id=service_id, is_positive=False, nrc=nrc)
    
    # === Service Handlers ===
    
    def _handle_session_control(self, request: UDSRequest) -> UDSResponse:
        """
        Handle Diagnostic Session Control (0x10)
        
        Sub-functions:
        - 0x01: Default Session
        - 0x02: Programming Session
        - 0x03: Extended Diagnostic Session
        """
        if request.sub_function is None:
            return self._negative_response(request.service_id, NegativeResponseCode.SUB_FUNCTION_NOT_SUPPORTED)
        
        try:
            session = DiagnosticSession(request.sub_function)
            
            # Programming session requires security unlock
            if session == DiagnosticSession.PROGRAMMING and not self.security_unlocked:
                # Still allow entry, but reset security
                self.security_unlocked = False
                self.security_level = 0
                
            self.current_session = session
            self.data_identifiers[0xF186] = bytes([session.value])
            
            # Response: Session + P2 timing parameters
            # P2Server_max = 50ms, P2*Server_max = 5000ms
            response_data = bytes([session.value, 0x00, 0x32, 0x01, 0xF4])
            return self._positive_response(request.service_id, response_data)
            
        except ValueError:
            return self._negative_response(request.service_id, NegativeResponseCode.SUB_FUNCTION_NOT_SUPPORTED)
    
    def _handle_ecu_reset(self, request: UDSRequest) -> UDSResponse:
        """
        Handle ECU Reset (0x11)
        
        Sub-functions:
        - 0x01: Hard Reset
        - 0x02: Key Off/On Reset
        - 0x03: Soft Reset
        """
        if request.sub_function is None:
            return self._negative_response(request.service_id, NegativeResponseCode.SUB_FUNCTION_NOT_SUPPORTED)
        
        if request.sub_function not in [0x01, 0x02, 0x03]:
            return self._negative_response(request.service_id, NegativeResponseCode.SUB_FUNCTION_NOT_SUPPORTED)
        
        # Reset session and security
        self.current_session = DiagnosticSession.DEFAULT
        self.security_unlocked = False
        self.security_level = 0
        self._download_active = False
        
        return self._positive_response(request.service_id, bytes([request.sub_function]))
    
    def _handle_security_access(self, request: UDSRequest) -> UDSResponse:
        """
        Handle Security Access (0x27)
        
        Odd sub-functions (0x01, 0x03, ...) = Request Seed
        Even sub-functions (0x02, 0x04, ...) = Send Key
        """
        if request.sub_function is None:
            return self._negative_response(request.service_id, NegativeResponseCode.SUB_FUNCTION_NOT_SUPPORTED)
        
        # Check session
        if self.current_session == DiagnosticSession.DEFAULT:
            return self._negative_response(request.service_id, 
                NegativeResponseCode.SERVICE_NOT_SUPPORTED_IN_ACTIVE_SESSION)
        
        # Check attempt limit
        if self._security_attempts >= self._max_security_attempts:
            return self._negative_response(request.service_id,
                NegativeResponseCode.EXCEEDED_NUMBER_OF_ATTEMPTS)
        
        if request.sub_function % 2 == 1:
            # Request Seed
            level = (request.sub_function + 1) // 2
            
            if self.security_unlocked and self.security_level >= level:
                # Already unlocked - return zero seed
                self._security_seed = bytes([0x00, 0x00, 0x00, 0x00])
            else:
                # Generate seed
                import random
                self._security_seed = bytes([random.randint(0, 255) for _ in range(4)])
            
            return self._positive_response(request.service_id, 
                bytes([request.sub_function]) + self._security_seed)
        
        else:
            # Send Key
            level = request.sub_function // 2
            
            if self._security_seed is None:
                return self._negative_response(request.service_id,
                    NegativeResponseCode.REQUEST_SEQUENCE_ERROR)
            
            # Simple algorithm: XOR each byte with 0x55
            expected_key = bytes([b ^ 0x55 for b in self._security_seed])
            provided_key = request.data
            
            if provided_key == expected_key:
                self.security_unlocked = True
                self.security_level = level
                self._security_attempts = 0
                return self._positive_response(request.service_id, bytes([request.sub_function]))
            else:
                self._security_attempts += 1
                return self._negative_response(request.service_id,
                    NegativeResponseCode.INVALID_KEY)
    
    def _handle_read_did(self, request: UDSRequest) -> UDSResponse:
        """
        Handle Read Data By Identifier (0x22)
        
        Reads data from specified DIDs (Data Identifiers).
        """
        # Need at least 2 bytes for DID
        data = bytes([request.sub_function]) + request.data if request.sub_function else request.data
        
        if len(data) < 2:
            return self._negative_response(request.service_id,
                NegativeResponseCode.INCORRECT_MESSAGE_LENGTH)
        
        response_data = bytes()
        offset = 0
        
        while offset + 1 < len(data):
            did = (data[offset] << 8) | data[offset + 1]
            offset += 2
            
            if did in self.data_identifiers:
                # Add DID and its data to response
                response_data += bytes([(did >> 8) & 0xFF, did & 0xFF])
                response_data += self.data_identifiers[did]
            else:
                return self._negative_response(request.service_id,
                    NegativeResponseCode.REQUEST_OUT_OF_RANGE)
        
        return self._positive_response(request.service_id, response_data)
    
    def _handle_write_did(self, request: UDSRequest) -> UDSResponse:
        """
        Handle Write Data By Identifier (0x2E)
        
        Writes data to specified DID.
        """
        # Security check for writing
        if not self.security_unlocked:
            return self._negative_response(request.service_id,
                NegativeResponseCode.SECURITY_ACCESS_DENIED)
        
        data = bytes([request.sub_function]) + request.data if request.sub_function else request.data
        
        if len(data) < 3:  # DID (2) + at least 1 byte data
            return self._negative_response(request.service_id,
                NegativeResponseCode.INCORRECT_MESSAGE_LENGTH)
        
        did = (data[0] << 8) | data[1]
        write_data = data[2:]
        
        # Check if DID is writable (for simulation, all DIDs >= 0xF100 are not writable)
        if did >= 0xF100:
            return self._negative_response(request.service_id,
                NegativeResponseCode.REQUEST_OUT_OF_RANGE)
        
        self.data_identifiers[did] = write_data
        return self._positive_response(request.service_id, bytes([(did >> 8) & 0xFF, did & 0xFF]))
    
    def _handle_tester_present(self, request: UDSRequest) -> UDSResponse:
        """
        Handle Tester Present (0x3E)
        
        Keeps the diagnostic session alive.
        """
        sub_func = request.sub_function if request.sub_function else 0x00
        
        # Bit 7 = suppress positive response
        if sub_func & 0x80:
            # Suppress response (but we return it anyway for logging)
            pass
        
        return self._positive_response(request.service_id, bytes([sub_func & 0x7F]))
    
    def _handle_request_download(self, request: UDSRequest) -> UDSResponse:
        """
        Handle Request Download (0x34)
        
        Initiates a software download to the ECU.
        """
        # Check session
        if self.current_session != DiagnosticSession.PROGRAMMING:
            return self._negative_response(request.service_id,
                NegativeResponseCode.SERVICE_NOT_SUPPORTED_IN_ACTIVE_SESSION)
        
        # Check security
        if not self.security_unlocked:
            return self._negative_response(request.service_id,
                NegativeResponseCode.SECURITY_ACCESS_DENIED)
        
        data = bytes([request.sub_function]) + request.data if request.sub_function else request.data
        
        if len(data) < 3:
            return self._negative_response(request.service_id,
                NegativeResponseCode.INCORRECT_MESSAGE_LENGTH)
        
        # Parse request
        data_format = data[0]  # Memory size and address length format
        address_len = (data_format >> 4) & 0x0F
        size_len = data_format & 0x0F
        
        # Extract address and size
        address = int.from_bytes(data[1:1+address_len], 'big')
        size = int.from_bytes(data[1+address_len:1+address_len+size_len], 'big')
        
        self._download_active = True
        self._download_address = address
        self._download_size = size
        self._download_received = 0
        self._download_block_counter = 1
        
        # Response: length format + max block size
        max_block_size = 4096  # 4KB blocks
        response_data = bytes([0x20])  # Length format: 2 bytes for length
        response_data += max_block_size.to_bytes(2, 'big')
        
        return self._positive_response(request.service_id, response_data)
    
    def _handle_transfer_data(self, request: UDSRequest) -> UDSResponse:
        """
        Handle Transfer Data (0x36)
        
        Transfers a block of software data.
        """
        if not self._download_active:
            return self._negative_response(request.service_id,
                NegativeResponseCode.REQUEST_SEQUENCE_ERROR)
        
        data = bytes([request.sub_function]) + request.data if request.sub_function else request.data
        
        if len(data) < 1:
            return self._negative_response(request.service_id,
                NegativeResponseCode.INCORRECT_MESSAGE_LENGTH)
        
        block_counter = data[0]
        block_data = data[1:]
        
        # Verify block sequence
        if block_counter != self._download_block_counter:
            return self._negative_response(request.service_id,
                NegativeResponseCode.WRONG_BLOCK_SEQUENCE_COUNTER)
        
        # "Receive" the data
        self._download_received += len(block_data)
        self._download_block_counter = (self._download_block_counter + 1) & 0xFF
        if self._download_block_counter == 0:
            self._download_block_counter = 1
        
        return self._positive_response(request.service_id, bytes([block_counter]))
    
    def _handle_transfer_exit(self, request: UDSRequest) -> UDSResponse:
        """
        Handle Request Transfer Exit (0x37)
        
        Ends the software transfer.
        """
        if not self._download_active:
            return self._negative_response(request.service_id,
                NegativeResponseCode.REQUEST_SEQUENCE_ERROR)
        
        # Check if all data was received
        transfer_complete = self._download_received >= self._download_size
        
        self._download_active = False
        
        if transfer_complete:
            return self._positive_response(request.service_id)
        else:
            return self._negative_response(request.service_id,
                NegativeResponseCode.GENERAL_PROGRAMMING_FAILURE)
    
    def get_service_log(self, count: int = 50) -> List[dict]:
        """Get recent service transactions"""
        return self.service_log[-count:]
    
    def get_state(self) -> dict:
        """Get current UDS handler state"""
        return {
            "current_session": self.current_session.name,
            "security_unlocked": self.security_unlocked,
            "security_level": self.security_level,
            "download_active": self._download_active,
            "download_progress": f"{self._download_received}/{self._download_size}" if self._download_active else None,
            "data_identifiers": {hex(k): v.hex() for k, v in list(self.data_identifiers.items())[:10]}
        }
