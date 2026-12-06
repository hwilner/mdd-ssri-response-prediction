# MDD SSRI Response Prediction (Paper 3)

## Introduction

Major depressive disorder is treated by trial and error: SSRIs are the dominant first-line pharmacotherapy, yet only a minority of patients remit on the first prescribed agent. This repository plans and tracks **Paper 3 of 3** of the MDD subtyping series — the first cross-site-benchmarked test of whether resting-state connectivity subtypes carry prognostic signal for SSRI response. It consumes Paper 1's harmonized data and LOSO replication framework (`mdd-subtyping-replication-framework`) and Paper 2's subtype assignments and normative-deviation maps (`mdd-connectivity-subtypes`) as **fixed inputs**, and asks four pre-registered questions: does subtype membership predict response beyond baseline severity; is there subtype-specific prognostic signal; do subtype-aware predictors generalize across held-out sites; and do continuous deviation scores beat discrete labels. Full background, references, and the verified research plan: [docs/INTRODUCTION.md](docs/INTRODUCTION.md).

![Concept figure: Paper 1 harmonized scans and Paper 2 subtype labels / deviation scores feed subtype-aware and subtype-agnostic models judged only on held-out sites, yielding calibrated response probabilities.](docs/figures/01-concept-schematic.svg)

*Figure 1: Paper 1 harmonized scans and Paper 2 subtype labels / deviation scores feed subtype-aware and subtype-agnostic models judged only on held-out sites, yielding calibrated response probabilities. (Source and editable Mermaid: [docs/figures/concept_figure.md](docs/figures/concept_figure.md).)*

## Extended introduction

[docs/EXTENDED_INTRODUCTION.md](docs/EXTENDED_INTRODUCTION.md) builds the full argument with no background assumed: the Drysdale et al. (2017) biotype claim and its failed replication (Dinga et al., 2019), Varoquaux's cross-validation error-bar argument, why harmonization and leave-one-site-out evaluation are preconditions for any credible treatment-response claim, and why this series is designed so that a clean null is a planned, publishable outcome. The primary dataset is the **REST-meta-MDD Phase II treatment subset** (harmonized FC + longitudinal HAMD trajectories; DUA via the R-fMRI Maps Project); EMBARC (NDA DUA) is a secondary/validation path, not the primary dataset.

## Materials and methods

Full protocol in [docs/METHODS.md](docs/METHODS.md); the pre-registered decisions in brief:

- **D1 — association first, then prediction.** Subtype × response mixed-effects association (site random effect) is the gatekeeper; subtype-aware vs subtype-agnostic predictive models follow, and the head-to-head comparison is a headline result either way.
- **D2 — nested LOSO.** Outer loop is Paper 1's leave-one-site-out framework; all tuning sits in an inner site-aware CV loop. Headline numbers are the distribution across held-out sites, reported with error bars per Varoquaux (2018).
- **D3 — harmonize-first primary analysis.** ComBat parameters, normative reference models, imputation, and scaling are fit on training sites only; a site-covariate model runs as a secondary analysis to quantify residual site effects, never to be adopted silently.
- **D4 — outcome definition.** Primary: binary response (≥50% HAMD reduction); secondary: remission and continuous symptom-change sensitivity; medication status and episode history are mandatory covariates. If the treatment subset is too small, the pre-committed pivot is a power-bounded negative result with simulation-based design recommendations.
- **Hygiene rules:** site-aware splitting only; participant-level splits (no pseudoreplication); leakage firewall on all fitted parameters; pre-registration before real-data modeling; explicit seeds (master `20250301`); pre-registered null reporting with achieved power.

## Results

The repository is at **planning stage** — no real-data analysis has been run, so results are recorded as pre-registered captioned shells in [docs/RESULTS.md](docs/RESULTS.md) (Tables 2–7, Figures 2–3), each linked to the issue that authorizes filling it, plus completed status/validation tables.

**Repository status (2026-11-15).**

