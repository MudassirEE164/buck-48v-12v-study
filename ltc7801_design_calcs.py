"""Hand design of the LTC7801 power stage: 36-60 V in, 12 V / 10 A out, 200 kHz.
Equations are from the LTC7801 datasheet (Rev. B), Applications Information section.
Inputs marked (assumed) are my design choices, not datasheet values."""
from math import sqrt

Vin_min, Vin_nom, Vin_max = 36.0, 48.0, 60.0
Vout, Iout, f = 12.0, 10.0, 200e3
L = 20e-6                      # (assumed) same as the LTspice study
Vsense_min, Vsense_typ, Vsense_max = 0.066, 0.075, 0.084   # datasheet VSENSE(MAX)
Ciss_top = 2430e-12            # BSC093N15NS5 typ, to verify in its datasheet
Qg = 33e-9                     # typ per related datasheet, to verify
R_AB = (36.5e3, 511e3)         # RA, RB

def dIL(Vin): return Vout * (1 - Vout / Vin) / (f * L)

print("== Inductor ripple (datasheet: dIL = Vout(1-Vout/Vin)/(f L)) ==")
for v in (Vin_min, Vin_nom, Vin_max):
    print(f"Vin {v:4.0f} V: dIL = {dIL(v):.2f} A ({100*dIL(v)/Iout:.0f} % of Iout), peak = {Iout+dIL(v)/2:.2f} A")

print("\n== Sense resistor: RSENSE <= VSENSE(MAX,min) / (IMAX + dIL/2) ==")
r_max = Vsense_min / (Iout + dIL(Vin_max) / 2)
Rs = 5e-3
print(f"RSENSE max = {r_max*1e3:.2f} mOhm -> choose {Rs*1e3:.0f} mOhm")
print(f"Peak current limit: min {Vsense_min/Rs:.1f} A, typ {Vsense_typ/Rs:.1f} A, max {Vsense_max/Rs:.1f} A")
print(f"RSENSE dissipation at {Iout:.0f} A = {Iout**2*Rs:.2f} W ({100*Iout**2*Rs/(Vout*Iout):.2f} % of output power)")

print("\n== Switching frequency resistor (datasheet points: 25k=105k, 65k=440k, 105k=835k Hz) ==")
pts = [(25, 105), (65, 440), (105, 835)]
for (r0, f0), (r1, f1) in zip(pts, pts[1:]):
    if f0 <= f/1e3 <= f1:
        r = r0 + (f/1e3 - f0) / (f1 - f0) * (r1 - r0)
print(f"Interpolated RFREQ for 200 kHz = {r:.1f} kOhm -> use 36.5 kOhm, check Figure 12 (+/-15 % tolerance)")

print("\n== Output voltage divider: Vout = 0.8 (1 + RB/RA) ==")
RA, RB = R_AB
print(f"RA={RA/1e3:.1f}k, RB={RB/1e3:.0f}k -> Vout = {0.8*(1+RB/RA):.3f} V, divider current = {Vout/(RA+RB)*1e6:.0f} uA")

print("\n== Soft start: tSS = CSS * 0.8 V / 10 uA ==")
for c in (22e-9, 33e-9):
    print(f"CSS = {c*1e9:.0f} nF -> tSS = {c*0.8/10e-6*1e3:.2f} ms")

print("\n== Minimum on-time: tON = Vout/(Vin f) must exceed ~130 ns ==")
print(f"At {Vin_max:.0f} V: {Vout/(Vin_max*f)*1e9:.0f} ns")

print("\n== Input capacitor RMS current: Iout/Vin * sqrt(Vout (Vin - Vout)) ==")
for v in (Vin_min, Vin_nom, Vin_max):
    irms = Iout / v * sqrt(Vout * (v - Vout))
    d = Vout / v
    print(f"Vin {v:4.0f} V: Irms = {irms:.2f} A; ripple with 10 uF effective ceramic = {Iout*d*(1-d)/(f*10e-6):.2f} V pp")

print("\n== Output ripple: dVout = dIL (ESR + 1/(8 f C)) with C = 100 uF, ESR = 10 mOhm ==")
for v in (Vin_min, Vin_nom, Vin_max):
    print(f"Vin {v:4.0f} V: {dIL(v)*(0.010+1/(8*f*100e-6))*1e3:.0f} mV pp")

