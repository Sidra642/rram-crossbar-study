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
