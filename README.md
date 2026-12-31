# BallTracker

OpenSportSense's experimental sideline ball-following phone mount.

## Rev A hardware

The [hardware/rev-a](hardware/rev-a) folder contains the first carrier PCB, KiCad project, all-through-hole BOM, wiring/pin map, verification reports, board previews and fabrication ZIP. It uses the same removable 30-pin ESP32-WROOM development board as the PassRing carrier, a socketed TB6612FNG breakout and a small brushed DC gearmotor with quadrature encoder. The motor is separate from the electronics carrier.

- [Fabrication ZIP](hardware/rev-a/BallTracker-rev-a-gerbers.zip)
- [Assembly, fit and bring-up directions](hardware/rev-a/README.md)
- [Schematic PDF](hardware/rev-a/preview/schematic.pdf)
- [Component list](hardware/rev-a/BOM.csv)
- [Firmware interface and tracking plan](firmware/README.md)

Rev A is an engineering prototype, not a child-ready device. KiCad checks pass; physical motor/driver fit, power integrity, thermal behavior, mechanism, firmware and tracking latency still require bench validation.

## System concept

Phone camera → local Wi-Fi video stream → laptop ball detector → latest ball center and confidence → pan command over local Wi-Fi → ESP32 motor controller → H-bridge → DC gearmotor → phone turntable.

The ESP32 owns the encoder/position control, motion limits, and stop behavior; the laptop is responsible for vision and the outer tracking loop. The phone does not need to run the detector. BLE can be an alternate command transport later.

The phone's mass is carried by a turntable bearing. The motor drives a printed gear or belt, rather than supporting the phone directly. A guarded mechanism, stability testing, and restrained motion are required before sideline deployment.