print("\n== Bootstrap capacitor: CB >= 100 x top-FET input capacitance ==")
print(f"CB min = {100*Ciss_top*1e9:.0f} nF -> use 470 nF (X7R, 25 V or higher)")
print(f"Charge check: {Qg/470e-9*1e3:.0f} mV droop per top-gate turn-on")

print("\n== Gate drive (DRVSET = INTVCC -> 10 V) ==")
print(f"Gate-drive power, both FETs = {2*Qg*10*f:.3f} W; DRVCC current = {2*Qg*f*1e3:.1f} mA")
for lbl, th in (("QFN (43 C/W)", 43), ("TSSOP (33 C/W)", 33)):
    p = (Vin_max - 10) * 2 * Qg * f
    print(f"Start-up, VIN LDO at {Vin_max:.0f} V: {p:.2f} W in IC -> +{p*th:.0f} C, {lbl}")
print(f"With EXTVCC = Vout (12 V): LDO dissipation = {(12-10)*2*Qg*f*1e3:.0f} mW")

print("\n== RUN/OVLO divider (RUN rising 1.2 V, falling 1.12 V; OVLO rising 1.2 V, falling 1.1 V; +/-8 % tolerance) ==")
R3, R4, R5 = 953e3, 21.5e3, 16.0e3
RT = R3 + R4 + R5
print(f"R3={R3/1e3:.0f}k R4={R4/1e3:.1f}k R5={R5/1e3:.1f}k, divider current at 48 V = {Vin_nom/RT*1e6:.0f} uA")
print(f"UVLO rising nominal = {1.2*RT/(R4+R5):.1f} V (range {1.1*RT/(R4+R5):.1f} to {1.3*RT/(R4+R5):.1f} V), falling = {1.12*RT/(R4+R5):.1f} V")
print(f"OVLO rising nominal = {1.2*RT/R5:.1f} V, falling = {1.1*RT/R5:.1f} V (worst-case lower falling = {1.0*RT/R5:.1f} V)")

# ---------------------------------------------------------------------------
# BSC093N15NS5 datasheet values (typed from the exact datasheet tables)
# Rds(on) max is from a distributor listing; verify in the same datasheet.
print("\n\n######## BSC093N15NS5 hand checks ########")
Qg_typ, Qg_max = 33e-9, 40.7e-9
Ciss_max = 3230e-12
Qgd = 6.8e-9
Qrr_typ, Qrr_max = 58e-9, 116e-9
Qoss_typ = 91e-9
Rds_max = 9.3e-3
Vth_min = 3.0
RDR = 2.0                 # datasheet's effective driver resistance at the Miller threshold
Vdrv = 10.0

print("\n== Gate drive ==")
print(f"Gate-drive power, both FETs: typ {2*Qg_typ*Vdrv*f:.3f} W, max {2*Qg_max*Vdrv*f:.3f} W")
i_max = 2*Qg_max*f
p_ldo = (Vin_max-10)*i_max
print(f"DRVCC current at max Qg = {i_max*1e3:.1f} mA; start-up LDO dissipation at 60 V = {p_ldo:.2f} W "
      f"(+{p_ldo*43:.0f} C QFN, +{p_ldo*33:.0f} C TSSOP)")
print(f"CB minimum from max Ciss = {100*Ciss_max*1e9:.0f} nF (470 nF still OK); droop at max Qg = {Qg_max/470e-9*1e3:.0f} mV")

