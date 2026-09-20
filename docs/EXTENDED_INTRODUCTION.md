# Extended Introduction — MDD SSRI Response Prediction (Paper 3)

> **Series note:** This is **Paper 3 of 3** in the MDD subtyping series. It **builds on Paper 1** (`mdd-subtyping-replication-framework`) — the ComBat harmonization pipeline and the leave-one-site-out (LOSO) replication framework — **and on Paper 2** (`mdd-connectivity-subtypes`), which defines and validates the depression connectivity subtypes that this paper tests as predictors of treatment response.

This document assumes **no neuroscience or medical background**. For the technical version, see [docs/INTRODUCTION.md](INTRODUCTION.md).

---

## 1. The SSRI problem: prescribing by trial and error

The most common first-line drug treatment for depression is a class of medications called **SSRIs** (selective serotonin reuptake inhibitors — names like sertraline or escitalopram). They help many people. But here is the uncomfortable fact that motivates this entire paper: **only around 40% of patients respond adequately to the first antidepressant they try.**

The consequences are measured in months. A standard medication trial runs six to eight weeks before a doctor can judge whether it worked. If it didn't, the patient starts over with another drug, or another dose, or a combination — while still depressed. For a condition that erodes work, relationships, and the will to keep trying, every failed trial is costly, and some patients run out of willingness before the system runs out of options.

Now imagine a doctor could say on day one: *"For people whose brains look like yours, drug A works noticeably more often than drug B."* Even a modest version of that — not a crystal ball, just better-than-coin-flip guidance — would shorten the trial-and-error loop for millions of people. That hypothetical tool is called a **predictive biomarker**: a measurement taken before treatment that predicts who will benefit from which treatment.

```mermaid
flowchart TB
    subgraph "Today: trial and error"
        D1[Diagnosis: depression] --> M1[Try SSRI #1<br/>wait 6-8 weeks]
        M1 -->|~40% respond| OK1[Improvement]
        M1 -->|~60% don't| M2[Try another drug<br/>wait 6-8 more weeks]
        M2 --> M3[...months lost...]
    end
    subgraph "The dream: biomarker-guided choice"
        S[Pre-treatment brain scan] --> P{Predictive model}
        P -->|predicted responder| MA[SSRI]
        P -->|predicted non-responder| MB[Different first choice<br/>or earlier escalation]
    end
```

This paper asks a precise, testable version of that dream: **do the brain-based subtypes of depression from Paper 2 carry information about who responds to SSRIs?**

A worked example makes the stakes concrete. Suppose a biomarker test could identify the 60% of patients unlikely to respond to the first-line SSRI with even modest reliability. Those patients could skip straight to a second-line option, saving one full failed trial — roughly two months of untreated or undertreated illness each. Multiplied across the millions of people who start an antidepressant every year, even a small improvement in first-choice accuracy translates into an enormous amount of human suffering avoided. That is why so much effort, including this three-paper series, goes into the search — and why the standards of evidence have to be so high, because a false biomarker doesn't just fail to help; it actively misdirects treatment at scale.

## 2. Why might brain scans carry the answer?

The idea isn't far-fetched. Meta-analyses show that depression involves measurable dysfunction in large-scale brain networks — the default mode network involved in self-focused thought, frontoparietal control networks, and limbic networks involved in emotion (Kaiser et al., 2015). More directly, a meta-analysis of treatment studies concluded that pre-treatment brain measurements — both resting and task-based — carry prognostic signal for antidepressant therapies (Fu et al., 2013). In plain terms: scans taken before treatment begins already contain some information about how the treatment will go. The signal exists — the open question is whether it's **strong, specific, and reproducible enough** to be useful, and whether organizing patients into subtypes first makes that signal clearer.

## 3. Why subtype membership might predict response

Here is the logic connecting this paper to the rest of the series. Paper 2 carves depression into connectivity-based subtypes — groups of patients whose brains deviate from healthy patterns in similar ways. If those subtypes index genuinely different biology, then it is plausible that a drug works differently across them: the same serotonin-targeting molecule is being dropped into differently wired systems. If that's true, **subtype membership should predict response** — a so-called *subtype-by-treatment interaction*.

There's also a subtler possibility. Maybe the useful information isn't in the discrete label ("you are subtype 2") but in the continuous pattern underneath: Paper 2 also produces **normative-deviation scores** — per-person maps of how far each brain connection sits from the expected curve for someone of their age and sex (Marquand et al., 2016, 2019). Response might depend on *how* atypical you are, and where, in a graded way that a label flattens. We test both formulations, and comparing them is one of the paper's explicit research questions.

There is a bonus scientific reason this test matters: it double-checks Paper 2. A clustering can look stable on paper and still be meaningless. If the subtypes are real biology, they should predict a real-world outcome measured in a completely different way (symptom change over weeks of treatment). If they are artifacts of scanner sites or sampling quirks, their apparent prognostic power should evaporate under honest testing. Prediction is the ultimate reality check.

## 4. The honesty test: leave-one-site-out

Why do we insist on such elaborate validation? Because this field has been burned. The most famous subtyping result — Drysdale et al. (2017), four depression subtypes that appeared to predict response to brain stimulation — failed methodological replication when Dinga et al. (2019) re-tested it rigorously in an independent sample. And Varoquaux (2018) showed mathematically why: at typical neuroimaging sample sizes, cross-validation error bars are so wide that impressive accuracies can be pure noise.

