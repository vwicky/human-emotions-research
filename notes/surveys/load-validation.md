# Validating an operator-state indicator against "real load" with one participant: methodology survey

Date of survey: 7 Dec 2026. Scope: how workload, strain and fatigue estimators are validated in MATB-like, UAV, aviation and control-room tasks, and what is defensible for a one-person, one-week study with a webcam (face, rPPG) plus keyboard and mouse dynamics.

Read marks used for every source: F = full text opened, A = abstract only, S = search snippet or secondary citation only, M = from memory, not checked. Numbers in square brackets refer to the source list in section 9. No number is given without a source; where a number is my own arithmetic on a sourced number, this is said.

Limits of this survey. Three planned searches were not carried out (passive-viewing or yoked control designs; originals of RSME, Bedford, SWAT; block bootstrap references). Statements on those items are marked M. Several publisher pages refused automated access (SAGE, Springer, BMJ, HAL, bioRxiv, Cranfield), so some classic papers are cited from abstracts or secondary snippets and are marked A or S. One source from a Russian institution surfaced during the search and was not used (see section 9, last entry).

Already known and not re-derived here: NASA-TLX (raw), KSS, SAM, ISA, the review of 19 MATB studies (used below only for facts that were not in the earlier brief), Smith and Little 2018, the per-subject permutation test idea, personal-baseline normalisation.

---

## 1. What "real load" can mean, and which reference each meaning needs

### 1.1 Five meanings, five references

| Meaning of "load" | What it is | Reference measure | Who controls it | Strength | Weakness for our case |
|---|---|---|---|---|---|
| Imposed task demand | The load level set by the experimenter (event rates, tracking difficulty, typing rate) | The protocol itself (block label easy, medium, hard) | Experimenter, can be randomised | Only reference that supports a causal statement, because it is manipulated and randomised | It is demand, not the operator's state; the keyboard and mouse channel is partly produced by it (circularity, section 5) |
| Task performance | Tracking RMSE, reaction time, misses, false alarms | Logged by the task | Outcome | Objective, continuous, available per window | Dissociates from effort: performance can be protected by investing effort, or collapse at overload [4][5]; in the MATB review tracking RMSE was the main objective measure [8] |
| Subjective workload | Experienced load | NASA-TLX after block; ISA or another single item during or between blocks; RSME, Bedford, SWAT as alternatives [79, M] | Outcome | Closest to "experienced strain"; cheap | Retrospective, demand characteristics, and with an author-participant directly exposed to expectancy (section 5.5) |
| Physiological reference | Autonomic activation | Contact heart rate (ECG or chest strap), pupil diameter | Outcome | Checks the camera pulse channel itself | Not a ground truth of load: physiological metrics are sensitive but divergent [6][9] |
| Fatigue and drowsiness | Decline of alertness with time awake, time of day, time on task | KSS before and after; PVT (response speed, lapses); time on task as the manipulated factor | Partly experimenter (time of day, block length) | Standard references exist | Hard to induce strongly without sleep loss (section 6) |

### 1.2 The classic framework for judging a workload measure

| Criterion | Definition | Source and mark |
|---|---|---|
| Sensitivity | Ability to discriminate between levels of load | O'Donnell and Eggemeier 1986 [1, S]; ISO 10075-3 clause 3.4: discriminates "different degrees of the object of measurement, e.g. different degrees of mental strain or fatigue" [3, F] |
| Diagnosticity | Ability to tell kinds or sources of load apart | [1, S]; ISO 10075-3 clause 3.5: discriminate "different kinds or sources of mental workload" or its effects, such as fatigue, monotony, satiation, reduced vigilance [3, F] |
| Intrusiveness | Degree to which measuring disturbs the primary task | [1, S] |
| Implementation requirements | Equipment, training, time | [1, S] |
| Operator acceptance | Willingness of operators to use the technique | [1, S] |
| Selectivity (validity) | Responds to workload and not to unrelated factors (physical activity, emotion, lighting) | Attributed in later literature to Eggemeier, Wilson, Kramer and Damos 1991 [2, S] |
| Reliability | Precision and repeatability; ISO splits it into homogeneity, consistency, stability (time-delayed replication), inter-rater reliability | ISO 10075-3 clause 3.2 [3, F]; in the Eggemeier line attributed to the 1991 list [2, S] |
| Objectivity | Independence of results from the person administering and analysing | ISO 10075-3 clause 3.1 [3, F] |
| Validity | Measures what it is intended to measure; assessed by concurrent, criterion-related or factorial validation | ISO 10075-3 clause 3.3 [3, F] |
| Generalizability (relative, absolute) | Relative: the rank order of conditions (low to high) is replicable. Absolute: an absolute level can be replicated | ISO 10075-3 clauses 3.6.1 and 3.6.2 [3, F] |
| Usability | Effectiveness, efficiency and satisfaction in a context of use | ISO 10075-3 clause 3.7 [3, F] |

Note on attribution. The secondary sources found describe the 1986 chapter as proposing five criteria (sensitivity, diagnosticity, intrusiveness, implementation requirements, operator acceptance), with sensitivity and diagnosticity as the two major ones; selectivity and reliability are cited from the 1991 chapter. The primary chapters were not opened, so cite the list with that caution [1][2, S]. ISO 10075-3:2004 was confirmed in 2019 and a second edition is in drafting (ISO catalogue, S).

Useful consequence for our wording: ISO's "relative generalizability" is exactly the claim a one-person study can support (the indicator ranks easy, medium, hard blocks correctly, and the ranking replicates across days). "Absolute generalizability" and "critical values" (a threshold that means overload) presuppose high-precision absolute scores (ISO clause 3.8) and cannot be supported here [3, F].

### 1.3 Dissociation between measures

| Finding | Source and mark |
|---|---|
| Performance and subjective ratings dissociate in predictable situations: when more resources are invested to improve a resource-limited task (performance improves, rated load rises), when working-memory demand rises through time-sharing, and when performance depends on resource competition while ratings follow total investment | Yeh and Wickens 1988 [4, A] |
| Across the literature, dissociations and insensitivities between workload measures "occur more frequently than extant explanatory theories imply"; three patterns are named: association, insensitivity, dissociation | Hancock and Matthews 2019 [5, A] |
| N = 150, unmanned ground vehicle simulation, EEG, ECG, transcranial Doppler, fNIRS, eye tracking and subjective ratings: single metrics were reliable and sensitive to demand, but no general workload factor was found; the authors advise caution about combining metrics, especially for individual operators | Matthews et al. 2015 [6, A] |
| Physiological measures are sensitive to mental workload but no single measure clearly discriminates it; triangulation is recommended (58 articles) | Charles and Nixon 2019 [9, A] |
| Most physiological measures discriminate workload changes but are not universally valid across task scenarios | Tao et al. 2019 [10, S] |
| Strong differences between persons in which physiological measure follows ISA ratings (for example pupil diameter R = .61 to .79 with ISA in 7 of 10 participants; R-R interval negative in two participants and positive in one) | Marinescu et al. 2018 [17, F] |
| In the MATB review, heart rate was inconsistent across studies and MATB workload was not associated with heart-rate change in the cited study; HRV is described as more sensitive to task versus rest than to difficulty within a task | Pontiggia et al. 2024 [8, F] |
| In fighter-simulator approaches heart-rate measures separated the high-performance from the sub-standard category but not sub-standard from low performance (insensitivity at the top of the range) | Mansikka et al. 2016 [16, F] |
| In a driving simulator heart rate rose with each n-back level while driving performance measures changed minimally | Mehler et al. 2009 [19, F] |

### 1.4 What this implies for the claim "the indicator follows load"

1. The phrase must name its reference. The only version that is both testable and causal with one participant is: "the indicator is sensitive to imposed task demand, in the pre-specified direction, under randomised presentation". This is sensitivity in the sense of [1] and ISO 3.4, plus relative generalizability if it replicates across days.
2. Agreement with subjective ratings and with performance is convergent evidence, not proof. Because the three families dissociate in known ways [4][5][6], a disagreement is an expected outcome that must be reported and interpreted, not a failure of the system. Brouwer et al. recommend validating against several ground truths at once (behaviour, self-report, knowledge of the condition) and stating which definition of the state is used [7, F].
3. Sensitivity is not diagnosticity. A rise of the "strain" index in hard blocks does not show that it measures strain as opposed to motor activity, visual demand, or time on task. That needs either design control or an explicit limitation (section 5).
4. A fused index needs extra care: the absence of a general workload factor [6] means a composite can be driven by one channel. Each channel must be reported alone next to the fusion (Brouwer recommendation 5 and 6: explain the cause of success, and show the added value over cheaper measures [7, F]).
5. The relation may be non-monotonic at overload. The MATB review advises more than two levels because performance can follow an inverted U [8, F].

---

## 2. How published studies validate workload, stress or fatigue estimators

### 2.1 Example studies

