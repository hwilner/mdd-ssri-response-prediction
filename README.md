# MDD SSRI Response Prediction (Paper 3)

This independent research repository plans and tracks subtype-specific prediction of antidepressant (SSRI) response in EMBARC, using the subtypes defined in Paper 2. It provides treatment-prediction utilities for transparent review and extension.

## Series position

This is **Paper 3** of the MDD subtyping series (3 papers). **It builds on Papers 1 and 2** (`mdd-subtyping-replication-framework`, `mdd-connectivity-subtypes`): the harmonization pipeline and subtype definitions are applied to EMBARC's treatment-arm data.

## Research plan

| Planned work | Expected outcome |
|---|---|
| Harmonize EMBARC imaging through Paper 1 pipeline | EMBARC features in the series' reference space. |
| Assign EMBARC participants to Paper 2 subtypes | Subtype assignments with assignment confidence. |
| Subtype × treatment interaction models | Evidence for/against subtype-specific SSRI response. |
| Pre-registered negative-result plan | Publishable outcome regardless of interaction detection. |

**Current status:** planning stage; EMBARC access via NDA DUA; blocked on Papers 1–2.

## What is included

| Path | Contents |
|---|---|
| `src/` | Subtype assignment and interaction-model utilities. |
| `tests/` | Synthetic tests. |
| `docs/` | Research status, methods scope, and contribution guidance. |

## Use and validation

```bash
python -m pytest -q
```

## Keywords

depression, EMBARC, SSRI, treatment response, precision psychiatry, reproducible research.

## Documentation

- [Introduction for new readers](docs/INTRODUCTION.md)
- [Extended introduction (no background assumed)](docs/EXTENDED_INTRODUCTION.md)
- [Methods: status, decisions, and hygiene rules](docs/METHODS.md)