Our defense, inherited from Paper 1, is **leave-one-site-out (LOSO)** validation. The data come from roughly 25 hospital sites. We train the entire prediction pipeline on 24 sites, then test it on patients from the 25th site — people whose scans the model has never seen, collected on a scanner it has never seen, at a hospital whose quirks it has never seen. Then we rotate and repeat. A predictor that survives LOSO has earned the right to be called a candidate biomarker; one that doesn't was probably learning scanner fingerprints instead of biology.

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

## 5. What "success" would mean — and what it wouldn't

Let's be careful. The best realistic outcome of this study is not a clinical test you can order; it is a **rigorous answer** to whether resting-state connectivity, organized through Paper 2's subtypes, contains reproducible SSRI-response signal in the largest harmonized multi-site depression dataset available (REST-meta-MDD Phase II; Yan et al., 2019; Chen et al., 2022). If yes, that establishes the evidence base for prospective biomarker trials. If no — and we have pre-committed to publishing null results with a power analysis, following Dinga et al. (2019) — that tells the field exactly which effect sizes to stop chasing, which is nearly as valuable. A clean negative is a contribution; an overhyped positive is a setback.

## 6. Key formulas, in one plain sentence each

**AUROC (area under the receiver-operating-characteristic curve).** AUROC is the probability that the model gives a higher risk score to a randomly chosen responder than to a randomly chosen non-responder — 0.5 is coin-flip useless, 1.0 is perfect — and it's our primary "is there any signal?" metric because it doesn't depend on choosing a cutoff. Friendly explainer: [StatQuest — ROC and AUC](https://statquest.org/).

**Nested cross-validation.** Nested CV is "a test inside a test": an inner loop is used to make all modeling choices (features, settings), and an outer loop scores the *entire procedure* on untouched data, so tuning can't secretly peek at the answer sheet; our LOSO design is the strictest version, where the outer split is by hospital site. Friendly explainers: [StatQuest — cross-validation](https://statquest.org/) and [Seeing Theory](https://seeing-theory.brown.edu/).

**Calibration.** Calibration asks whether the model's stated probabilities mean what they say — among all patients the model calls "70% likely to respond," do about 70% actually respond? — and it matters because a treatment decision needs trustworthy probabilities, not just a good ranking. Friendly explainers: [Khan Academy — probability and statistics](https://www.khanacademy.org/math/statistics-probability) and [Seeing Theory](https://seeing-theory.brown.edu/).

## 7. Where this paper sits in the series

```mermaid
flowchart LR
    P1["<b>Paper 1</b><br/>mdd-subtyping-replication-framework<br/>ComBat harmonization + LOSO benchmark<br/>+ registry of 8 published findings"]
    P2["<b>Paper 2</b><br/>mdd-connectivity-subtypes<br/>Cross-site-validated connectivity subtypes<br/>+ normative-deviation maps"]
    P3["<b>Paper 3 (this repo)</b><br/>mdd-ssri-response-prediction<br/>Do subtypes / deviation scores<br/>predict SSRI response?"]
    P1 --> P2 --> P3
    P1 -. "LOSO framework,<br/>harmonized features" .-> P3
```

**Honest dependency note:** everything real-data here awaits the REST-meta-MDD Phase II DUA (via the R-fMRI Maps Project) and the completion of Papers 1–2; until then the pipeline runs on synthetic data via Paper 1's staging scripts (`make benchmark`). The EMBARC cohort named in early planning is a secondary/validation option, also gated by a data-use agreement (NDA).

## References

All references below are reused verbatim from this repository's verified [INTRODUCTION.md](INTRODUCTION.md):

1. Yan C-G, et al. *PNAS* 2019;116(18):9078–9083. doi:10.1073/pnas.1900390116
2. Kaiser RH, et al. *JAMA Psychiatry* 2015;72(6):603–611. doi:10.1001/jamapsychiatry.2015.0071
3. Drysdale AT, et al. *Nature Medicine* 2017;23(1):28–38. doi:10.1038/nm.4246
4. Dinga R, et al. *NeuroImage: Clinical* 2019;22:101796. doi:10.1016/j.nicl.2019.101796
5. Varoquaux G. *NeuroImage* 2018;180:68–77. doi:10.1016/j.neuroimage.2017.06.061
6. Fortin J-P, et al. *NeuroImage* 2018;167:104–120. doi:10.1016/j.neuroimage.2017.11.024
7. Marquand AF, et al. *Biological Psychiatry* 2016;80(7):552–561. doi:10.1016/j.biopsych.2015.12.023
8. Chen X, et al. *Psychoradiology* 2022;2(1):32–42. doi:10.1093/psyrad/kkac005
9. Varol E, Sotiras A, Davatzikos C. *NeuroImage* 2017;145:346–364. doi:10.1016/j.neuroimage.2016.02.041
10. Fu CHY, Steiner H, Costafreda SG. *Neurobiology of Disease* 2013;52:75–83. doi:10.1016/j.nbd.2012.05.008
11. Marquand AF, et al. *Molecular Psychiatry* 2019;24(10):1415–1424. doi:10.1038/s41380-019-0441-1
