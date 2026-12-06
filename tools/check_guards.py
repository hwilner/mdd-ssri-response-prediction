#!/usr/bin/env python3
"""Prove that every documentation check in this repository can fail.

A check that cannot fail is worse than no check, because it looks like
coverage. This harness copies the tracked tree into a scratch directory,
breaks one thing at a time, and asserts that the corresponding check
reports the break. A mutation that applies nothing is itself a failure:
the harness reports how many mutations it actually applied.

Usage::

    python tools/check_guards.py
"""

from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_docs_consistency as checks  # noqa: E402 - the sibling tool lives beside this one.

REPO_ROOT = Path(__file__).resolve().parents[1]


def _replace(root: Path, relpath: str, old: str, new: str) -> bool:
    """Replace a string in a file of the scratch tree.

    Args:
        root: The scratch repository root.
        relpath: The repository-relative path of the file to edit.
        old: The text to replace.
        new: The replacement text.

    Returns:
        True when the replacement was applied.
    """
    path = root / relpath
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    if old not in text:
        return False
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    return True


def _corrupt_figure(root: Path) -> bool:
    """Change one character of the tracked figure.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    path = root / "docs" / "figures" / "01-concept-schematic.svg"
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    if "Leave-one-site-out" not in text:
        return False
    path.write_text(
        text.replace("Leave-one-site-out", "Leave-one-site-oot", 1), encoding="utf-8"
    )
    return True


def _rename_pre_registered_stage(root: Path) -> bool:
    """Rename a stage in the pre-registered caption that the figure cannot show.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/RESULTS.md",
        "calibrated response probabilities",
        "raw response labels",
    )


def _stale_image_embed(root: Path) -> bool:
    """Point the README's embedded figure at a file that does not exist.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "README.md",
        "(docs/figures/01-concept-schematic.svg)",
        "(docs/figures/01-concept-schematic-absent.svg)",
    )


def _false_asset_provenance(root: Path) -> bool:
    """Re-introduce the claim that the figure asset could not be committed.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    path = root / "docs" / "figures" / "concept_figure.md"
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    note = (
        "\nA rendered raster could not be committed through the tooling used "
        "for this update.\n"
    )
    path.write_text(text + note, encoding="utf-8")
    return True


def _break_link(root: Path) -> bool:
    """Point a relative link at a file that does not exist.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "README.md",
        "(docs/METHODS.md)",
        "(docs/METHODS-ABSENT.md)",
    )


def _stale_contents_path(root: Path) -> bool:
    """Add a path to the contents table that the tree does not have.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    path = root / "README.md"
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    marker = "| " + chr(96) + "tools/" + chr(96) + " |"
    if marker not in text:
        return False
    row = (
        "| " + chr(96) + "reports/" + chr(96)
        + " | Analysis outputs of the run that is not committed |\n"
    )
    path.write_text(text.replace(marker, row + marker, 1), encoding="utf-8")
    return True


def _add_analysis_package(root: Path) -> bool:
    """Create the source directory the documentation says is not committed.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    package = root / "src"
    if package.exists():
        return False
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    return True


def _duplicate_table_number(root: Path) -> bool:
    """Give the README status table the number the pre-registered one owns.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "README.md",
        "**Repository status (2026-11-15).**",
        "*Table 1: Repository status (2026-11-15).*",
    )


def _drop_caption_stage(root: Path) -> bool:
    """Drop a stage from the README's copy of the Figure 1 caption.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "README.md",
        "subtype-aware and subtype-agnostic models judged",
        "models judged",
    )


def _alter_drop(root: Path) -> bool:
    """Change a stated drop so it no longer matches the two scores.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "| A | 24 | 8 | 67% | yes |",
        "| A | 24 | 8 | 37% | yes |",
    )


