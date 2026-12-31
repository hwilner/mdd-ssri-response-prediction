# Introduction — MDD SSRI Response Prediction

**Dependencies:** this repository builds on `mdd-subtyping-replication-framework` and `mdd-connectivity-subtypes`: it reuses the harmonized data and validation framework of the former, and tests whether the subtype membership defined by the latter predicts SSRI treatment response.

## Concept figure

The pipeline in one picture — harmonized scans and subtype labels / deviation scores feed prediction models that are judged only on hospitals they never saw, yielding calibrated probabilities of SSRI response (standalone version: [figures/concept_figure.md](figures/concept_figure.md)):

![Concept figure: Harmonized scans and subtype labels / deviation scores feed subtype-aware and subtype-agnostic models judged only on held-out sites, yielding calibrated response probabilities.](figures/01-concept-schematic.svg)

*Figure 1: Harmonized scans and subtype labels / deviation scores feed subtype-aware and subtype-agnostic models judged only on held-out sites, yielding calibrated response probabilities. (Source and editable Mermaid: [figures/concept_figure.md](figures/concept_figure.md).)*

## Background

Major depressive disorder (MDD) is treated by trial and error. Selective serotonin reuptake inhibitors (SSRIs) are the dominant first-line pharmacotherapy, yet only a minority of patients achieve remission on the first prescribed agent, and identifying the right medication can take months of sequential trials. A pre-treatment predictor of SSRI response — even a modest one — would have immediate clinical value. Resting-state functional MRI (R-fMRI) is an attractive candidate substrate: meta-analyses establish that MDD involves distributed connectivity dysfunction in default mode, frontoparietal, and limbic networks [2], and meta-analyses of treatment studies suggest that baseline connectivity and task-evoked activation carry prognostic signal for pharmacological and psychological therapies [10]. Randomized, placebo-controlled biomarker trials such as EMBARC — which randomized patients with MDD to sertraline or placebo with comprehensive baseline neuroimaging — have established both the design standard for this enterprise and the difficulty of extracting drug-specific predictive signal [12].

Yet prognostic neuroimaging in depression inherits the field's reproducibility problems. The most famous biotyping result — Drysdale et al. (2017), four connectivity-defined subtypes with differential treatment response [3] — failed methodological replication: Dinga et al. (2019) showed that neither the brain–symptom canonical correlations nor the cluster structure survived rigorous statistical testing in an independent sample [4]. More broadly, Varoquaux (2018) demonstrated that at neuroimaging sample sizes, cross-validation error bars are large enough that apparently strong predictive accuracies can be statistical mirages [5]. Any credible treatment-response claim must therefore be built on large samples, harmonization across acquisition sites [6], and validation that respects the multi-site structure of the data.

This study is designed around those constraints. Earlier work built a ComBat-harmonized REST-meta-MDD Phase II resource (~2,400 subjects, ~25 sites) [1][8] and a leave-one-site-out (LOSO) replication benchmark quantifying which connectivity findings generalize across sites (`mdd-subtyping-replication-framework`). Later work used that infrastructure to derive semi-supervised connectivity subtypes with HYDRA [9] and normative-model deviation subtypes [7][11], validated under the LOSO benchmark (`mdd-connectivity-subtypes`). The present study asks the decisive external-validity question: do these subtypes predict who responds to SSRIs?

The rationale is that subtype membership is a stronger validity test than clustering stability alone. If the subtypes of `mdd-connectivity-subtypes` index real biological heterogeneity, they should stratify a meaningful clinical outcome; conversely, if they are artifacts of site or sampling variation, their prognostic signal should collapse under out-of-site evaluation. Normative modeling motivates a complementary prediction: individual deviation patterns — rather than discrete labels — may carry continuous prognostic signal, since patients can deviate from the normative reference in graded, partially overlapping ways [7][11]. Both formulations are tested.

REST-meta-MDD Phase II provides the foundation: harmonized resting-state fMRI with phenotypes including longitudinal symptom trajectories for a treatment subset [1][8]. Phase I already showed that connectivity findings in MDD depend on clinical context — reduced DMN connectivity was specific to recurrent MDD and associated with medication usage [1] — underscoring that medication status and episode history must be modeled carefully in any treatment-response analysis.

## Prior work and gap

Prior neuroimaging predictors of antidepressant response come overwhelmingly from small single-site studies with in-sample or random-fold validation [10]; even well-designed randomized biomarker studies such as EMBARC [12] are single-trial rather than multi-site-consortium analyses. Multi-site predictors have rarely harmonized features [6] and have essentially never been benchmarked leave-one-site-out. The biotype-to-treatment link claimed by Drysdale et al. [3] has not been reproducibly established [4]. What is missing is a test of subtype-informed treatment prediction that is (i) large, (ii) harmonized, (iii) built on subtypes that themselves survived cross-site validation, and (iv) evaluated on fully held-out sites. This paper supplies exactly that test.

## Research questions

1. Does subtype membership (from `mdd-connectivity-subtypes`) predict SSRI response better than baseline symptom severity and demographic/clinical covariates alone?
2. Can pre-treatment connectivity features predict response *within* subtypes, i.e., is there subtype-specific prognostic signal beyond the subtype label?
3. Do subtype-aware predictive models generalize across sites under the leave-one-site-out benchmark of `mdd-subtyping-replication-framework`?
4. Do continuous normative-deviation scores outperform discrete subtype labels as prognostic features?

