# Prediction of a hit by window

Scores on flight attempts the model was not fitted on. The hit is looked for in a slot of 2 s; moments with an error before the slot are left out. F1 uses a warning threshold chosen on the fitting attempts. AUC: 0.5 is chance. The last columns are the F1 of a warning given all the time and the accuracy of never warning.


## By time from the last signal to the hit: AUC

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 1512 | 74 | 0.47 | 0.68 | 0.73 | 0.71 | 0.74 | 0.76 | 0.09 | 0.95 |
| 1 to 3 | 1437 | 68 | 0.47 | 0.63 | 0.68 | 0.64 | 0.71 | 0.70 | 0.09 | 0.95 |
| 2 to 4 | 1365 | 60 | 0.46 | 0.60 | 0.63 | 0.61 | 0.70 | 0.67 | 0.08 | 0.96 |
| 3 to 5 | 1298 | 53 | 0.37 | 0.55 | 0.65 | 0.60 | 0.70 | 0.68 | 0.08 | 0.96 |
| 4 to 6 | 1236 | 48 | 0.38 | 0.50 | 0.65 | 0.57 | 0.71 | 0.68 | 0.07 | 0.96 |
| 5 to 7 | 1179 | 46 | 0.45 | 0.49 | 0.59 | 0.51 | 0.67 | 0.61 | 0.08 | 0.96 |
| 6 to 8 | 1124 | 45 | 0.42 | 0.47 | 0.54 | 0.47 | 0.63 | 0.53 | 0.08 | 0.96 |

## By time from the last signal to the hit: F1

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 1512 | 74 | 0.11 | 0.14 | 0.18 | 0.16 | 0.17 | 0.20 | 0.09 | 0.95 |
| 1 to 3 | 1437 | 68 | 0.11 | 0.11 | 0.15 | 0.14 | 0.11 | 0.18 | 0.09 | 0.95 |
| 2 to 4 | 1365 | 60 | 0.10 | 0.09 | 0.16 | 0.14 | 0.12 | 0.16 | 0.08 | 0.96 |
| 3 to 5 | 1298 | 53 | 0.09 | 0.09 | 0.15 | 0.14 | 0.18 | 0.11 | 0.08 | 0.96 |
| 4 to 6 | 1236 | 48 | 0.09 | 0.04 | 0.14 | 0.08 | 0.20 | 0.11 | 0.07 | 0.96 |
| 5 to 7 | 1179 | 46 | 0.10 | 0.04 | 0.10 | 0.05 | 0.17 | 0.06 | 0.08 | 0.96 |
| 6 to 8 | 1124 | 45 | 0.10 | 0.00 | 0.12 | 0.03 | 0.16 | 0.06 | 0.08 | 0.96 |

## By time from the last signal to the hit: all signals together, every measure

| s to the hit | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 0 to 2 | 0.76 | 0.20 | 0.15 | 0.30 | 0.61 | 0.88 |
| 1 to 3 | 0.70 | 0.18 | 0.15 | 0.25 | 0.59 | 0.89 |
| 2 to 4 | 0.67 | 0.16 | 0.15 | 0.18 | 0.57 | 0.92 |
| 3 to 5 | 0.68 | 0.11 | 0.10 | 0.13 | 0.54 | 0.92 |
| 4 to 6 | 0.68 | 0.11 | 0.09 | 0.17 | 0.55 | 0.90 |
| 5 to 7 | 0.61 | 0.06 | 0.04 | 0.13 | 0.50 | 0.85 |
| 6 to 8 | 0.53 | 0.06 | 0.04 | 0.11 | 0.50 | 0.86 |

## By seconds of signal used: AUC

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 1757 | 86 | 0.46 | 0.72 | 0.74 | 0.76 | 0.74 | 0.79 | 0.09 | 0.95 |
| 3 | 1673 | 82 | 0.46 | 0.70 | 0.73 | 0.74 | 0.76 | 0.79 | 0.09 | 0.95 |
| 5 | 1512 | 74 | 0.47 | 0.68 | 0.73 | 0.71 | 0.74 | 0.76 | 0.09 | 0.95 |
| 8 | 1298 | 53 | 0.37 | 0.64 | 0.74 | 0.69 | 0.76 | 0.76 | 0.08 | 0.96 |
| 12 | 1069 | 42 | 0.44 | 0.54 | 0.71 | 0.62 | 0.72 | 0.69 | 0.08 | 0.96 |

## By seconds of signal used: F1

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 1757 | 86 | 0.10 | 0.17 | 0.18 | 0.18 | 0.16 | 0.20 | 0.09 | 0.95 |
| 3 | 1673 | 82 | 0.09 | 0.19 | 0.19 | 0.16 | 0.18 | 0.18 | 0.09 | 0.95 |
| 5 | 1512 | 74 | 0.11 | 0.14 | 0.18 | 0.16 | 0.17 | 0.20 | 0.09 | 0.95 |
| 8 | 1298 | 53 | 0.09 | 0.15 | 0.19 | 0.15 | 0.15 | 0.17 | 0.08 | 0.96 |
| 12 | 1069 | 42 | 0.10 | 0.06 | 0.17 | 0.07 | 0.15 | 0.14 | 0.08 | 0.96 |

## By seconds of signal used: all signals together, every measure

| s of signal | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 2 | 0.79 | 0.20 | 0.15 | 0.30 | 0.61 | 0.88 |
| 3 | 0.79 | 0.18 | 0.14 | 0.24 | 0.58 | 0.89 |
| 5 | 0.76 | 0.20 | 0.15 | 0.30 | 0.61 | 0.88 |
| 8 | 0.76 | 0.17 | 0.12 | 0.30 | 0.61 | 0.88 |
| 12 | 0.69 | 0.14 | 0.09 | 0.26 | 0.58 | 0.87 |
