# Prediction of a hit by window

Scores on flight attempts the model was not fitted on. The hit is looked for in a slot of 2 s; moments with an error before the slot are left out. F1 uses a warning threshold chosen on the fitting attempts. AUC: 0.5 is chance. The last columns are the F1 of a warning given all the time and the accuracy of never warning.


## By time from the last signal to the hit: AUC

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 6425 | 206 | 0.50 | 0.67 | 0.69 | 0.71 | 0.66 | 0.72 | 0.06 | 0.97 |
| 1 to 3 | 6203 | 197 | 0.50 | 0.62 | 0.65 | 0.65 | 0.63 | 0.67 | 0.06 | 0.97 |
| 2 to 4 | 5986 | 183 | 0.50 | 0.57 | 0.62 | 0.60 | 0.61 | 0.64 | 0.06 | 0.97 |
| 3 to 5 | 5779 | 171 | 0.50 | 0.55 | 0.60 | 0.58 | 0.60 | 0.61 | 0.06 | 0.97 |
| 4 to 6 | 5583 | 164 | 0.50 | 0.53 | 0.58 | 0.56 | 0.58 | 0.60 | 0.06 | 0.97 |
| 5 to 7 | 5397 | 159 | 0.50 | 0.54 | 0.57 | 0.55 | 0.56 | 0.59 | 0.06 | 0.97 |
| 6 to 8 | 5214 | 151 | 0.50 | 0.52 | 0.54 | 0.52 | 0.53 | 0.56 | 0.06 | 0.97 |

## By time from the last signal to the hit: F1

| s to the hit | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 to 2 | 6425 | 206 | 0.07 | 0.11 | 0.09 | 0.10 | 0.09 | 0.14 | 0.06 | 0.97 |
| 1 to 3 | 6203 | 197 | 0.07 | 0.08 | 0.08 | 0.07 | 0.09 | 0.12 | 0.06 | 0.97 |
| 2 to 4 | 5986 | 183 | 0.07 | 0.06 | 0.07 | 0.07 | 0.07 | 0.08 | 0.06 | 0.97 |
| 3 to 5 | 5779 | 171 | 0.07 | 0.06 | 0.07 | 0.05 | 0.07 | 0.06 | 0.06 | 0.97 |
| 4 to 6 | 5583 | 164 | 0.07 | 0.04 | 0.06 | 0.05 | 0.07 | 0.06 | 0.06 | 0.97 |
| 5 to 7 | 5397 | 159 | 0.07 | 0.05 | 0.07 | 0.04 | 0.07 | 0.05 | 0.06 | 0.97 |
| 6 to 8 | 5214 | 151 | 0.07 | 0.03 | 0.06 | 0.04 | 0.07 | 0.06 | 0.06 | 0.97 |

## By time from the last signal to the hit: all signals together, every measure

| s to the hit | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 0 to 2 | 0.72 | 0.14 | 0.12 | 0.17 | 0.56 | 0.93 |
| 1 to 3 | 0.67 | 0.12 | 0.09 | 0.17 | 0.56 | 0.92 |
| 2 to 4 | 0.64 | 0.08 | 0.06 | 0.14 | 0.53 | 0.91 |
| 3 to 5 | 0.61 | 0.06 | 0.04 | 0.13 | 0.52 | 0.87 |
| 4 to 6 | 0.60 | 0.06 | 0.04 | 0.15 | 0.52 | 0.87 |
| 5 to 7 | 0.59 | 0.05 | 0.03 | 0.11 | 0.51 | 0.89 |
| 6 to 8 | 0.56 | 0.06 | 0.04 | 0.09 | 0.52 | 0.91 |

## By seconds of signal used: AUC

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 7139 | 232 | 0.50 | 0.69 | 0.71 | 0.74 | 0.69 | 0.76 | 0.06 | 0.97 |
| 3 | 6895 | 222 | 0.50 | 0.69 | 0.71 | 0.73 | 0.70 | 0.75 | 0.06 | 0.97 |
| 5 | 6425 | 206 | 0.50 | 0.67 | 0.69 | 0.71 | 0.66 | 0.72 | 0.06 | 0.97 |
| 8 | 5779 | 171 | 0.50 | 0.63 | 0.67 | 0.67 | 0.65 | 0.68 | 0.06 | 0.97 |
| 12 | 5036 | 141 | 0.50 | 0.62 | 0.63 | 0.64 | 0.61 | 0.66 | 0.05 | 0.97 |

## By seconds of signal used: F1

| s of signal | moments | before a hit | level | face | controls | face + controls | drone | all | always warn F1 | never warn accuracy |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 7139 | 232 | 0.06 | 0.13 | 0.11 | 0.14 | 0.09 | 0.15 | 0.06 | 0.97 |
| 3 | 6895 | 222 | 0.07 | 0.13 | 0.10 | 0.13 | 0.10 | 0.15 | 0.06 | 0.97 |
| 5 | 6425 | 206 | 0.07 | 0.11 | 0.09 | 0.10 | 0.09 | 0.14 | 0.06 | 0.97 |
| 8 | 5779 | 171 | 0.07 | 0.07 | 0.09 | 0.09 | 0.08 | 0.10 | 0.06 | 0.97 |
| 12 | 5036 | 141 | 0.07 | 0.09 | 0.07 | 0.06 | 0.07 | 0.07 | 0.05 | 0.97 |

## By seconds of signal used: all signals together, every measure

| s of signal | auc | f1 | precision | recall | balanced_accuracy | accuracy |
|---|---|---|---|---|---|---|
| 2 | 0.76 | 0.15 | 0.11 | 0.24 | 0.59 | 0.91 |
| 3 | 0.75 | 0.15 | 0.13 | 0.18 | 0.57 | 0.93 |
| 5 | 0.72 | 0.14 | 0.12 | 0.17 | 0.56 | 0.93 |
| 8 | 0.68 | 0.10 | 0.07 | 0.15 | 0.55 | 0.92 |
| 12 | 0.66 | 0.07 | 0.05 | 0.11 | 0.52 | 0.92 |
