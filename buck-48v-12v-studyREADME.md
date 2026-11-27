# 48 V to 12 V, 120 W Synchronous Buck Converter: Design and Simulation Study

> DRAFT for review. Check every number against the logs in `results/logs/` before publishing.

Open-loop synchronous buck power stage designed from specs and simulated in LTspice. The study covers
loss analysis, a switch-node voltage-spike investigation (258 V reduced to about 106 V at 48 V input and about 116 V at 60 V input in simulation; with the selected 150 V MOSFET and a simplified model, 85 V and 95 V),
and a gate-coupling problem found at the MOSFET's minimum threshold voltage and fixed with a gate diode.
Simulation only; no hardware has been built or measured.

## Specification

| Item | Value |
|---|---|
| Input voltage | 48 V nominal, also checked at 60 V |
| Output | 12 V, 10 A (120 W) |
| Switching frequency | 200 kHz |
| Topology | Synchronous buck, same MOSFET on both sides |
| MOSFET | Infineon BSC077N12NS3 (120 V) |

## Final component values (final circuit)

| Part | Value |
|---|---|
| L1 | 20 uH, 10 mOhm DCR |
| C1 (output) | 100 uF, 10 mOhm ESR |
| C2 (input) | 100 uF, 10 mOhm ESR |
| Input loop inductance (L2) | 2 nH |
| High-side gate resistor R1 | 10 Ohm |
| Low-side gate resistor R2 | 10 Ohm, with a diode in parallel (anode at the gate, cathode at the driver) |
| Programmed dead time | about 130 ns |
| M1 on-time | 1.22 us at 48 V, 0.94 us at 60 V |
| Snubber across low-side FET | 0.5 Ohm in series with 3.3 nF |

## Method

- Hand design of duty cycle, inductor ripple, capacitor ripple and loss budget, then LTspice transient simulation.
- Steady-state runs start from initial conditions near the operating point, to avoid LC start-up ringing.
- Efficiency is corrected for the change in energy stored in L1 and C1 over the measurement window
  (Pin_corrected = Pin - dE/dt), because an open-loop LC filter keeps ringing for milliseconds at light load.
- Efficiency excludes gate-drive power (the gate supplies are separate sources). Estimate:
  66 nC x 12 V x 200 kHz x 2 FETs = about 0.32 W.

## Results

### 1. Start-up
Without soft start the output overshoots to about 18 V (about 50 percent), as expected for a lightly damped
LC filter (Q about 2.7 at full load). A 2 ms input ramp reduces the peak to about 12.3 V.
(Values read from plots.)

### 2. Switch-node voltage spike study (earlier circuit, before the gate diode)

The unsnubbed design showed a switch-node peak of about 258 V on a 120 V device (48 V in, full load).
Changes were applied one at a time. Efficiency in this table comes from short measurement windows and is
not energy-corrected (about +/- 0.3 points).

| Run | Change | Switch-node peak (V) | Efficiency (%) |
|---|---|---|---|
| A | Baseline: 5 nH loop, 10 Ohm gate, no snubber | 258.2 | 93.86 |
| B | Loop inductance 2 nH | 233.3 | 93.69 |
| C | High-side gate resistor 22 Ohm | 194.5 | 80.58 |
| D | Snubber 3 Ohm + 1.5 nF (5 nH loop) | 179.5 | 93.42 |
| E | 2 nH loop + snubber 3 Ohm + 1.5 nF | 167.5 | 93.36 |
| F | 2 nH + snubber 2 Ohm + 1.5 nF | 148.8 | 93.37 |
| G | 2 nH + snubber 2 Ohm + 3.3 nF | 139.8 | 92.86 |
| H | 2 nH + snubber 1 Ohm + 3.3 nF | 105.2 | 92.90 |
| I | 2 nH + snubber 0.5 Ohm + 3.3 nF | 96.1 | 92.93 |

Findings:
- Loop inductance helped modestly; the snubber, and especially lowering its resistance, did most of the work.
- Snubber loss follows C x V^2 x f (about 1.5 W for 3.3 nF at 48 V), independent of its resistance.
- A 22 Ohm gate resistor lowered the spike but efficiency collapsed. The gate RC time constant
  (about 4.3 nF x 23 Ohm = 99 ns) is close to the 130 ns dead time, so cross-conduction is the likely cause.
  This was not confirmed by plotting the gate voltages.
- The spike shrank as load current fell (about 96 V at 10 A to about 55 V at 1 A).

### 3. Gate coupling at the minimum threshold, and the fix

