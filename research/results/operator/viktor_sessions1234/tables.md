# Prediction of a hit by window

Scores on flight attempts the model was not fitted on. The hit is looked for in a slot of 2 s; moments with an error before the slot are left out. F1 uses a warning threshold chosen on the fitting attempts. AUC: 0.5 is chance. The last columns are the F1 of a warning given all the time and the accuracy of never warning.


## By time from the last signal to the hit: AUC

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 3515 | 118 | 0.48 | 0.73 | 0.70 | 0.75 | 0.72 | 0.77 | 0.06 | 0.97 |
| 1 to 3 | 3389 | 111 | 0.48 | 0.67 | 0.65 | 0.67 | 0.67 | 0.70 | 0.06 | 0.97 |
| 2 to 4 | 3266 | 100 | 0.47 | 0.64 | 0.59 | 0.63 | 0.64 | 0.66 | 0.06 | 0.97 |
| 3 to 5 | 3151 | 91 | 0.46 | 0.62 | 0.55 | 0.62 | 0.62 | 0.64 | 0.06 | 0.97 |
| 4 to 6 | 3043 | 85 | 0.46 | 0.61 | 0.53 | 0.61 | 0.61 | 0.64 | 0.05 | 0.97 |
| 5 to 7 | 2941 | 82 | 0.46 | 0.61 | 0.47 | 0.60 | 0.59 | 0.63 | 0.05 | 0.97 |
| 6 to 8 | 2842 | 80 | 0.46 | 0.60 | 0.42 | 0.58 | 0.56 | 0.60 | 0.05 | 0.97 |

## By time from the last signal to the hit: F1

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 3515 | 118 | 0.08 | 0.12 | 0.10 | 0.11 | 0.10 | 0.13 | 0.06 | 0.97 |
| 1 to 3 | 3389 | 111 | 0.08 | 0.10 | 0.09 | 0.09 | 0.09 | 0.13 | 0.06 | 0.97 |
| 2 to 4 | 3266 | 100 | 0.07 | 0.09 | 0.06 | 0.10 | 0.08 | 0.10 | 0.06 | 0.97 |
| 3 to 5 | 3151 | 91 | 0.07 | 0.08 | 0.06 | 0.08 | 0.09 | 0.09 | 0.06 | 0.97 |
| 4 to 6 | 3043 | 85 | 0.07 | 0.07 | 0.07 | 0.08 | 0.08 | 0.09 | 0.05 | 0.97 |
| 5 to 7 | 2941 | 82 | 0.07 | 0.06 | 0.05 | 0.06 | 0.09 | 0.08 | 0.05 | 0.97 |
| 6 to 8 | 2842 | 80 | 0.07 | 0.09 | 0.05 | 0.07 | 0.08 | 0.05 | 0.05 | 0.97 |

## By time from the last signal to the hit: all signals together, every measure

| s to the hit | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 0 to 2 | 0.77 | 0.13 | 0.10 | 0.19 | 0.56 | 0.92 |
| 1 to 3 | 0.70 | 0.13 | 0.10 | 0.20 | 0.57 | 0.91 |
| 2 to 4 | 0.66 | 0.10 | 0.07 | 0.17 | 0.55 | 0.91 |
| 3 to 5 | 0.64 | 0.09 | 0.06 | 0.15 | 0.54 | 0.91 |
| 4 to 6 | 0.64 | 0.09 | 0.06 | 0.16 | 0.55 | 0.91 |
| 5 to 7 | 0.63 | 0.08 | 0.05 | 0.17 | 0.54 | 0.88 |
| 6 to 8 | 0.60 | 0.05 | 0.03 | 0.14 | 0.51 | 0.85 |

## By seconds of signal used: AUC

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 3922 | 136 | 0.47 | 0.76 | 0.73 | 0.79 | 0.74 | 0.81 | 0.07 | 0.97 |
| 3 | 3783 | 129 | 0.47 | 0.75 | 0.73 | 0.78 | 0.76 | 0.81 | 0.07 | 0.97 |
| 5 | 3515 | 118 | 0.48 | 0.73 | 0.70 | 0.75 | 0.72 | 0.77 | 0.06 | 0.97 |
| 8 | 3151 | 91 | 0.46 | 0.70 | 0.65 | 0.70 | 0.69 | 0.72 | 0.06 | 0.97 |
| 12 | 2745 | 76 | 0.46 | 0.71 | 0.63 | 0.71 | 0.66 | 0.71 | 0.05 | 0.97 |

## By seconds of signal used: F1

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 3922 | 136 | 0.07 | 0.13 | 0.13 | 0.15 | 0.11 | 0.17 | 0.07 | 0.97 |
| 3 | 3783 | 129 | 0.07 | 0.14 | 0.13 | 0.15 | 0.13 | 0.14 | 0.07 | 0.97 |
| 5 | 3515 | 118 | 0.08 | 0.12 | 0.10 | 0.11 | 0.10 | 0.13 | 0.06 | 0.97 |
| 8 | 3151 | 91 | 0.07 | 0.10 | 0.06 | 0.13 | 0.11 | 0.12 | 0.06 | 0.97 |
| 12 | 2745 | 76 | 0.06 | 0.09 | 0.06 | 0.08 | 0.07 | 0.15 | 0.05 | 0.97 |

## By seconds of signal used: all signals together, every measure

| s of signal | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 2 | 0.81 | 0.17 | 0.11 | 0.35 | 0.63 | 0.88 |
| 3 | 0.81 | 0.14 | 0.10 | 0.22 | 0.58 | 0.91 |
| 5 | 0.77 | 0.13 | 0.10 | 0.19 | 0.56 | 0.92 |
| 8 | 0.72 | 0.12 | 0.09 | 0.20 | 0.57 | 0.92 |
| 12 | 0.71 | 0.15 | 0.13 | 0.17 | 0.57 | 0.95 |
