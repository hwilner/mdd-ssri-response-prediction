# Concept figure — MDD SSRI Response Prediction

**Caption:** The translational payoff of the series. Harmonized pre-treatment resting-state fMRI (Paper 1) and Paper 2's subtype labels / normative-deviation scores feed subtype-aware and subtype-agnostic prediction models. All training, harmonization-parameter estimation, and tuning happen inside leave-one-site-out cross-validation, and the frozen pipeline is scored once per held-out site — output is calibrated probabilities of SSRI response, reported per site with honest error bars.

```mermaid
flowchart LR
    A["Pre-treatment resting-state fMRI<br/>harmonized (Paper 1)"] --> C["Prediction models<br/>subtype-aware vs subtype-agnostic"]
    B["Subtype labels + deviation scores<br/>(Paper 2)"] --> C
    C --> V{"Leave-one-site-out<br/>evaluation"}
    V --> R["Calibrated probability of<br/>SSRI response"]
```

*A rendered PNG concept figure was generated for this repository; because binary assets cannot be committed through the tooling used for this update, this file carries the faithful Mermaid source of the same diagram.*
