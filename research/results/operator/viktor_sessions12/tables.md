# Prediction of a hit by window

Scores on flight attempts the model was not fitted on. The hit is looked for in a slot of 2 s; moments with an error before the slot are left out. F1 uses a warning threshold chosen on the fitting attempts. AUC: 0.5 is chance. The last columns are the F1 of a warning given all the time and the accuracy of never warning.


## By time from the last signal to the hit: AUC

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 2271 | 96 | 0.48 | 0.67 | 0.72 | 0.73 | 0.71 | 0.76 | 0.08 | 0.96 |
| 1 to 3 | 2171 | 89 | 0.48 | 0.62 | 0.67 | 0.66 | 0.67 | 0.70 | 0.08 | 0.96 |
| 2 to 4 | 2074 | 79 | 0.48 | 0.60 | 0.61 | 0.61 | 0.65 | 0.66 | 0.07 | 0.96 |
| 3 to 5 | 1985 | 71 | 0.46 | 0.57 | 0.58 | 0.58 | 0.64 | 0.63 | 0.07 | 0.96 |
| 4 to 6 | 1902 | 66 | 0.47 | 0.57 | 0.55 | 0.57 | 0.63 | 0.63 | 0.07 | 0.97 |
| 5 to 7 | 1824 | 64 | 0.48 | 0.57 | 0.47 | 0.55 | 0.59 | 0.59 | 0.07 | 0.96 |
| 6 to 8 | 1748 | 63 | 0.48 | 0.55 | 0.45 | 0.53 | 0.53 | 0.54 | 0.07 | 0.96 |

## By time from the last signal to the hit: F1

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 2271 | 96 | 0.10 | 0.16 | 0.11 | 0.13 | 0.15 | 0.16 | 0.08 | 0.96 |
| 1 to 3 | 2171 | 89 | 0.10 | 0.11 | 0.10 | 0.11 | 0.12 | 0.16 | 0.08 | 0.96 |
| 2 to 4 | 2074 | 79 | 0.09 | 0.09 | 0.08 | 0.13 | 0.10 | 0.13 | 0.07 | 0.96 |
| 3 to 5 | 1985 | 71 | 0.09 | 0.08 | 0.10 | 0.05 | 0.12 | 0.11 | 0.07 | 0.96 |
| 4 to 6 | 1902 | 66 | 0.09 | 0.06 | 0.09 | 0.05 | 0.11 | 0.09 | 0.07 | 0.97 |
| 5 to 7 | 1824 | 64 | 0.09 | 0.08 | 0.07 | 0.05 | 0.13 | 0.06 | 0.07 | 0.96 |
| 6 to 8 | 1748 | 63 | 0.09 | 0.10 | 0.07 | 0.09 | 0.08 | 0.06 | 0.07 | 0.96 |

## By time from the last signal to the hit: all signals together, every measure

| s to the hit | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 0 to 2 | 0.76 | 0.16 | 0.13 | 0.22 | 0.58 | 0.90 |
| 1 to 3 | 0.70 | 0.16 | 0.12 | 0.21 | 0.57 | 0.91 |
| 2 to 4 | 0.66 | 0.13 | 0.10 | 0.20 | 0.56 | 0.90 |
| 3 to 5 | 0.63 | 0.11 | 0.07 | 0.24 | 0.56 | 0.86 |
| 4 to 6 | 0.63 | 0.09 | 0.06 | 0.23 | 0.55 | 0.84 |
| 5 to 7 | 0.59 | 0.06 | 0.04 | 0.19 | 0.50 | 0.80 |
| 6 to 8 | 0.54 | 0.06 | 0.04 | 0.17 | 0.50 | 0.80 |

## By seconds of signal used: AUC

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 2596 | 110 | 0.47 | 0.72 | 0.73 | 0.77 | 0.73 | 0.79 | 0.08 | 0.96 |
| 3 | 2485 | 105 | 0.47 | 0.71 | 0.72 | 0.75 | 0.75 | 0.79 | 0.08 | 0.96 |
| 5 | 2271 | 96 | 0.48 | 0.67 | 0.72 | 0.73 | 0.71 | 0.76 | 0.08 | 0.96 |
| 8 | 1985 | 71 | 0.46 | 0.67 | 0.69 | 0.71 | 0.71 | 0.74 | 0.07 | 0.96 |
| 12 | 1672 | 60 | 0.49 | 0.66 | 0.65 | 0.71 | 0.67 | 0.72 | 0.07 | 0.96 |

## By seconds of signal used: F1

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 2596 | 110 | 0.09 | 0.14 | 0.14 | 0.17 | 0.14 | 0.17 | 0.08 | 0.96 |
| 3 | 2485 | 105 | 0.09 | 0.14 | 0.13 | 0.17 | 0.16 | 0.16 | 0.08 | 0.96 |
| 5 | 2271 | 96 | 0.10 | 0.16 | 0.11 | 0.13 | 0.15 | 0.16 | 0.08 | 0.96 |
| 8 | 1985 | 71 | 0.09 | 0.09 | 0.08 | 0.13 | 0.08 | 0.14 | 0.07 | 0.96 |
| 12 | 1672 | 60 | 0.09 | 0.10 | 0.09 | 0.09 | 0.13 | 0.16 | 0.07 | 0.96 |

## By seconds of signal used: all signals together, every measure

| s of signal | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 2 | 0.79 | 0.17 | 0.12 | 0.30 | 0.60 | 0.88 |
| 3 | 0.79 | 0.16 | 0.13 | 0.21 | 0.57 | 0.91 |
| 5 | 0.76 | 0.16 | 0.13 | 0.22 | 0.58 | 0.90 |
| 8 | 0.74 | 0.14 | 0.11 | 0.20 | 0.57 | 0.91 |
| 12 | 0.72 | 0.16 | 0.11 | 0.27 | 0.59 | 0.90 |
