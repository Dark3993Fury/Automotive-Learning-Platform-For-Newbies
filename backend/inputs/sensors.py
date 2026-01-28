"""
Sensor Simulators
Simulates various automotive sensors.
"""
import random
import time
from typing import Callable, Optional
from dataclasses import dataclass
from enum import Enum
import math


@dataclass
class SensorReading:
    """Generic sensor reading"""
    value: float
    unit: str
    timestamp: float
    raw_value: int  # Raw ADC/digital value
    status: str = "ok"
    
    def to_dict(self) -> dict:
        return {
            "value": self.value,
            "unit": self.unit,
            "timestamp": self.timestamp,
            "raw_value": self.raw_value,
            "status": self.status
        }


class SensorStatus(Enum):
    """Sensor operational status"""
    OK = "ok"
    WARNING = "warning"
    ERROR = "error"
    NOT_AVAILABLE = "not_available"


class Sensor:
    """Base class for all sensors"""
    
    def __init__(self, name: str, unit: str, min_val: float, max_val: float):
        self.name = name
        self.unit = unit
        self.min_value = min_val
        self.max_value = max_val
        self.current_value = min_val
        self.status = SensorStatus.OK
        self.noise_level = 0.01  # ±1% noise
        self.update_callbacks = []
        
    def read(self) -> SensorReading:
        """Read current sensor value with realistic noise"""
        noise = random.uniform(-self.noise_level, self.noise_level) * (self.max_value - self.min_value)
        noisy_value = self.current_value + noise
        noisy_value = max(self.min_value, min(self.max_value, noisy_value))
        
        # Calculate raw value (simulate 10-bit ADC)
        raw = int((noisy_value - self.min_value) / (self.max_value - self.min_value) * 1023)
        
        return SensorReading(
            value=round(noisy_value, 2),
            unit=self.unit,
            timestamp=time.time(),
            raw_value=raw,
            status=self.status.value
        )
        
    def set_value(self, value: float):
        """Set sensor value (for simulation)"""
        self.current_value = max(self.min_value, min(self.max_value, value))
        self._notify_update()
        
    def on_update(self, callback: Callable):
        """Register update callback"""
        self.update_callbacks.append(callback)
        
    def _notify_update(self):
        """Notify callbacks of value update"""
        reading = self.read()
        for callback in self.update_callbacks:
            try:
                callback(self.name, reading)
            except Exception as e:
                print(f"Error in sensor callback: {e}")
                
    def to_dict(self) -> dict:
        reading = self.read()
        return {
            "name": self.name,
            "reading": reading.to_dict(),
            "min": self.min_value,
            "max": self.max_value,
            "status": self.status.value
        }


class SpeedSensor(Sensor):
    """
    Vehicle Speed Sensor (VSS)
    
    Typically a hall effect sensor on the transmission output shaft
    or wheel speed sensors.
    """
    
    def __init__(self):
        super().__init__("Vehicle Speed", "km/h", 0, 250)
        self.pulses_per_km = 8000  # Typical value
        self._last_update = time.time()
        self._acceleration = 0  # m/s²
        
    def set_acceleration(self, accel: float):
        """Set acceleration for automatic speed update"""
        self._acceleration = accel
        
    def update(self):
        """Update speed based on acceleration"""
        current_time = time.time()
        dt = current_time - self._last_update
        self._last_update = current_time
        
        # v = v0 + a*t (convert m/s² to km/h/s)
        delta_speed = self._acceleration * 3.6 * dt
        new_speed = self.current_value + delta_speed
        self.set_value(new_speed)
        
    def get_pulse_frequency(self) -> float:
        """Get pulse frequency in Hz (for debugging/display)"""
        # pulses/km * km/h / 3600 = pulses/s = Hz
        return self.pulses_per_km * self.current_value / 3600
        
    def to_dict(self) -> dict:
        base = super().to_dict()
        base["pulse_frequency_hz"] = round(self.get_pulse_frequency(), 1)
        base["acceleration"] = self._acceleration
        return base


