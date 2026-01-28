"""
Stalk Module Simulators
Simulates steering column stalk controls for turn signals, wipers, and lights.
"""
from typing import Callable, Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import time


class TurnSignalPosition(Enum):
    """Turn signal stalk positions"""
    OFF = 0
    LEFT = 1
    RIGHT = 2
    LEFT_LANE_CHANGE = 3  # Momentary left
    RIGHT_LANE_CHANGE = 4  # Momentary right


class WiperPosition(Enum):
    """Wiper stalk positions"""
    OFF = 0
    INTERMITTENT_1 = 1
    INTERMITTENT_2 = 2
    INTERMITTENT_3 = 3
    LOW = 4
    HIGH = 5
    SINGLE_WIPE = 6  # Momentary


class LightPosition(Enum):
    """Light switch positions"""
    OFF = 0
    PARKING = 1  # Also called position lights
    LOW_BEAM = 2  # Dipped headlights
    HIGH_BEAM = 3  # Full beam
    AUTO = 4  # Automatic lights


@dataclass
class StalkState:
    """Current state of all stalks"""
    turn_signal: TurnSignalPosition = TurnSignalPosition.OFF
    wiper: WiperPosition = WiperPosition.OFF
    light: LightPosition = LightPosition.OFF
    hazard: bool = False
    flash_to_pass: bool = False
    rear_wiper: bool = False
    front_washer: bool = False
    rear_washer: bool = False
    
    def to_dict(self) -> dict:
        return {
            "turn_signal": self.turn_signal.name,
            "turn_signal_value": self.turn_signal.value,
            "wiper": self.wiper.name,
            "wiper_value": self.wiper.value,
            "light": self.light.name,
            "light_value": self.light.value,
            "hazard": self.hazard,
            "flash_to_pass": self.flash_to_pass,
            "rear_wiper": self.rear_wiper,
            "front_washer": self.front_washer,
            "rear_washer": self.rear_washer
        }


class TurnSignalStalk:
    """
    Turn Signal Stalk Simulator
    
    Physical behavior:
    - Push down = Left turn signal (latches)
    - Push up = Right turn signal (latches)
    - Light push = Lane change (momentary, 3 blinks)
    - Center = Off
    """
    
    def __init__(self, on_change: Callable[[TurnSignalPosition], None] = None):
        self.position = TurnSignalPosition.OFF
        self.on_change = on_change
        self._lane_change_start = None
        self._lane_change_blinks = 0
        
    def set_position(self, position: TurnSignalPosition):
        """Set stalk position"""
        old_position = self.position
        self.position = position
        
        if position in [TurnSignalPosition.LEFT_LANE_CHANGE, TurnSignalPosition.RIGHT_LANE_CHANGE]:
            self._lane_change_start = time.time()
            self._lane_change_blinks = 0
            
        if self.on_change and old_position != position:
            self.on_change(position)
            
    def update(self) -> TurnSignalPosition:
        """Update stalk state (for lane change timing)"""
        if self.position in [TurnSignalPosition.LEFT_LANE_CHANGE, TurnSignalPosition.RIGHT_LANE_CHANGE]:
            # Lane change = 3 blinks (~1.5 seconds)
            if self._lane_change_start and time.time() - self._lane_change_start > 1.5:
                self.set_position(TurnSignalPosition.OFF)
        return self.position
        
    def cancel(self):
        """Cancel turn signal (simulates steering wheel return)"""
        self.set_position(TurnSignalPosition.OFF)
        
    def to_dict(self) -> dict:
        return {
            "position": self.position.name,
            "value": self.position.value,
            "description": self._get_description()
        }
        
    def _get_description(self) -> str:
        descriptions = {
            TurnSignalPosition.OFF: "Turn signals off",
            TurnSignalPosition.LEFT: "Left turn signal active",
            TurnSignalPosition.RIGHT: "Right turn signal active",
            TurnSignalPosition.LEFT_LANE_CHANGE: "Left lane change (momentary)",
            TurnSignalPosition.RIGHT_LANE_CHANGE: "Right lane change (momentary)"
        }
        return descriptions.get(self.position, "Unknown")