| Item | Status |
|---|---|
| Stage | Planning; no real-data analysis run |
| Primary data | REST-meta-MDD Phase II treatment subset — DUA via R-fMRI Maps Project (pending); EMBARC (NDA DUA) secondary/validation path |
| Hard dependencies | Paper 1 harmonized release; Paper 2 subtype assignments (both in progress in their own repos) |
| Code | None committed; `src/` + `tests/` are planned deliverables beginning with issue #10 |
| Issues | 19 open (#1–#19): 4 umbrellas (#1, #2, #3, #5) decomposed into atomic [XS]/[S] children with task-keys and Blocked-by notes |

## Research plan

| Issue | Task | Size | Depends on |
|---|---|---|---|
| #4 | Define and QC SSRI treatment-outcome subset | S | Paper 1 harmonized release (external DUA) |
| #5 | Subtype-membership association with SSRI response (umbrella) | M | #4 + Paper 2 subtype assignments |
| #8 | Association analysis plan and config | XS | #4 + Paper 2 |
| #12 | Run adjusted subtype-response association models | S | #8 |
| #17 | Association effect sizes and CI summary | XS | #12 |
| #1 | Predictive models of SSRI response (umbrella) | L | #5 |
| #9 | Pre-register prediction features and nested CV protocol | XS | #5 |
| #10 | Baseline subtype-agnostic prediction model | S | #9 |
| #16 | Subtype-aware model and head-to-head comparison | S | #10 |
| #18 | Calibration and decision-curve analysis | XS | #16 |
| #3 | Leave-one-site-out generalization benchmark (umbrella) | M | #1 |
| #6 | LOSO evaluation runner for prediction models | S | #1 |
| #13 | Pooled-CV optimism comparison | XS | #6 |
| #15 | LOSO performance tables and figures | XS | #6 |
| #2 | Results writeup and code release (umbrella) | M | #3 |
| #7 | Figure and table scripts | S | #3 |
| #11 | Reproducibility re-run and prediction code release | S | #7 |
| #14 | Manuscript draft | S | #7 |
| #19 | MDD project-level summary in project README | XS | #7 |

## Series position

This is **Paper 3** of the MDD subtyping series (3 papers). **It builds on Papers 1 and 2** (`mdd-subtyping-replication-framework`, `mdd-connectivity-subtypes`): the harmonization pipeline and subtype definitions are applied to the Phase II treatment-outcome data. This repo implements **no** new harmonization and **no** new subtype discovery; both are consumed as fixed inputs.

## What is included

| Path | Contents |
|---|---|
| `docs/` | Research introduction, extended introduction, methods/decisions/hygiene, results record (`docs/RESULTS.md`), concept figure (`docs/figures/`) |
| `tools/` | Repository checks: the concept-figure renderer, the documentation consistency checker, and the mutation harness that proves those checks can fail |
| `src/`, `tests/` | **Planned** — subtype-assignment and interaction-model utilities with synthetic tests (issue #10 onward); not yet committed |

## Use and validation

No analysis code is committed yet, so there is nothing scientific to execute. What the repository does carry are the checks that keep its documents honest, and they run today:

```bash
python tools/check_docs_consistency.py
python tools/render_concept_figure.py --check
python tools/check_guards.py
```

`tools/check_docs_consistency.py` recomputes the worked examples of the extended introduction from their own tables, checks that the concept figure shows every stage the pre-registered Figure 1 caption names, and verifies the issue map against the documents. `tools/check_guards.py` breaks the tree one thing at a time and confirms that each of those checks notices, so a check that cannot fail cannot pass unnoticed.

When `src/` and `tests/` land (issue #10), the validation command for the analysis code will be:

```bash
python -m pytest -q
```

All code must run end-to-end on synthetic data until the DUA-gated real-data work begins (see the hygiene rules in [docs/METHODS.md](docs/METHODS.md)).

## Keywords

depression, REST-meta-MDD, EMBARC, SSRI, treatment response, precision psychiatry, reproducible research.

## Documentation

- [Introduction for new readers](docs/INTRODUCTION.md)
- [Extended introduction (no background assumed)](docs/EXTENDED_INTRODUCTION.md)
- [Methods: status, decisions, and hygiene rules](docs/METHODS.md)
- [Results record (pre-registered shells + validation)](docs/RESULTS.md)
- [Software verification record](docs/VERIFICATION.md)
