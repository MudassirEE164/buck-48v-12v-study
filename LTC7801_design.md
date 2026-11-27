# LTC7801 Controller Design: 36-60 V in, 12 V / 10 A out, 200 kHz

Design-only stage (no hardware planned). Equations come from the LTC7801 datasheet (Rev. B, Applications
Information). Values marked **(verify)** must be checked against the exact component datasheets before the
schematic is final. Run `ltc7801_design_calcs.py` to reproduce every number.

## Chosen parts
| Function | Part | Why |
|---|---|---|
| Controller | LTC7801 (ADI) | 150 V absolute maximum on VIN and SW; simulated switch-node peaks reach 105 to 116 V |
| Power MOSFETs | BSC093N15NS5 x2 (Infineon, 150 V) | Lower Qg and Qrr than the 120 V part; datasheet values checked below |
| Package | TSSOP-24 (FE) if hand-soldered, QFN-24 (UFD) if assembled | Same function; TSSOP is easier by hand, lower thermal resistance |

## Calculated values
| Item | Value | Basis |
|---|---|---|
| Inductor | 22 uH +/-20 percent: CPEX2626S-220MC (Isat 43 A, DCR 3.88 typ / 4.66 max mOhm, Irms 25 A) | Ripple 1.8 to 2.2 A at nominal L (36 to 60 V), peak 11.1 A; Isat is 2.56x the 16.8 A worst-case current limit; DCR loss 0.39 to 0.60 W |
| Sense resistor | 5 mOhm 1 percent 2512: WSLP25125L000FEA (3 W) | RSENSE <= 66 mV / 11.2 A = 5.89 mOhm. Limit 13.2 A min, 15 A typ, 16.8 A max. 0.50 W at 10 A, 1.41 W at the current limit |
| Frequency | RFREQ = 36.5 kOhm, PLLIN to GND | Interpolated 36.3 kOhm from the datasheet's tabulated points; **verify against Figure 12** (+/-15 percent) |
| Output divider | RA = 36.5 kOhm, RB = 511 kOhm | 0.8 V x (1 + RB/RA) = 12.000 V; 22 uA divider current |
| Soft start | CSS = 22 nF | tSS = CSS x 0.8 V / 10 uA = 1.76 ms (the LTspice study used a 2 ms ramp) |
| Min on-time check | 1.0 us at 60 V | Far above the 80 to 130 ns controller limit |
| Boost capacitor CB | 470 nF X7R, 25 V or higher | Datasheet rule: 100 x top-FET input capacitance = 323 nF minimum (max Ciss 3230 pF); droop 87 mV at max Qg |
| DRVCC / INTVCC | 4.7 uF and 0.1 uF ceramic, next to the IC | Datasheet minimums |
| Input capacitors | 4 x C5750X7S2A106K230KB (10 uF, 100 V, X7S, 2220) plus 2 x 100SXV27M (27 uF, 100 V polymer) | Irms 4.7 A (36 V), 4.3 A (48 V), 4.0 A (60 V). With an assumed 50 percent DC-bias retention, ceramic-only ripple is 0.4 to 0.56 V pp; the polymers damp input-cable ringing |
| Output capacitors | 8 x 10 uF, 100 V, X7R, 2220 (TDK CKG57NX7R2A106M500JH) | With an assumed 90 percent retention at 12 V, ripple is 18 to 22 mV pp |
| RUN / OVLO divider | R3 = 953 kOhm, R4 = 21.5 kOhm, R5 = 16.0 kOhm | UVLO rising about 31.7 V (range 29.1 to 34.3 V); OVLO rising about 74.3 V, falling 68.1 V (worst case 61.9 V, above 60 V) |
| Gate-drive power | 0.13 W typ, 0.16 W max (both FETs, 10 V) | Qg 33 nC typ, 40.7 nC max |

## MOSFET datasheet check (BSC093N15NS5)
| Parameter | Min | Typ | Max | Conditions |
|---|---|---|---|---|
| V(BR)DSS | 150 V | | | VGS 0 V, ID 1 mA |
| VGS(th) | 3.0 V | 3.8 V | 4.6 V | ID 107 uA |
| Qg | | 33 nC | 40.7 nC | VDD 75 V, ID 44 A, VGS 0 to 10 V |
| Qgs / Qgd / plateau | | 14 nC / 6.8 nC / 5.7 V | Qgd max 10.2 nC | same |
| Ciss / Coss / Crss | | 2430 / 604 / 15 pF | 3230 / 803 / 26 pF | VDS 75 V, 1 MHz |
| Qoss | | 91 nC | 121 nC | VDD 75 V |
| td(on) / tr / td(off) / tf | | 14 / 4.3 / 14.4 / 3.8 ns | | RG,ext 3 ohm, 75 V, 44 A |
| VSD | | 0.88 V | 1.2 V | 44 A |
| trr / Qrr | | 49 ns / 58 nC | 98 ns / 116 nC | VR 75 V, IF 44 A, 100 A/us |

