# 48V-to-12V (120W) Synchronous Buck Converter — Design Review
- Controller LTC7801 (48 V input, 12 V  10 A output)
- Stackup 4-layer (`F.Cu` powersignal, `In1.Cu` GND, `In2.Cu` GND, `B.Cu` signalGND)
- Key Layout Local `CIN1–CIN4` hot-loop decoupling next to `Q1``Q2`, `3×3` thermal via grid under `U1` Pad 25, and Kelvin sensing across `RS1`.
- Verification ERC 0 errors, DRC 0 errors. Simulation-verified; PCB designed, not fabricated or tested.