def _alter_feature_value(root: Path) -> bool:
    """Change a feature value so the one-line model misclassifies it.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "A 0.62, B 0.31",
        "A 0.32, B 0.31",
    )


def _alter_auroc(root: Path) -> bool:
    """Change the stated AUROC so it no longer matches the table.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "8/9",
        "9/9",
    )


def _alter_site_split(root: Path) -> bool:
    """Change the split between training sites and held-out sites.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "docs/EXTENDED_INTRODUCTION.md",
        "Training sites: 24 of 25",
        "Training sites: 23 of 25",
    )


def _remove_issue_row(root: Path) -> bool:
    """Remove a card from the README's research plan.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "README.md",
        "| #19 | MDD project-level summary in project README | XS | #7 |\n",
        "",
    )


def _replace_validation_command(root: Path) -> bool:
    """Document a command that does not exist in the tree.

    Args:
        root: The scratch repository root.

    Returns:
        True when the mutation was applied.
    """
    return _replace(
        root,
        "README.md",
        "python tools/check_docs_consistency.py",
        "python tools/check_absent.py",
    )


#: Each entry names the mutation, the check that must catch it, and the
#: function that applies it.
MUTATIONS = (
    ("corrupted-tracked-figure", "figure-regenerable", _corrupt_figure),
    (
        "renamed-pre-registered-stage",
        "pre-registered-stages",
        _rename_pre_registered_stage,
    ),
    ("stale-figure-embed", "figure-embeddings", _stale_image_embed),
    ("false-asset-provenance", "asset-provenance", _false_asset_provenance),
    ("broken-relative-link", "internal-links", _break_link),
    ("stale-contents-path", "contents-table", _stale_contents_path),
    ("unexpected-analysis-package", "no-code-claim", _add_analysis_package),
    ("duplicate-table-number", "caption-numbers", _duplicate_table_number),
    ("dropped-caption-stage", "figure-caption", _drop_caption_stage),
    ("altered-drop", "hamd-example", _alter_drop),
    ("altered-feature-value", "feature-example", _alter_feature_value),
    ("altered-auroc", "auroc-example", _alter_auroc),
    ("altered-site-split", "site-arithmetic", _alter_site_split),
    ("removed-issue-card", "issue-map", _remove_issue_row),
    ("absent-validation-command", "validation-command", _replace_validation_command),
)


def _copy_tree(destination: Path) -> None:
    """Copy the tracked tree into a scratch directory.

    Args:
        destination: The directory to copy into.
    """
    shutil.copytree(
        REPO_ROOT,
        destination,
        ignore=shutil.ignore_patterns(".git", "__pycache__"),
    )


def main(argv: list) -> int:
    """Break one thing at a time and check that the right check notices.

    Args:
        argv: The command-line arguments, excluding the program name.

    Returns:
        0 when every mutation was caught, 1 otherwise.
    """
    if argv:
        print("this harness takes no arguments", file=sys.stderr)
        return 2

    failures = []
    applied = 0
    for name, check_name, mutate in MUTATIONS:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "tree"
            _copy_tree(root)
            if not mutate(root):
                failures.append(name + ": the mutation applied nothing")
                continue
            applied += 1
            results = checks.run_checks(root, [check_name])
            if not results:
                failures.append(name + ": the check " + check_name + " is unknown")
                continue
            problems = results[0][1]
            if problems is None:
                failures.append(name + ": the check " + check_name + " could not run")
                continue
            if not problems:
                failures.append(name + ": the check " + check_name + " did not notice")
                continue
            print("CAUGHT " + name + " by " + check_name + ": " + problems[0])

    if applied != len(MUTATIONS):
        failures.append(
            "only " + str(applied) + " of " + str(len(MUTATIONS))
            + " mutations were applied"
        )

    if failures:
        print("\nFAIL: the checks are not able to fail", file=sys.stderr)
        for failure in failures:
            print("  - " + failure, file=sys.stderr)
        return 1

    print(
        "\nPASS: all " + str(applied) + " mutations were applied and caught"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
