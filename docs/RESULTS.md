# Results — MDD SSRI Response Prediction (Paper 3)

Paper-style results record. The repository is at **planning stage**: no real-data analysis has been run — work is blocked on the REST-meta-MDD Phase II DUA, the Paper 1 harmonized release, and Paper 2 subtype assignments (see the "Hard dependencies" note in [METHODS.md](METHODS.md)). Tables 2–7 and Figures 2–3 below are **pre-registered shells**: their structure, metrics, and captions are fixed in advance, each is linked to the issue that authorizes filling it, and they are empty by design until the corresponding analysis lands. Tables 1 and 8 are completed (repository status; validation record).

## Completed results

*Table 1: Repository status summary (2026-11-15).*

| Item | Status |
|---|---|
| Stage | Planning; no real-data analysis run |
| Primary data | REST-meta-MDD Phase II treatment subset (harmonized FC + longitudinal HAMD trajectories); DUA via R-fMRI Maps Project pending |
| Secondary/validation data | EMBARC (NDA DUA) — secondary path per METHODS.md, not the primary dataset |
| Hard dependencies | Paper 1 harmonized release (`mdd-subtyping-replication-framework`); Paper 2 subtype assignments (`mdd-connectivity-subtypes`) |
| Code | None committed; `src/` + `tests/` planned (issue #10 onward) |
| Task graph | 19 open issues #1–#19; umbrellas #1/#2/#3/#5 with atomic [XS]/[S] children, task-keys, Blocked-by notes; no `gantt/tasks.csv` |

## Pre-registered results (empty by design)

*Table 2: SSRI treatment-outcome subset QC — inclusion/exclusion counts, response (≥50% HAMD reduction) and remission operationalization, per-site outcome availability. Authorized by issue #4; committed under `reports/` per that issue's acceptance criteria.*

| Step | n excluded | n remaining | Note |
|---|---|---|---|
| Phase II treatment subset | — | — | pending #4 |
| Longitudinal HAMD available | — | — | pending #4 |
| Response label operationalized | — | — | pending #4 |
| Paper 2 subtype assignment available | — | — | pending #4 + Paper 2 |

*Table 3: Subtype × SSRI-response association — effect sizes with confidence intervals for the covariate-adjusted model and the baseline-severity-only comparison model, site as random effect. Authorized by issues #8 (plan/config), #12 (model fits), #17 (effect-size summary); umbrella issue #5.*

| Term | Adjusted OR (95% CI) | Severity-only OR (95% CI) | p (adjusted) |
|---|---|---|---|
| Subtype membership | — | — | — |
| Baseline severity | — | — | — |
| Medication status / episode history | — | — | — |

*Table 4: Nested-CV predictive performance — subtype-aware vs subtype-agnostic models, per the pre-registered feature set and inner site-aware tuning loop (decisions D1–D2). Authorized by issues #9 (pre-registration), #10 (baseline), #16 (head-to-head); umbrella issue #1. Primary metric AUROC.*

| Model | AUROC (median across folds) | AUPRC | Brier | Fold count |
|---|---|---|---|---|
| Subtype-agnostic baseline | — | — | — | — |
| Subtype-aware (label feature) | — | — | — | — |
| Subtype-aware (interactions / per-subtype) | — | — | — | — |
| Normative-deviation features | — | — | — | — |

*Table 5: Calibration and decision-curve summary for the final subtype-aware and baseline models. Authorized by issue #18.*

| Model | Calibration slope | Calibration intercept | Net benefit range (DCA) |
|---|---|---|---|
| Subtype-agnostic baseline | — | — | — |
| Subtype-aware (final) | — | — | — |

*Table 6: Leave-one-site-out generalization — per-site performance of frozen models on each held-out site, with error bars per Varoquaux (2018). Authorized by issues #6 (runner) and #15 (tables/figures); umbrella issue #3.*

| Held-out site | n | AUROC | AUPRC | Brier |
|---|---|---|---|---|
| (per site) | — | — | — | — |
| Distribution summary | — | — | — | — |

*Table 7: Pooled-CV vs LOSO optimism — performance gap between pooled cross-validation and per-site LOSO for the same frozen models. Authorized by issue #13.*

| Metric | Pooled CV | LOSO (distribution) | Optimism gap |
|---|---|---|---|
| AUROC | — | — | — |
| AUPRC | — | — | — |

## Figures

*Figure 1 (committed): concept schematic — Paper 1 harmonized scans and Paper 2 subtype labels / deviation scores feed subtype-aware and subtype-agnostic models judged only on held-out sites, yielding calibrated response probabilities.* See [figures/01-concept-schematic.png](figures/01-concept-schematic.png) (Mermaid source: [figures/concept_figure.md](figures/concept_figure.md)).

*Figure 2 (planned): subtype × response association summary — response rates by Paper 2 subtype with adjusted effect sizes. Authorized by issue #17.*

*Figure 3 (planned): LOSO benchmark figures — per-site performance distributions for subtype-aware vs subtype-agnostic models. Authorized by issue #15. All main-result figures/tables are rendered by one-command scripts under `reports/results/` per issue #7.*

## Validation record

*Table 8: Validation and audit record (completed).*

| Date | Check | Result |
|---|---|---|
| 2026-11-15 | README restructured with Introduction / Extended introduction / Materials and methods / Results sections | committed this run |
| 2026-11-15 | Pre-registered results record (this file) committed; all internal links resolve against the repo tree | committed this run |
| 2026-11-15 | Stale claims corrected: README previously named EMBARC as the dataset and listed `src/`/`tests/` as committed; METHODS.md "Done" listed committed `src/`/`tests/`. INTRODUCTION.md and the issue graph establish REST-meta-MDD Phase II as primary (EMBARC secondary/validation) and no code exists. README and METHODS.md now state this accurately | corrected this run |
| 2026-11-15 | Issue graph verified: 19 issues #1–#19, umbrellas #1/#2/#3/#5; chains #4→#8→#12→#17; #5→#9→#10→#16→#18; #1→#6→{#13,#15}; #3→#7→{#11,#14,#19} | verified |
| 2026-11-15 | Test suite | DEFERRED (needs code) — no `src/` or `tests/` exist yet; first code arrives with issue #10. Real-data compute DEFERRED (needs environment/data — REST-meta-MDD Phase II DUA, issue #4) |
