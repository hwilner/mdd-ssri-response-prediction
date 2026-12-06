#!/usr/bin/env python3
"""Check that the documentation of this repository agrees with itself.

This repository is a plan, not a program: there is no `src/` and no
`tests/` yet. The ways it can be wrong are therefore not crashes
but mismatches — a figure that contradicts the caption that pre-registers
it, a worked example whose arithmetic no longer matches its own table, a
status table that names a card that does not exist, or a document that
claims a file is absent when it is tracked.

Every check below is written so that it can fail. A check that cannot fail
is worse than no check, because it looks like coverage.
`tools/check_guards.py` proves that by breaking the tree one thing
at a time and confirming that the matching check notices.

Usage::

    python tools/check_docs_consistency.py
    python tools/check_docs_consistency.py --only issue-map
    python tools/check_docs_consistency.py --skip live-issues
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import render_concept_figure as figure  # noqa: E402 - the sibling tool sits beside this one.

REPO_ROOT = Path(__file__).resolve().parents[1]

#: The document that pre-registers the tables and the figures. Every number
#: in the manuscript comes from here, so no other document may spend one.
REGISTER_RELPATH = Path("docs") / "RESULTS.md"

#: The stages the pre-registered Figure 1 caption names, paired with the
#: text the figure must show for each of them. The caption is the arbiter:
#: a stage it names has to be visible in the figure.
REQUIRED_STAGES = (
    ("harmonized", "harmonized"),
    ("subtype labels", "Subtype labels"),
    ("deviation scores", "deviation scores"),
    ("subtype-aware", "subtype-aware"),
    ("subtype-agnostic", "subtype-agnostic"),
    ("held-out site", "Leave-one-site-out"),
    ("calibrated", "Calibrated probability"),
)

#: The file name of the tracked concept figure.
FIGURE_FILENAME = "01-concept-schematic.svg"

#: The stages that the figure must show, as a single string.
FIGURE_TEXT = " ".join(
    label.replace("<br/>", " ") for _, label in figure.NODES.values()
)

#: A backticked token that names a path in the repository.
_PATH_TOKEN = re.compile("`([^`\n]+)`")

#: A Markdown link or image target.
_LINK_TARGET = re.compile(r"!?\[[^\]]*\]\(\s*([^)\s]+)")

#: A fenced Mermaid block.
_MERMAID_BLOCK = re.compile("```mermaid\n(.*?)```", re.DOTALL)

#: An italic caption that numbers a table or a figure.
_CAPTION = re.compile(r"^\*(Table|Figure)\s+(\d+)\b(.*)$")

#: A phrase that claims a binary asset could not be committed.
_UNCOMMITTED_ASSET = re.compile(
    r"(?:can|could|may)\s*not\s*be\s*committed", re.IGNORECASE
)

#: The end of a sentence.
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")

#: A fenced code block.
_CODE_BLOCK = re.compile("```\\w*\n(.*?)```", re.DOTALL)


def _read(root: Path, relpath: Path) -> str:
    """Return the text of a tracked Markdown file.

    Args:
        root: The root of the repository.
        relpath: The path of the file, relative to the root.

    Returns:
        The text of the file.
    """
    return (root / relpath).read_text(encoding="utf-8")


def _markdown_files(root: Path) -> list:
    """Return every tracked Markdown file, relative to the repository root.

    Args:
        root: The root of the repository.

    Returns:
        The relative paths of the Markdown files, sorted.
    """
    paths = []
    for path in root.rglob("*.md"):
        if ".git" in path.parts:
            continue
        paths.append(path.relative_to(root))
    return sorted(paths)


def _section(text: str, heading: str) -> str:
    """Return the body of a Markdown section.

    Args:
        text: The text of the document.
        heading: The heading to look for, without its leading hashes.

    Returns:
        The lines of the section, or an empty string when the heading is
        absent.
    """
    lines = text.splitlines()
    collected = []
    inside = False
    for line in lines:
        if line.startswith("#"):
            if inside:
                break
            inside = line.lstrip("#").strip().lower() == heading.lower()
            continue
        if inside:
            collected.append(line)
    return "\n".join(collected)


def _sentences(text: str) -> list:
    """Split a Markdown document into sentences.

    Args:
        text: The text of the document.

    Returns:
        The sentences of the document.
    """
    sentences = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("|"):
            continue
        for sentence in _SENTENCE_END.split(stripped):
            sentence = sentence.strip()
            if sentence:
                sentences.append(sentence)
    return sentences


def _table_rows(text: str) -> list:
    """Parse every Markdown table of a document.

    Args:
        text: The text of the document.

    Returns:
        One list of rows per table. The first row of each table is its
        header.
    """
    tables = []
    current = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("|"):
            cells = [cell.strip() for cell in stripped.strip("|").split("|")]
            current.append(cells)
            continue
        if current:
            tables.append(current)
            current = []
    if current:
        tables.append(current)
    return tables


def _find_table(tables: list, header: list) -> list:
    """Return the rows of the table whose header starts with the given cells.

    The header is matched on a prefix, because a column heading may end in
    a symbol that the check does not need to read.

    Args:
        tables: The parsed tables of a document.
        header: The expected leading header cells.

    Returns:
        The data rows of the matching table, or an empty list when no table
        matches.
    """
    for table in tables:
        if not table:
            continue
        first = [cell.lower() for cell in table[0]]
        wanted = [cell.lower() for cell in header]
        if len(first) >= len(wanted) and first[: len(wanted)] == wanted:
            return table[2:]
    return []


def check_figure_regenerable(root: Path) -> list:
    """Check that the tracked figure is exactly what its renderer produces.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    return figure.figure_problems(root)