print("\n== Hand loss estimate at full load (10 A), two input voltages ==")
delta = 0.005 * (100 - 25)           # datasheet approximation, Tj = 100 C
Rs, Rdcr, Resr = 5e-3, 10e-3, 10e-3
C_snub = 3.3e-9
for Vin in (48.0, 60.0):
    D = Vout / Vin
    P_cond = Iout**2 * (1 + delta) * Rds_max
    CM = (Qgd / 75.0) * (Vin / 75.0)
    P_trans = Vin**2 * (Iout/2) * RDR * CM * (1/(Vdrv - Vth_min) + 1/Vth_min) * f
    P_qrr_typ, P_qrr_max = Qrr_typ*Vin*f, Qrr_max*Vin*f
    Qoss_v = Qoss_typ * Vin / 75.0
    P_coss = 2 * 0.5 * Qoss_v * Vin * f        # rough upper bound, linear-scaling assumption
    P_gate_t, P_gate_m = 2*Qg_typ*Vdrv*f, 2*Qg_max*Vdrv*f
    P_rs = Iout**2 * Rs
    P_dcr = Iout**2 * Rdcr
    Irms = Iout / Vin * sqrt(Vout * (Vin - Vout))
    P_esr = Irms**2 * Resr
    I_pk, I_vl = Iout + dIL(Vin)/2, Iout - dIL(Vin)/2
    P_dead = 0.88 * (I_pk*55e-9 + I_vl*50e-9) * f
    P_snub = C_snub * Vin**2 * f
    low  = P_cond + P_trans + P_qrr_typ + P_gate_t + P_rs + P_dcr + P_esr + P_dead + P_snub
    high = P_cond + P_trans + P_qrr_max + P_coss + P_gate_m + P_rs + P_dcr + P_esr + P_dead + P_snub
    Pout = Vout*Iout
    print(f"\nVin {Vin:.0f} V (D = {D:.2f}):")
    print(f"  MOSFET conduction (Tj 100 C, Rds 9.3 mOhm): {P_cond:.2f} W")
    print(f"  Top-FET transition (datasheet formula, CMILLER {CM*1e12:.0f} pF): {P_trans:.2f} W")
    print(f"  Reverse recovery Qrr: typ {P_qrr_typ:.2f} W, max {P_qrr_max:.2f} W")
    print(f"  Coss (rough upper bound): {P_coss:.2f} W")
    print(f"  Gate drive: {P_gate_t:.2f} to {P_gate_m:.2f} W")
    print(f"  Sense resistor {P_rs:.2f} W, inductor DCR {P_dcr:.2f} W, input ESR {P_esr:.2f} W")
    print(f"  Dead-time body diode: {P_dead:.2f} W; snubber (3.3 nF): {P_snub:.2f} W")
    print(f"  Identified total: {low:.1f} to {high:.1f} W -> efficiency {100*Pout/(Pout+high):.1f} to {100*Pout/(Pout+low):.1f} %")
    print(f"  Plus the 2 to 2.7 W gap seen in the earlier LTspice comparison: "
          f"{100*Pout/(Pout+high+2.7):.1f} to {100*Pout/(Pout+low+2.0):.1f} %")

print("\n== Dead time vs FET switching times ==")
print("Controller delays: TG off to BG on 55 ns, BG off to TG on 50 ns (datasheet, 3300 pF loads).")
print("FET turn-off: td(off) 14.4 ns + tf 3.8 ns = 18.2 ns at Rg,ext = 3 Ohm (datasheet).")
print("Qrr comparison: 58 nC here versus 264 nC for the BSC077N12NS3 (different test conditions).")

# ---------------------------------------------------------------------------
print("\n\n######## Passive candidate checks ########")
I_lim_max = Vsense_max / Rs      # 16.8 A worst-case peak limit with 5 mOhm
print(f"Worst-case peak current limit = {I_lim_max:.1f} A")

print("\n== Inductor candidates (L, DCR typ/max mOhm, Isat A, Irms A) ==")
cands = {
    "CPEX2626S-220MC": (22e-6, 3.88e-3, 4.66e-3, 43.0, 25.0),
    "CPEA2626L-200MC": (20e-6, 2.18e-3, 2.62e-3, 22.0, 33.0),
    "SER2918H-223KL (14 A at 20 % drop)": (22e-6, 2.60e-3, 2.86e-3, 14.0, 20.0),
}
for name, (Lc, dtyp, dmax, isat, irms) in cands.items():
    print(f"\n{name}: L = {Lc*1e6:.0f} uH +/-tolerance, Isat {isat:.0f} A, margin over {I_lim_max:.1f} A limit = {isat/I_lim_max:.2f}x")
    for tol in (0.8, 1.0, 1.2):
        Lx = Lc * tol
        r = Vout*(1-Vout/Vin_max)/(f*Lx)
        print(f"  L x{tol:.1f}: ripple at 60 V = {r:.2f} A, peak at 10 A = {Iout + r/2:.2f} A")
    hot = 1 + 0.0039*(100-25)
    print(f"  DCR loss at 10 A: typ {Iout**2*dtyp:.2f} W, max {Iout**2*dmax:.2f} W, max at 100 C {Iout**2*dmax*hot:.2f} W")

