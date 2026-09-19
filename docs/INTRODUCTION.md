# Introduction — MDD SSRI Response Prediction

**Series note:** This is **Paper 3 of 3** in the MDD subtyping series. **It builds on Paper 1** (`mdd-subtyping-replication-framework`) *and* **Paper 2** (`mdd-connectivity-subtypes`): it reuses Paper 1's harmonized data and validation framework, and tests whether Paper 2's subtype membership predicts SSRI treatment response.

## Background

Only ~40% of MDD patients respond to first-line SSRIs, and there is no clinically usable predictor. If connectivity subtypes from Paper 2 are biologically meaningful, they should carry prognostic signal for treatment response — a stronger validity test than clustering stability alone.

## Research questions

1. Does Paper 2 subtype membership predict SSRI response better than baseline symptom severity?
2. Can pre-treatment connectivity features predict response within subtypes?
3. Do predictions generalize across sites under the Paper 1 benchmark?

## Data

| Dataset | Size | Content | Access |
| --- | --- | --- | --- |
| REST-meta-MDD Phase II (treatment subset) | subset with longitudinal clinical outcomes | FC matrices + HAMD trajectories / SSRI response | DUA |
| Paper 2 subtype assignments | all MDD subjects | subtype labels + models | Internal |

## Methods

- Subtype-stratified outcome analysis of SSRI response.
- Cross-validated predictive models (baseline connectivity + clinical features), benchmarked leave-one-site-out.

## Expected contributions

- A prognostic test of the Paper 2 subtypes — the translational payoff of the series.
- Open prediction code and benchmark results.

## Scope and boundary

- SSRI response only; no other drug classes or neuromodulation.
- Depends entirely on availability of longitudinal outcome fields in the Phase II phenotypes.