def check_pre_registered_stages(root: Path) -> list:
    """Check that the figure shows every stage the pre-registered caption names.

    The caption of Figure 1 in `docs/RESULTS.md` was written before
    the figure, so it is the arbiter: a stage it names has to be visible in
    the drawing.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    register = _read(root, REGISTER_RELPATH)
    captions = [
        line for line in register.splitlines() if line.startswith("*Figure 1")
    ]
    if not captions:
        return [
            "{} has no pre-registered Figure 1 caption, so the figure has no "
            "arbiter".format(REGISTER_RELPATH.as_posix())
        ]
    caption = captions[0]
    for caption_phrase, figure_phrase in REQUIRED_STAGES:
        if caption_phrase.lower() not in caption.lower():
            problems.append(
                "the pre-registered Figure 1 caption no longer names the "
                "stage {!r}, so the figure can no longer be checked against "
                "it".format(caption_phrase)
            )
        if figure_phrase.lower() not in FIGURE_TEXT.lower():
            problems.append(
                "the figure no longer shows the stage {!r} that the "
                "pre-registered caption names".format(figure_phrase)
            )
    return problems


def check_figure_embeddings(root: Path) -> list:
    """Check that every image the documents embed exists in the tree.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    for relpath in _markdown_files(root):
        text = _read(root, relpath)
        for target in re.findall(r"!\[[^\]]*\]\(\s*([^)\s]+)", text):
            if target.startswith(("http://", "https://", "data:")):
                continue
            resolved = (root / relpath).parent / target.split("#", 1)[0]
            if not resolved.exists():
                problems.append(
                    "{}: the embedded image {!r} does not resolve to "
                    "{}".format(
                        relpath.as_posix(), target, resolved.relative_to(root)
                    )
                )
    return problems


def check_asset_provenance(root: Path) -> list:
    """Check that no figure note describes an asset as absent when it is there.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    for relpath in _markdown_files(root):
        parent = (root / relpath).parent
        if parent.name != "figures":
            continue
        assets = sorted(
            path.name
            for path in parent.iterdir()
            if path.suffix.lower() in (".png", ".jpg", ".svg", ".gif", ".webp")
        )
        if not assets:
            continue
        text = _read(root, relpath)
        for sentence in _sentences(text):
            if _UNCOMMITTED_ASSET.search(sentence):
                problems.append(
                    "{}: the note says an asset could not be committed, but "
                    "{} is tracked in the same directory".format(
                        relpath.as_posix(), ", ".join(assets)
                    )
                )
    return problems


def check_internal_links(root: Path) -> list:
    """Check that every internal Markdown link resolves.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    for relpath in _markdown_files(root):
        text = _read(root, relpath)
        for target in _LINK_TARGET.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            resolved = (root / relpath).parent / target
            if not resolved.exists():
                problems.append(
                    "{}: the link target {!r} does not resolve to {}".format(
                        relpath.as_posix(), target, resolved.relative_to(root)
                    )
                )
    return problems


