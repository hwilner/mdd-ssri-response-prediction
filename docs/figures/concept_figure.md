# Concept figure — MDD SSRI Response Prediction

**Caption:** The translational payoff of the series. Harmonized pre-treatment resting-state fMRI (Paper 1) and Paper 2's subtype labels / normative-deviation scores feed subtype-aware and subtype-agnostic prediction models. All training, harmonization-parameter estimation, and tuning happen inside leave-one-site-out cross-validation, and the frozen pipeline is scored once per held-out site — output is calibrated probabilities of SSRI response, reported per site with honest error bars.

```mermaid
flowchart LR
    A["Pre-treatment resting-state fMRI<br/>harmonized (Paper 1)"] --> C["Prediction models<br/>subtype-aware vs subtype-agnostic"]
    B["Subtype labels + deviation scores<br/>(Paper 2)"] --> C
    C --> V{"Leave-one-site-out<br/>evaluation"}
    V --> R["Calibrated probability of<br/>SSRI response"]
```

## Files

| File | Role |
|---|---|
| `concept_figure.md` | This file: the Mermaid source, which GitHub renders directly. |
| `01-concept-schematic.svg` | The drawing the documents embed, generated from the node and edge table in `tools/render_concept_figure.py`. |

The drawing and the Mermaid source come from one table of nodes and edges, so the picture and the editable diagram cannot drift apart. Regenerate the drawing with:

```bash
python tools/render_concept_figure.py
```

and verify the tracked copy with:

```bash
python tools/render_concept_figure.py --check
```

A raster copy, for a submission that needs one, is produced from the drawing with LibreOffice's headless SVG-to-PNG filter:

```bash
soffice --headless --convert-to png --outdir . docs/figures/01-concept-schematic.svg
```

The stages the drawing shows are the ones the pre-registered Figure 1 caption in `docs/RESULTS.md` names, and that caption is the arbiter: `tools/check_docs_consistency.py` fails when the drawing and the caption disagree.