| # | Study (mark) | Task and domain | N | Design | Reference for load | Statistics and metrics | Result |
|---|---|---|---|---|---|---|---|
| 1 | Wilson and Russell 2003 [11, A] | MATB, EEG (6 ch) plus eye, heart, respiration | 7 | Within-subject; baseline plus low and high difficulty | Imposed demand | Neural network classification per condition | Mean accuracy 85% baseline, 82% low, 86% high; contribution of 43 features reported |
| 2 | Fairclough, Venables, Tattersall 2005 [12, F] | MATB, EEG, ECG, EOG, respiration | 30 | Within; 15-min rest baseline, 5-min practice, four 16-min blocks, each with two 4-min high and two 4-min low periods in four possible orders, counterbalanced | Imposed demand, performance (RMS error, RT) | MANOVA, univariate ANOVA with effect sizes, multiple regression | IBI 880 ms at high versus 897 ms at low demand; heart rate sensitive to demand but not to time on task; blink duration 86.7 versus 90.7 ms; blink-rate effect transient (first 32 min) |
| 3 | Fairclough and Venables 2006 [13, S] | MATB, demanding version | 35 | Four consecutive 20-min blocks | Subjective states (task engagement, distress, worry) | Multiple regression of subjective factors on physiology | Physiology predicted a substantial share of variance of engagement and distress, not worry |
| 4 | Singh, Chanel, Roy 2021 [14, F] | Pilot and UAV teaming search-and-rescue (fly aircraft, manage 3 UAVs) | 14 | Within; four 8-min missions alternating low and high in pseudo-random order (H-L-H-L or L-H-L-H); 1-min breaks | Design label, checked by ISA (0 to 100) and performance; no NASA-TLX | Paired t and Wilcoxon, repeated-measures ANOVA; per-subject classification under two validation schemes | ISA, heart rate and pupil rose with load; intra-subject accuracy about 75% with ordinary cross-validation but 59.6% when training and test were separated in time; no effect sizes reported |
| 5 | Aricò et al. 2016 [15, F] | Air traffic control radar simulator, EEG index | 12 ATC students | 15-min scenarios: 5 min easy, 5 min transition (not analysed), 5 min hard; two 3-min calibration scenarios | Design label, NASA-TLX, performance index | ROC-based threshold with 10-fold CV on calibration data, 30-s moving average index, paired t-tests | Offline accuracy 75 ± 10%; index rose from easy to hard (p = 0.03) |
| 6 | Mansikka et al. 2016 [16, F] | F/A-18 simulator, instrument approaches | 35 pilots (28 analysed) | Within; 5-min rest baseline, baseline approach, 12 approaches with shrinking start range, order randomised and balanced; 3-min ECG sample per trial | Imposed temporal demand and examiner-rated performance | Repeated-measures MANOVA, paired t-tests, partial eta squared (mean RR 0.64, mean HR 0.54) | HR and mean RR separated rest, high performance and sub-standard performance, but not sub-standard from low |
| 7 | Marinescu et al. 2018 [17, F] | Computer game with time-varying demand; facial thermography, pupil, heart, breathing | 10 analysed of 14 | Three stages of 13 sub-stages of 45 s (about 29 min); stage 2 harder | ISA every 45 s, NASA-TLX per stage, performance | Per-participant Pearson correlations of each signal with ISA; per-participant stepwise regression on performance | Pupil most consistent (R .61 to .79 in 7 of 10); other signals person-specific; no lag analysis, no correction for multiple tests |
| 8 | Hogervorst, Brouwer, van Erp 2014 [18, F] | n-back (0, 1, 2), EEG, ECG, respiration, skin conductance, eye | 14 analysed of 35 | 2-min blocks, 8 per level over four sessions, pseudo-random order (each level once per half session, no immediate repeats); visual input and button presses matched across levels | Level, RSME (31, 39, 55), accuracy (0.96, 0.94, 0.90) | Per-subject SVM and elastic net, trained on first three sessions and tested on the last; binomial tests | 0-back versus 2-back with 120-s windows: EEG 0.86, eye 0.75, respiration 0.70, skin conductance 0.63, ECG 0.61; fusion gains not significant; 30-s windows cost 5 to 8 points |
| 9 | Mehler et al. 2009 [19, F] | Driving simulator plus auditory n-back with verbal answers | 121 | Within; single-task baseline, then 0-, 1-, 2-back 2-min periods | Imposed cognitive demand; driving performance | Repeated-measures ANOVA, pairwise tests | HR 70.5, 73.6, 78.3, 79.4 bpm (F(3,360) = 116); driving performance differences minimal |
| 10 | Sale et al. 2026, preprint [21, F] | OpenMATB with a standard webcam (facial keypoint kinematics) | 72 | Within; three levels; three 2-min baseline blocks and three 8-min blocks; six orders fully counterbalanced; practice to 80% accuracy; load levels not announced | Imposed load; NASA-TLX after each block as manipulation check | Random forest, 3 classes, 60-s windows with 50% overlap; random split, leave-one-participant-out, participant-specific learning curves; task-performance features as comparison baseline | 85% with random window split (optimistic, overlapping windows), 43% across participants (chance 33%), 73% participant-specific with 11 windows per condition; task performance metrics alone 55% |
| 11 | Matthews et al. 2015 [6, A] | Unmanned ground vehicle simulation, many sensors | 150 | Four scenarios, single and dual task | Imposed demand, subjective ratings | Sensitivity analysis, psychometric (factor) analysis | Metrics sensitive but no common factor |
| 12 | McDuff, Gontarek, Picard 2014 [22, A] | Camera pulse (five-band camera, 3 m), rest versus mental arithmetic | 10 | Within; rest and cognitive stress | Condition label | Person-independent classifier | 85% accuracy; HRV low-frequency power and breathing rate changed, heart rate did not differ significantly |
| 13 | Naegelin et al. 2023 [25, A] | Simulated group office; mouse, keyboard, HRV | 90 | Stress manipulations in office tasks | Self-reported stress, valence, arousal (three levels) | SVM, random forest, gradient boosting, 10-fold CV, F1 | Mouse plus keyboard F1 = 0.625 for stress, better than HRV |
| 14 | Fan et al. 2022 [28, F] | MATB (monitoring, tracking, resource management) under three noise conditions | 12 | Within; 12-min blocks; three load levels (2, 16, 36 triggers per subtask); Latin square for noise | Imposed load, NASA-TLX, weighted performance | Generalised additive mixed models; Pearson correlations | HRV and EEG effects of load reported as model coefficients; no bpm values |

Related but opened only as snippets: Pepa et al. 2021, 62 volunteers using a web application with 8 tasks under stress conditions, three stress classes, 76% from keyboard and 63% from mouse data [26, S]; Banholzer et al. 2021, 7-week field study, 70 employees, 1829 observations, stress associated with a speed and accuracy interaction of mouse movements [27, A]; Bousefsaf et al., 12 subjects, webcam pulse-rate variability during a computerised Stroop test compared with electrodermal activity [24, S]; McDuff et al. 2016 (COGCAM), 10 people, camera at 3 m, HRV separated stress better than heart rate or breathing rate [23, A].

No study was found that combines camera pulse with a MATB task; the nearest are [21] (webcam kinematics with OpenMATB) and [22][23][24] (camera pulse with arithmetic, card sorting or Stroop).

### 2.2 The common pattern

| Design element | Typical practice | Source |
|---|---|---|
| Design | Within-subject in essentially all studies; within-subject is explicitly recommended for cardiac measures because of individual differences | [12][14][16][18][21]; Laborde et al. 2017 [57, F] |
| Number of levels | Two (low, high) is most common; three when a moderate level is wanted; the MATB review recommends more than two | [8, F] |
| Block length | 2 min (n-back) to 8 to 16 min (MATB, UAV); MATB median about 10 min per level, 20 min per test | [8][12][14][18][21] |
| Order | Counterbalanced across participants or pseudo-random; some fixed ascending orders (a confound with time) | [8][12][14][21] |
| Practice | 13 of 19 MATB studies trained participants, typically at least 15 min; recommendation at least 3 x 5 min including higher levels | [8, F] |
| Baseline | 5 to 15 min seated rest before the task | [12][16][57] |
| Rest between blocks | Often short (1 min) or unreported | [14][8] |
| Manipulation check | NASA-TLX after each block or ISA during the task, plus performance | [8][14][15][17][21] |
| Group statistics | Repeated-measures ANOVA or MANOVA with partial eta squared; paired t or Wilcoxon; mixed or additive mixed models | [12][14][16][19][28] |
| Individual statistics | Per-participant correlation with ISA; per-participant classifiers | [17][18][14] |
| Classification metrics | Two- or three-class accuracy, ROC threshold; F1 for stress classes | [11][15][18][21][25] |
| Validation scheme | The decisive detail: accuracy drops from about 75% to about 60% when test data are separated in time from training data [14], and from 85% (random windows) to 43% (new participant) in [21] | [14][21][7] |
| Repeated-measures correlation | rmcorr estimates the common within-person association across participants with parallel regression lines; error df = N(k - 1) - 1 | Bakdash and Marusich 2017 [44, F] |

rmcorr was not seen as the primary analysis in the validation studies opened; correlation with NASA-TLX or ISA is usually a per-participant Pearson coefficient [17] or a group-level correlation [28].

---

## 3. Statistics that are valid for one participant

### 3.1 The design is the statistics: single-case alternation designs

In single-case methodology the measurement occasions (here: blocks), not people, are randomly assigned to conditions, and the randomisation itself justifies the test [29, M][32, F].

| Design | Definition | Number of possible assignments | Source |
|---|---|---|---|
| Completely randomised design (CRD) | Blocks assigned to conditions without restriction | Two levels, k blocks each: C(2k, k). Three levels, k each: (3k)! / (k!)^3 | [30, A][31, S][33, F]; counts are standard combinatorics |
| Randomised block design (RBD) | Blocks grouped in sets containing every condition once, order randomised within each set | Two levels: 2^k for k pairs. Three levels: 6^k for k triplets | [33, F] gives 2^k; 6^k follows from 3! orders per triplet |
| Alternating treatments design (ATD) with restricted randomisation | Random order with at most two consecutive blocks of the same condition | Fewer than CRD; enumerated by software | [30][33] |

The R package SCRT implements CRD, RBD and ATD randomisation tests (design types "CRD", "RBD", "ATD") [30, S for the CRAN documentation].

For our case the randomised block design with triplets (easy, medium, hard in random order within each triplet) is the natural choice: it balances time-on-task and day effects by construction, and Manolov et al. note that analysis is most straightforward with block randomisation [33, F].

### 3.2 Randomisation test

p = (number of admissible assignments whose statistic is at least as extreme as the observed one, including the observed one) / (number of admissible assignments). The smallest attainable p is 1/N for a one-sided test, where N is the number of admissible assignments [32, F].

Smallest possible p-values (my arithmetic from the counts above; the 2^5 = 32 and 1/32 = .031 case is given in [32, F]):

