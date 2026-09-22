# Extended Introduction — MDD SSRI Response Prediction (Paper 3)

> **Series note:** This is **Paper 3 of 3** in the MDD subtyping series. It **builds on Paper 1** (`mdd-subtyping-replication-framework`) — the ComBat harmonization pipeline and the leave-one-site-out (LOSO) replication framework — **and on Paper 2** (`mdd-connectivity-subtypes`), which defines and validates the depression connectivity subtypes that this paper tests as predictors of treatment response.

This document assumes **no background in neuroscience, medicine, or statistics**. Each technical idea is built from a tiny made-up example you can check by hand, then given intuition, then — only at the end — its formal name, used as shorthand for the procedure you just did. For the technical version, see [docs/INTRODUCTION.md](INTRODUCTION.md).

**Concept figure.** Pre-treatment harmonized scans (Paper 1) plus subtype labels and deviation scores (Paper 2) feed prediction models, which are judged only on hospitals they never saw; output is calibrated probabilities of SSRI response (standalone version: [figures/concept_figure.md](figures/concept_figure.md)):

```mermaid
flowchart LR
    A["Pre-treatment resting-state fMRI<br/>harmonized (Paper 1)"] --> C["Prediction models<br/>subtype-aware vs subtype-agnostic"]
    B["Subtype labels + deviation scores<br/>(Paper 2)"] --> C
    C --> V{"Leave-one-site-out<br/>evaluation"}
    V --> R["Calibrated probability of<br/>SSRI response"]
```

## 1. The SSRI problem: prescribing by trial and error

The most common first-line drug treatment for depression is a class of medications called **SSRIs** (selective serotonin reuptake inhibitors — names like sertraline or escitalopram). They help many people. But here is the uncomfortable fact that motivates this entire paper: **only around 40% of patients respond adequately to the first antidepressant they try.**

The consequences are measured in months. A standard medication trial runs six to eight weeks before a doctor can judge whether it worked. If it didn't, the patient starts over with another drug, or another dose, or a combination — while still depressed. For a condition that erodes work, relationships, and the will to keep trying, every failed trial is costly, and some patients run out of willingness before the system runs out of options.

Now imagine a doctor could say on day one: *"For people whose brains look like yours, drug A works noticeably more often than drug B."* Even a modest version of that — not a crystal ball, just better-than-coin-flip guidance — would shorten the trial-and-error loop for millions of people. That hypothetical tool is called a **predictive biomarker**: a measurement taken before treatment that predicts who will benefit from which treatment.

This paper asks a precise, testable version of that dream: **do the brain-based subtypes of depression from Paper 2 carry information about who responds to SSRIs?**

## 2. Why might brain scans carry the answer?

The idea isn't far-fetched. Meta-analyses show that depression involves measurable dysfunction in large-scale brain networks — the default mode network involved in self-focused thought, frontoparietal control networks, and limbic networks involved in emotion [2]. More directly, a meta-analysis of treatment studies concluded that pre-treatment brain measurements — both resting and task-based — carry prognostic signal for antidepressant therapies [10]. In plain terms: scans taken before treatment begins already contain some information about how the treatment will go. The signal exists — the open question is whether it's **strong, specific, and reproducible enough** to be useful, and whether organizing patients into subtypes first makes that signal clearer.

## 3. What "response" means, on a tiny example

Before predicting anything we must define the target. Doctors measure depression severity with a questionnaire score called **HAMD** (higher = more severe), before and after treatment. Six imaginary patients:

| Patient | HAMD before | HAMD after | Drop | Responder? (drop ≥ 50%) |
|---|---|---|---|---|
| A | 24 | 8 | 67% | yes |
| B | 22 | 20 | 9% | no |
| C | 20 | 9 | 55% | yes |
| D | 26 | 25 | 4% | no |
| E | 23 | 10 | 57% | yes |
| F | 21 | 19 | 10% | no |

The conventional rule — **response = symptoms at least 50% lower than baseline** — turns each row into a yes/no label, the last column. (We also run sensitivity analyses on the raw percentage drop, because throwing away the size of the change wastes information.) Three responders, three non-responders. Prediction means: *using only information available before treatment, guess the last column.*

## 4. Prediction, by hand, on the same six patients

Suppose that before treatment we measured one brain connection for each patient, and the values were: A 0.62, B 0.31, C 0.58, D 0.28, E 0.55, F 0.33. Notice anything? Responders (A, C, E) all sit above 0.5; non-responders below 0.35. A one-line "model" — *predict responder if the value exceeds 0.45* — gets all six right. A machine-learning model is exactly this, done honestly and in more dimensions: choose a rule of the form "a weighted sum of the features, thresholded," and adjust the weights until the rule's mistakes on the training patients are as few as possible.

**The trap.** With enough features you can always find a rule that perfectly separates six training patients — even if the features are random noise. The rule memorizes instead of learning. That's why everything below is about *testing on patients the rule never saw*.

## 5. Scoring predictions without prerequisites: AUROC and calibration, computed by hand

Our model outputs a score (say, a probability-like number) for each patient. Here are six **new** patients the model never saw, with model scores and true outcomes:

| Patient | Model score | Truly responded? |
|---|---|---|
| G | 0.81 | yes |
| H | 0.66 | yes |
| I | 0.55 | no |
| J | 0.40 | yes |
| K | 0.30 | no |
| L | 0.12 | no |

