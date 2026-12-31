# BallTracker

OpenSportSense's experimental sideline ball-following phone mount.

## Rev B hardware (current)

The [hardware/rev-b](hardware/rev-b) folder contains the current nominal-6V-input carrier PCB, KiCad project, all-through-hole BOM, wiring/pin map, verification reports, board previews and fabrication ZIP. It uses the same removable 30-pin ESP32-WROOM development board as the PassRing carrier, a socketed TB6612FNG breakout and a small brushed DC gearmotor with quadrature encoder. The motor is separate from the electronics carrier. The battery rail feeds the motor driver through the motor cutoff; a separate 5V buck-boost regulator powers the ESP32. A 4 × AAA pack or a protected single-cell LiPo with a suitable external 6V converter can connect to the same input.

- [Fabrication ZIP](hardware/rev-b/BallTracker-rev-b-gerbers.zip)
- [Assembly, fit and bring-up directions](hardware/rev-b/README.md)
- [Schematic PDF](hardware/rev-b/preview/schematic.pdf)
- [Component list](hardware/rev-b/BOM.csv)
- [Firmware interface and tracking plan](firmware/README.md)

Rev B is an engineering prototype, not a child-ready device. KiCad checks pass; physical motor/driver fit, power integrity, thermal behavior, mechanism, firmware and tracking latency still require bench validation.

The original regulated-5V-input [Rev A](hardware/rev-a) design remains available for reference. Do not order Rev A for a nominal 6V source.

## System concept

Phone camera → local Wi-Fi video stream → laptop ball detector → latest ball center and confidence → pan command over local Wi-Fi → ESP32 motor controller → H-bridge → DC gearmotor → phone turntable.

The ESP32 owns the encoder/position control, motion limits, and stop behavior; the laptop is responsible for vision and the outer tracking loop. The phone does not need to run the detector. BLE can be an alternate command transport later.

The phone's mass is carried by a turntable bearing. The motor drives a printed gear or belt, rather than supporting the phone directly. A guarded mechanism, stability testing, and restrained motion are required before sideline deployment.
