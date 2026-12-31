# Methods — MDD SSRI Response Prediction

For **new contributors**: what is built, what is planned, which decisions remain open (and how we'll resolve them), and the hygiene rules that keep this study honest. Complements [docs/INTRODUCTION.md](INTRODUCTION.md) and [docs/EXTENDED_INTRODUCTION.md](EXTENDED_INTRODUCTION.md).

## Done

- Repository scaffolding: docs structure ([INTRODUCTION.md](INTRODUCTION.md), [EXTENDED_INTRODUCTION.md](EXTENDED_INTRODUCTION.md), this file, [RESULTS.md](RESULTS.md)) and the concept figure (`figures/`). Code scaffolding (`src/` subtype-assignment and interaction-model utilities, `tests/` synthetic tests) is **planned** — it begins with issue #10; no code is committed yet.
- [docs/INTRODUCTION.md](INTRODUCTION.md): verified research plan, questions, and reference list.
- Open issues defining the work plan: **#4** Define and QC SSRI treatment-outcome subset; **#5** Subtype-membership association with SSRI response; **#1** Predictive models of SSRI response; **#3** Leave-one-site-out generalization benchmark; **#2** Results writeup and code release.
- Inherited from `mdd-subtyping-replication-framework`: ComBat harmonization pipeline, LOSO replication framework with three replication metrics, registry of eight published MDD findings, staging scripts (`make benchmark`) with a green synthetic demo. Inherited from `mdd-connectivity-subtypes` (when complete): subtype assignment models and normative-deviation maps. This repo implements **no** new harmonization and **no** new subtype discovery; both are consumed as fixed inputs.

**Hard dependencies:** real-data work is blocked on (a) the REST-meta-MDD Phase II DUA (via the R-fMRI Maps Project), (b) availability/quality of longitudinal outcome fields in the Phase II phenotypes, and (c) the outputs of the companion repositories (`mdd-subtyping-replication-framework` and `mdd-connectivity-subtypes`). EMBARC access (NDA DUA) is a secondary/validation path. All code must run end-to-end on synthetic data until then.

## Intended

| Planned work | Tracking issue | Dependency |
|---|---|---|
| Define & QC the SSRI outcome subset (response ≥50% HAMD reduction; remission; sensitivity on continuous change) | #4 | DUA; `mdd-subtyping-replication-framework` |
| Subtype-membership association with response (mixed-effects, site-aware) | #5 | #4 + `mdd-connectivity-subtypes` |
| Predictive models of SSRI response (subtype-aware vs. subtype-agnostic) | #1 | #5 |
| LOSO generalization benchmark for all predictors | #3 | #1 |
| Results writeup + code release | #2 | #3 |

## Planned decisions and rationale

### D1. Subtype-stratified association vs. direct prediction — **both, in sequence**

Two designs answer different questions, and we run both:

- **Association (issue #5):** test whether response rates differ by subtype using mixed-effects models with site as a random effect. This is the cleaner scientific question — "do subtypes carry prognostic information at all?" — and is interpretable even with modest sample sizes.
- **Direct prediction (issue #1):** train models to predict individual response from baseline features, comparing **subtype-aware** variants (subtype label as a feature; subtype-by-feature interactions; per-subtype models; normative-deviation scores as continuous features) against **subtype-agnostic baselines** (connectivity + clinical covariates only). This answers the translational question — "does knowing the subtype improve a deployable predictor?"

**Rationale for the ordering:** the association test is the gatekeeper. If subtype membership shows no out-of-site association with response, complex subtype-aware predictors are very unlikely to be real, and their LOSO results are interpreted with extra skepticism. The comparison of subtype-aware vs. subtype-agnostic performance is itself a headline result either way.

### D2. Nested cross-validation design

The outer loop is fixed: **the LOSO framework of `mdd-subtyping-replication-framework`** — train on N−1 sites, score on the held-out site, rotate. Inside each training set, an **inner site-aware cross-validation loop** (grouped by site within the training fold, or by participant where site groups are too few) handles all model selection: hyperparameters, feature sets, and the choice among D1 model variants. Nothing about the held-out site — not a single label, not a single tuning decision — may influence the inner loop. Per-site scores are reported individually with error bars per Varoquaux (2018); the headline number is the distribution across held-out sites, not a cherry-picked best site or an average that hides failures.

### D3. Handling site effects in prediction — covariate vs. harmonize-first

Two options, and this is genuinely undecided until benchmarking:

- **Option A: harmonize first (default).** Apply the ComBat harmonization of `mdd-subtyping-replication-framework` to remove site/scanner batch effects before modeling (Fortin et al., 2018), then train the predictor on harmonized features without any site term. Rationale: consistent with the companion benchmark; removes site as a learnable shortcut feature.
- **Option B: include site as a covariate** in the predictive model (e.g., site random effect or site indicator). Rationale: residual site effects may survive harmonization, and modeling them explicitly can improve calibration on training sites.

**The leakage caveat that decides between them:** in *both* options, anything estimated from data — ComBat parameters, site-effect coefficients, feature scaling — must be estimated **on training sites only** and then applied to the held-out site. Option B has a structural trap: a model with a site term has seen no data from the held-out site's term, so at LOSO time it must fall back to a population-average site effect, which can silently handicap it. **Decision rule:** Option A is the pre-registered primary analysis; Option B is run as a secondary analysis to *quantify* residual site effects, and if B beats A out-of-site we investigate why rather than adopting it — out-of-site superiority of a site-covariate model would most likely indicate incomplete harmonization, a finding to report, not a trick to exploit.

### D4. Outcome definition

Primary: binary response (conventionally ≥50% reduction in HAMD total score). Secondary: remission, and continuous symptom-change sensitivity analyses. Medication status and episode history must be modeled as covariates, per the Phase I finding that DMN effects were specific to recurrent MDD and associated with medication usage (Yan et al., 2019). If the treatment subset proves too small, the pre-committed pivot is a **power-bounded negative result** with simulation-based design recommendations (see Scope in INTRODUCTION.md).

## Parametric vs. non-parametric decision guide

Default to fewer assumptions unless diagnostics justify more; report both when they disagree.

```mermaid
flowchart TD
    Q1{Does the claim rest on a<br/>distributional assumption?} -->|No / unclear| NP[Non-parametric default]
    Q1 -->|Yes| Q2{Diagnostics pass on<br/>training folds?<br/>normality, outliers, link fit}
    Q2 -->|No or unverifiable| NP
    Q2 -->|Yes| Q3{Meaningful power/efficiency<br/>gain at our n?}
    Q3 -->|Marginal| NP
    Q3 -->|Substantial| P[Parametric allowed;<br/>report both versions]
```

Concrete rules:

- **LOSO benchmark inference (inherited from `mdd-subtyping-replication-framework`):** permutation/sign-based by default. With ~25 held-out-site scores, the sampling distribution of any summary statistic is small and non-normal by construction; significance comes from permutation nulls, not t-tables.
- **Association tests (D1):** logistic mixed-effects models for binary response with site random effect; if the random-effects structure is unstable or residuals fail diagnostics, fall back to site-stratified permutation tests of the response-rate difference.
- **Effect-map / feature correlations:** **Spearman by default, Pearson alongside.** Rationale: connectivity features contain outlier edges (residual motion, harmonization edge cases), and rank correlation is robust to them; a large Spearman–Pearson gap is a QC flag, and the rank-based result governs the headline.
- **Predictive performance metrics:** AUROC is primary (threshold-free); calibration is assessed with calibration curves and reliability statistics rather than distributional assumptions about predicted probabilities.
- **Meta-rule:** when parametric and non-parametric disagree, the non-parametric result governs the headline claim and the discrepancy is reported.

## Hygiene rules (non-negotiable)

1. **Site-aware splitting only.** Every headline number comes from the LOSO loop with an inner site-aware tuning loop (D2). Random k-fold over mixed-site participants is forbidden for reported results — it leaks site identity and inflates accuracy.
2. **Pseudoreplication.** Participants with multiple visits/scans are assigned to exactly one side of every split; splits are defined on participants, participants nest within sites. Longitudinal outcome fields are used as *labels*, never as input features — a feature that post-dates treatment start is leakage by definition.
3. **Leakage firewall.** Harmonization parameters, normative reference models (`mdd-connectivity-subtypes`), subtype assignment models, imputation, and feature scaling are all fit on training sites only and applied to the held-out site. Any violation invalidates the fold and must be disclosed.
4. **Pre-registration plan.** Before any real-data modeling, we pre-register: outcome definition (D4), the association-first-then-prediction sequence (D1), model variants, the LOSO + inner-CV design (D2), the harmonize-first primary analysis (D3), primary metric (AUROC) with calibration reporting, and the null-reporting commitment. Post-registration deviations are labeled exploratory.
5. **Seeds and reproducibility.** All stochastic steps (resampling, model fitting, permutation loops) take explicit seeds logged in the run config; default master seed `20250301`, with derived seeds deterministic per fold. `python -m pytest -q` must pass on synthetic data before any `src/` change is merged.
6. **Pre-registered null-reporting.** Following Dinga et al. (2019), negative results are published with achieved power. A clean null at this sample size is a planned, valuable outcome — not a failure to be re-analyzed until it disappears.

## References

All references are reused from the verified list in [INTRODUCTION.md](INTRODUCTION.md): Yan et al. 2019 (doi:10.1073/pnas.1900390116); Kaiser et al. 2015 (doi:10.1001/jamapsychiatry.2015.0071); Drysdale et al. 2017 (doi:10.1038/nm.4246); Dinga et al. 2019 (doi:10.1016/j.nicl.2019.101796); Varoquaux 2018 (doi:10.1016/j.neuroimage.2017.06.061); Fortin et al. 2018 (doi:10.1016/j.neuroimage.2017.11.024); Marquand et al. 2016 (doi:10.1016/j.biopsych.2015.12.023); Chen et al. 2022 (doi:10.1093/psyrad/kkac005); Varol et al. 2017 (doi:10.1016/j.neuroimage.2016.02.041); Fu et al. 2013 (doi:10.1016/j.nbd.2012.05.008); Marquand et al. 2019 (doi:10.1038/s41380-019-0441-1).
