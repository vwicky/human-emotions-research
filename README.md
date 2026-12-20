# Human Emotions Research

Course work: «Методи і засоби визначення емоційного стану операторів з використання штучного інтелекту».

Methods and tools for determining the emotional state of human operators with artificial intelligence.

## Repository layout

| Path | Content |
|---|---|
| [docs/task](docs/task) | topic and report requirements |
| [notes](notes) | working notes: one file per stage of the work |
| [experiment](experiment) | UAV operator experiment: course worlds, sim director, flight bridge, pilot console, [distractions](experiment/distractions/README.md) |

## Notes

Notes 1 to 4 are the plan of 6 Dec 2026. The design changed on 10 Dec (a UAV operator in a flight simulator, a local Python application, no merged indicator, no own model training); each of them opens with a list of what was done instead. The work as built is in note 8 and in the READMEs of [experiment](experiment/README.md) and [research](research/README.md).

1. [Research idea](notes/01-research-idea.md): what exists, for whom, hardware and platform constraints, decisions
2. [Implementation concept](notes/02-implementation-concept.md): form of the system, pipeline, modules, interface ideas
3. [Deep research](notes/03-deep-research.md): methods, formulas, thresholds and measurements behind every channel; [source pool](notes/03-references.md)
4. [Implementation plan](notes/04-implementation-plan.md): layout, technology, indicators, storage schema, experiments, build stages
5. [Expression channel survey](notes/05-expression-survey.md): classical features, datasets, ready-made models, candidate research questions
6. [Pulse survey](notes/06-pulse-survey.md): methods, accuracy evidence, datasets, tools, reference sensors
7. [Load evaluation survey](notes/07-load-evaluation-survey.md): evidence per channel, metrics, statistics for one participant, evaluation designs
8. [UAV operator case](notes/08-uav-case.md): related studies, simulator choice, flight protocol, targets and feature subset
9. [Preparation of the report](notes/09-report-preparation.md): what the report must contain, the material for each part, the final numbers, what stays out

Open questions of the surveys are collected in [notes/open-questions.md](notes/open-questions.md). The full survey reports with their sources are in [notes/surveys](notes/surveys).
