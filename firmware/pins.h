#pragma once
// BallTracker hardware Rev A, verified against the KiCad net/pin map.
// This header deliberately does not enable any motor output.
namespace balltracker {
constexpr int PWM_A = 25;
constexpr int AIN1 = 26;
constexpr int AIN2 = 27;
constexpr int STBY = 23;
constexpr int ENC_A = 32;
constexpr int ENC_B = 33;
constexpr int LIMIT_L = 18;
constexpr int LIMIT_R = 19;
constexpr int SDA_PIN = 21;
constexpr int SCL_PIN = 22;
}
