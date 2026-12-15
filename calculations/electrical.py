"""Сценарии для проектирования измерений. I_peak и I_run — допущения для PWM шины."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Supply:
    peak_a: float = 2.5
    run_a: float = .6
    servo_v: float = 6.
    aux_w: float = 5.
    battery_v: float = 10.
    efficiency: float = .88

    def case(self, high_current_servos):
        if not 0 <= high_current_servos <= 12:
            raise ValueError("invalid number of servos")
        servo_a = high_current_servos*self.peak_a + (12-high_current_servos)*self.run_a
        output_w = self.servo_v*servo_a+self.aux_w
        input_w = output_w/self.efficiency
        return servo_a, output_w, input_w/self.battery_v, input_w-output_w

if __name__ == "__main__":
    for n in (0,1,3,12):
        print(n, tuple(round(v,2) for v in Supply().case(n)))
