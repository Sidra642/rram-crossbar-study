# Freezing of gait detection with multiplier-free weights

## Question
Do power-of-2 weights tolerate analog crossbar errors as well as float weights?

## Data and method
Daphnet Freezing of Gait dataset, 4 s windows, 27 features, 27-16-1 network,
leave-one-patient-out testing.

## Results
- Balanced accuracy: float 0.752, one power of 2 0.689, two powers of 2 0.751.
- With 30 % conductance variation, float and two-term weights lost a similar
  amount (about 0.045).
- The Verilog network matched the fixed-point Python model on all 1998 windows
  of one patient.
- The shift neuron used 431 LUTs and the multiplier neuron 401, so no area saving.
- Column amplifier settling: 86 ns with Cc = 1 pF, 30 % overshoot.
  With 5 pF: 110 ns, 1 % overshoot.

## Limitations
- One training seed; the two-term fix was tried after seeing test results.
- Biases are ideal in the crossbar simulation.
- Verilog checked on one patient; the testbench handles weights and sequencing.
- Generic transistor models; no noise, mismatch or stability analysis.
- No power measurement.

## Data source
Daphnet dataset (Bachlin et al.). Full reference: see the dataset's README.