class TemperatureSensor(Sensor):
    """
    Temperature Sensor
    
    Can represent engine coolant, intake air, ambient, or cabin temperature.
    Typically NTC thermistor or thermocouple.
    """
    
    def __init__(self, name: str = "Engine Coolant", min_temp: float = -40, max_temp: float = 150):
        super().__init__(name, "°C", min_temp, max_temp)
        self._target_temp = 90  # Normal operating temperature
        self._thermal_mass = 0.1  # How fast temperature changes
        
    def set_target(self, target: float):
        """Set target temperature (engine warms up to this)"""
        self._target_temp = max(self.min_value, min(self.max_value, target))
        
    def update(self):
        """Update temperature toward target (thermal simulation)"""
        # Simple exponential approach to target
        diff = self._target_temp - self.current_value
        self.set_value(self.current_value + diff * self._thermal_mass)
        
    def get_resistance(self) -> float:
        """Get approximate sensor resistance (NTC simulation)"""
        # Simplified NTC calculation: R increases as T decreases
        # R = R25 * exp(B * (1/T - 1/T25))
        t_kelvin = self.current_value + 273.15
        r25 = 2000  # 2k ohm at 25°C
        b = 3500  # Beta value
        t25 = 298.15
        resistance = r25 * math.exp(b * (1/t_kelvin - 1/t25))
        return round(resistance, 0)
        
    def to_dict(self) -> dict:
        base = super().to_dict()
        base["target_temp"] = self._target_temp
        base["resistance_ohm"] = self.get_resistance()
        return base


class FuelSensor(Sensor):
    """
    Fuel Level Sensor
    
    Typically a float arm with variable resistor.
    """
    
    def __init__(self, tank_capacity: float = 80):
        super().__init__("Fuel Level", "L", 0, tank_capacity)
        self.tank_capacity = tank_capacity
        self.current_value = tank_capacity * 0.75  # Start at 75% full
        self._consumption_rate = 0  # L/hour
        self._last_update = time.time()
        
    def set_consumption_rate(self, rate: float):
        """Set fuel consumption rate in L/hour"""
        self._consumption_rate = max(0, rate)
        
    def update(self):
        """Update fuel level based on consumption"""
        current_time = time.time()
        dt = (current_time - self._last_update) / 3600  # Convert to hours
        self._last_update = current_time
        
        consumed = self._consumption_rate * dt
        self.set_value(self.current_value - consumed)
        
    def refuel(self, liters: float):
        """Add fuel to tank"""
        self.set_value(self.current_value + liters)
        
    def get_percentage(self) -> float:
        """Get fuel level as percentage"""
        return round((self.current_value / self.tank_capacity) * 100, 1)
        
    def get_range_km(self, avg_consumption: float = 8) -> float:
        """Estimate remaining range in km (assuming L/100km consumption)"""
        if avg_consumption <= 0:
            return 0
        return round((self.current_value / avg_consumption) * 100, 0)
        
    def to_dict(self) -> dict:
        base = super().to_dict()
        base["tank_capacity"] = self.tank_capacity
        base["percentage"] = self.get_percentage()
        base["estimated_range_km"] = self.get_range_km()
        base["consumption_rate"] = self._consumption_rate
        return base


class BrakePressureSensor(Sensor):
    """
    Brake Pressure Sensor
    
    Measures hydraulic pressure in the brake system.
    """
    
    def __init__(self):
        super().__init__("Brake Pressure", "bar", 0, 200)
        self.brake_applied = False
        
    def apply_brake(self, intensity: float):
        """Apply brake with given intensity (0-1)"""
        intensity = max(0, min(1, intensity))
        self.brake_applied = intensity > 0.05
        # Max pressure around 150 bar under hard braking
        self.set_value(intensity * 150)
        
    def release_brake(self):
        """Release brake"""
        self.brake_applied = False
        self.set_value(0)
        
    def to_dict(self) -> dict:
        base = super().to_dict()
        base["brake_applied"] = self.brake_applied
        return base


class RainSensor(Sensor):
    """
    Rain Sensor
    
    Typically optical sensor on windshield that detects water droplets.
    """
    
    def __init__(self):
        super().__init__("Rain Intensity", "%", 0, 100)
        self.wiper_recommendation = "off"
        
    def set_rain_level(self, level: float):
        """Set rain intensity (0-100%)"""
        self.set_value(level)
        self._update_recommendation()
        
    def _update_recommendation(self):
        """Update wiper speed recommendation based on rain"""
        if self.current_value < 5:
            self.wiper_recommendation = "off"
        elif self.current_value < 20:
            self.wiper_recommendation = "intermittent"
        elif self.current_value < 60:
            self.wiper_recommendation = "low"
        else:
            self.wiper_recommendation = "high"
            
    def to_dict(self) -> dict:
        base = super().to_dict()
        base["wiper_recommendation"] = self.wiper_recommendation
        return base