def check_contents_table(root: Path) -> list:
    """Check that the README's contents table matches the tree.

    A row may name a path that does not exist yet, but only when the row
    says that the path is planned.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    readme = _read(root, Path("README.md"))
    section = _section(readme, "What is included")
    rows = [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in section.splitlines()
        if line.strip().startswith("|")
    ]
    if len(rows) < 2:
        return ["README.md has no contents table to check"]
    named = 0
    for cells in rows[2:]:
        paths = _PATH_TOKEN.findall(cells[0])
        if not paths:
            continue
        path = paths[0].strip()
        if path in ("Path", "---") or set(path) <= {"-", ":", " "}:
            continue
        if (root / path).exists():
            named += 1
            continue
        if "planned" in cells[1].lower():
            continue
        problems.append(
            "README.md lists {!r} in its contents table, but that path is "
            "neither in the tree nor marked as planned".format(path)
        )
    if not named:
        problems.append(
            "README.md's contents table names no path that exists, so the "
            "check cannot tell whether the table is stale"
        )
    return problems


def check_no_code_claim(root: Path) -> list:
    """Check that the documents' claim that no code is committed stays true.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    for relpath in ("src", "tests"):
        if (root / relpath).exists():
            problems.append(
                "the documents state that {} is not committed yet, but the "
                "directory exists".format(relpath)
            )
    readme = _read(root, Path("README.md"))
    if "not yet committed" not in readme:
        problems.append(
            "README.md no longer states that the planned code is not yet "
            "committed, so the claim cannot be checked"
        )
    return problems


def check_caption_numbers(root: Path) -> list:
    """Check that no table or figure number is spent twice.

    The numbers belong to the pre-registered register in
    `docs/RESULTS.md`. A second document that captions one of its
    own tables with the same number sends the reader to the wrong table.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    register_numbers = {}
    others = []
    for relpath in _markdown_files(root):
        text = _read(root, relpath)
        for line in text.splitlines():
            match = _CAPTION.match(line.strip())
            if not match:
                continue
            kind, number, caption = match.group(1), match.group(2), match.group(3)
            key = (kind, number)
            if relpath == REGISTER_RELPATH:
                if key in register_numbers:
                    problems.append(
                        "{}: {} {} is captioned twice".format(
                            REGISTER_RELPATH.as_posix(), kind, number
                        )
                    )
                register_numbers[key] = caption.strip()
            else:
                others.append((relpath, kind, number))
    # The register is read first and the other documents are judged against
    # it afterwards: a document that is read first must not be able to
    # spend a number the register owns. A table number belongs to the
    # register alone. A figure number may be repeated, because the same
    # figure is described in several documents; `check_figure_caption` is
    # what keeps those copies saying the same thing.
    for relpath, kind, number in others:
        if kind == "Table" and ("Table", number) in register_numbers:
            problems.append(
                "{}: Table {} is captioned here, but that number belongs to "
                "the pre-registered register in {}".format(
                    relpath.as_posix(), number, REGISTER_RELPATH.as_posix()
                )
            )
    if not register_numbers:
        problems.append(
            "{} has no numbered caption, so the numbering cannot be "
            "checked".format(REGISTER_RELPATH.as_posix())
        )
    return problems


def check_figure_caption(root: Path) -> list:
    """Check that every copy of the Figure 1 caption names the same stages.

    One figure has one caption. A document that repeats the caption in its
    own words may leave out a stage the pre-registered caption names, and a
    reader of that document then sees a figure that promises less than the
    study does.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    captions = []
    for relpath in _markdown_files(root):
        text = _read(root, relpath)
        for line in text.splitlines():
            if line.strip().startswith("*Figure 1"):
                captions.append((relpath, "caption", line.strip()))
        # The alternative text of the embedded figure is a copy of the same
        # caption, and it is the copy a screen reader reads.
        for alt, target in re.findall(r"!\[([^\]]*)\]\(\s*([^)\s]+)", text):
            if target.split("/")[-1] == FIGURE_FILENAME:
                captions.append((relpath, "alternative text", alt))
    if len(captions) < 2:
        return [
            "fewer than two copies of the Figure 1 caption were found, so "
            "the copies cannot be compared"
        ]
    for relpath, kind, caption in captions:
        for phrase, _ in REQUIRED_STAGES:
            if phrase.lower() not in caption.lower():
                problems.append(
                    "{}: the Figure 1 {} does not name the stage {!r} "
                    "that the pre-registered caption names".format(
                        relpath.as_posix(), kind, phrase
                    )
                )
    return problems


