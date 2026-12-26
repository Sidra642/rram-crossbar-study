# Analog Compute-in-Memory and Multiplier-Free Edge AI

**A learning project that goes from Ohm's law to a transistor-level column amplifier, real patient data and Verilog, using free tools.**

![Python](https://img.shields.io/badge/Python-3-blue)
![ngspice](https://img.shields.io/badge/Circuit-ngspice-orange)
![Verilog](https://img.shields.io/badge/RTL-Icarus_Verilog-purple)
![Yosys](https://img.shields.io/badge/Synthesis-Yosys-green)

## Background

**The problem.** People with Parkinson's disease can experience *freezing of gait*:
they suddenly feel unable to step forward, which can lead to falls. A small wearable
that notices a freeze could give a cue, such as a sound, to help the person move again.

**What is needed.** A wearable runs on a small battery, so its electronics must use
little energy. Neural networks spend much of their effort multiplying numbers and
moving them in and out of memory. Two ideas can reduce this:

- **Analog compute-in-memory:** store the weights as electrical conductances and let
  the circuit do the multiply-and-add where they are stored.
- **Power-of-2 weights:** replace multiplication with bit shifts in digital hardware.

**The catch.** Analog circuits are imperfect: devices vary, signals are noisy and
wires have resistance. Simplified weights can also reduce accuracy.

**What this project does**
1. Builds a crossbar step by step, from Ohm's law to a transistor-level amplifier.
2. Measures how device and circuit imperfections affect results.
3. Detects freezing of gait from body-worn motion sensors, using public patient data.
4. Implements a shift-based neuron in Verilog and takes it to a chip layout.

This is a learning study in simulation. It is not a medical device, no chip was
fabricated, and energy use was not measured.

### Key terms
| Term | Meaning |
|---|---|
| Crossbar | A grid of wires with a programmable resistor at each crossing |
| Conductance | How easily current flows (the inverse of resistance) |
| Sensitivity | Share of real freezes that are detected |
| Specificity | Share of normal windows correctly left alone |
| RTL | A description of digital hardware, here written in Verilog |

## Highlights

| Result | Value |
|---|---|
| Ideal crossbar vs digital network (digits) | 96.7 % in both |
| Transistor-level amplifier, column current error | under 0.01 % (DC) |
| Freeze detection, float vs two powers of 2 (balanced accuracy) | 0.752 vs 0.751 |
| Verilog vs fixed-point Python | 0 mismatches in 1,998 windows |

## Contents
1. [How a crossbar computes](#1-how-a-crossbar-computes)
2. [Reading a column](#2-reading-a-column)
3. [Device non-idealities](#3-device-non-idealities)
4. [Circuit effects](#4-circuit-effects)
5. [Freezing of gait detection](#5-freezing-of-gait-detection)
6. [Run it](#run-it)
7. [Limitations](#limitations)

## 1. How a crossbar computes

Each cell passes a current I = G × V (Ohm's law). Each column wire adds those currents (Kirchhoff's current law), giving a dot product.

```mermaid
flowchart LR
    V["Input voltages"] --> X["Crossbar<br/>conductances = weights"]
    X --> T["Column amplifiers<br/>current to voltage"]
    T --> D["Outputs"]
```

Weights can be negative but conductance cannot, so each weight uses two cells: W = scale × (G⁺ − G⁻).

## 2. Reading a column

| Readout | Column voltage | Current (ideal 1.4 µA) |
|---|---|---|
| 100 kΩ sense resistor | 87.5 mV | 0.875 µA |
| 1 kΩ sense resistor | 1.4 mV | 1.392 µA |
| Ideal-style op-amp, gain 100 000 | 0.0014 mV | 1.39998 µA |
| Two-stage CMOS op-amp | 0.02 mV | 1.39988 µA |

A larger sense resistor gives a readable signal but disturbs the column. A transimpedance amplifier holds the column near 0 V and still gives about 140 mV of output.

![Settling](docs/figures/settling.png)

| Compensation capacitor | 0.5 pF | 1 pF | 2 pF | 5 pF |
|---|---|---|---|---|
| Settling time, within 1 % | 89 ns | 86 ns | 96 ns | 110 ns |
| Overshoot | 44 % | 30 % | 16 % | 1 % |

## 3. Device non-idealities

A 64-16-10 digit classifier mapped onto simulated crossbars. Each effect is tested separately.

![Non-idealities](docs/figures/nonidealities.png)

## 4. Circuit effects

![Circuit effects](docs/figures/circuit_effects.png)

Low amplifier gain lets the column drift from 0 V. Wire resistance limits array size: mean error reaches 21.5 % at 64 × 64.

## 5. Freezing of gait detection

**Question:** do power-of-2 weights, which replace multipliers with shifts, tolerate analog errors as well as float weights?

```mermaid
flowchart LR
    A["Accelerometers"] --> B["4 s windows<br/>27 features"]
    B --> C["27-16-1 network"]
    C --> D["Power-of-2 weights"]
    D --> E["Crossbar simulation"]
    D --> F["Verilog check"]
```

![Freezing of gait](docs/figures/freezing_of_gait.png)

- One power of 2 per weight lowered balanced accuracy to 0.689. Two recovered it to 0.751.
- Under 30 % variation, float and two-term weights lost a similar amount.
- The shift neuron used **431 LUTs** and the 8-bit multiplier neuron **401**, so removing the multiplier did **not** save area here.

Method details: [fog/README.md](fog/README.md). The shift-based approach was inspired by work from the [LPiNS Laboratory](https://www.boisestate.edu/coen-lpins/research/edgeai/); this is an independent learning project.

## Run it

```bash
sudo apt install ngspice iverilog yosys
pip install -r requirements.txt matplotlib

python variation.py                 # also precision.py, noise.py, drift.py, calibration.py
python ir_drop.py
ngspice -b opamp_tia.cir            # also settling.cir
python make_figures.py              # redraw the figures
```

For the freezing of gait study, download the [Daphnet dataset](https://archive.ics.uci.edu/dataset/245/daphnet+freezing+of+gait) and copy its `.txt` recordings into `fog/data/`.

```bash
cd fog
python features.py
python baseline.py
python crossbar_fog.py
python export_rtl.py
cd rtl
iverilog -g2012 -o sim_network shift_mult.v neuron.v tb_network.v
vvp sim_network
```
### Hardware diagrams (Yosys)

**Shift neuron:** two shift units feeding an accumulator
![Shift neuron](docs/figures/neuron.png)

**Inside one shift unit**
![Shift unit](docs/figures/shift_mult.png)

**Multiplier neuron, for comparison**
![Multiplier neuron](docs/figures/mult_neuron.png)

### Physical layout (LibreLane, SkyWater 130 nm)
![Neuron layout](docs/figures/layout.png)

Layout of one shift-accumulate neuron. DRC, LVS and antenna checks passed, with no
setup or hold violations at a 20 ns clock. Max slew warnings remain in the slow
corners. Die area: 22831.2µm². Not fabricated.
## Repository layout

```
.
├── *.py            crossbar, network and non-ideality experiments
├── *.cir           ngspice circuits
├── docs/figures/   README images
└── fog/            freezing of gait study
    └── rtl/        Verilog, testbenches and synthesis reports
```

## Limitations
- Device values are assumed, not measured. The drift law comes mainly from phase-change memory.
- Transistor models are generic. Noise, mismatch and stability analysis are not included.
- Circuit effects are not yet included in network accuracy. No DAC or ADC is modelled.
- One training seed; the two-term fix was tried after seeing test results.
- Verilog was checked on one patient. The testbench handles weights and sequencing.
- No power or energy measurement.

## Reference
M. Bächlin et al., "Wearable assistant for Parkinson's disease patients with the freezing of gait symptom," *IEEE Transactions on Information Technology in Biomedicine*, 14(2), 2010.

