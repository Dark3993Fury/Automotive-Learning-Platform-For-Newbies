"""
Actuator Simulators
Simulates various automotive actuators (outputs).
"""
import time
from typing import Callable, Optional
from dataclasses import dataclass
from enum import Enum


class ActuatorStatus(Enum):
    """Actuator operational status"""
    OFF = "off"
    ON = "on"
    TRANSITIONING = "transitioning"
    ERROR = "error"


@dataclass
class ActuatorState:
    """Generic actuator state"""
    status: ActuatorStatus
    power_level: float  # 0-100%
    current_draw: float  # Amps
    
    def to_dict(self) -> dict:
        return {
            "status": self.status.value,
            "power_level": self.power_level,
            "current_draw": round(self.current_draw, 2)
        }


class Actuator:
    """Base class for all actuators"""
    
    def __init__(self, name: str, max_current: float = 10.0):
        self.name = name
        self.max_current = max_current
        self.status = ActuatorStatus.OFF
        self.power_level = 0.0
        self.update_callbacks = []
        
    def turn_on(self, power_level: float = 100.0):
        """Turn on actuator"""
        self.status = ActuatorStatus.ON
        self.power_level = max(0, min(100, power_level))
        self._notify_update()
        
    def turn_off(self):
        """Turn off actuator"""
        self.status = ActuatorStatus.OFF
        self.power_level = 0
        self._notify_update()
        
    def set_power(self, level: float):
        """Set power level (0-100%)"""
        if level <= 0:
            self.turn_off()
        else:
            self.turn_on(level)
            
    def get_current_draw(self) -> float:
        """Calculate current draw based on power level"""
        return (self.power_level / 100) * self.max_current
        
    def get_state(self) -> ActuatorState:
        """Get current actuator state"""
        return ActuatorState(
            status=self.status,
            power_level=self.power_level,
            current_draw=self.get_current_draw()
        )
        
    def on_update(self, callback: Callable):
        """Register update callback"""
        self.update_callbacks.append(callback)
        
    def _notify_update(self):
        """Notify callbacks of state update"""
        state = self.get_state()
        for callback in self.update_callbacks:
            try:
                callback(self.name, state)
            except Exception as e:
                print(f"Error in actuator callback: {e}")
                
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "state": self.get_state().to_dict(),
            "max_current": self.max_current
        }


class Headlights(Actuator):
    """
    Headlight Actuator
    
    Controls the vehicle headlights with multiple modes.
    Modern vehicles use LED or HID, older use halogen.
    """
    
    class Mode(Enum):
        OFF = "off"
        PARKING = "parking"  # DRL or position lights
        LOW_BEAM = "low_beam"
        HIGH_BEAM = "high_beam"
    
    def __init__(self):
        super().__init__("Headlights", max_current=15.0)
        self.mode = self.Mode.OFF
        self.left_on = False
        self.right_on = False
        self.drl_on = False  # Daytime running lights
        
        # Power levels for each mode (watts)
        self.power_levels = {
            self.Mode.OFF: 0,
            self.Mode.PARKING: 10,  # ~5W per side
            self.Mode.LOW_BEAM: 55,  # Standard H7 bulb
            self.Mode.HIGH_BEAM: 110  # Both high and low
        }
        
    def set_mode(self, mode: Mode):
        """Set headlight mode"""
        self.mode = mode
        if mode == self.Mode.OFF:
            self.turn_off()
            self.left_on = False
            self.right_on = False
        else:
            power = (self.power_levels[mode] / self.power_levels[self.Mode.HIGH_BEAM]) * 100
            self.turn_on(power)
            self.left_on = True
            self.right_on = True
        self._notify_update()
        
    def flash(self):
        """Flash high beams (momentary)"""
        current_mode = self.mode
        self.set_mode(self.Mode.HIGH_BEAM)
        # In real implementation, would return after brief delay
        return current_mode
        
    def to_dict(self) -> dict:
        base = super().to_dict()
        base["mode"] = self.mode.value
        base["left_on"] = self.left_on
        base["right_on"] = self.right_on
        base["drl_on"] = self.drl_on
        return base


class TailLights(Actuator):
    """
    Tail Light Actuator
    
    Controls rear lights including tail lights, brake lights, and reverse lights.
    """
    
    def __init__(self):
        super().__init__("Tail Lights", max_current=8.0)
        self.tail_on = False
        self.brake_on = False
        self.reverse_on = False
        self.left_turn = False
        self.right_turn = False
        
    def set_tail_lights(self, on: bool):
        """Set tail lights (follows headlights)"""
        self.tail_on = on
        self._update_power()
        
    def set_brake_lights(self, on: bool):
        """Set brake lights"""
        self.brake_on = on
        self._update_power()
        
    def set_reverse_lights(self, on: bool):
        """Set reverse lights"""
        self.reverse_on = on
        self._update_power()
        
    def set_turn_signals(self, left: bool, right: bool):
        """Set rear turn signals"""
        self.left_turn = left
        self.right_turn = right
        self._update_power()
        
    def _update_power(self):
        """Update power based on what's on"""
        # Estimate total power
        power = 0
        if self.tail_on:
            power += 20
        if self.brake_on:
            power += 50  # Brakes are brighter
        if self.reverse_on:
            power += 20
        if self.left_turn or self.right_turn:
            power += 20
            
        if power > 0:
            self.turn_on(min(100, power))
        else:
            self.turn_off()
            
    def to_dict(self) -> dict:
        base = super().to_dict()
        base["tail_on"] = self.tail_on
        base["brake_on"] = self.brake_on
        base["reverse_on"] = self.reverse_on
        base["left_turn"] = self.left_turn
        base["right_turn"] = self.right_turn
        return base


