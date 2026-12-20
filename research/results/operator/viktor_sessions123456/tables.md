# Prediction of a hit by window

Scores on flight attempts the model was not fitted on. The hit is looked for in a slot of 2 s; moments with an error before the slot are left out. F1 uses a warning threshold chosen on the fitting attempts. AUC: 0.5 is chance. The last columns are the F1 of a warning given all the time and the accuracy of never warning.


## By time from the last signal to the hit: AUC

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 4994 | 169 | 0.50 | 0.70 | 0.70 | 0.73 | 0.69 | 0.74 | 0.07 | 0.97 |
| 1 to 3 | 4818 | 161 | 0.50 | 0.64 | 0.65 | 0.66 | 0.65 | 0.68 | 0.06 | 0.97 |
| 2 to 4 | 4646 | 148 | 0.49 | 0.61 | 0.61 | 0.62 | 0.64 | 0.65 | 0.06 | 0.97 |
| 3 to 5 | 4483 | 137 | 0.48 | 0.59 | 0.59 | 0.60 | 0.62 | 0.63 | 0.06 | 0.97 |
| 4 to 6 | 4328 | 130 | 0.48 | 0.59 | 0.56 | 0.58 | 0.61 | 0.62 | 0.06 | 0.97 |
| 5 to 7 | 4181 | 127 | 0.48 | 0.58 | 0.55 | 0.58 | 0.59 | 0.61 | 0.06 | 0.97 |
| 6 to 8 | 4037 | 122 | 0.49 | 0.56 | 0.53 | 0.56 | 0.56 | 0.57 | 0.06 | 0.97 |

## By time from the last signal to the hit: F1

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 4994 | 169 | 0.08 | 0.11 | 0.11 | 0.11 | 0.11 | 0.14 | 0.07 | 0.97 |
| 1 to 3 | 4818 | 161 | 0.08 | 0.09 | 0.09 | 0.09 | 0.08 | 0.12 | 0.06 | 0.97 |
| 2 to 4 | 4646 | 148 | 0.07 | 0.07 | 0.08 | 0.07 | 0.07 | 0.11 | 0.06 | 0.97 |
| 3 to 5 | 4483 | 137 | 0.07 | 0.07 | 0.06 | 0.07 | 0.07 | 0.08 | 0.06 | 0.97 |
| 4 to 6 | 4328 | 130 | 0.07 | 0.06 | 0.07 | 0.07 | 0.07 | 0.07 | 0.06 | 0.97 |
| 5 to 7 | 4181 | 127 | 0.07 | 0.06 | 0.07 | 0.06 | 0.08 | 0.05 | 0.06 | 0.97 |
| 6 to 8 | 4037 | 122 | 0.07 | 0.06 | 0.06 | 0.08 | 0.07 | 0.07 | 0.06 | 0.97 |

## By time from the last signal to the hit: all signals together, every measure

| s to the hit | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 0 to 2 | 0.74 | 0.14 | 0.11 | 0.18 | 0.57 | 0.92 |
| 1 to 3 | 0.68 | 0.12 | 0.10 | 0.17 | 0.56 | 0.92 |
| 2 to 4 | 0.65 | 0.11 | 0.08 | 0.16 | 0.55 | 0.92 |
| 3 to 5 | 0.63 | 0.08 | 0.06 | 0.12 | 0.53 | 0.92 |
| 4 to 6 | 0.62 | 0.07 | 0.05 | 0.18 | 0.53 | 0.87 |
| 5 to 7 | 0.61 | 0.05 | 0.04 | 0.09 | 0.51 | 0.90 |
| 6 to 8 | 0.57 | 0.07 | 0.04 | 0.16 | 0.52 | 0.86 |

## By seconds of signal used: AUC

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 5559 | 189 | 0.48 | 0.73 | 0.72 | 0.77 | 0.71 | 0.78 | 0.07 | 0.97 |
| 3 | 5366 | 181 | 0.49 | 0.72 | 0.72 | 0.76 | 0.73 | 0.78 | 0.07 | 0.97 |
| 5 | 4994 | 169 | 0.50 | 0.70 | 0.70 | 0.73 | 0.69 | 0.74 | 0.07 | 0.97 |
| 8 | 4483 | 137 | 0.48 | 0.67 | 0.67 | 0.69 | 0.68 | 0.70 | 0.06 | 0.97 |
| 12 | 3895 | 114 | 0.49 | 0.66 | 0.64 | 0.68 | 0.65 | 0.69 | 0.06 | 0.97 |

## By seconds of signal used: F1

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 5559 | 189 | 0.06 | 0.15 | 0.11 | 0.15 | 0.11 | 0.14 | 0.07 | 0.97 |
| 3 | 5366 | 181 | 0.07 | 0.14 | 0.12 | 0.15 | 0.11 | 0.14 | 0.07 | 0.97 |
| 5 | 4994 | 169 | 0.08 | 0.11 | 0.11 | 0.11 | 0.11 | 0.14 | 0.07 | 0.97 |
| 8 | 4483 | 137 | 0.07 | 0.10 | 0.09 | 0.06 | 0.08 | 0.15 | 0.06 | 0.97 |
| 12 | 3895 | 114 | 0.07 | 0.09 | 0.06 | 0.10 | 0.08 | 0.12 | 0.06 | 0.97 |

## By seconds of signal used: all signals together, every measure

| s of signal | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 2 | 0.78 | 0.14 | 0.11 | 0.21 | 0.57 | 0.92 |
| 3 | 0.78 | 0.14 | 0.11 | 0.22 | 0.58 | 0.91 |
| 5 | 0.74 | 0.14 | 0.11 | 0.18 | 0.57 | 0.92 |
| 8 | 0.70 | 0.15 | 0.15 | 0.15 | 0.56 | 0.95 |
| 12 | 0.69 | 0.12 | 0.10 | 0.17 | 0.56 | 0.93 |
