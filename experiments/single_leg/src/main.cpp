// Стенд, 3 оси. Заменять нули только значениями, утверждёнными для конкретной лапы.
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

struct AxisLimits { uint16_t low, center, high, maxStepUs; };
constexpr AxisLimits limits[3] = {{0,0,0,0}, {0,0,0,0}, {0,0,0,0}};
constexpr uint8_t oePin = 17;
constexpr uint8_t permitPin = 42; // НО контакт разрешения на землю
constexpr uint32_t leaseMs = 180;
Adafruit_PWMServoDriver pwm(0x40, Wire);
uint16_t actual[3], targets[3];
uint32_t lastCommand = 0, lastStep = 0;
bool ready = false, active = false, released = false;
char line[48];
size_t used = 0;
bool discard = false;

void disableOutput() {
    digitalWrite(oePin, HIGH);
    active = false;
    released = false;
}

bool writePulse(uint8_t channel, uint16_t us) {
    return pwm.setPWM(channel, 0, (us * 4096UL + 10000UL) / 20000UL) == 0;
}

void setup() {
    digitalWrite(oePin, HIGH);
    pinMode(oePin, OUTPUT);
    disableOutput();
    pinMode(permitPin, INPUT_PULLUP);
    Serial.begin(115200);
    Wire.begin(8, 9);
    Wire.setTimeOut(10);
    if (!pwm.begin()) return;
    pwm.setPWMFreq(50);
    for (uint8_t channel = 0; channel < 16; ++channel)
        if (pwm.setPWM(channel, 0, 4096) != 0) return;
    for (const auto &axis : limits)
        if (!axis.low || axis.low >= axis.center || axis.center >= axis.high ||
            axis.high >= 20000 || !axis.maxStepUs || axis.maxStepUs > axis.high-axis.low) return;
    ready = true;
}

void command() {
    unsigned pulse[3];
    char extra;
    if (!ready || digitalRead(permitPin) != LOW || !released ||
        sscanf(line, "P %u %u %u %c", &pulse[0], &pulse[1], &pulse[2], &extra) != 3) {
        disableOutput();
        return;
    }
    for (unsigned i = 0; i < 3; ++i) {
        if (pulse[i] < limits[i].low || pulse[i] > limits[i].high ||
            (!active && pulse[i] != limits[i].center)) {
            disableOutput();
            return;
        }
    }
    for (unsigned i = 0; i < 3; ++i) {
        targets[i] = pulse[i];
        if (!active) {
            actual[i] = limits[i].center;
            if (!writePulse(i, actual[i])) { disableOutput(); return; }
        }
    }
    lastCommand = millis();
    active = true;
    digitalWrite(oePin, LOW);
}

void loop() {
    if (digitalRead(permitPin) == HIGH) {
        disableOutput();
        released = true;
    } else if (active && millis() - lastCommand >= leaseMs) {
        disableOutput();
    }
    if (Serial.available()) {
        const char ch = Serial.read();
        if (ch == '\n') {
            line[used] = 0;
            if (!discard) command();
            discard = false;
            used = 0;
        } else if (ch != '\r' && !discard) {
            if (used < sizeof(line)-1) line[used++] = ch;
            else { discard = true; disableOutput(); }
        }
    }
    if (active && millis() - lastStep >= 20) {
        lastStep = millis();
        for (unsigned i=0; i<3; ++i) {
            int delta = int(targets[i]) - actual[i];
            int limit = limits[i].maxStepUs;
            actual[i] += constrain(delta, -limit, limit);
            if (!writePulse(i, actual[i])) { disableOutput(); break; }
        }
    }
    static uint32_t previous = 0;
    if (millis() - previous >= 50) {
        previous = millis();
        Serial.printf("%lu,%d,%u,%u\n", (unsigned long)previous, active,
                      analogReadMilliVolts(1), analogReadMilliVolts(6));
    }
}