Compared with the BSC077N12NS3 used in the LTspice study: VGS(th) minimum is 3.0 V instead of 2.0 V, Qg is about 33 nC
instead of 66 nC, and Qrr is 58 nC instead of 264 nC (the two Qrr figures use different test conditions). Rds(on) max is
9.3 mOhm (distributor listing; confirm in the datasheet) versus 7.7 mOhm.

What this suggests for the gate problem found in simulation: a higher threshold, a small Crss (15 pF typ) and the
controller's low gate pull-down (about 1 ohm, against 10 ohm in the simulation) should make dv/dt-induced turn-on weaker.
This is an expectation, not a result. Re-simulate with the new model and keep the gate-diode footprint until it is shown
to be unnecessary.

The controller's fixed delays are about 55 ns (top off to bottom on) and 50 ns (bottom off to top on), against a FET
turn-off time of roughly 18 ns at 3 ohm external gate resistance. Larger external resistors lengthen it.

## Hand loss estimate at full load (not a simulation)
Method: datasheet equations plus the values above. Rough items are flagged. Tj assumed 100 C, Rds(on) 9.3 mOhm,
inductor DCR 10 mOhm, snubber 3.3 nF.

| Item | 48 V in | 60 V in |
|---|---|---|
| MOSFET conduction | 1.28 W | 1.28 W |
| Top-FET transition (datasheet formula) | 0.13 W | 0.25 W |
| Reverse recovery (Qrr typ / max) | 0.56 / 1.11 W | 0.70 / 1.39 W |
| Coss (rough upper bound) | up to 0.56 W | up to 0.87 W |
| Gate drive | 0.13 to 0.16 W | 0.13 to 0.16 W |
| Sense resistor / inductor DCR / input ESR | 0.50 / 1.00 / 0.19 W | 0.50 / 1.00 / 0.16 W |
| Dead-time body diode | 0.19 W | 0.19 W |
| Snubber (C x V^2 x f) | 1.52 W | 2.38 W |
| Identified total | 5.5 to 6.6 W | 6.6 to 8.2 W |
| Efficiency from identified losses | 94.8 to 95.6 % | 93.6 to 94.8 % |
| Efficiency if the 2 to 2.7 W gap seen in the LTspice study also applies | 92.8 to 94.1 % | 91.7 to 93.3 % |

The LTspice study's own hand budget missed 2 to 2.7 W of its simulated loss, so the last two rows bracket the likely result.
A simulation with the real MOSFET model is needed before quoting an efficiency.

## Passive selection (draft BOM)
Candidates come from the datasheet tables you supplied. Verdicts use the limits in this file.

| Part | Verdict | Reason |
|---|---|---|
| CPEX2626S-220MC (22 uH) | **Selected** | Isat 43 A is 2.56x the 16.8 A worst-case limit; DCR 3.88 to 4.66 mOhm |
| CPEA2626L-200MC (20 uH) | Backup | Isat 22 A is only 1.31x the limit, and saturation current falls with temperature; DCR 2.18 to 2.62 mOhm |
| Wurth 7443642200 (22 uH) | Pending | Only a single 30 A rating was supplied; need Isat and Irms separately |
| Coilcraft SER2918H-223KL | **Rejected** | Isat is 14 A at 20 percent drop and 15 A at 30 percent, below the 16.8 A limit |
| WSLP25125L000FEA (5 mOhm, 3 W) | **Selected** | Automotive, pulse withstanding; 17 percent of rating at 10 A |
| CSNL2512FT5L00 (5 mOhm, 3 W) | Cost alternative | Same rating, no automotive grade |
| TLRP3A20DR005FTE (5 mOhm, 2 W) | Alternative | 71 percent of its rating at the 16.8 A limit |
| C5750X7S2A106K230KB (10 uF, 100 V) | **Selected, input** | Low ESR; capacitance at 48 V bias must be read from its curve |
| 100SXV27M (27 uF, 100 V polymer) | **Selected, input damping** | Crude estimate: about 1.5 A each at 36 V, against a 3.0 A rating at 100 kHz |
| 100SXV18MX (18 uF, 100 V) | Alternative | ESR 40 mOhm, 2.5 A rating |
| CKG57NX7R2A106M500JH | **Selected, output** | Metal-terminal stack, more robust to board flex |
| KRM55QR72A106KH01L | Alternative | The supplied link was an eBay listing; take the datasheet and the part from an authorized distributor |
| CGA9N3X7S2A106M230KB | Alternative | Automotive, X7S |