| Design | k (blocks per level) | Assignments | Smallest one-sided p | Smallest two-sided p |
|---|---|---|---|---|
| Two levels, CRD | 3 | 20 | 0.050 (not below 0.05) | 0.100 |
| Two levels, CRD | 4 | 70 | 0.0143 | 0.0286 |
| Two levels, CRD | 5 | 252 | 0.0040 | 0.0079 |
| Two levels, RBD (pairs) | 4 | 16 | 0.0625 | 0.125 |
| Two levels, RBD (pairs) | 5 | 32 | 0.031 | 0.0625 |
| Two levels, RBD (pairs) | 6 | 64 | 0.0156 | 0.031 |
| Three levels, RBD (triplets), ordered statistic | 2 | 36 | 0.028 | n/a (directional by nature) |
| Three levels, RBD (triplets), ordered statistic | 3 | 216 | 0.0046 | n/a |
| Three levels, RBD (triplets), ordered statistic | 6 | 46 656 | 0.00002 | n/a |
| Three levels, CRD | 2 | 90 | 0.011 | n/a |

These are best cases: they are reached only if the observed assignment is the single most extreme one. A one-sided test is legitimate when the direction (harder means higher strain) is written down in advance. Practical minimum: 5 pairs for two levels, and 3 triplets for three levels with an ordered statistic; but power, not the smallest p, is the real constraint. A simulation study recommends at least 20 measurement occasions for single-case designs with randomised treatment order evaluated by a randomisation test at the 5% level [35, S], and randomised AB phase designs have enough power only for large effects [36, A]. With family-wise correction over several comparisons, 6 to 7 block-randomised sessions per condition are needed even with perfect separation [32, F].

### 3.3 Ordered alternatives for three levels

Page's L for k triplets and n = 3 ordered levels: rank the three block values inside each triplet (1 to 3), sum the ranks per level over triplets (R1, R2, R3 in the hypothesised order easy, medium, hard), then

L = 1·R1 + 2·R2 + 3·R3.

Large-sample form: chi-square(1) = (12L - 3kn(n+1)^2)^2 / (k n^2 (n^2 - 1)(n + 1)), equivalently E[L] = kn(n+1)^2/4 and Var[L] = k n^2 (n+1)(n^2 - 1)/144; for n = 3 this is E = 12k and Var = 2k (formula from [41]; the simplification is mine). With few triplets use the exact distribution over the 6^k within-triplet permutations, which is the randomisation test of the RBD. Page's test is the repeated-measures counterpart of Jonckheere's test [40][41].

Jonckheere-Terpstra (independent groups, suitable for a CRD): S = P - Q, where P counts pairs in which the value from the higher level is larger and Q pairs in which it is smaller; under H0 E[S] = 0 and, without ties, Var[S] = [2(n^3 - sum t_i^3) + 3(n^2 - sum t_i^2)]/18 with n the total number of values and t_i the number in level i [40, formula from the encyclopedia article, F; primary paper not opened].

### 3.4 Non-overlap effect sizes

| Index | Formula | Notes | Source |
|---|---|---|---|
| NAP (non-overlap of all pairs) | NAP = (number of pairs with hard > easy + 0.5 · ties) / (n_easy · n_hard) | Range 0 to 1, 0.5 = no effect; identical to the Mann-Whitney probability of superiority, that is, the area under the ROC curve | Parker and Vannest 2009 [37, S via SingleCaseES documentation] |
| Tau (non-overlap form) | Tau = 2·NAP - 1 | Tau-U adds a correction for baseline trend, built for AB phases; criticised, with a baseline-corrected Tau proposed as replacement | Parker et al. 2011; Tarlow 2017 [38, S] |
| PND | Share of hard-block values above the highest easy-block value | Simple, but determined by one extreme baseline point | Scruggs et al. 1987 [39, M] |
| ALIV, ADISO | Average difference between condition data paths (with interpolation, or between adjacent observations) | Built for alternating treatments designs; ADISO fits block randomisation | Manolov et al. 2022 [33, F]; Manolov and Onghena 2018 [34, S] |

NAP computed on block means is at once the single-case effect size and the "AUC between easy and hard blocks" asked for in point 4.

### 3.5 Windows are not independent samples

Windows inside a block share the same load label and are serially correlated. Treating them as independent inflates everything:

| Evidence | Source |
|---|---|
| Neighbouring samples from the same block inflate classification accuracy; keep training and test data independent in time | Brouwer et al. 2015, recommendation 4 [7, F] |
| With many correlated epochs per trial and low class separability, k-fold CV overestimated true accuracy by about 8 to 12 points (up to 25 in some conditions), while block-wise CV underestimated it by 6 to 11 points; advice: fewer samples per trial, report both, add a label-shuffled control at trial level | White and Power 2023 [49, F] |
| Intra-subject accuracy 74.8% with ordinary CV against 59.6% with time-separated validation | Singh et al. 2021 [14, F] |
| Accuracy at ceiling within a session and about 85 to 90% when trained on one session and tested 45 min later; earlier work reported lower accuracy across days, improved by multi-day training sets | Estepp and Christensen 2015 [50, F]; Christensen et al. 2012 [50, S] |
| Debate on block designs in EEG classification: slow drifts shared within a block can be learned instead of the condition | Li et al. and the reply by Palazzo et al. [51, S and A] |
| Single-case series are autocorrelated on average (a bias-corrected mean near 0.20 is attributed to Shadish and Sullivan 2011 by a secondary source), heterogeneous between studies | [42, S] |
| Randomisation tests keep the Type I error under control with autocorrelated data under some conditions (Monte Carlo studies cited by Weaver and Lloyd) | [32, F] |

Remedies:

1. Block-level aggregation. One number per block (mean or median of the indicator after dropping a transition period). The block is the randomised unit, so block values are exchangeable under H0 whatever the autocorrelation inside blocks.
2. Label permutation at block level for any window-level statistic (AUC, correlation): keep windows in place, permute the block labels within triplets, recompute.
3. Blocked cross-validation for any classifier: leave-one-triplet-out or leave-one-day-out, never random window splits [7][49].
4. Block bootstrap for confidence intervals: resample whole blocks (or triplets) with replacement; inside a block, a moving-block or stationary bootstrap if a within-block statistic needs an interval (Künsch 1989; Politis and Romano 1994 [48, M]).
5. Effective sample size as a sanity check: for an AR(1) series with lag-1 autocorrelation r, n_eff ≈ n(1 - r)/(1 + r) (standard result, M). With 60 windows and r = 0.8 this gives about 7 effective observations per block (my arithmetic).

### 3.6 Bayesian options

| Option | What it gives | Source |
|---|---|---|
| JZS+AR Bayes factor for a mean difference between two phases with an AR(1) error; time-series Bayes factor for intercept and slope differences; R package BayesSingleSub | A Bayes factor for a single-subject AB comparison that models serial dependence | de Vries and Morey 2013 [43, A]; tutorial by de Vries, Hartogs and Morey 2015 (S) |
| Bayesian paired comparison on triplet-level differences (hard minus easy per triplet) | A posterior or Bayes factor on the block-level effect; an adaptation, not a published single-case standard | M (suggestion) |

The Bayes factor of [43] is built for phase designs; for alternating blocks it is a secondary analysis at most.

### 3.7 Replication and standards

| Rule | Content | Source |
|---|---|---|
| WWC single-case standards (pilot version 1.0) | The independent variable must be systematically manipulated; at least three attempts to demonstrate an effect at three points in time; "An alternating treatment design needs five repetitions of the alternating sequence to Meet Standards", four repetitions meet standards with reservations, fewer do not; visual analysis of level, trend, variability, immediacy of effect, overlap and consistency across similar phases | Kratochwill et al. 2010 [47, F] |
| Later WWC version (2020) as cited | At least five data points per condition and no more than two consecutive sessions of one condition in alternating treatments designs | cited in [33, F]; the WWC handbook itself not opened |
| Replication across days | Direct replication of the whole randomised session on another day is the single-case analogue of replicating across subjects; the WWC logic of three demonstrations at different times maps to three days. It shows stability within the person, not generality across persons | [47, F]; Smith and Little (already known) |
| SCRIBE 2016 (26 items) | Among others: name the design and phases (5), procedural changes (6), planned replication (7), randomisation method and what was randomised (8), blinding and who was blinded (9), measures with reliability and validity (14), procedural fidelity (17), analyses (18), sequence actually completed (19), raw data per outcome (20), limitations (23), protocol availability (25) | Tate et al. 2016 [45, F] |
| CENT 2015 | CONSORT extension for N-of-1 trials, 25 items with 44 sub-items; an N-of-1 trial is a prospectively planned multiple crossover in one person, with periods, washout, carry-over and period effects to report | Vohra et al. 2015 [46, A; item wording not opened] |

### 3.8 Summary table: statistics suitable for one participant

| Question | Unit of analysis | Method | Why valid with n = 1 | Minimum data |
|---|---|---|---|---|
| Does the indicator rise from easy to medium to hard? | Block mean, triplets | Exact randomisation test with Page's L (6^k permutations), one-sided | Randomisation of order within triplets is the basis of validity | 3 triplets (p_min 0.0046); 6 or more recommended |
| Easy versus hard difference | Block mean, pairs inside triplets | Sign-flip randomisation test on the mean difference | Same | 5 pairs (p_min 0.031 one-sided), 6 for two-sided |
| How large is the effect? | Block means | NAP (= AUC) with block bootstrap interval; mean difference in units of the baseline SD; PND | Descriptive, distribution-free | 5 blocks per level (WWC) |
| Is it visible to the eye? | Block series plot per day | Structured visual analysis (level, trend, variability, immediacy, overlap, consistency) | Standard of the field | 5 repetitions |
| Does it replicate? | Day | Same test per day, sign and size of effect per day, pooled test stratified by day | Direct replication | 3 days |
| Window-level discrimination | Windows, labels permuted at block level | AUC with block-permutation p and blocked CV | Respects dependence | as above |
| Coupling with performance or ISA | Windows within blocks, or block values | Spearman or rmcorr-style common slope with block as the grouping unit, significance by block-level permutation or circular-shift surrogates | rmcorr relaxes independence of errors between repeated measures but was defined for several individuals and does not treat autocorrelation explicitly [44, F]; hence the permutation | 12 or more blocks |
| Evidence strength | Triplet differences or AB phases | Bayes factor (secondary) | Model-based | 6 or more triplets |

---

## 4. Metrics for a continuous indicator against load