The datasheet gives VGS(th) = 2 V min, 3 V typ, 4 V max. A first check at 3 V found no time with both gate-source
voltages above threshold. Repeating it at the 2 V minimum found a small overlap. M2's gate (which should be off)
rose to about 2.4 to 2.8 V while M1 turned on, consistent with dv/dt coupling through the gate-drain capacitance.
Full load, 48 V in, 1 ns timestep, measured over the last 20 us:

| Run | Change | Time both gates above 2 V (s) | Peak M2 gate during M1 turn-on (V) | Efficiency (%) |
|---|---|---|---|---|
| 1 | 130 ns dead time, no diode | 3.64e-8 | 2.81 | 93.08 |
| 2 | 200 ns dead time, no diode | 2.42e-8 | 2.39 | 91.91 |
| 3 | 130 ns dead time, diode across R2 | 0 | 0.83 | 92.14 |

Findings:
- The overlap did not depend on the timestep (5 ns versus 1 ns gave nearly the same result).
- Longer dead time reduced the overlap only slightly and cost about 1.2 points of efficiency.
- A diode across the low-side gate resistor removed the overlap and cut the gate bump to 0.83 V,
  at a cost of about 1 point of efficiency. A likely reason (not verified) is that M2 now turns off sooner,
  so the effective gap before M1 turns on is longer. Retuning M2's on-time may recover part of this.
- Runs 1 to 3 are single runs at one operating point.

### 4. Final circuit results (with gate diode)

48 V input, load sweep (energy-corrected efficiency, 1 ns timestep, 200 to 300 us window):

| Rload | Iout (approx.) | Pin (W) | Pout (W) | Efficiency (%) | Switch-node peak (V) | Time both gates above 2 V (s) | Peak M2 gate during M1 turn-on (V) |
|---|---|---|---|---|---|---|---|
| 6 Ohm | 2.1 A | 28.2 | 26.1 | 92.6 | 57.2 | 0 | 0.82 |
| 3 Ohm | 4.1 A | 54.8 | 50.8 | 92.7 | 71.6 | 0 | 0.82 |
| 2.4 Ohm | 5.1 A | 68.1 | 63.1 | 92.6 | 78.1 | 0 | 0.83 |
| 1.5 Ohm | 8.1 A | 107.6 | 99.4 | 92.3 | 95.6 | 0 | 0.83 |
| 1.2 Ohm | 10.1 A | 133.7 | 123.1 | 92.1 | 105.6 | 0 | 0.83 |

60 V input, full load (on-time retuned so the output is about 11.9 V):

| Vin | Pin (W) | Pout (W) | Efficiency (%) | Switch-node peak (V) | Time both gates above 2 V (s) | Peak M2 gate during M1 turn-on (V) |
|---|---|---|---|---|---|---|
| 60 V | 131.5 | 118.8 | 90.4 | 116.4 | 0 | 0.83 |

Findings:
- No time with both gates above 2 V at any load, at 48 V or 60 V. The M2 gate peaks at about 0.82 to 0.83 V.
- Efficiency is 92.1 to 92.7 percent from 2 A to 10 A at 48 V (about 1 point below the circuit without the gate diode),
  and 90.4 percent at 60 V.
- The switch-node peak is about 10 V higher than in the circuit without the gate diode
  (105.6 V versus about 96 V at 48 V, and 116.4 V versus about 105 V at 60 V). The cause was not verified.
  One possibility is the longer gap before M1 turns on, which gives more body-diode conduction before reverse recovery.
  The gate fix therefore trades voltage margin and about 1 point of efficiency for a clean gate.
- At 60 V the peak is within 3 percent of the 120 V device rating. This is too little margin, and real
  layout parasitics will add to it, so the board design needs a higher-rated MOSFET or a restricted input range.
- The peak rises with load current (57 V at 2 A to 106 V at 10 A).

### 5. Earlier load sweep (before the gate diode, for reference)

Energy-corrected, 48 V in. These points were measured on the earlier circuit and show how efficiency varied with load.

| Rload | Iout (approx.) | Pin (W) | Pout (W) | Efficiency (%) |
|---|---|---|---|---|
| 1.2 Ohm | 10.1 A | 132.5 | 123.3 | 93.0 |
| 1.5 Ohm | 8.1 A | 106.7 | 99.5 | 93.2 |
| 2.4 Ohm | 5.1 A | 67.5 | 63.1 | 93.5 |
| 3 Ohm | 4.1 A | 54.4 | 50.8 | 93.5 |
| 6 Ohm | 2.1 A | 28.1 | 26.1 | 93.1 |

A 12 Ohm point (1.1 A) was excluded: its implied loss was lower than the snubber loss alone.
At 60 V input and full load the earlier circuit gave 90.8 percent (not energy-corrected).

### 6. Datasheet values used (BSC077N12NS3)

