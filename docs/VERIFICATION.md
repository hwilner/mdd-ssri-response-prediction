# Software verification record

This file records **what was executed** in this repository and **what it does not cover**. It is a statement about the repository, not about depression: nothing below is a finding about major depressive disorder, about SSRI response, or about the subtypes of `mdd-connectivity-subtypes`.

The study itself is unimplemented. No real-data analysis has been run, the REST-meta-MDD Phase II data are behind a data-use agreement, and the pre-registered tables in [docs/RESULTS.md](RESULTS.md) stay empty by design. What this record covers is the software the repository does ship: the concept figure and the checks that keep the documents honest.

**Environment.** Python 3.11.2 on Linux 5.10.134-18.0.12.lifsea8.x86_64, standard library only. No third-party package is imported by any tool in `tools/`.

## What was executed

### The documentation checks

```bash
python tools/check_docs_consistency.py
```

**Outcome:** 16 checks, 16 passed. Fifteen run offline; the sixteenth, `live-issues`, queries the issue tracker and reported that every card the research plan names exists.

### The figure renderer

```bash
python tools/render_concept_figure.py --check
```

**Outcome:** the tracked figure is byte-identical to a fresh rendering of `tools/render_concept_figure.py`. The drawing has 5 nodes and 4 edges and is 3,491 bytes; it is generated from one table of nodes and edges, which also emits the canonical Mermaid source.

### The mutation harness

```bash
python tools/check_guards.py
```

**Outcome:** 15 mutations, 15 applied and 15 caught. A mutation that applies nothing is reported as a failure, so the harness cannot pass by breaking less than it claims to.


## The runs

Each row is one executed run of the commands above. The record cites runs of the code state at `main` `cea384b`; the commit that adds this section changes no code, so the runs it points at are the runs of the code as it stands.

| Date | Run | Environment | Outcome |
|---|---|---|---|
| 2026-12-06 | Local run of the three commands in the working tree | Python 3.11.2, Linux 5.10.134-18.0.12.lifsea8.x86_64 | 16 of 16 checks passed; the tracked figure was byte-identical to a fresh rendering; 15 of 15 mutations applied and caught |
| 2026-12-06 | Fresh clone of `main` at `cea384b` from origin, with the three commands run inside the clone | Python 3.11.2, Linux 5.10.134-18.0.12.lifsea8.x86_64 | 16 of 16 checks passed; the tracked figure was byte-identical to a fresh rendering; 15 of 15 mutations applied and caught |
| 2026-12-06 | Continuous integration, run 47619863949 on `main` at `cea384b` | GitHub Actions; Python 3.10, 3.11 and 3.12 | 5 jobs green: the documentation checks and the figure check on three Python versions, the mutation harness, and the live issue map |

## What each check proves

| Check | What it would otherwise let through |
|---|---|
| `figure-regenerable` | A tracked figure that no longer matches the code that draws it, or a figure that is not well-formed XML. |
| `pre-registered-stages` | A figure that has lost a stage the pre-registered Figure 1 caption in [docs/RESULTS.md](RESULTS.md) names, or a caption that has been renamed so it can no longer arbitrate. |
| `figure-embeddings` | A document embedding an image the tree does not have. |
| `asset-provenance` | A note claiming that an asset could not be committed while the asset is tracked in the same directory. |
| `internal-links` | A link to a file that is not there. |
| `contents-table` | A contents table that names a path the tree does not have and does not mark as planned. |
| `no-code-claim` | A `src/` or `tests/` directory appearing while the documents still say that no code is committed. |
| `caption-numbers` | A second table claiming a number the pre-registered register owns. |
| `figure-caption` | A copy of the Figure 1 caption, or of its alternative text, that promises less than the pre-registered caption. |
| `hamd-example` | A worked example whose stated drops and responder labels stop matching its own two HAMD scores. |
| `feature-example` | A threshold that no longer classifies the worked example the way the document says it does. |
| `auroc-example` | A stated AUROC that no longer follows from the six scores in its own table. |
| `site-arithmetic` | A leave-one-site-out split that does not hold one site out, or a training-site count that disagrees with the resource size in the introduction. |
| `issue-map` | A research plan that drops a card, lists one twice, or disagrees with the number of open issues the documents claim. |
| `validation-command` | A documented command that cannot run in the tree. |
| `live-issues` | A research plan that names a card the tracker does not have. |

## What each mutation breaks

Each mutation is applied to a copy of the tracked tree, and the named check has to notice.

| Mutation | Caught by |
|---|---|
| One character changed in the tracked figure | `figure-regenerable` |
| A stage renamed in the pre-registered caption | `pre-registered-stages` |
| The README's embedded figure pointed at a missing file | `figure-embeddings` |
| The false "could not be committed" note re-introduced | `asset-provenance` |
| A relative link pointed at a missing file | `internal-links` |
| A stale path added to the contents table | `contents-table` |
| A `src/` directory created | `no-code-claim` |
| The README's status table given the register's number | `caption-numbers` |
| A stage dropped from the README's copy of the caption | `figure-caption` |
| A stated drop changed to 37% | `hamd-example` |
| A feature value changed so the threshold misclassifies it | `feature-example` |
| The stated AUROC changed to 9/9 | `auroc-example` |
| The training-site split changed to 23 of 25 | `site-arithmetic` |
| A card removed from the research plan | `issue-map` |
| A documented command replaced by one that does not exist | `validation-command` |

## What this record does not cover

- **No scientific result.** No number here is a measurement of a brain, a subtype, a response rate or a treatment effect. The pre-registered tables in [docs/RESULTS.md](RESULTS.md) are empty by design and stay empty until the analysis that authorizes them is run.
- **No analysis code was executed.** The repository has no `src/` and no `tests/` yet; the work of issue #10 is what would make those exist. The only code executed here is the repository's own tooling.
- **No real data.** The REST-meta-MDD Phase II data are behind a data-use agreement, and no part of the pipeline was run against them or against any surrogate of them.
- **The checks do not read the issue tracker in the offline matrix.** `live-issues` needs a token and network access, so it runs in its own job. When it cannot run it says so rather than passing silently, and a check selected explicitly on the command line has to run.
- **The figure check is byte-level, not visual.** The guard proves that the tracked drawing is exactly what the renderer produces; it does not prove that the drawing reads well. That was checked by eye, and the drawing is deliberately plain.
- **Coverage was not measured.** No statement is made about how much of the prose the checks cover; they guard specific, named claims.