def _hamd_example(root: Path):
    """Return the worked example of the extended introduction.

    Args:
        root: The root of the repository.

    Returns:
        The rows of the worked example and the text of the document.
    """
    relpath = Path("docs") / "EXTENDED_INTRODUCTION.md"
    text = _read(root, relpath)
    rows = _find_table(
        _table_rows(text),
        ["Patient", "HAMD before", "HAMD after", "Drop"],
    )
    return rows, text


def check_hamd_example(root: Path) -> list:
    """Recompute the worked example of the outcome definition.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    rows, _ = _hamd_example(root)
    if not rows:
        return [
            "the extended introduction no longer holds the worked example of "
            "the response definition"
        ]
    responders = 0
    for row in rows:
        cells = [cell.strip() for cell in row]
        try:
            before = float(cells[1])
            after = float(cells[2])
            stated = float(cells[3].rstrip("%"))
        except (IndexError, ValueError):
            problems.append(
                "the worked example has a row whose scores cannot be read: "
                "{}".format(row)
            )
            continue
        drop = (before - after) / before * 100
        if abs(stated - drop) > 0.5 + 1e-9:
            problems.append(
                "the worked example states a drop of {} for patient {}, but "
                "the two scores give {:.1f}%".format(cells[3], cells[0], drop)
            )
        label = cells[4].lower() if len(cells) > 4 else ""
        expected = "yes" if drop >= 50 else "no"
        if label != expected:
            problems.append(
                "the worked example marks patient {} as {!r}, but a drop of "
                "{:.1f}% is a {!r}".format(cells[0], label, drop, expected)
            )
        if expected == "yes":
            responders += 1
    if responders * 2 != len(rows):
        problems.append(
            "the worked example has {} responders in {} rows, but the "
            "document says the rows split evenly".format(responders, len(rows))
        )
    return problems


def check_feature_example(root: Path) -> list:
    """Recompute the worked example of the one-line model.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    rows, text = _hamd_example(root)
    values = re.search(
        r"the values were:\s*([A-Z]\s*[0-9]+(?:\.[0-9]+)?"
        r"(?:,\s*[A-Z]\s*[0-9]+(?:\.[0-9]+)?)*)",
        text,
    )
    threshold = re.search(r"exceeds\s+([0-9.]+)", text)
    if not values or not threshold:
        return [
            "the extended introduction no longer states the feature values "
            "and the threshold of the one-line model"
        ]
    features = dict(
        (name, float(value))
        for name, value in re.findall(
            r"([A-Z])\s*([0-9]+(?:\.[0-9]+)?)", values.group(1)
        )
    )
    cut = float(threshold.group(1))
    responders = {}
    for row in rows:
        cells = [cell.strip() for cell in row]
        responders[cells[0]] = cells[4].lower() == "yes"
    if set(features) != set(responders):
        problems.append(
            "the one-line model is scored for {} patients but the worked "
            "example holds {}".format(len(features), len(responders))
        )
        return problems
    wrong = []
    for name, value in sorted(features.items()):
        predicted = value > cut
        if predicted != responders[name]:
            wrong.append(
                "{} ({} -> {})".format(name, value, "yes" if predicted else "no")
            )
    if wrong:
        problems.append(
            "the threshold {} does not classify the worked example "
            "correctly: {}".format(cut, ", ".join(wrong))
        )
    return problems