class WiperMotor(Actuator):
    """
    Wiper Motor Actuator
    
    Controls windshield wiper motor speed and position.
    """
    
    class Speed(Enum):
        OFF = "off"
        INTERMITTENT = "intermittent"
        LOW = "low"
        HIGH = "high"
    
    def __init__(self):
        super().__init__("Wiper Motor", max_current=6.0)
        self.speed = self.Speed.OFF
        self.position = 0  # 0-180 degrees
        self.parked = True
        self._sweep_direction = 1  # 1 = up, -1 = down
        self._last_update = time.time()
        
        # Speed in degrees per second
        self.sweep_speeds = {
            self.Speed.OFF: 0,
            self.Speed.INTERMITTENT: 60,
            self.Speed.LOW: 90,
            self.Speed.HIGH: 180
        }
        
    def set_speed(self, speed: Speed):
        """Set wiper speed"""
        self.speed = speed
        if speed == self.Speed.OFF:
            self.turn_off()
        else:
            power_map = {
                self.Speed.INTERMITTENT: 30,
                self.Speed.LOW: 60,
                self.Speed.HIGH: 100
            }
            self.turn_on(power_map.get(speed, 0))
        self.parked = (speed == self.Speed.OFF and self.position < 10)
        self._notify_update()
        
    def update(self):
        """Update wiper position (call this in animation loop)"""
        if self.speed == self.Speed.OFF:
            # Return to park position
            if self.position > 0:
                self.position = max(0, self.position - 5)
                if self.position == 0:
                    self.parked = True
            return
            
        current_time = time.time()
        dt = current_time - self._last_update
        self._last_update = current_time
        
        # Calculate position change
        degrees_per_sec = self.sweep_speeds[self.speed]
        delta = degrees_per_sec * dt * self._sweep_direction
        
        self.position += delta
        
        # Reverse at limits
        if self.position >= 180:
            self.position = 180
            self._sweep_direction = -1
        elif self.position <= 0:
            self.position = 0
            self._sweep_direction = 1
            # For intermittent, pause at park
            if self.speed == self.Speed.INTERMITTENT:
                self._last_update = current_time + 2  # Add delay
                
        self.parked = False
        
    def single_wipe(self):
        """Execute a single wipe cycle"""
        self.set_speed(self.Speed.LOW)
        # In real implementation, would auto-return to off
        
    def to_dict(self) -> dict:
        base = super().to_dict()
        base["speed"] = self.speed.value
        base["position"] = round(self.position, 1)
        base["parked"] = self.parked
        return base


class Horn(Actuator):
    """
    Horn Actuator
    
    Simple on/off actuator for the vehicle horn.
    """
    
    def __init__(self):
        super().__init__("Horn", max_current=15.0)
        self.is_honking = False
        self._honk_start = None
        
    def honk(self, duration: float = None):
        """Sound the horn"""
        self.is_honking = True
        self._honk_start = time.time()
        self.turn_on(100)
        
    def release(self):
        """Stop horn"""
        self.is_honking = False
        self._honk_start = None
        self.turn_off()
        
    def get_honk_duration(self) -> float:
        """Get current honk duration in seconds"""
        if self._honk_start:
            return time.time() - self._honk_start
        return 0
        
    def to_dict(self) -> dict:
        base = super().to_dict()
        base["is_honking"] = self.is_honking
        base["honk_duration"] = round(self.get_honk_duration(), 2)
        return base


class FuelPump(Actuator):
    """
    Fuel Pump Actuator
    
    Controls the electric fuel pump.
    """
    
    def __init__(self):
        super().__init__("Fuel Pump", max_current=8.0)
        self.pressure_bar = 0
        self.target_pressure = 4.0  # Typical fuel rail pressure
        
    def prime(self):
        """Prime fuel system (key on, engine off)"""
        self.turn_on(50)
        # Build pressure
        self.pressure_bar = 3.0
        
    def run(self):
        """Run pump at normal operating level"""
        self.turn_on(80)
        self.pressure_bar = self.target_pressure
        
    def stop(self):
        """Stop fuel pump"""
        self.turn_off()
        # Pressure slowly drops
        self.pressure_bar = max(0, self.pressure_bar - 0.5)
        
    def to_dict(self) -> dict:
        base = super().to_dict()
        base["pressure_bar"] = round(self.pressure_bar, 2)
        base["target_pressure"] = self.target_pressure
        return base