| Metric | Definition for our data | Used in the literature? | Source | Comment for n = 1 |
|---|---|---|---|---|
| Block-level AUC easy versus hard | NAP on block means | Yes, as NAP in single-case research; as ROC threshold selection in workload indices | [37][15] | Primary effect size |
| Window-level AUC or accuracy | AUC of 30 to 60-s windows between easy and hard | Very common (two- and three-class accuracy) | [11][14][18][21] | Report only with blocked CV and block-label permutation [7][49] |
| Monotonic trend over three levels | Page's L on triplets; Spearman between level and block mean | Level effects usually tested by repeated-measures ANOVA with pairwise tests | [16][19][41] | Primary test |
| Response lag after a load change | Lag of maximum cross-correlation between the demand step function and the indicator; time from block start until the indicator crosses the midpoint between the two block means | Rare. Marinescu et al. state that no lag or cross-correlation analysis was run [17, F]; Aricò et al. drop a 5-min transition segment and smooth with a 30-s moving average [15, F]; heart rate peaks at the start of each task level [19, F]; a workload-prediction preprint needed 240-s lag horizons for univariate prediction [55, S] | [15][17][19][55] | Descriptive; median over all transitions with an interquartile range |
| Hysteresis | Compare indicator in a medium block that follows hard versus one that follows easy | Studied for ratings and performance after demand transitions; effects depend on direction and rate of the transition | Jansen et al. 2016 [55, S] | Exploratory; needs the realised order |
| Agreement with within-block performance | Window-level correlation of the indicator with tracking error or reaction time, computed within blocks and pooled | Per-participant correlations with ISA and regression on performance | [17, F] | Secondary; shows moment-to-moment coupling beyond the block label |
| Agreement with subjective load | Correlation of block mean with ISA or raw NASA-TLX over blocks | Standard manipulation check and convergent measure | [8][14][21] | Secondary; expectancy-prone here |
| Warning detection metrics | Hit rate and false-alarm rate against a criterion; in drowsiness research hit rates of 64 to 74% with false-alarm rates of 22 to 32% depending on the ground truth were reported, and 82% correct with 55% false detections for PERCLOS plus blink duration | Yes, but as rates per epoch | [80, S] | False warnings per hour of easy blocks, event-based precision and recall, and time in each state are proposed here by analogy; no source opened reports false alarms per hour (M) |
| Stability across sessions | Effect size per day; train on day 1, test on day 2 | Cross-session and cross-day classification | [14][18][50] | Required by the replication logic of section 3.7 |
| Fusion versus single channels and versus trivial baselines | Same metric for fused index, each channel alone, and baselines: task event rate, input activity alone, head-motion energy, elapsed time | Yes: per-modality accuracies and fusion [18]; task-performance features as comparison [21]; elapsed time as an added feature [18]; recommendation to show added value over simpler measures [7] | [7][18][21] | Essential against circularity |

Interpretation rule for the last row. If "input activity alone" or "task event rate" separates the levels as well as the fused indicator, the result shows that the system sees the task, not the operator. In [21] webcam kinematics reached 85% against 55% for task performance metrics, but the authors treated task-linked movement (looking at the keyboard, speech in the communications task) as signal rather than as a confound, which is exactly the ambiguity to avoid.

---

## 5. Pitfalls and how to handle them

### 5.1 Circularity: the task produces the input channel and the reference

| Approach | How it separates task from state | Seen in | Feasible here? |
|---|---|---|---|
| Physiological channels only for the main claim | The primary indicator excludes keyboard and mouse features; the full fusion is reported as secondary and labelled task-coupled | Follows from Brouwer recommendations 3, 5, 6 [7, F] | Yes, free |
| Matching motor and visual demand across levels | n-back with identical visual input and button presses at all levels | Hogervorst et al. 2014 [18, F] | Partly: an added cognitive task with constant motor demand |
| Dual-task cognitive load on top of a constant primary task | Auditory n-back with spoken answers while driving; heart rate rose 3.1, 7.8 and 8.9 bpm above single-task driving while driving behaviour barely changed | Mehler et al. 2009 [19, F] | Yes: fixed medium task settings with and without silent mental arithmetic |
| Trivial baselines and ablation | Compare with event rate, input activity, head motion, elapsed time | [18][21][7] | Yes, analysis only |
| Statistical control | Regress the camera indicator on motor covariates per window and test the residual against load at block level | Individual calibration of movement-related heart rate is recommended, while accelerometer-based "additional heart rate" lacks validation [52, F] | Yes, but weaker than design control |
| Passive-viewing or yoked replay block | The participant watches a recording of a hard block without acting: screen content identical, no motor demand, no task | No opened source uses it for workload validation (M) | Optional; separates visual stimulation from task engagement, but removes the cognitive task as well |

### 5.2 Motor and speech artefacts

| Problem | Evidence | Mitigation |
|---|---|---|
| Head motion and talking degrade camera pulse | On the MMPD benchmark the classical POS method had a heart-rate MAE of 9.70 bpm when stationary, 7.50 with head rotation, 8.05 while talking and 17.05 while walking; CHROM 10.23, 9.28, 9.31, 17.61; a supervised model trained on another dataset 5.34 stationary and 11.73 with rotation [58, F]. In a favourable setting (driving simulator, ECG reference) the best pipeline reached 1.92 bpm MAE [59, A] | Report signal quality (SNR, share of valid windows) per load level; reject low-quality windows by a rule fixed in advance; test whether quality differs by level before interpreting pulse features; ideally a contact reference in the fuller version |
| Movement itself changes heart rate | Posture changes and speech raise heart rate without mental cause; movement does not map directly onto metabolic need [52, F]; speaking alters respiration and masks vagal withdrawal in HRV [62, A] | No spoken responses; keep posture constant; same seating for baseline and task [57, F] |
| HRV needs long windows | At least 1 min for high-frequency analysis, 5 min for comparability; ultra-short RMSSD possible [57, F]; HRV features suffer most from short windows [18, F] | Use heart rate and RMSSD per block rather than spectral HRV per window |
| Classifier may learn the artefact | High-frequency frontal EEG power as muscle activity is the example given; insight into which features drive success is required [7, F] | Report feature contributions and the head-motion baseline |

### 5.3 Order, learning, time on task, carry-over, recovery