print("\n== Sense resistor candidates (5 mOhm) ==")
for name, rated in (("WSLP25125L000FEA", 3.0), ("CSNL2512FT5L00", 3.0), ("TLRP3A20DR005FTE", 2.0)):
    print(f"{name}: rated {rated:.0f} W; at 10 A = {Iout**2*Rs:.2f} W ({100*Iout**2*Rs/rated:.0f} % of rating); "
          f"at current limit {I_lim_max:.1f} A = {I_lim_max**2*Rs:.2f} W ({100*I_lim_max**2*Rs/rated:.0f} %)")

print("\n== Input capacitors: 4 x 10 uF X7S 100 V ceramic + 2 x 27 uF polymer (ESR 30 mOhm max) ==")
print("ASSUMPTION: ceramic keeps 50 % of 10 uF at 48 V bias; read the real DC-bias curve.")
Cc = 4 * 10e-6 * 0.5
for v in (Vin_min, Vin_nom, Vin_max):
    d = Vout / v
    print(f"Vin {v:.0f} V: ripple with ceramics only = {Iout*d*(1-d)/(f*Cc):.2f} V pp")
Zc = 1/(2*3.14159*f*Cc)
Xp = 1/(2*3.14159*f*54e-6)
Zp = sqrt(0.015**2 + Xp**2)         # two 27 uF in parallel, ESR 15 mOhm
share_p = Zc/(Zc+Zp)
irms36 = Iout/Vin_min*sqrt(Vout*(Vin_min-Vout))
print(f"Impedance at 200 kHz: ceramics {Zc*1e3:.0f} mOhm, polymers {Zp*1e3:.0f} mOhm -> crude polymer share {100*share_p:.0f} % of {irms36:.1f} A")
print(f"  = {irms36*share_p:.1f} A total, {irms36*share_p/2:.1f} A per 27 uF part (rating 3.0 A at 100 kHz)")
print(f"  polymer ESR loss at 48 V = {(Iout/48*sqrt(12*36)*share_p)**2*0.015:.2f} W")

print("\n== Output capacitors: 8 x 10 uF 100 V X7R ceramic ==")
print("ASSUMPTION: 90 % of 10 uF remains at 12 V bias; read the real DC-bias curve.")
Co = 8*10e-6*0.9
for v in (Vin_min, Vin_nom, Vin_max):
    print(f"Vin {v:.0f} V: ripple = {dIL(v)*(1/(8*f*Co) + 0.0025/8)*1e3:.0f} mV pp (22 uH nominal ripple scaled: {Vout*(1-Vout/v)/(f*22e-6)*(1/(8*f*Co) + 0.0025/8)*1e3:.0f} mV)")

print("\n== Hand loss estimate with the selected passives (22 uH, DCR 4.66 mOhm max at 100 C, input ESR ~0.1 W) ==")
for Vin in (48.0, 60.0):
    D = Vout/Vin
    delta = 0.005*(100-25)
    P_cond = Iout**2*(1+delta)*Rds_max
    CM = (Qgd/75.0)*(Vin/75.0)
    P_trans = Vin**2*(Iout/2)*RDR*CM*(1/(Vdrv-Vth_min)+1/Vth_min)*f
    r = Vout*(1-Vout/Vin)/(f*22e-6)
    I_pk, I_vl = Iout + r/2, Iout - r/2
    P_dead = 0.88*(I_pk*55e-9 + I_vl*50e-9)*f
    P_dcr = Iout**2*4.66e-3*(1+0.0039*75)
    common = P_cond + P_trans + 2*Qg_typ*Vdrv*f + 0.5 + P_dcr + 0.1 + P_dead + C_snub*Vin**2*f
    low  = common + Qrr_typ*Vin*f
    high = common + (Qrr_max-Qrr_typ)*Vin*f + 2*0.5*(Qoss_typ*Vin/75.0)*Vin*f + 2*(Qg_max-Qg_typ)*Vdrv*f
    Pout = Vout*Iout
    print(f"Vin {Vin:.0f} V: inductor loss {P_dcr:.2f} W; identified total {low:.1f} to {high:.1f} W -> "
          f"{100*Pout/(Pout+high):.1f} to {100*Pout/(Pout+low):.1f} %; with the 2 to 2.7 W gap: "
          f"{100*Pout/(Pout+high+2.7):.1f} to {100*Pout/(Pout+low+2.0):.1f} %")