def check_auroc_example(root: Path) -> list:
    """Recompute the worked example of the AUROC.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    relpath = Path("docs") / "EXTENDED_INTRODUCTION.md"
    text = _read(root, relpath)
    section = _section(
        text,
        "5. Scoring predictions without prerequisites: AUROC and calibration, "
        "computed by hand",
    )
    rows = _find_table(
        _table_rows(section), ["Patient", "Model score", "Truly responded?"]
    )
    if not rows:
        return [
            "the extended introduction no longer holds the worked example of "
            "the AUROC"
        ]
    scores = []
    labels = []
    for row in rows:
        cells = [cell.strip() for cell in row]
        try:
            scores.append(float(cells[1]))
        except (IndexError, ValueError):
            problems.append(
                "the AUROC example has a row whose score cannot be read: "
                "{}".format(row)
            )
            continue
        labels.append(cells[2].lower() == "yes")
    positives = [score for score, label in zip(scores, labels) if label]
    negatives = [score for score, label in zip(scores, labels) if not label]
    total = len(positives) * len(negatives)
    if not total:
        return ["the AUROC example has no responder and non-responder pair"]
    wins = sum(
        1 for positive in positives for negative in negatives if positive > negative
    )
    ties = sum(
        1 for positive in positives for negative in negatives if positive == negative
    )
    auroc = (wins + 0.5 * ties) / total
    stated = re.search(r"(\d+)\s*/\s*(\d+)", section)
    if not stated:
        return [
            "the extended introduction no longer states the AUROC as a "
            "fraction of correctly ordered pairs"
        ]
    if int(stated.group(1)) != wins or int(stated.group(2)) != total:
        problems.append(
            "the document states the AUROC as {}/{}, but the table gives "
            "{}/{}".format(stated.group(1), stated.group(2), wins, total)
        )
    values = re.findall(r"\*\*([01]\.\d+)\*\*", section)
    if not values:
        problems.append(
            "the extended introduction no longer states the AUROC as a "
            "decimal, so the number cannot be checked"
        )
    elif not any(abs(float(value) - auroc) <= 0.005 for value in values):
        problems.append(
            "the document states the AUROC as {}, but the table gives "
            "{:.4f}".format(", ".join(values), auroc)
        )
    return problems


def check_site_arithmetic(root: Path) -> list:
    """Check the arithmetic of the leave-one-site-out example.

    The number of sites of the resource, the number of training sites and the
    number of held-out sites have to agree across two documents: one site
    is held out of the loop at every fold.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    extended = _read(root, Path("docs") / "EXTENDED_INTRODUCTION.md")
    introduction = _read(root, Path("docs") / "INTRODUCTION.md")
    resource = re.search(r"~(\d+)\s+sites", introduction)
    split = re.search(r"Training sites:\s*(\d+)\s+of\s+(\d+)", extended)
    training = re.search(r"\(the (\d+) training sites\)", extended)
    if not resource or not split or not training:
        return [
            "the documents no longer state the number of sites, the number of "
            "training sites and the split between them"
        ]
    held_out = int(split.group(1))
    total = int(split.group(2))
    if held_out != int(training.group(1)):
        problems.append(
            "the extended introduction trains on {} sites in one place and "
            "on {} in another".format(training.group(1), held_out)
        )
    if held_out + 1 != total:
        problems.append(
            "the extended introduction trains on {} of {} sites, but one "
            "site is held out at every fold".format(held_out, total)
        )
    if total != int(resource.group(1)):
        problems.append(
            "the introduction states ~{} sites for the resource, but the "
            "extended introduction runs the loop over {} sites".format(
                resource.group(1), total
            )
        )
    return problems


