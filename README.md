# buck-48v-12v-study
48 V to 12 V, 120 W synchronous buck: LTspice loss and voltage-spike study
## PCB Hardware Design (4-Layer, KiCad 10.0)

> **Status:** Simulation-verified; PCB designed, not fabricated or tested.

| Top 3D Render | Bottom 3D Render |
| :---: | :---: |
| ![PCB Top View](hardware/images/buck-48v-12v_pcb_top.png) | ![PCB Bottom View](hardware/images/buck-48v-12v_pcb_bottom.png) |

### Architecture & Layout Highlights
- **4-Layer Stackup:** `F.Cu` (high-current power paths and local routing), `In1.Cu` (unbroken `GND` reference plane), `In2.Cu` (secondary `GND` plane), and `B.Cu` (low-speed routing + `GND` pour).
- **Hot-Loop & Thermal Control:** Local ceramic input decoupling (`CIN1–CIN4`) sits directly adjacent to the synchronous MOSFET pair (`Q1`/`Q2`) to keep switching-node ringing low, paired with a `3 × 3` thermal via array under `U1` Pad 25 and differential Kelvin sensing (`SENSE+` / `SENSE-`) across `RS1`.
- **Design Rule Verification:** KiCad ERC passed with **0 errors**; DRC passed with **0 errors** and **0 unconnected items** (full text reports in `hardware/docs/`).