Things to confirm in the manufacturer datasheets:
- How the inductor datasheet defines Isat (percent inductance drop) and Irms (temperature rise)
- Inductor size, height and footprint
- DC-bias curves: the two capacitor families at 48 V and at 12 V; the 50 percent and 90 percent figures above are assumptions
- Ripple-current rating at 200 kHz for the polymer capacitors
- Stock and price at the distributor you will use

Design notes:
- A 2512 sense resistor has two terminals. Take the SENSE+ and SENSE- traces from the inner edge of each pad (Kelvin).
- Low-ESR ceramics on a 48 to 60 V input can ring when a supply is hot-plugged through a cable, overshooting the 100 V rating. The polymer capacitors provide damping.
- An all-ceramic output changes the loop: re-check the ITH compensation, because the datasheet's starting values assume a different output capacitor.

## Hand loss estimate with the selected passives (not a simulation)
Same method as above, with 22 uH (DCR 4.66 mOhm max at 100 C) and about 0.1 W of input-capacitor loss.

| | 48 V in | 60 V in |
|---|---|---|
| Inductor loss | 0.60 W | 0.60 W |
| Identified total | 5.0 to 5.6 W | 6.1 to 7.0 W |
| Efficiency from identified losses | 95.5 to 96.0 % | 94.5 to 95.1 % |
| With the 2 to 2.7 W gap from the LTspice study | 93.5 to 94.5 % | 92.5 to 93.7 % |

## Pin strapping
| Pin | Connection |
|---|---|
| VIN | From input through <= 10 ohm, with 0.1 to 1 uF to GND at the pin |
| RUN / OVLO | R3 / R4 / R5 divider from VIN |
| FREQ / PLLIN | 36.5 kOhm to GND / GND |
| MODE | INTVCC (forced continuous, as simulated); 0 ohm link footprint to select burst or pulse skipping |
| CPUMP_EN | GND (no dropout in a 36 to 60 V range). Do not float |
| DRVSET / DRVUV | INTVCC / INTVCC (10 V gate drive, higher UVLO thresholds) |
| EXTVCC | VOUT (12 V; must not exceed VIN or 14 V) |
| NDRV | Tied to DRVCC (NDRV LDO disabled) |
| SS | 22 nF to GND; no resistor to INTVCC needed because EXTVCC is used |
| PGOOD | 100 kOhm pull-up to INTVCC (6 V maximum) |
| ITH | 10 kOhm + 4.7 nF in series to GND, 100 pF to GND. Starting point from the datasheet's 12 V example; tune after layout |
| SENSE+ / SENSE- | Kelvin to the sense resistor, 1 nF between them next to the IC |
| VFB | RA / RB from VOUT; optional feed-forward capacitor footprint (10 pF in the datasheet example) |
| BOOST | 470 nF to SW; DNP bootstrap-diode footprint between DRVCC and BOOST |

## Footprints to include so the board can be tuned
- Series gate resistor on each gate (start near 4.7 ohm) with an anti-parallel diode footprint; populate the
  low-side diode (the LTspice study found dv/dt coupling into the off gate)
- About 1 nF from TG to SW and from BG to GND, close to the IC (datasheet advice for drive above 8 V)
- Snubber across the low-side FET: resistor rated for several watts (or several in parallel) plus a
  100 V or higher C0G capacitor; the simulated loss is about 1.5 W at 48 V and 2.4 W at 60 V
- Test points: VIN, VOUT, SW, GND, ITH, PGOOD

## Open checks before the schematic is final
- LCSC or Digi-Key stock check for the controller and the MOSFET
- Inductor and capacitor part numbers with Isat, DCR, ripple current and DC-bias derating
- Re-simulate the snubber and gate network with the 150 V MOSFET's SPICE model (check Infineon's product page); the LTspice study used a 120 V part
- Verify compensation and phase margin; the datasheet advises checking the ITH pin response to a load step
- Pin clearance: the datasheet warns that LTC7801 pin spacing may be too tight between high- and low-voltage
  pins in some high-voltage designs and points to the LTC3895 as an alternative; check IPC-2221 for 60 V
- Thermal: MOSFET and sense-resistor dissipation versus copper area

## Limitations
Calculation stage only; nothing here has been simulated with the LTC7801 or the 150 V MOSFET.
