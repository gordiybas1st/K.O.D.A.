"""Исполняемая модель переходов Motion. Аппаратные драйверы реализуются после стенда."""
from dataclasses import dataclass
from enum import Enum, auto


class State(Enum):
    BOOT = auto()
    CALIBRATION = auto()
    IDLE = auto()
    STAND = auto()
    SIT = auto()
    LIE = auto()
    WALK = auto()
    TURN = auto()
    SAFE_STOP = auto()
    LOW_BATTERY = auto()
    FAULT = auto()
    EMERGENCY_STOP = auto()


@dataclass
class Motion:
    state: State = State.BOOT
    deadline_ms: int = 0

    def initialize(self, calibrated):
        if self.state is State.BOOT:
            self.state = State.IDLE if calibrated else State.CALIBRATION

    def local_reset(self, healthy, motor_power_off):
        if healthy and motor_power_off:
            self.state = State.BOOT
            self.deadline_ms = 0

    def update(self, now_ms, emergency=False, fault=False, low_cell=False):
        if emergency:
            self.state = State.EMERGENCY_STOP
        elif self.state is State.EMERGENCY_STOP:
            return
        elif fault or self.state is State.FAULT:
            self.state = State.FAULT
        elif low_cell:
            self.state = State.LOW_BATTERY
        elif self.state in (State.WALK, State.TURN, State.STAND) and now_ms >= self.deadline_ms:
            self.state = State.SAFE_STOP

    def accept(self, action, now_ms, locally_armed):
        self.update(now_ms)
        allowed = {
            State.IDLE: {"stand": State.STAND},
            State.STAND: {"stand": State.STAND, "walk_forward": State.WALK, "turn": State.TURN,
                          "sit": State.SIT, "lie": State.LIE},
            State.WALK: {"walk_forward": State.WALK, "stand": State.STAND},
            State.TURN: {"turn": State.TURN, "stand": State.STAND},
            State.SIT: {"stand": State.STAND},
            State.LIE: {"stand": State.STAND},
        }
        if action == "stop" and self.state in allowed:
            self.state = State.SAFE_STOP
            return True
        if not locally_armed or action not in allowed.get(self.state, {}):
            return False
        self.state = allowed[self.state][action]
        self.deadline_ms = now_ms + 200
        return True
