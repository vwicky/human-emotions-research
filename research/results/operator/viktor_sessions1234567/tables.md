# Prediction of a hit by window

Scores on flight attempts the model was not fitted on. The hit is looked for in a slot of 2 s; moments with an error before the slot are left out. F1 uses a warning threshold chosen on the fitting attempts. AUC: 0.5 is chance. The last columns are the F1 of a warning given all the time and the accuracy of never warning.


## By time from the last signal to the hit: AUC

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 5689 | 186 | 0.51 | 0.67 | 0.69 | 0.71 | 0.66 | 0.73 | 0.06 | 0.97 |
| 1 to 3 | 5491 | 177 | 0.51 | 0.62 | 0.64 | 0.64 | 0.63 | 0.67 | 0.06 | 0.97 |
| 2 to 4 | 5298 | 163 | 0.51 | 0.58 | 0.60 | 0.60 | 0.61 | 0.63 | 0.06 | 0.97 |
| 3 to 5 | 5115 | 151 | 0.50 | 0.56 | 0.57 | 0.57 | 0.59 | 0.61 | 0.06 | 0.97 |
| 4 to 6 | 4942 | 144 | 0.50 | 0.54 | 0.54 | 0.54 | 0.57 | 0.58 | 0.06 | 0.97 |
| 5 to 7 | 4778 | 139 | 0.50 | 0.55 | 0.53 | 0.54 | 0.54 | 0.58 | 0.06 | 0.97 |
| 6 to 8 | 4617 | 132 | 0.50 | 0.54 | 0.52 | 0.53 | 0.52 | 0.56 | 0.06 | 0.97 |

## By time from the last signal to the hit: F1

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 5689 | 186 | 0.08 | 0.12 | 0.12 | 0.12 | 0.08 | 0.13 | 0.06 | 0.97 |
| 1 to 3 | 5491 | 177 | 0.08 | 0.09 | 0.08 | 0.09 | 0.09 | 0.11 | 0.06 | 0.97 |
| 2 to 4 | 5298 | 163 | 0.08 | 0.09 | 0.07 | 0.07 | 0.08 | 0.09 | 0.06 | 0.97 |
| 3 to 5 | 5115 | 151 | 0.07 | 0.06 | 0.05 | 0.04 | 0.06 | 0.07 | 0.06 | 0.97 |
| 4 to 6 | 4942 | 144 | 0.07 | 0.05 | 0.06 | 0.05 | 0.08 | 0.07 | 0.06 | 0.97 |
| 5 to 7 | 4778 | 139 | 0.07 | 0.05 | 0.07 | 0.04 | 0.06 | 0.06 | 0.06 | 0.97 |
| 6 to 8 | 4617 | 132 | 0.07 | 0.04 | 0.06 | 0.06 | 0.06 | 0.05 | 0.06 | 0.97 |

## By time from the last signal to the hit: all signals together, every measure

| s to the hit | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 0 to 2 | 0.73 | 0.13 | 0.10 | 0.18 | 0.56 | 0.92 |
| 1 to 3 | 0.67 | 0.11 | 0.08 | 0.19 | 0.56 | 0.90 |
| 2 to 4 | 0.63 | 0.09 | 0.07 | 0.16 | 0.54 | 0.90 |
| 3 to 5 | 0.61 | 0.07 | 0.05 | 0.13 | 0.52 | 0.90 |
| 4 to 6 | 0.58 | 0.07 | 0.05 | 0.13 | 0.53 | 0.90 |
| 5 to 7 | 0.58 | 0.06 | 0.04 | 0.08 | 0.51 | 0.92 |
| 6 to 8 | 0.56 | 0.05 | 0.04 | 0.09 | 0.51 | 0.91 |

## By seconds of signal used: AUC

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 6323 | 208 | 0.50 | 0.71 | 0.71 | 0.75 | 0.69 | 0.77 | 0.06 | 0.97 |
| 3 | 6106 | 199 | 0.50 | 0.70 | 0.71 | 0.74 | 0.70 | 0.76 | 0.06 | 0.97 |
| 5 | 5689 | 186 | 0.51 | 0.67 | 0.69 | 0.71 | 0.66 | 0.73 | 0.06 | 0.97 |
| 8 | 5115 | 151 | 0.50 | 0.64 | 0.65 | 0.66 | 0.65 | 0.68 | 0.06 | 0.97 |
| 12 | 4461 | 124 | 0.51 | 0.64 | 0.63 | 0.66 | 0.62 | 0.67 | 0.05 | 0.97 |

## By seconds of signal used: F1

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 6323 | 208 | 0.08 | 0.14 | 0.11 | 0.14 | 0.09 | 0.15 | 0.06 | 0.97 |
| 3 | 6106 | 199 | 0.08 | 0.15 | 0.08 | 0.15 | 0.10 | 0.16 | 0.06 | 0.97 |
| 5 | 5689 | 186 | 0.08 | 0.12 | 0.12 | 0.12 | 0.08 | 0.13 | 0.06 | 0.97 |
| 8 | 5115 | 151 | 0.07 | 0.09 | 0.09 | 0.09 | 0.08 | 0.10 | 0.06 | 0.97 |
| 12 | 4461 | 124 | 0.07 | 0.06 | 0.06 | 0.06 | 0.07 | 0.10 | 0.05 | 0.97 |

## By seconds of signal used: all signals together, every measure

| s of signal | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 2 | 0.77 | 0.15 | 0.12 | 0.20 | 0.58 | 0.93 |
| 3 | 0.76 | 0.16 | 0.13 | 0.21 | 0.58 | 0.93 |
| 5 | 0.73 | 0.13 | 0.10 | 0.18 | 0.56 | 0.92 |
| 8 | 0.68 | 0.10 | 0.07 | 0.17 | 0.55 | 0.91 |
| 12 | 0.67 | 0.10 | 0.07 | 0.18 | 0.55 | 0.91 |