class WiperStalk:
    """
    Wiper Stalk Simulator
    
    Physical behavior:
    - Twist ring for intermittent speed settings
    - Push down through positions: INT -> LOW -> HIGH
    - Pull for momentary single wipe
    - Push button for washer
    """
    
    def __init__(self, on_change: Callable[[WiperPosition], None] = None):
        self.position = WiperPosition.OFF
        self.on_change = on_change
        self.intermittent_delay = 2.0  # seconds between wipes
        self._last_wipe = time.time()
        
    def set_position(self, position: WiperPosition):
        """Set wiper stalk position"""
        old_position = self.position
        self.position = position
        
        if self.on_change and old_position != position:
            self.on_change(position)
            
    def set_intermittent_delay(self, delay: float):
        """Set intermittent delay (1-10 seconds typically)"""
        self.intermittent_delay = max(1.0, min(10.0, delay))
        
    def trigger_single_wipe(self):
        """Trigger a single wipe (mist function)"""
        old = self.position
        self.position = WiperPosition.SINGLE_WIPE
        if self.on_change:
            self.on_change(WiperPosition.SINGLE_WIPE)
        # Return to previous position after wipe
        self.position = old
        
    def to_dict(self) -> dict:
        return {
            "position": self.position.name,
            "value": self.position.value,
            "intermittent_delay": self.intermittent_delay,
            "description": self._get_description()
        }
        
    def _get_description(self) -> str:
        descriptions = {
            WiperPosition.OFF: "Wipers off",
            WiperPosition.INTERMITTENT_1: "Intermittent - slow",
            WiperPosition.INTERMITTENT_2: "Intermittent - medium",
            WiperPosition.INTERMITTENT_3: "Intermittent - fast",
            WiperPosition.LOW: "Continuous low speed",
            WiperPosition.HIGH: "Continuous high speed",
            WiperPosition.SINGLE_WIPE: "Single wipe (mist)"
        }
        return descriptions.get(self.position, "Unknown")


class LightSwitch:
    """
    Light Switch Simulator
    
    Can be a stalk or rotary switch depending on vehicle.
    Controls: Parking lights, Low beam, High beam, Auto
    Also includes flash-to-pass (pulling stalk toward driver)
    """
    
    def __init__(self, on_change: Callable[[LightPosition], None] = None):
        self.position = LightPosition.OFF
        self.on_change = on_change
        self.flash_to_pass_active = False
        self.fog_front = False
        self.fog_rear = False
        
    def set_position(self, position: LightPosition):
        """Set light switch position"""
        old_position = self.position
        self.position = position
        
        if self.on_change and old_position != position:
            self.on_change(position)
            
    def flash_to_pass(self, active: bool):
        """Activate/deactivate flash-to-pass"""
        self.flash_to_pass_active = active
        # When flash-to-pass is active, high beams are temporarily on
        # regardless of switch position
        
    def toggle_fog_front(self):
        """Toggle front fog lights"""
        self.fog_front = not self.fog_front
        
    def toggle_fog_rear(self):
        """Toggle rear fog light"""
        self.fog_rear = not self.fog_rear
        
    def get_effective_light_state(self) -> str:
        """Get effective light state considering flash-to-pass"""
        if self.flash_to_pass_active:
            return "high"
        return self.position.name.lower().replace("_", " ")
        
    def to_dict(self) -> dict:
        return {
            "position": self.position.name,
            "value": self.position.value,
            "flash_to_pass": self.flash_to_pass_active,
            "fog_front": self.fog_front,
            "fog_rear": self.fog_rear,
            "effective_state": self.get_effective_light_state(),
            "description": self._get_description()
        }
        
    def _get_description(self) -> str:
        descriptions = {
            LightPosition.OFF: "All lights off",
            LightPosition.PARKING: "Parking/position lights on",
            LightPosition.LOW_BEAM: "Low beam headlights on",
            LightPosition.HIGH_BEAM: "High beam headlights on",
            LightPosition.AUTO: "Automatic light control"
        }
        return descriptions.get(self.position, "Unknown")


class StalkController:
    """
    Master controller for all stalk inputs.
    Coordinates between stalks and provides unified state.
    """
    
    def __init__(self):
        self.turn_signal = TurnSignalStalk(self._on_turn_change)
        self.wiper = WiperStalk(self._on_wiper_change)
        self.light = LightSwitch(self._on_light_change)
        self.hazard_active = False
        self._change_callbacks: List[Callable[[StalkState], None]] = []
        
    def _on_turn_change(self, position: TurnSignalPosition):
        self._notify_change()
        
    def _on_wiper_change(self, position: WiperPosition):
        self._notify_change()
        
    def _on_light_change(self, position: LightPosition):
        self._notify_change()
        
    def _notify_change(self):
        """Notify all callbacks of state change"""
        state = self.get_state()
        for callback in self._change_callbacks:
            try:
                callback(state)
            except Exception as e:
                print(f"Error in stalk change callback: {e}")
                
    def on_change(self, callback: Callable[[StalkState], None]):
        """Register callback for any stalk change"""
        self._change_callbacks.append(callback)
        
    def toggle_hazard(self):
        """Toggle hazard lights"""
        self.hazard_active = not self.hazard_active
        self._notify_change()
        
    def get_state(self) -> StalkState:
        """Get current state of all stalks"""
        return StalkState(
            turn_signal=self.turn_signal.position,
            wiper=self.wiper.position,
            light=self.light.position,
            hazard=self.hazard_active,
            flash_to_pass=self.light.flash_to_pass_active,
            rear_wiper=False,  # Would be separate control
            front_washer=False,
            rear_washer=False
        )
        
    def to_dict(self) -> dict:
        return {
            "state": self.get_state().to_dict(),
            "turn_signal": self.turn_signal.to_dict(),
            "wiper": self.wiper.to_dict(),
            "light": self.light.to_dict()
        }