| Problem | Evidence | Mitigation |
|---|---|---|
| Learning lowers reactivity | The sensitivity of respiration and alpha suppression to high demand faded with practice within 64 min; performance improved over time [12, F] | Practice before data collection: at least 3 x 5 min including the hard level [8, F]; freeze task parameters afterwards |
| Time on task confounded with load | Fixed ascending orders appear in the literature; blink duration and IBI show time-on-task main effects [12, F]; subjective fatigue rises linearly over a 2.5-h session [75, F] | Randomised triplets; same time of day for all sessions [57, F]; elapsed time as a baseline predictor [18] |
| Carry-over between blocks | Workload history effects depend on direction and rate of the transition [55, S] | Rest between blocks; discard the first part of each block; at most two consecutive blocks of one level (automatic in triplets except across triplet borders) |
| Recovery of heart rate | After a 60-min reaction-time stressor heart rate fell back within the first 10 min of rest, while blood pressure and finger blood flow had not recovered after 30 min [56, F]; after a 20-min Stroop task high-frequency HRV recovered within minutes while the very-low-frequency component stayed low for 2 h (https://pmc.ncbi.nlm.nih.gov/articles/PMC5555691 , S) | For 4 to 5-min blocks a 2-min rest is a compromise; randomisation turns the remaining carry-over into noise rather than bias; analyse the last 3 to 4 min of each block |

### 5.4 Visual load and blinking

| Evidence | Source |
|---|---|
| Blink rate moves in opposite directions: cognitive workload increases blinking, visual demand suppresses it; pupil, blink and NASA-TLX agreed in single-task conditions but gave a complex pattern in dual-task conditions (29 participants, within-subject) | Recarte et al. 2008 [53, A] |
| In MATB, blink frequency was reduced under high demand only transiently; blink duration was shorter at high demand (86.7 versus 90.7 ms) | Fairclough et al. 2005 [12, F] |
| Blink counts were lower in high-visual-load tasks and at higher workload in MATB | Cranfield study cited in the MATB review [8, F for the review] |
| High visual-demand tasks yield lower blink rates; in a memory task harder levels shortened the blink interval, possibly through subvocal rehearsal | Brookings et al. 1996 and Veltman and Gaillard 1998 as cited [54, S] |

Consequences. Blink rate cannot be read as a monotone workload signal: in a tracking-heavy task a drop of blink rate in hard blocks reflects visual demand at least as much as mental load. For fatigue, PERCLOS and blink duration (not rate) are the candidates (section 6). If blink rate enters the strain index, its sign must be fixed in advance and the visual demand of the levels reported (for example tracking on in all levels).

### 5.5 The participant is the author

| Risk | What can be done | What cannot be done |
|---|---|---|
| Expectancy and demand characteristics: the author knows the hypothesis and can, without intending to, try harder, tense up or move more in hard blocks | Automated scripted protocol with fixed timing; block order drawn by a seeded generator at run time, stored but not shown; no difficulty label on screen; indicators and raw signals hidden during the session; no inspection of data between sessions | The participant cannot be blinded to the load level itself: difficulty is felt within seconds |
| Flexible analysis | Analysis plan, primary outcome, direction, window and rejection rules written and time-stamped (for example a commit) before the first recorded session; preregistration is feasible for single-case designs and specific templates exist | |
| Selective reporting | Report every session, the sequence actually completed, protocol changes and exclusions (SCRIBE items 6, 9, 19, 20, 23) [45, F] | |
| Subjective ratings | Treat ISA and NASA-TLX as manipulation checks, not as the criterion for the main claim | Ratings by an informed author are not independent evidence |
| Generalisation | State plainly that the result concerns one trained, motivated, informed person | |

How the literature frames it. SCRIBE asks to state whether blinding was used and who was blinded (item 9) and to discuss sources of bias (item 23) [45, F]. Roberts' target article on long-term self-experimentation presents it as a way to generate plausible ideas rather than to confirm them; the critical commentaries concentrate on the lack of controls and blinding and on confounding [77, S]. Johnson and Cook give a rationale and recommendations for preregistering single-case studies [78, A]. Laborde et al. recommend that the analyst be blind to condition when cleaning cardiac data [57, F]; with one person this becomes "automatic cleaning with rules fixed in advance". The classic reference for demand characteristics (Orne 1962) is cited from memory [79, M].

---

## 6. Fatigue

### 6.1 Ethical ways to sample fatigue or drowsiness alone at home

| Method | Evidence | Expected strength | Source |
|---|---|---|---|
| Time of day | In 431 daytime workers KSS was about 4.5 at 07:00, 3 to 4 between 10:00 and 16:00 and about 6.0 at 22:00; the diurnal pattern is U-shaped and stable; activity, social interaction and light lower KSS by 1 to 2 units; values above 6 go with impaired driving and sleep intrusions in the EEG | About 2 to 3 KSS units between midday and late evening | Åkerstedt et al. 2014 and 2017 [73, S] |
| Post-lunch dip | A real phenomenon that can occur without lunch and without knowledge of the time, linked to the 12-hour harmonic of the circadian system; stronger after a high-carbohydrate lunch and in extreme morning types; applies to some performance variables and some individuals | Modest, person-dependent | Monk 2005 [74, A] |
| Time on task in a long monotonous block | Sustained-attention deficits over a 20-min PVT in well-rested subjects with increased self-reported sleepiness and fatigue (S); a 30-min high-workload protocol lengthened PVT reaction times and increased lapses pre to post (S); in a 2.5-h working-memory session subjective fatigue rose linearly while accuracy fell only without reward [75, F] | Subjective fatigue reliably; performance and ocular signs less so | [75][76] |
| Combination: monotonous 30 to 40-min block in the late evening | Not found as a validated protocol; proposed | | M |

Recovery after fatiguing tasks is slow for the feeling of fatigue (10 to 60 min depending on the task, S [76]), so a fatigue block must be the last thing in a session.

Sleep deprivation is not needed for a convergent-validity demonstration, but the limits are real: eyelid closures are a strong predictor of task disengagement in the sleep-deprived state and less relevant during rested wakefulness (S [76]); PERCLOS did not respond to moderate sleep restriction in one simulator study and its accuracy falls with shorter evaluation windows [70, F]. A null result for PERCLOS in a rested author is therefore a likely outcome and should be planned for.

### 6.2 References

| Reference | Outcome | Notes | Source |
|---|---|---|---|
| KSS before and after | 1 to 9 rating | Correlation with PVT lapses about r = 0.56 in the validation study; closely related to EEG and behavioural measures | Kaida et al. 2006 [72, S] |
| PVT, 10 min | Primary outcomes should be response speed (mean 1/RT, slowest 10% 1/RT) and number of lapses (RT of 500 ms or more); effect sizes for these were 1.59 to 1.94 under total and 0.88 to 1.21 under partial sleep deprivation, while mean and median RT had low to moderate effect sizes | Lapse-based metrics profit from longer tests | Basner and Dinges 2011 [66, A] |
| PVT-B, 3 min | Inter-stimulus interval 1 to 4 s; lapse threshold lowered to 355 ms (chosen post hoc so that lapse frequency matched the 10-min PVT); false starts are responses without stimulus or below 100 ms; effect sizes on average 22.7% lower (range 6.9 to 67.8%) than the 10-min PVT; 74 adults, total and partial sleep deprivation | Run on a handheld PVT-192 device; the 355-ms threshold "may depend on hardware"; validated only for sleep loss, not for time on task or circadian effects | Basner, Mollicone, Dinges 2011 [65, F] |
| Other short PVTs | 3-min smartphone and tablet PVTs validated against a 10-min laptop PVT in 16 participants under total sleep deprivation; a later study reports inadequate convergent validity of 3-min against 10-min versions for lapses, better for 1/RT | Speed generalises better than lapse counts | [67, S] |

### 6.3 How PERCLOS and blink measures were validated

| Step | Content | Source |
|---|---|---|
| Definition | Percentage of time the eyes are more than 80% closed; definitions vary (exclusion of blinks shorter than 250, 400 or 500 ms; sampling 2 to 120 Hz); no single standard time window | Abe 2023 [70, F] |
| Original validation | Wierwille et al. 1994 for drivers; Dinges et al. 1998: 10 healthy adults, 42 h of sleep deprivation, PVT lapses as criterion, six technologies compared (two EEG algorithms, two blink monitors, head position, PERCLOS); PERCLOS was the most accurate; a mean correlation of r = 0.875 with PVT lapses is reported in a secondary abstract | [70, F][71, A and S] |
| Later | PERCLOS tracked PVT decrements over 40 h awake with higher intraclass correlation than EEG, heart rate, HRV and blink measures (N = 24); blink duration and PERCLOS are the most often assessed eyelid metrics and both increase with drowsiness, with mixed results on which is more accurate | [70, F] |
| Limits | Trait-like individual differences; glasses, reflections and head movement prevent detection; weaker in mild to moderate fatigue; weaker with short windows | [70, F] |
| Blink duration and time on task | Older electro-oculography work: blink duration and rate increase and amplitude decreases with cumulative time on task; in a 40-h study blink duration showed circadian but not homeostatic effects | [76, S] |

Yawning and head nods did not appear in the validation literature opened; they should be reported as event counts without a validity claim.

### 6.4 Is a brief browser PVT valid?

| Fact | Source |
|---|---|
| Robot-actuator measurement of web experiments: recorded reaction times were late by 71 to 87 ms on average depending on the platform (SD 8 to 28 ms), 77 to 82 ms by browser, 74 to 85 ms by operating system and keyboard type; laptop keyboards slightly more variable; display duration error 10 to 26 ms by platform (one frame at 60 Hz is 16.7 ms); the authors consider online platforms adequate when accuracy below 100 ms is not needed and recommend within-participant designs; three authors work for one of the tested platforms | Anwyl-Irvine et al. 2021 [68, F] |
| With a button box most packages reached a precision below 10 ms in browsers; laboratory packages below 1 ms; macOS was the worst for visual stimuli; researchers should validate timing on their own configuration | Bridges et al. 2020 [69, A] |

Conclusion. A 3-min browser PVT with the PVT-B timing is defensible as a within-person, same-hardware, before-and-after contrast. It is not the validated PVT-B: the constant delay of roughly 70 to 90 ms shifts every RT, so the fixed thresholds of 355 or 500 ms count more lapses than on reference hardware, and published norms do not apply. Report mean 1/RT and slowest-10% 1/RT (robust to a constant delay in their differences), lapses with the threshold stated, false starts, and the hardware, browser and refresh rate. Use a wired keyboard, full screen, the same machine, and no other load on the computer.

---

## 7. Stress or strain induction usable alone at a computer, and heart-rate effects

| Manipulation | Setting | Heart-rate effect | Source |
|---|---|---|---|
| MATB, high versus low demand | N = 30, 4-min periods | IBI 880 versus 897 ms, that is about 68.2 versus 66.9 bpm, a difference of about 1.3 bpm (conversion mine) | Fairclough et al. 2005 [12, F] |
| MATB in general | Review of 19 studies | Heart rate inconsistent; no association with MATB workload in the cited study; LF power and LF/HF rose with level | Pontiggia et al. 2024 [8, F] |
| Pilot and UAV teaming, low versus high | N = 14 | Normalised heart rate higher at high load (t = 27, p < 0.001); no bpm given | Singh et al. 2021 [14, F] |
| Auditory n-back added to simulated driving | N = 121, 2-min periods | 70.5 (baseline), 73.6 (0-back), 78.3 (1-back), 79.4 (2-back) bpm; plus 3.1, plus 7.8, plus 8.9 relative to baseline; peak at the start of each level even higher | Mehler et al. 2009 [19, F] |
| Same paradigm on the road, three age groups | N = 108 | Heart rate rose significantly with each level | Mehler et al. 2012 [20, S] |
| Montreal Imaging Stress Task (timed arithmetic slightly above ability, negative feedback) | N = 40 with valid data, in the scanner, control then stress in fixed order | 69.4 versus 76.1, about plus 6.7 (units presumably bpm) | Wheelock et al. 2016 [60, F]; task described in Dedovic et al. 2005 [61, S] |
| MIST outside the scanner compared with speech and Stroop | Randomised cross-over | MIST judged a valid, standardised non-verbal alternative; speaking distorts HRV through respiration | Brugnera et al. 2018 [62, A] |
| Stroop colour-word | Single studies | Plus 5.4 bpm from baseline to Stroop phase (Johnsen et al. 2003 as cited in a review); 69.1 to 72.9 bpm, about plus 3.8, in another sample | [64, S] |
| Mental arithmetic | Same sample as above | About 72 bpm against a 69.1 baseline, about plus 3 | [64, S] |
| Two-choice reaction-time work for 60 min | N = 42 | 71 at baseline, 75 in the first 10 min, back to 72 at 50 to 60 min; average response plus 2.3 bpm; 69 in recovery | Nilsen et al. 2007 [56, F] |
| Trier Social Stress Test (speech and arithmetic before an audience) | Classic protocol | Mean about 70.5 before to a mean peak of about 96.5 bpm during the task according to a secondary encyclopedia summary; not usable alone since it needs an evaluating audience; the systematic review found very heterogeneous heart-rate sampling and gives no pooled bpm | Kirschbaum et al. 1993 [63, S]; Narvaez Linares et al. 2020 [63, F] |
| Noise | MATB under 75 to 85 dB(A) | Effects on HRV and EEG reported as model coefficients; no bpm | Fan et al. 2022 [28, F] |
| Time pressure, loss of points | Components of MIST and of incentive schemes | No separate bpm figure found | [61, S] |

No pooled meta-analytic bpm value for Stroop or mental arithmetic was found; the Stroop and arithmetic rows are single-study values from snippets.

What this means given a camera pulse error of several bpm (section 5.2: about 2 bpm MAE in a favourable setting [59, A] and 8 to 10 bpm for classical methods on a hard benchmark [58, F]):

1. A MATB-like load contrast alone moves heart rate by roughly 1 to 3 bpm [12][56], which is at or below the camera error. At window level the pulse channel will not see it; at block level, averaging reduces random error but not an error that co-varies with load through head motion.
2. A cognitive stressor with constant motor demand (paced n-back or timed mental arithmetic with failure feedback) gives roughly 5 to 9 bpm [19][60][64], which block averages can plausibly resolve.
3. Heart rate is also not guaranteed to respond: in the camera study of McDuff et al. heart rate did not differ significantly between rest and arithmetic, while HRV and breathing rate did [22, A].
4. Therefore the pulse channel should be judged against a contact reference if one is available, and the main claim should not rest on heart rate alone.

---

## 8. Proposed evaluation pipeline

### 8.1 Common elements of both versions

| Element | Choice | Basis |
|---|---|---|
| Design | Single-case randomised block design: triplets of blocks (easy, medium, hard), order drawn independently for each triplet by a seeded generator at run time, not shown | [30][32][33] |
| Block length | 4 or 5 min; first 60 s treated as transition and not analysed | MATB levels are usually longer (median about 10 min [8]), but single-case logic needs many repetitions; HRV minimum 1 min [57]; transition dropped as in [15] |
| Rest | 90 to 120 s between blocks, hands off, eyes on a fixation mark; ISA single item (and optionally raw NASA-TLX) given in the rest | [14][56] |
| Practice | On a separate occasion before any recorded session: at least 3 x 5 min including the hard level, until tracking error stops improving; then freeze all task parameters | [8][12] |
| Baseline | 5 min seated in task posture after 5 min of settling; no talking; same time of day for all sessions; no caffeine or food in the 2 h before | [57] |
| Manipulation check | Performance (tracking RMSE, alert RT, misses) and ISA must follow the imposed level; if they do not, the primary result is not interpretable | [8][7] |
| Primary indicator | Strain index from camera channels only (expression model, blink and eye features with pre-fixed signs, rPPG), normalised to the session baseline; one value per block (mean of valid windows after the transition) | Sections 1.4 and 5.1 |
| Primary test | Exact randomisation test with Page's L over all triplets, one-sided (easy < medium < hard), alpha 0.05 | Section 3 |
| Primary effect sizes | NAP easy versus hard on block means with a block-bootstrap interval; mean difference in units of the baseline SD; structured visual analysis of the block series | [37][47] |
| Blinding and fixation | Hidden order, hidden indicators, scripted protocol, analysis script and exclusion rules committed before the first recorded session, no looking at data between sessions | Section 5.5 |
| Exclusion rule (example) | A block is excluded if fewer than a pre-set share of its windows have a valid face and pulse signal; excluded blocks are reported | [45] items 19, 20 |
| Reporting | SCRIBE 2016 checklist as the frame; raw block values in a table; sequence actually run | [45] |

Secondary outcomes (both versions, all labelled exploratory): the same test for the full fused index including keyboard and mouse; each single channel; trivial baselines (event rate, input activity, head-motion energy, elapsed time); window-level AUC with block-label permutation and leave-one-triplet-out validation; response lag after block onset; within-block correlation of the indicator with tracking error; false warnings per hour in easy blocks and time in each state per level; effect per day; rPPG signal quality per level.

### 8.2 Minimal version (two days)

| Item | Content |
|---|---|
| Sessions | 2 recorded sessions on 2 days at the same clock time, plus practice beforehand |
| One session | KSS (1 min); settle and baseline rest (10 min); 3 randomised triplets = 9 blocks x 4 min (36 min); 8 rests x 90 s with ISA (12 min); KSS and raw NASA-TLX for the session (2 min). About 60 min |
| Data | 6 triplets, 18 blocks, 6 blocks per level |
| Primary test | Page's L randomisation test over 6 triplets (46 656 permutations, smallest p about 0.00002); easy versus hard sign-flip test over 6 pairs (smallest one-sided p 0.0156) |
| Standards met | Six repetitions of the alternating sequence (WWC asks for five [47]); two days give one replication only |
| Fatigue | Not tested; KSS before and after each session reported descriptively |
| Participant time | Practice about 25 min, sessions 2 x 60 min: about 2.5 h |

### 8.3 Fuller version (three or four days)

| Item | Content |
|---|---|
| Main part | 3 sessions on 3 days, each as in the minimal version but with 5-min blocks: 9 triplets, 27 blocks. About 75 min per session |
| Contact pulse reference | If any contact sensor is available (chest strap or fingertip sensor), record it in parallel and report camera-minus-reference error per load level and per day |
| Motor-matched add-on | On each day after the main part: 2 randomised pairs of 4-min blocks at the fixed medium task setting, with versus without a silent paced mental task (for example serial subtraction or n-back with the answer entered only after the block). 6 pairs in total; sign-flip randomisation test (smallest one-sided p 0.0156). Tests whether camera channels respond to cognitive load when the hands and the screen do the same thing [18][19] |
| Optional passive replay | 3 short blocks watching a recorded hard block without acting; descriptive comparison of blink and expression features |
| Fatigue part | 2 extra sessions: one mid-day (10:00 to 16:00) and one late evening (about 22:00) [73]. Each: KSS, 3-min browser PVT, 30 to 40-min monotonous low-event block, 3-min PVT, KSS. Outcomes: change in KSS, PVT speed and lapses; time trend of PERCLOS and blink duration inside the block; fatigue index before versus after and evening versus mid-day. Two sessions give a contrast, not a test; a third pair on another day gives a replication |
| Stability | Effect size per day; train any threshold on day 1 and evaluate on days 2 and 3 |
| Primary test | Page's L randomisation test over 9 triplets, stratified by day; easy versus hard sign-flip over 9 pairs (smallest one-sided p 0.002) |
| Participant time | Practice 0.5 h; main 3 x 75 min = 3.75 h; add-on 3 x 20 min = 1 h; fatigue 2 x 55 min = about 1.8 h. About 7 h in total (about 5.2 h without the fatigue part) |

### 8.4 What can and cannot be claimed

| Can be claimed (if the data support it) | Cannot be claimed |
|---|---|
| In one trained participant, under a randomised and scripted protocol, the camera-based indicator rose in the pre-specified order with imposed task demand (exact p, NAP, per-day replication) | That the result holds for other people or for UAV operators; no between-person inference is possible |
| The ranking of load levels by the indicator was reproduced on k of k days (relative generalizability in the ISO sense) | Absolute thresholds or critical values for overload |
| The indicator agreed, or did not agree, with performance and with self-rated load; disagreement is reported as dissociation | That it measures "strain" as a psychological construct rather than correlates of the task; sensitivity is not diagnosticity |
| The fused indicator did, or did not, add anything over each single channel and over trivial baselines | That fusion is better in general; with one person this is descriptive |
| With the motor-matched add-on: the camera channels responded to added cognitive load at constant motor and visual demand | Without the add-on: any separation of operator state from motor and visual correlates of the task |
| Fatigue indicators moved in the expected direction together with KSS and PVT between mid-day and late evening, and across a monotonous block | Detection accuracy for drowsiness, or validity under real sleep loss; PERCLOS may not respond in a rested person |
| Camera pulse error per load level against a contact reference (fuller version) | Validity of the pulse channel without such a reference |
| | Validity of the valence indicator: nothing in this protocol manipulates valence |
| | Absence of expectancy effects: the participant is the author and can feel the load level; only order, indicators and analysis were blinded |

---

## 9. Sources

Marks: F full text opened, A abstract only, S search snippet or secondary citation, M from memory.

1. O'Donnell R.D., Eggemeier F.T. (1986). Workload assessment methodology. In Boff, Kaufman, Thomas (eds), Handbook of Perception and Human Performance, vol. II, ch. 42. Wiley. Criteria as described by secondary sources; DTIC documents discussing them: https://apps.dtic.mil/sti/pdfs/ADA289587.pdf , https://apps.dtic.mil/sti/pdfs/ADA289568.pdf . S
2. Eggemeier F.T., Wilson G.F., Kramer A.F., Damos D.L. (1991). Workload assessment in multi-task environments. In Damos (ed.), Multiple-Task Performance, Taylor and Francis, pp. 207 ff. Cited second-hand. S
3. ISO 10075-3:2004. Ergonomic principles related to mental workload, Part 3: Principles and requirements concerning methods for measuring and assessing mental workload. https://www.iso.org/standard/27571.html ; preview with scope and clause 3: https://cdn.standards.iteh.ai/samples/27571/2105e14cb8b3456aa88520d88c0cb4cf/ISO-10075-3-2004.pdf . F (preview only: definitions of clause 3)
4. Yeh Y.-Y., Wickens C.D. (1988). Dissociation of performance and subjective measures of workload. Human Factors 30. https://ntrs.nasa.gov/citations/19880042174 . A
5. Hancock P.A., Matthews G. (2019). Workload and performance: associations, insensitivities, and dissociations. Human Factors 61(3), 374-392. DOI 10.1177/0018720818809590. A
6. Matthews G., Reinerman-Jones L.E., Barber D.J., Abich J. (2015). The psychometrics of mental workload: multiple measures are sensitive but divergent. Human Factors 57(1), 125-143. DOI 10.1177/0018720814539505. https://stars.library.ucf.edu/scopus2015/279 . A
7. Brouwer A.-M., Zander T.O., van Erp J.B.F., Korteling J.E., Bronkhorst A.W. (2015). Using neurophysiological signals that reflect cognitive or affective state: six recommendations to avoid common pitfalls. Frontiers in Neuroscience 9:136. DOI 10.3389/fnins.2015.00136. F
8. Pontiggia A. et al. (2024). MATB for assessing different mental workload levels. Frontiers in Physiology 15:1408242. https://pmc.ncbi.nlm.nih.gov/articles/PMC11300324/ . F (first 100 000 characters)
9. Charles R.L., Nixon J. (2019). Measuring mental workload using physiological measures: a systematic review. Applied Ergonomics 74, 221-232. DOI 10.1016/j.apergo.2018.08.028. A
10. Tao D. et al. (2019). A systematic review of physiological measures of mental workload. Int. J. Environ. Res. Public Health 16(15):2716. https://pmc.ncbi.nlm.nih.gov/articles/PMC6696017 . S
11. Wilson G.F., Russell C.A. (2003). Real-time assessment of mental workload using psychophysiological measures and artificial neural networks. Human Factors 45(4), 635-644. DOI 10.1518/hfes.45.4.635.27088. A
12. Fairclough S.H., Venables L., Tattersall A. (2005). The influence of task demand and learning on the psychophysiological response. Int. J. Psychophysiology 56, 171-184. https://physiologicalcomputing.org/wp-content/uploads/2015/03/IJPP051.pdf . F
13. Fairclough S.H., Venables L. (2006). Prediction of subjective states from psychophysiology: a multivariate approach. Biological Psychology 71(1), 100-110. S
14. Singh G., Chanel C.P.C., Roy R.N. (2021). Mental workload estimation based on physiological features for pilot-UAV teaming applications. Frontiers in Human Neuroscience 15:692878. DOI 10.3389/fnhum.2021.692878. F
15. Aricò P. et al. (2016). Adaptive automation triggered by EEG-based mental workload index: a passive brain-computer interface application in realistic air traffic control environment. Frontiers in Human Neuroscience 10:539. DOI 10.3389/fnhum.2016.00539. F
16. Mansikka H., Simola P., Virtanen K., Harris D., Oksama L. (2016). Fighter pilots' heart rate, heart rate variation and performance during instrument approaches. Ergonomics 59(10), 1344-1352. DOI 10.1080/00140139.2015.1136699. Author post-print: https://pure.coventry.ac.uk/ws/files/7349920/Revised_Manuscript_Mansikka_et_al.pdf . F (tables with bpm values are images and were not readable)
17. Marinescu A.C., Sharples S., Ritchie A.C., Sánchez López T., McDowell M., Morvan H.P. (2018). Physiological parameter response to variation of mental workload. Human Factors 60(1), 31-56. https://pmc.ncbi.nlm.nih.gov/articles/PMC5777546 . F
18. Hogervorst M.A., Brouwer A.-M., van Erp J.B.F. (2014). Combining and comparing EEG, peripheral physiology and eye-related measures for the assessment of mental workload. Frontiers in Neuroscience 8:322. DOI 10.3389/fnins.2014.00322. F
19. Mehler B., Reimer B., Coughlin J.F. (and co-author per journal record) (2009). Impact of incremental increases in cognitive workload on physiological arousal and performance in young adult drivers. Transportation Research Record 2138, 6-12. https://escholarship.org/uc/item/24v2r5n3 . F
20. Mehler B., Reimer B., Coughlin J.F. (2012). Sensitivity of physiological measures for detecting systematic variations in cognitive demand from a working memory task: an on-road study across three age groups. Human Factors 54(3), 396-412. S
21. Sale C. et al. (2026). Facial movement dynamics reveal workload during complex multitasking. arXiv:2603.17767 (preprint, not peer reviewed). https://arxiv.org/abs/2603.17767 . F
22. McDuff D., Gontarek S., Picard R. (2014). Remote measurement of cognitive stress via heart rate variability. IEEE EMBC 2014. https://www.media.mit.edu/publications/remote-measurement-of-cognitive-stress-via-heart-rate-variability . A
23. McDuff D., Hernandez J., Gontarek S., Picard R. (2016). COGCAM: contact-free measurement of cognitive stress during computer tasks with a digital camera. CHI 2016. https://dspace.mit.edu/handle/1721.1/138061 . A
24. Bousefsaf F., Maaoui C., Pruski A. (2014). Remote detection of mental workload changes using cardiac parameters assessed with a low-cost webcam. Elsevier journal (Computers in Biology and Medicine, from memory). https://hal.univ-lorraine.fr/hal-01345311v1/document . S
25. Naegelin M. et al. (2023). An interpretable machine learning approach to multimodal stress detection in a simulated office environment. J. Biomedical Informatics 139:104299. A
26. Pepa L., Sabatelli A., Ciabattoni L., Monteriù A., Lamberti F., Morra L. (2021). Stress detection in computer users from keyboard and mouse dynamics. IEEE Trans. Consumer Electronics 67(1), 12-19. DOI 10.1109/TCE.2020.3045228. S
27. Banholzer N., Feuerriegel S., Fleisch E., Bauer G.F., Kowatsch T. (2021). Computer mouse movements as an indicator of work stress: longitudinal observational field study. J. Med. Internet Res. 23(4):e27121. DOI 10.2196/27121. A
28. Fan Y., Liang J., Cao X., Pang L., Zhang J. (2022). Effects of noise exposure and mental workload on physiological responses during task execution. Int. J. Environ. Res. Public Health 19(19):12434. https://pmc.ncbi.nlm.nih.gov/articles/PMC9566815/ . F
29. Edgington E.S., Onghena P. (2007). Randomization Tests, 4th ed. Chapman and Hall/CRC. M (cited through [32][33])
30. Bulté I., Onghena P. (2008). An R package for single-case randomization tests. Behavior Research Methods 40(2), 467-478. DOI 10.3758/BRM.40.2.467. A. CRAN package SCRT: https://cran.r-project.org/package=SCRT . S
31. Onghena P., Edgington E.S. (2005). Customization of pain treatments: single-case design and analysis. Clinical Journal of Pain 21(1), 56-68 (journal details from memory). S
32. Weaver E.S., Lloyd B.P. (2019). Randomization tests for single case designs with rapidly alternating conditions: an analysis of p-values from published experiments. Perspectives on Behavior Science 42(3), 617-645. https://pmc.ncbi.nlm.nih.gov/articles/PMC6768928 . F
33. Manolov R., Tanious R., Onghena P. (2022). Quantitative techniques and graphical representations for interpreting results from alternating treatment design. Perspectives on Behavior Science 45(1), 259-294. https://pmc.ncbi.nlm.nih.gov/articles/PMC8894511 . F
34. Manolov R., Onghena P. (2018). Analyzing data from single-case alternating treatments designs. Psychological Methods 23(3), 480-504. DOI 10.1037/met0000133. S
35. Michiels B., Heyvaert M., Onghena P. (2018). The conditional power of randomization tests for single-case effect sizes in designs with randomized treatment order: a Monte Carlo simulation study. Behavior Research Methods. DOI 10.3758/s13428-017-0885-7. S
36. Michiels B., Onghena P. (2019). Randomized single-case AB phase designs: prospects and pitfalls. Behavior Research Methods 51(6), 2454-2476. DOI 10.3758/s13428-018-1084-x. A
37. Parker R.I., Vannest K. (2009). An improved effect size for single-case research: nonoverlap of all pairs. Behavior Therapy 40(4), 357-367. DOI 10.1016/j.beth.2008.10.006. Formula via https://cran.r-project.org/web/packages/SingleCaseES/vignettes/Effect-size-definitions.html . S
38. Parker R.I., Vannest K.J., Davis J.L., Sauber S.B. (2011). Combining nonoverlap and trend for single-case research: Tau-U. Behavior Therapy 42(2), 284-299; Tarlow K.R. (2017). An improved rank correlation effect size statistic for single-case designs: baseline corrected Tau. Behavior Modification. DOI 10.1177/0145445516676750. S
39. Scruggs T.E., Mastropieri M.A., Casto G. (1987). The quantitative synthesis of single-subject research: methodology and validation. Remedial and Special Education 8(2), 24-33. M
40. Jonckheere A.R. (1954). A distribution-free k-sample test against ordered alternatives. Biometrika 41, 133-145; Terpstra T.J. (1952). S. Formula checked in https://en.wikipedia.org/wiki/Jonckheere%27s_trend_test . F (encyclopedia)
41. Page E.B. (1963). Ordered hypotheses for multiple treatments: a significance test for linear ranks. J. American Statistical Association 58(301), 216-230. DOI 10.2307/2282965. A. Formula checked in https://en.wikipedia.org/wiki/Page%27s_trend_test . F (encyclopedia)
42. Shadish W.R., Sullivan K.J. (2011). Characteristics of single-case designs used to assess intervention effects in 2008. Behavior Research Methods 43, 971-980. DOI 10.3758/s13428-011-0111-y; Solomon B.G. (2014). Violations of assumptions in school-based single-case data. Behavior Modification 38(4). S
43. de Vries R.M., Morey R.D. (2013). Bayesian hypothesis testing for single-subject designs. Psychological Methods 18(2), 165-185. DOI 10.1037/a0031037. A
44. Bakdash J.Z., Marusich L.R. (2017). Repeated measures correlation. Frontiers in Psychology 8:456. DOI 10.3389/fpsyg.2017.00456 (corrigendum 2019). F
45. Tate R.L. et al. (2016). The Single-Case Reporting Guideline In BEhavioural Interventions (SCRIBE) 2016 statement. Neuropsychological Rehabilitation 27(1), 1-15. https://pmc.ncbi.nlm.nih.gov/articles/PMC5214372 . F
46. Vohra S., Shamseer L., Sampson M. et al. (2015). CONSORT extension for reporting N-of-1 trials (CENT) 2015 statement. BMJ 350:h1738. DOI 10.1136/bmj.h1738. A
47. Kratochwill T.R., Hitchcock J., Horner R.H., Levin J.R., Odom S.L., Rindskopf D.M., Shadish W.R. (2010). Single-case designs technical documentation, version 1.0 (pilot). What Works Clearinghouse. https://ies.ed.gov/ncee/WWC/Docs/ReferenceResources/wwc_scd.pdf . F. Later WWC handbook (2020) cited through [33]. S
48. Künsch H.R. (1989). The jackknife and the bootstrap for general stationary observations. Annals of Statistics 17, 1217-1241; Politis D.N., Romano J.P. (1994). The stationary bootstrap. JASA 89, 1303-1313. M
49. White J., Power S.D. (2023). k-fold cross-validation can significantly over-estimate true classification accuracy in common EEG-based passive BCI experimental designs: an empirical investigation. Sensors 23(13):6077. https://pmc.ncbi.nlm.nih.gov/articles/PMC10346713 . F
50. Estepp J.R., Christensen J.C. (2015). Electrode replacement does not affect classification accuracy in dual-session use of a passive brain-computer interface for assessing cognitive workload. Frontiers in Neuroscience 9:54. DOI 10.3389/fnins.2015.00054. F. Christensen J.C., Estepp J.R., Wilson G.F., Russell C.A. (2012). The effects of day-to-day variability of physiological data on operator functional state classification. NeuroImage 59(1), 57-63. S
51. Li R. et al. The perils and pitfalls of block design for EEG classification experiments. IEEE TPAMI (2020/2021). S. Palazzo S. et al. (2020). Correct block-design experiments mitigate temporal correlation bias in EEG classification. arXiv:2012.03849. A
52. Brouwer A.-M., van Dam E., van Erp J.B.F., Spangler D.P., Brooks J.R. (2018). Improving real-life estimates of emotion based on heart rate: a perspective on taking metabolic heart rate into account. Frontiers in Human Neuroscience 12:284. DOI 10.3389/fnhum.2018.00284. F
53. Recarte M.A., Pérez E., Conchillo A., Nunes L.M. (2008). Mental workload and visual impairment: differences between pupil, blink, and subjective rating. Spanish Journal of Psychology 11(2), 374-385 (author order differs between indexes). https://revistas.ucm.es/index.php/SJOP/article/view/SJOP0808220374A . A
54. Veltman J.A., Gaillard A.W.K. (1996). Physiological indices of workload in a simulated flight task. Biological Psychology 42(3), 323-342. DOI 10.1016/0301-0511(95)05165-1; Veltman and Gaillard (1998), Ergonomics; Brookings J.B., Wilson G.F., Swain C.R. (1996). Psychophysiological responses to changes in workload during simulated air traffic control. Biological Psychology 42(3), 361-377. DOI 10.1016/0301-0511(95)05167-8. S
55. Jansen R.J., Sawyer B.D., van Egmond R., de Ridder H., Hancock P.A. (2016). Hysteresis in mental workload and task performance: the influence of demand transitions and task prioritization. Human Factors. DOI 10.1177/0018720816669271 (author list from memory). S. Lag-horizon preprint: https://arxiv.org/html/2505.15939v1 . S
56. Nilsen K.B., Sand T., Stovner L.J., Leistad R.B., Westgaard R.H. (2007). Autonomic and muscular responses and recovery to one-hour laboratory mental stress in healthy subjects. BMC Musculoskeletal Disorders 8:81. https://pmc.ncbi.nlm.nih.gov/articles/PMC2045095/ . F
57. Laborde S., Mosley E., Thayer J.F. (2017). Heart rate variability and cardiac vagal tone in psychophysiological research: recommendations for experiment planning, data analysis, and data reporting. Frontiers in Psychology 8:213. https://pmc.ncbi.nlm.nih.gov/articles/PMC5316555 . F (first 100 000 characters)
58. Tang J., Chen K., Wang Y., Shi Y., Patel S., McDuff D., Liu X. (2023). MMPD: multi-domain mobile video physiology dataset. arXiv:2302.03840. F
59. Nešković Đ.D., Miljković N. (2026). A signal extraction approach for remote heart rate variability assessment using proxy measure in a driving simulator. arXiv:2605.24525 (preprint). A
60. Wheelock M.D. et al. (2016). Prefrontal cortex activity is associated with biobehavioral components of the stress response. Frontiers in Human Neuroscience. https://pmc.ncbi.nlm.nih.gov/articles/PMC5112266/ . F
61. Dedovic K. et al. (2005). The Montreal Imaging Stress Task: using functional imaging to investigate the effects of perceiving and processing psychosocial stress in the human brain. J. Psychiatry and Neuroscience 30(5), 319-325. S
62. Brugnera A., Zarbo C., Tarvainen M., Marchettini P., Adorni R., Compare A. (2018). Heart rate variability during acute psychosocial stress: a randomized cross-over trial of verbal and non-verbal laboratory stressors. Int. J. Psychophysiology 127, 17-25. DOI 10.1016/j.ijpsycho.2018.02.016. A
63. Kirschbaum C., Pirke K.-M., Hellhammer D.H. (1993). The Trier Social Stress Test. Neuropsychobiology 28, 76-81; bpm values from the secondary summary at https://en.wikipedia.org/wiki/Trier_social_stress_test . S. Narvaez Linares N.F. et al. (2020). A systematic review of the Trier Social Stress Test methodology. Neurobiology of Stress 13:100235. https://pmc.ncbi.nlm.nih.gov/articles/PMC7739033 . F (first 100 000 characters)
64. Single-study Stroop and mental arithmetic heart-rate values: table at https://pmc.ncbi.nlm.nih.gov/articles/PMC2866176/table/T2 (study not identified in the snippet); Johnsen et al. 2003 as cited in a 2009 review. S
65. Basner M., Mollicone D., Dinges D.F. (2011). Validity and sensitivity of a brief psychomotor vigilance test (PVT-B) to total and partial sleep deprivation. Acta Astronautica 69, 949-959. https://pmc.ncbi.nlm.nih.gov/articles/PMC3197786 . F
66. Basner M., Dinges D.F. (2011). Maximizing sensitivity of the psychomotor vigilance test (PVT) to sleep loss. Sleep 34(5), 581-591. https://pmc.ncbi.nlm.nih.gov/articles/PMC3079937 . A
67. Grant D.A. et al. (2017). 3-minute smartphone-based and tablet-based psychomotor vigilance tests. Behavior Research Methods. DOI 10.3758/s13428-016-0763-8; later study on convergent validity of 3-min versus 10-min PVT: https://pmc.ncbi.nlm.nih.gov/articles/PMC8885985 . S
68. Anwyl-Irvine A., Dalmaijer E.S., Hodges N., Evershed J.K. (2021). Realistic precision and accuracy of online experiment platforms, web browsers, and devices. Behavior Research Methods 53, 1407-1425. https://pmc.ncbi.nlm.nih.gov/articles/PMC8367876 . F
69. Bridges D., Pitiot A., MacAskill M.R., Peirce J.W. (2020). The timing mega-study: comparing a range of experiment generators, both lab-based and online. PeerJ 8:e9414. DOI 10.7717/peerj.9414. A
70. Abe T. (2023). PERCLOS-based technologies for detecting drowsiness: current evidence and future directions. Sleep Advances. https://pmc.ncbi.nlm.nih.gov/articles/PMC10108649/ . F (first 100 000 characters)
71. Dinges D.F., Mallis M.M., Maislin G., Powell J.W. (1998). Evaluation of techniques for ocular measurement as an index of fatigue and the basis for alertness management. NHTSA DOT HS 808 762. https://rosap.ntl.bts.gov/view/dot/2518 ; tech brief https://rosap.ntl.bts.gov/view/dot/113 . A (tech brief), S (correlation value)
72. Kaida K. et al. (2006). Validation of the Karolinska sleepiness scale against performance and EEG variables. Clinical Neurophysiology 117(7), 1574-1581. DOI 10.1016/j.clinph.2006.03.011. S
73. Åkerstedt T., Anund A., Axelsson J., Kecklund G. (2014). Subjective sleepiness is a sensitive indicator of insufficient sleep and impaired waking function. J. Sleep Research (DOI 10.1111/jsr.12158); Åkerstedt T. et al. (2017). Normative KSS data in daytime workers. J. Sleep Research 26(5) (DOI 10.1111/jsr.12528). S
74. Monk T.H. (2005). The post-lunch dip in performance. Clinics in Sports Medicine 24(2), e15-e23. https://pubmed.ncbi.nlm.nih.gov/15892914/ . A
75. Herlambang M.B., Taatgen N.A., Cnossen F. (2019). The role of motivation as a factor in mental fatigue. Human Factors 61(7), 1171-1185. https://pmc.ncbi.nlm.nih.gov/articles/PMC6764012 . F
76. Time-on-task and rested-wakefulness snippets: https://pmc.ncbi.nlm.nih.gov/articles/PMC12190366 (2025 mental fatigue paradigm); DOI 10.3758/s13428-023-02191-5 (2023 methods paper); https://pmc.ncbi.nlm.nih.gov/articles/PMC3825436 and https://pmc.ncbi.nlm.nih.gov/articles/PMC4418540 (ocular measures and vigilance). S
77. Roberts S. (2004). Self-experimentation as a source of new ideas: ten examples about sleep, mood, health, and weight. Behavioral and Brain Sciences 27(2), with open peer commentary (for example "The birth of a confounded idea: the joys and pitfalls of self-experimentation"). https://escholarship.org/uc/item/2xc2h866 . S
78. Johnson A.H., Cook B.G. (2019). Preregistration in single-case design research. Exceptional Children 86(1), 95-112. DOI 10.1177/0014402919868529. A
79. From memory, not checked: Zijlstra F.R.H. (1993), Rating Scale Mental Effort; Roscoe A.H., Ellis G.A. (1990), Bedford workload scale; Reid G.B., Nygren T.E. (1988), SWAT; Orne M.T. (1962), demand characteristics; Dinges D.F., Powell J.W. (1985), PVT; Wierwille W.W. et al. (1994), PERCLOS. M
80. Drowsiness-detection evaluation snippets: Drowsiness metrics and thresholds, Virginia Tech (https://vtechworks.lib.vt.edu/items/ad3c3cb5-061d-43e6-b329-b338bbe305cc); PERCLOS plus blink duration with a Bayesian neural network, ITSC 2018 (https://www.cs.unc.edu/~csturton/papers/ByrnesITSC2018.pdf). S

Flagged and not used. Dimitriev D.A., Saperova E.V., Indeykina O.S., Dimitriev A.D. (2018). Heart rate variability in mental stress: the data reveal regression to the mean. Data in Brief 22, 245-250 (https://pmc.ncbi.nlm.nih.gov/articles/PMC6305805/). The authors appear to be from a Russian institution (affiliation recalled, not verified on the page). It reports heart-rate change under a 10-min serial-subtraction task in 162 students. Its numbers are not used anywhere in this report; the mental-arithmetic row in section 7 relies on other sources. Nothing essential exists only there.
