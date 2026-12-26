Studying rram crossbar and its implementation

## Sense resistor experiment
When I read column 1 through a 100k resistor, the column voltage rose to
0.0875 V instead of staying at 0 V. This reduced the voltage across each cell,
so the current fell from 1.4 uA to 0.875 uA and no longer matched the dot product.

## Op-amp readout (TIA)
A transimpedance amplifier keeps the column near 0 V and converts the column
current into a voltage (Vout = -I x Rf). The 1.4 uA current gave about -0.14 V.

## Effect of op-amp gain
| Gain | Column voltage | Current error |
|---|---|---|
| 100000 | 0.0014 mV | 0.0015 % |
| 100 | 1.38 mV | 1.6 % |
| 10 | 12.1 mV | 13.8 % |

Lower gain lets the column move away from 0 V, so the current is less accurate.

## Conductance variation (30 simulated chips per setting)
| Sigma | Mean accuracy | Std |
|---|---|---|
| 0 % | 96.7 % | 0.0 |
| 5 % | 96.7 % | 0.4 |
| 10 % | 95.8 % | 0.7 |
| 20 % | 91.9 % | 2.7 |
| 30 % | 85.0 % | 7.1 |
| 50 % | 68.3 % | 12.4 |

Accuracy falls and chips differ more from each other as variation grows.
The error values are assumed, not measured from real RRAM devices.

## Limited conductance precision
| Bits per cell | 1 | 2 | 3 | 4 | 6 | 8 |
|---|---|---|---|---|---|---|
| Accuracy (%) | 25.6 | 88.4 | 95.3 | 97.3 | 96.7 | 96.7 |

About 3-4 bits per cell is enough for this small network. The small rise at
4 bits is only 3 test images and is not a real improvement.

## Read noise (30 runs per setting)
| Sigma | 0 % | 2 % | 5 % | 10 % | 20 % | 30 % |
|---|---|---|---|---|---|---|
| Accuracy (%) | 96.7 | 96.9 | 96.6 | 95.7 | 91.7 | 84.5 |

Read noise changes on every read, unlike programming variation, which stays fixed.

## Conductance drift (30 simulated chips per setting)
| Time (s) | 1 | 1e2 | 1e4 | 1e6 | 1e8 |
|---|---|---|---|---|---|
| Accuracy (%) | 96.7 | 96.0 | 93.2 | 86.2 | 75.8 |

The drift law comes mainly from phase-change memory. I use it as a stress test,
not as a validated RRAM model.


## Gain calibration for drift
| Time (s) | 1 | 1e2 | 1e4 | 1e6 | 1e8 |
|---|---|---|---|---|---|
| Uncalibrated (%) | 96.7 | 96.0 | 93.2 | 86.2 | 75.8 |
| Calibrated (%) | 96.7 | 96.0 | 93.4 | 88.0 | 80.2 |

One gain per layer corrects the average drift but not the cell-to-cell differences.

## IR drop (ngspice, random N x N arrays, 2 ohm per wire segment)
| Array size | 4 | 8 | 16 | 32 | 64 |
|---|---|---|---|---|---|
| Mean current error (%) | 0.16 | 0.51 | 1.89 | 6.86 | 21.51 |

## What I learned
- A column must be held near 0 V, otherwise its current is not the dot product.
- Variation, read noise, drift and few conductance levels all can reduce accuracy.
- Gain calibration recovers only part of the accuracy lost to drift.
- Wire resistance limits how large an array can be.

## Limitations
- Device values are assumed, not measured.
- Each non-ideality was tested separately, not all together.
- IR drop and op-amp gain are not yet included in the network accuracy.
- Bias, ReLU and subtraction are ideal math; no DAC or ADC is modelled.
- One small network and dataset.

## How to run
Install ngspice, then:
```
pip install -r requirements.txt
python variation.py
ngspice -b tia_column.cir
```

## Resource comparison (Yosys, 6-input LUTs, no DSP blocks)
With programmable two-term shifts, the neuron did not clearly save area over an
8-bit multiplier neuron. The result changed with the synthesis flow.


## Second study
Daphnet Freezing of Gait - https://archive.ics.uci.edu/dataset/245/daphnet+freezing+of+gait