**AUROC.** Pair every responder with every non-responder: (G,I), (G,K), (G,L), (H,I), (H,K), (H,L), (J,I), (J,K), (J,L) — nine pairs. In how many does the responder have the higher score? All except (J,I) → 8/9 ≈ **0.89**. That's the whole definition: *the probability that a random responder outranks a random non-responder.* 0.5 is coin-flip useless, 1.0 is perfect. We use it as the primary "is there any signal?" metric because no cutoff choice is involved.

**Calibration.** Ranking well isn't enough for clinical use; the probabilities must mean what they say. The check: group patients by predicted probability, and compare with the actual fraction who responded. If the model says "about 70%" for a group and roughly 70% of them respond, it's calibrated; if it says 70% and only 30% respond, the numbers are overconfident fiction. A treatment decision needs trustworthy probabilities, not just a good ordering.

## 6. Why subtype membership might predict response

Here is the logic connecting this paper to the rest of the series. Paper 2 carves depression into connectivity-based subtypes — groups of patients whose brains deviate from healthy patterns in similar ways. If those subtypes index genuinely different biology, then a drug plausibly works differently across them: the same serotonin-targeting molecule is being dropped into differently wired systems. If that's true, **subtype membership should predict response** — a so-called *subtype-by-treatment interaction*. The concrete test is a table just like Section 3's, split by subtype: does subtype 1 respond at 70% while subtype 2 responds at 30%? If so, the label alone carries prognostic signal.

There's also a subtler possibility. Maybe the useful information isn't in the discrete label ("you are subtype 2") but in the continuous pattern underneath: Paper 2 also produces **normative-deviation scores** — per-person maps of how far each brain connection sits from the expected curve for someone of that age and sex [7][11]. Response might depend on *how* atypical you are, and where, in a graded way that a label flattens. We test both formulations, and comparing them is one of the paper's explicit research questions.

There is a bonus scientific reason this test matters: it double-checks Paper 2. A clustering can look stable on paper and still be meaningless. If the subtypes are real biology, they should predict a real-world outcome measured in a completely different way (symptom change over weeks of treatment). If they are artifacts of scanner sites or sampling quirks, their apparent prognostic power should evaporate under honest testing. Prediction is the ultimate reality check.

## 7. The honesty test: leave-one-site-out, plus nesting

Why do we insist on such elaborate validation? Because this field has been burned. The most famous subtyping result — Drysdale et al. (2017), four depression subtypes that appeared to predict response to brain stimulation — failed methodological replication when Dinga et al. (2019) re-tested it rigorously in an independent sample [3][4]. And Varoquaux (2018) showed mathematically why: at typical neuroimaging sample sizes, cross-validation error bars are so wide that impressive accuracies can be pure noise [5].

Our defense, inherited from Paper 1, is **leave-one-site-out (LOSO)** validation, made stricter by **nesting**. Think back to Section 4's trap: any choices we make by looking at the data — which features, which model settings — count as "seeing" it. So the held-out hospital must stay locked away not only during model fitting but during *all* tuning: harmonization parameters are estimated on the training sites only [6], and every modeling choice is made inside the training set. Only then is the finished, frozen pipeline scored once on the hidden site. Picture an exam where the students never saw any past paper from *that school*: an inner loop practices on practice tests (the 24 training sites), and the outer exam is the hidden site.

```mermaid
flowchart LR
    subgraph "Outer loop: LOSO (the honesty test)"
        TR[Training sites: 24 of 25] --> FIT[Fit full pipeline:<br/>harmonization, subtype assignment,<br/>predictive model, tuning]
        FIT --> TE[Held-out site:<br/>untouched until final scoring]
        TE --> SC[Score: AUROC, calibration,<br/>reported per site with error bars]
        SC --> ROT{Rotate held-out site}
        ROT --> TR
    end
```

## 8. What "success" would mean — and what it wouldn't

Let's be careful. The best realistic outcome of this study is not a clinical test you can order; it is a **rigorous answer** to whether resting-state connectivity, organized through Paper 2's subtypes, contains reproducible SSRI-response signal in the largest harmonized multi-site depression dataset available (REST-meta-MDD Phase II [1][8]). If yes, that establishes the evidence base for prospective biomarker trials. If no — and we have pre-committed to publishing null results with a power analysis, following Dinga et al. [4] — that tells the field exactly which effect sizes to stop chasing, which is nearly as valuable. A clean negative is a contribution; an overhyped positive is a setback.

## 9. Where this paper sits in the series

```mermaid
flowchart LR
    P1["Paper 1<br/>mdd-subtyping-replication-framework<br/>ComBat harmonization + LOSO benchmark<br/>+ registry of 8 published findings"]
    P2["Paper 2<br/>mdd-connectivity-subtypes<br/>Cross-site-validated connectivity subtypes<br/>+ normative-deviation maps"]
    P3["Paper 3 (this repo)<br/>mdd-ssri-response-prediction<br/>Do subtypes / deviation scores<br/>predict SSRI response?"]
    P1 --> P2 --> P3
    P1 -. "LOSO framework,<br/>harmonized features" .-> P3
```

**Honest dependency note:** everything real-data here awaits the REST-meta-MDD Phase II DUA (via the R-fMRI Maps Project) and the completion of Papers 1–2; until then the pipeline runs on synthetic data via Paper 1's staging scripts (`make benchmark`). The EMBARC cohort named in early planning is a secondary/validation option, also gated by a data-use agreement (NDA).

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
