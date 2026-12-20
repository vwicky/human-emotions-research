# Prediction of a hit by window

Scores on flight attempts the model was not fitted on. The hit is looked for in a slot of 2 s; moments with an error before the slot are left out. F1 uses a warning threshold chosen on the fitting attempts. AUC: 0.5 is chance. The last columns are the F1 of a warning given all the time and the accuracy of never warning.


## By time from the last signal to the hit: AUC

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 2902 | 106 | 0.49 | 0.70 | 0.71 | 0.73 | 0.72 | 0.76 | 0.07 | 0.96 |
| 1 to 3 | 2790 | 99 | 0.48 | 0.64 | 0.66 | 0.66 | 0.69 | 0.70 | 0.07 | 0.96 |
| 2 to 4 | 2681 | 88 | 0.48 | 0.62 | 0.61 | 0.62 | 0.66 | 0.67 | 0.06 | 0.97 |
| 3 to 5 | 2580 | 79 | 0.46 | 0.62 | 0.58 | 0.62 | 0.64 | 0.65 | 0.06 | 0.97 |
| 4 to 6 | 2486 | 74 | 0.46 | 0.61 | 0.55 | 0.61 | 0.63 | 0.65 | 0.06 | 0.97 |
| 5 to 7 | 2397 | 72 | 0.48 | 0.60 | 0.49 | 0.59 | 0.60 | 0.62 | 0.06 | 0.97 |
| 6 to 8 | 2310 | 70 | 0.47 | 0.60 | 0.44 | 0.58 | 0.55 | 0.59 | 0.06 | 0.97 |

## By time from the last signal to the hit: F1

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 2902 | 106 | 0.09 | 0.14 | 0.12 | 0.09 | 0.13 | 0.12 | 0.07 | 0.96 |
| 1 to 3 | 2790 | 99 | 0.09 | 0.10 | 0.10 | 0.11 | 0.09 | 0.10 | 0.07 | 0.96 |
| 2 to 4 | 2681 | 88 | 0.08 | 0.07 | 0.08 | 0.10 | 0.09 | 0.12 | 0.06 | 0.97 |
| 3 to 5 | 2580 | 79 | 0.07 | 0.08 | 0.07 | 0.08 | 0.08 | 0.09 | 0.06 | 0.97 |
| 4 to 6 | 2486 | 74 | 0.07 | 0.06 | 0.05 | 0.07 | 0.07 | 0.11 | 0.06 | 0.97 |
| 5 to 7 | 2397 | 72 | 0.08 | 0.08 | 0.05 | 0.08 | 0.10 | 0.08 | 0.06 | 0.97 |
| 6 to 8 | 2310 | 70 | 0.08 | 0.07 | 0.05 | 0.07 | 0.07 | 0.05 | 0.06 | 0.97 |

## By time from the last signal to the hit: all signals together, every measure

| s to the hit | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 0 to 2 | 0.76 | 0.12 | 0.10 | 0.14 | 0.55 | 0.92 |
| 1 to 3 | 0.70 | 0.10 | 0.07 | 0.16 | 0.54 | 0.90 |
| 2 to 4 | 0.67 | 0.12 | 0.09 | 0.19 | 0.56 | 0.91 |
| 3 to 5 | 0.65 | 0.09 | 0.06 | 0.16 | 0.54 | 0.89 |
| 4 to 6 | 0.65 | 0.11 | 0.08 | 0.19 | 0.56 | 0.91 |
| 5 to 7 | 0.62 | 0.08 | 0.05 | 0.21 | 0.54 | 0.85 |
| 6 to 8 | 0.59 | 0.05 | 0.03 | 0.14 | 0.50 | 0.83 |

## By seconds of signal used: AUC

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 3265 | 122 | 0.48 | 0.74 | 0.72 | 0.77 | 0.73 | 0.79 | 0.07 | 0.96 |
| 3 | 3141 | 116 | 0.48 | 0.73 | 0.72 | 0.76 | 0.75 | 0.79 | 0.07 | 0.96 |
| 5 | 2902 | 106 | 0.49 | 0.70 | 0.71 | 0.73 | 0.72 | 0.76 | 0.07 | 0.96 |
| 8 | 2580 | 79 | 0.46 | 0.70 | 0.67 | 0.71 | 0.71 | 0.74 | 0.06 | 0.97 |
| 12 | 2224 | 66 | 0.47 | 0.71 | 0.63 | 0.72 | 0.68 | 0.73 | 0.06 | 0.97 |

## By seconds of signal used: F1

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 3265 | 122 | 0.08 | 0.15 | 0.13 | 0.17 | 0.13 | 0.16 | 0.07 | 0.96 |
| 3 | 3141 | 116 | 0.08 | 0.16 | 0.11 | 0.15 | 0.14 | 0.14 | 0.07 | 0.96 |
| 5 | 2902 | 106 | 0.09 | 0.14 | 0.12 | 0.09 | 0.13 | 0.12 | 0.07 | 0.96 |
| 8 | 2580 | 79 | 0.07 | 0.13 | 0.08 | 0.15 | 0.10 | 0.15 | 0.06 | 0.97 |
| 12 | 2224 | 66 | 0.07 | 0.11 | 0.06 | 0.12 | 0.12 | 0.17 | 0.06 | 0.97 |

## By seconds of signal used: all signals together, every measure

| s of signal | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 2 | 0.79 | 0.16 | 0.11 | 0.29 | 0.60 | 0.89 |
| 3 | 0.79 | 0.14 | 0.11 | 0.22 | 0.57 | 0.90 |
| 5 | 0.76 | 0.12 | 0.10 | 0.14 | 0.55 | 0.92 |
| 8 | 0.74 | 0.15 | 0.12 | 0.22 | 0.58 | 0.93 |
| 12 | 0.73 | 0.17 | 0.16 | 0.18 | 0.58 | 0.95 |
