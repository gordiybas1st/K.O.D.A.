#pragma once
#include "control.h"
// FL, FR, RL, RR: отведение, бедро, колено. Заполнять только по протоколам.
constexpr Axis axes[12] = {};
constexpr Pose poses[] = {{"stand",{},false},{"sit",{},false},{"lie",{},false},
    {"step_forward",{},false},{"step_back",{},false},{"turn_left",{},false},{"turn_right",{},false}};
constexpr bool powerTestPassed=false; // M-T05, 12 каналов
constexpr bool useBattery=false; // false только при лабораторном питании
constexpr float dividerRatio=0; // U пакета / U на GPIO1 после калибровки
constexpr int minPackMv=0; // дополнительный порог, не заменяет контроль каждой ячейки
constexpr float maxTiltDeg=0; // 0 запрещает запуск платформы
constexpr float rollZero=0, pitchZero=0;
constexpr bool useDisplay=false; // SPI ST7789 240×320, без смещения
constexpr bool useWifi=false; // изолированная точка доступа, только mini12