| Parameter | Value |
|---|---|
| VDS max | 120 V |
| VGS(th) | 2 V min, 3 V typ, 4 V max |
| RDS(on) at 10 V, 50 A | 6.6 mOhm typ, 7.7 mOhm max (25 C) |
| Qg (10 V) | 66 nC typ |
| Ciss / Coss | 4300 pF / 550 pF |
| Qrr (VR 60 V, IF 25 A, 100 A/us) | 264 nC typ |

### 7. Hand loss budget versus simulation (earlier circuit, full load, 48 V)

Estimates, roughly +/- 50 percent each. The reverse-recovery figure uses datasheet test conditions that
differ from the simulated switching edge.

| Item | Estimate (W) |
|---|---|
| MOSFET conduction (7.7 mOhm, 25 C to hot) | 0.8 to 1.3 |
| L1 DCR | 1.0 |
| C2 ESR | 0.2 |
| Dead-time body-diode conduction | 0.4 |
| Reverse recovery (264 nC x 48 V x 200 kHz) | about 2.5 |
| Coss | 0.1 to 0.3 |
| Snubber (C x V^2 x f) | 1.5 |
| Identified total | about 6.5 to 7.2 |
| Simulated total loss | 9.2 |

About 2 to 2.7 W is unaccounted for (gate-edge overlap loss and model differences).

### 8. Selected parts: BSC093N15NS5 (Infineon simplified Level 0 model)

Circuit: 22 uH inductor (5 mOhm series resistance), 70 uF output (1 mOhm), 20 uF input (1 mOhm), 6 Ohm gate resistors,
dead times of about 55 ns and 50 ns (the controller datasheet's delays), snubber and gate diode kept from the final
circuit (confirmed present in the schematic). The detailed Level 1 model (BSC093N15NS5_L1) failed to converge at the first
time step, so Infineon's simplified Level 0 model was used. Steady-state measurement window 900 us to 1 ms
(stored-energy drift about 0.007 W, so the run had settled), 1 ns maximum timestep.

| Vin | Vout / Iout | Pin (W) | Pout (W) | Efficiency | Switch-node peak (V) | Time both gates above 3 V (s) | Peak off-gate (V) |
|---|---|---|---|---|---|---|---|
| 48 V | about 11.8 V / 9.8 A | 121.1 | 115.7 | 95.5 % (about 95.0 % with sense resistor 0.48 W and gate drive 0.13 W added, both estimates) | 84.9 | 0 | 0.90 |
| 60 V | about 12.15 V / 10.1 A | 129.9 | 123.0 | 94.7 % (about 94.2 % with sense resistor 0.51 W and gate drive 0.13 W added, both estimates) | 94.7 | 0 | 0.91 |

Several things changed together relative to sections 3 and 4 (MOSFET, inductor, capacitors, dead time), so the
improvement over the earlier circuit cannot be attributed to any one change. The result uses a simplified model.

## Limitations

- Open loop with fixed duty cycle; no feedback, so the output voltage depends on load and input voltage.
- Built-in LTspice MOSFET model; its reverse-recovery behaviour may differ from the real part.
- Inductor core loss, gate-driver loss and PCB parasitics are not modeled (except the 2 nH loop inductance).
- Gate-coupling results come from single runs; the gate-diode fix has not been tuned further.
- The 60 V switch-node peak (116.4 V) is within 3 percent of the device rating in simulation; real layout parasitics will add to it.
- Section 8 uses Infineon's simplified Level 0 model, which is less accurate than the detailed Level 1 model that did not converge here.
- Simulation only; no measured data.

## Carried into the PCB design

- Gate network footprints: a diode across each gate resistor and a gate pull-down.
- Snubber resistor: about 1.5 W at 48 V and about 2.4 W at 60 V (C x V^2 x f) in nanosecond pulses of
  tens of amps (read from a plot), so use a part with a suitable pulse rating or several in parallel, and
  leave footprints to tune R and C on the bench.
- Gate driver: at least 2 to 3 A peak drive for 66 nC of gate charge; bootstrap capacitor of about 1 uF or more.
- Tight hot loop (input ceramics next to both FETs) and a solid ground plane.
- Voltage margin: the 120 V device peaked at 105.6 V (48 V in) and 116.4 V (60 V in); the selected 150 V BSC093N15NS5
  peaked at 84.9 V and 94.7 V in the simplified-model simulation (57 and 63 percent of its rating). Layout parasitics will add to this.

## Next steps

1. Choose a synchronous buck controller with external MOSFETs (150 V class) and a gate driver able to drive the chosen device at 200 kHz.
2. Design the feedback and compensation network and check phase margin.
3. KiCad schematic and 4-layer layout; JLCPCB design-rule check and cost quote.
4. Optional: retune M2's on-time with the gate diode in place; compare a lower-Qrr device.