## Data

| Dataset | Size | Content | Access |
| --- | --- | --- | --- |
| REST-meta-MDD Phase II (treatment subset) | Subset of ~2,400 subjects with longitudinal clinical outcomes | Harmonized FC matrices + HAMD trajectories / SSRI response indicators | DUA via R-fMRI Maps Project [8] |
| Subtype assignments and models (`mdd-connectivity-subtypes`) | All MDD subjects | Subtype labels, assignment models, normative-deviation maps | Companion repository |

## Methods

- Outcome definition: SSRI response (conventionally ≥50% HAMD reduction) and remission from Phase II longitudinal phenotypes; sensitivity analyses on continuous symptom change.
- Subtype-stratified outcome analysis: response rates by subtype, with mixed-effects models accounting for site.
- Predictive modeling: baseline harmonized connectivity + clinical features; subtype-aware models (subtype label, subtype-by-feature interactions, per-subtype models, and normative-deviation features [7][11]) benchmarked against subtype-agnostic baselines.
- All training/tuning nested inside the leave-one-site-out framework of `mdd-subtyping-replication-framework`; harmonization parameters estimated on training sites only to prevent leakage [6]; calibrated uncertainty estimates per Varoquaux [5].
- Pre-registered null-reporting plan: negative results are reported with achieved power, following the corrective example of Dinga et al. [4].

## Expected contributions

- The first cross-site-benchmarked test of whether resting-state connectivity subtypes of MDD carry prognostic signal for SSRI response.
- A direct, honest comparison of subtype-aware vs. subtype-agnostic prediction, quantifying whether subtyping adds anything to precision prescribing.
- Open prediction code, benchmark results, and — regardless of sign — a rigorous evidentiary basis for future treatment-biomarker work in this dataset.

## Scope and boundary

- SSRI response only; no other drug classes, psychotherapy, or neuromodulation outcomes.
- Dependent on the availability and quality of longitudinal outcome fields in the Phase II phenotypes; if the treatment subset is too small, the paper pivots to a power-bounded negative result with simulation-based design recommendations.
- No new subtype discovery and no new harmonization methodology; both are consumed as fixed inputs from `mdd-connectivity-subtypes` and `mdd-subtyping-replication-framework`, respectively.

## References

1. Yan C-G, Chen X, Li L, et al. Reduced default mode network functional connectivity in patients with recurrent major depressive disorder. *Proceedings of the National Academy of Sciences* 2019;116(18):9078–9083. doi:10.1073/pnas.1900390116
2. Kaiser RH, Andrews-Hanna JR, Wager TD, Pizzagalli DA. Large-scale network dysfunction in major depressive disorder: a meta-analysis of resting-state functional connectivity. *JAMA Psychiatry* 2015;72(6):603–611. doi:10.1001/jamapsychiatry.2015.0071
3. Drysdale AT, Grosenick L, Downar J, et al. Resting-state connectivity biomarkers define neurophysiological subtypes of depression. *Nature Medicine* 2017;23(1):28–38. doi:10.1038/nm.4246 (PMID: 27918562)
4. Dinga R, Schmaal L, Penninx BWH, et al. Evaluating the evidence for biotypes of depression: methodological replication and extension of Drysdale et al. (2017). *NeuroImage: Clinical* 2019;22:101796. doi:10.1016/j.nicl.2019.101796
5. Varoquaux G. Cross-validation failure: small sample sizes lead to large error bars. *NeuroImage* 2018;180:68–77. doi:10.1016/j.neuroimage.2017.06.061
6. Fortin J-P, Cullen N, Sheline YI, et al. Harmonization of cortical thickness measurements across scanners and sites. *NeuroImage* 2018;167:104–120. doi:10.1016/j.neuroimage.2017.11.024
7. Marquand AF, Rezek I, Buitelaar J, Beckmann CF. Understanding heterogeneity in clinical cohorts using normative models: beyond case–control studies. *Biological Psychiatry* 2016;80(7):552–561. doi:10.1016/j.biopsych.2015.12.023
8. Chen X, Lu B, Li H-X, et al. The DIRECT consortium and the REST-meta-MDD project: towards neuroimaging biomarkers of major depressive disorder. *Psychoradiology* 2022;2(1):32–42. doi:10.1093/psyrad/kkac005
9. Varol E, Sotiras A, Davatzikos C. HYDRA: revealing heterogeneity of imaging and genetic patterns through a multiple max-margin discriminative analysis framework. *NeuroImage* 2017;145:346–364. doi:10.1016/j.neuroimage.2016.02.041
10. Fu CHY, Steiner H, Costafreda SG. Predictive neural biomarkers of clinical response in depression: a meta-analysis of functional and structural neuroimaging studies of pharmacological and psychological therapies. *Neurobiology of Disease* 2013;52:75–83. doi:10.1016/j.nbd.2012.05.008
11. Marquand AF, Kia SM, Zabihi M, Wolfers T, Buitelaar JK, Beckmann CF. Conceptualizing mental disorders as deviations from normative functioning. *Molecular Psychiatry* 2019;24(10):1415–1424. doi:10.1038/s41380-019-0441-1
12. Trivedi MH, McGrath PJ, Fava M, et al. Establishing moderators and biosignatures of antidepressant response in clinical care (EMBARC): rationale and design. *Journal of Psychiatric Research* 2016;78:11–23. doi:10.1016/j.jpsychires.2016.03.001 (PMID: 27038550)
