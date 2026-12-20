# Prediction of a hit by window

Scores on flight attempts the model was not fitted on. The hit is looked for in a slot of 2 s; moments with an error before the slot are left out. F1 uses a warning threshold chosen on the fitting attempts. AUC: 0.5 is chance. The last columns are the F1 of a warning given all the time and the accuracy of never warning.


## By time from the last signal to the hit: AUC

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 4316 | 142 | 0.50 | 0.71 | 0.70 | 0.74 | 0.69 | 0.75 | 0.06 | 0.97 |
| 1 to 3 | 4167 | 135 | 0.50 | 0.66 | 0.64 | 0.67 | 0.65 | 0.68 | 0.06 | 0.97 |
| 2 to 4 | 4021 | 123 | 0.49 | 0.63 | 0.60 | 0.63 | 0.63 | 0.65 | 0.06 | 0.97 |
| 3 to 5 | 3883 | 112 | 0.48 | 0.61 | 0.56 | 0.62 | 0.60 | 0.62 | 0.06 | 0.97 |
| 4 to 6 | 3753 | 105 | 0.48 | 0.60 | 0.53 | 0.60 | 0.59 | 0.61 | 0.05 | 0.97 |
| 5 to 7 | 3630 | 102 | 0.48 | 0.60 | 0.51 | 0.60 | 0.56 | 0.60 | 0.05 | 0.97 |
| 6 to 8 | 3510 | 100 | 0.48 | 0.58 | 0.48 | 0.57 | 0.53 | 0.57 | 0.06 | 0.97 |

## By time from the last signal to the hit: F1

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 4316 | 142 | 0.08 | 0.11 | 0.11 | 0.14 | 0.11 | 0.14 | 0.06 | 0.97 |
| 1 to 3 | 4167 | 135 | 0.08 | 0.10 | 0.09 | 0.09 | 0.09 | 0.14 | 0.06 | 0.97 |
| 2 to 4 | 4021 | 123 | 0.08 | 0.08 | 0.08 | 0.07 | 0.09 | 0.13 | 0.06 | 0.97 |
| 3 to 5 | 3883 | 112 | 0.07 | 0.07 | 0.06 | 0.08 | 0.07 | 0.08 | 0.06 | 0.97 |
| 4 to 6 | 3753 | 105 | 0.07 | 0.05 | 0.05 | 0.06 | 0.07 | 0.05 | 0.05 | 0.97 |
| 5 to 7 | 3630 | 102 | 0.07 | 0.07 | 0.05 | 0.07 | 0.07 | 0.05 | 0.05 | 0.97 |
| 6 to 8 | 3510 | 100 | 0.07 | 0.07 | 0.05 | 0.07 | 0.07 | 0.07 | 0.06 | 0.97 |

## By time from the last signal to the hit: all signals together, every measure

| s to the hit | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 0 to 2 | 0.75 | 0.14 | 0.11 | 0.18 | 0.57 | 0.93 |
| 1 to 3 | 0.68 | 0.14 | 0.10 | 0.21 | 0.57 | 0.92 |
| 2 to 4 | 0.65 | 0.13 | 0.10 | 0.18 | 0.56 | 0.92 |
| 3 to 5 | 0.62 | 0.08 | 0.05 | 0.13 | 0.53 | 0.91 |
| 4 to 6 | 0.61 | 0.05 | 0.04 | 0.10 | 0.51 | 0.90 |
| 5 to 7 | 0.60 | 0.05 | 0.04 | 0.08 | 0.51 | 0.91 |
| 6 to 8 | 0.57 | 0.07 | 0.04 | 0.12 | 0.52 | 0.90 |

## By seconds of signal used: AUC

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 4793 | 160 | 0.49 | 0.74 | 0.73 | 0.78 | 0.72 | 0.79 | 0.06 | 0.97 |
| 3 | 4630 | 153 | 0.49 | 0.73 | 0.73 | 0.77 | 0.74 | 0.79 | 0.06 | 0.97 |
| 5 | 4316 | 142 | 0.50 | 0.71 | 0.70 | 0.74 | 0.69 | 0.75 | 0.06 | 0.97 |
| 8 | 3883 | 112 | 0.48 | 0.69 | 0.66 | 0.70 | 0.67 | 0.70 | 0.06 | 0.97 |
| 12 | 3392 | 95 | 0.48 | 0.69 | 0.64 | 0.70 | 0.65 | 0.69 | 0.05 | 0.97 |

## By seconds of signal used: F1

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 4793 | 160 | 0.08 | 0.14 | 0.14 | 0.14 | 0.10 | 0.16 | 0.06 | 0.97 |
| 3 | 4630 | 153 | 0.08 | 0.14 | 0.12 | 0.15 | 0.11 | 0.14 | 0.06 | 0.97 |
| 5 | 4316 | 142 | 0.08 | 0.11 | 0.11 | 0.14 | 0.11 | 0.14 | 0.06 | 0.97 |
| 8 | 3883 | 112 | 0.07 | 0.08 | 0.07 | 0.10 | 0.10 | 0.13 | 0.06 | 0.97 |
| 12 | 3392 | 95 | 0.07 | 0.12 | 0.05 | 0.12 | 0.08 | 0.12 | 0.05 | 0.97 |

## By seconds of signal used: all signals together, every measure

| s of signal | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 2 | 0.79 | 0.16 | 0.12 | 0.25 | 0.59 | 0.91 |
| 3 | 0.79 | 0.14 | 0.11 | 0.20 | 0.57 | 0.92 |
| 5 | 0.75 | 0.14 | 0.11 | 0.18 | 0.57 | 0.93 |
| 8 | 0.70 | 0.13 | 0.11 | 0.15 | 0.56 | 0.94 |
| 12 | 0.69 | 0.12 | 0.09 | 0.18 | 0.56 | 0.93 |