def check_issue_map(root: Path) -> list:
    """Check that the documents agree with each other about the issue map.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    readme = _read(root, Path("README.md"))
    register = _read(root, REGISTER_RELPATH)
    plan = _section(readme, "Research plan")
    listed = [
        int(number)
        for number in re.findall(r"^\|\s*#(\d+)\s*\|", plan, re.MULTILINE)
    ]
    if not listed:
        return ["README.md's research plan table lists no issue"]
    duplicates = sorted({number for number in listed if listed.count(number) > 1})
    if duplicates:
        problems.append(
            "README.md's research plan lists issue(s) {} more than once".format(
                ", ".join("#" + str(number) for number in duplicates)
            )
        )
    expected = set(range(1, max(listed) + 1))
    missing = sorted(expected - set(listed))
    if missing:
        problems.append(
            "README.md's research plan does not list issue(s) {}".format(
                ", ".join("#" + str(number) for number in missing)
            )
        )
    claims = set()
    for text in (readme, register):
        for match in re.finditer(r"(\d+)\s+open issues?\s*(?:#1[^\s]*)?", text):
            claims.add(int(match.group(1)))
        for match in re.finditer(r"(\d+)\s+open\s*\(#1", text):
            claims.add(int(match.group(1)))
    for count in sorted(claims):
        if count != len(listed):
            problems.append(
                "the documents claim {} open issues, but the research plan "
                "lists {} of them".format(count, len(listed))
            )
    if not claims:
        problems.append(
            "the documents no longer state how many issues are open, so the "
            "claim cannot be checked"
        )
    return problems


def check_validation_command(root: Path) -> list:
    """Check that the documented validation command can run in the tree.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found.
    """
    problems = []
    readme = _read(root, Path("README.md"))
    section = _section(readme, "Use and validation")
    commands = []
    for block in _CODE_BLOCK.findall(section):
        for line in block.splitlines():
            line = line.strip()
            if line:
                commands.append(line)
    if not commands:
        return [
            "README.md's 'Use and validation' section names no command, so "
            "the repository documents no way to check itself"
        ]
    runnable = 0
    for command in commands:
        parts = command.split()
        if len(parts) < 2 or parts[0] != "python":
            continue
        target = parts[1]
        if target.startswith("-"):
            continue
        if (root / target).exists():
            runnable += 1
        else:
            problems.append(
                "README.md documents {!r}, but {} is not in the "
                "repository".format(command, target)
            )
    if not runnable:
        problems.append(
            "README.md's 'Use and validation' section names no command that "
            "runs in the tree today"
        )
    return problems


def check_live_issues(root: Path):
    """Check the documents' issue claims against the live issue tracker.

    The check needs network access and a token. It reports that it could
    not run rather than passing silently.

    Args:
        root: The root of the repository.

    Returns:
        The problems that were found, or `None` when the check could
        not run at all.
    """
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    owner = "hwilner"
    name = "mdd-ssri-response-prediction"
    url = "https://api.github.com/repos/{}/{}".format(owner, name)
    request = urllib.request.Request(
        url + "/issues?state=all&per_page=100",
        headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/vnd.github+json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            issues = json.load(response)
    except (urllib.error.URLError, OSError, ValueError) as error:
        print("note: the live issue check could not run: {}".format(error))
        return None
    numbers = set()
    for issue in issues:
        if "pull_request" in issue:
            continue
        numbers.add(issue["number"])
    readme = _read(root, Path("README.md"))
    plan = _section(readme, "Research plan")
    listed = set(
        int(number)
        for number in re.findall(r"^\|\s*#(\d+)\s*\|", plan, re.MULTILINE)
    )
    problems = []
    missing = sorted(listed - numbers)
    if missing:
        problems.append(
            "the research plan names issue(s) {} that the tracker does not "
            "have".format(", ".join("#" + str(number) for number in missing))
        )
    return problems


CHECKS = (
    ("figure-regenerable", check_figure_regenerable),
    ("pre-registered-stages", check_pre_registered_stages),
    ("figure-embeddings", check_figure_embeddings),
    ("asset-provenance", check_asset_provenance),
    ("internal-links", check_internal_links),
    ("contents-table", check_contents_table),
    ("no-code-claim", check_no_code_claim),
    ("caption-numbers", check_caption_numbers),
    ("figure-caption", check_figure_caption),
    ("hamd-example", check_hamd_example),
    ("feature-example", check_feature_example),
    ("auroc-example", check_auroc_example),
    ("site-arithmetic", check_site_arithmetic),
    ("issue-map", check_issue_map),
    ("validation-command", check_validation_command),
    ("live-issues", check_live_issues),
)


def run_checks(root: Path, names: list = None) -> list:
    """Run the named checks against a tree.

    Args:
        root: The root of the repository to check.
        names: The names of the checks to run. Every check runs when the
            list is omitted.

    Returns:
        One entry per check, holding its name and the problems it found. A
        check that could not run holds `None` instead of a list.
    """
    results = []
    for name, check in CHECKS:
        if names is not None and name not in names:
            continue
        results.append((name, check(root)))
    return results


def main(argv: list) -> int:
    """Run the checks and report the problems.

    Args:
        argv: The command-line arguments, excluding the program name.

    Returns:
        `0` when every check passed, `1` when a check failed, `2` on
        a usage error.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--only",
        action="append",
        default=None,
        help="run only the named check; may be given more than once",
    )
    parser.add_argument(
        "--skip",
        action="append",
        default=None,
        help="do not run the named check; may be given more than once",
    )
    arguments = parser.parse_args(argv)
    names = [name for name, _ in CHECKS]
    if arguments.only:
        unknown = sorted(set(arguments.only) - set(names))
        if unknown:
            print("unknown check(s): {}".format(", ".join(unknown)), file=sys.stderr)
            return 2
        names = list(dict.fromkeys(arguments.only))
    if arguments.skip:
        names = [name for name in names if name not in arguments.skip]

    failures = 0
    skipped = 0
    for name, problems in run_checks(REPO_ROOT, names):
        if problems is None:
            skipped += 1
            print("skipped: {} (it could not run)".format(name))
            continue
        if problems:
            failures += 1
            print("FAIL: {}".format(name))
            for problem in problems:
                print("  - {}".format(problem))
        else:
            print("ok: {}".format(name))
    if failures:
        print(
            "\n{} of {} checks failed".format(failures, len(names)), file=sys.stderr
        )
        return 1
    print("\nall {} checks passed".format(len(names)))
    if skipped:
        print("{} check(s) were skipped".format(skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
