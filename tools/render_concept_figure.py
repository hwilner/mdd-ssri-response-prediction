#!/usr/bin/env python3
"""Render the concept figure of the MDD SSRI response prediction paper.

The figure has a single source of truth: the node and edge table below.
Both the SVG drawing that the documents embed and the canonical Mermaid
source are derived from that table, so the picture and the editable
Mermaid cannot drift apart. The renderer uses only the standard library
and emits a deterministic byte stream, which is what makes the `--check`
mode meaningful: the tracked figure must be byte-identical to a fresh
rendering.

The stages of the pipeline are the ones the pre-registered Figure 1
caption in `docs/RESULTS.md` names. That caption is the arbiter:
`tools/check_docs_consistency.py` verifies that every stage it names
appears in the rendered figure.

Usage::

    python tools/render_concept_figure.py            # write the tracked figure
    python tools/render_concept_figure.py --check    # verify the tracked figure
"""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ElementTree
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

#: The repository-relative path of the tracked figure.
FIGURE_RELPATH = Path("docs") / "figures" / "01-concept-schematic.svg"

#: The node table. Every entry is a node identifier, its shape and its
#: label. The label uses the `<br/>` separator that Mermaid understands, so
#: the same string serves the drawing and the Mermaid source. The shapes are
#: `input` and `model` (drawn as boxes), `decision` (drawn as a hexagon and
#: written with braces in Mermaid) and `output` (drawn as a box).
NODES = {
    "A": ("input", "Pre-treatment resting-state fMRI<br/>harmonized (Paper 1)"),
    "B": ("input", "Subtype labels + deviation scores<br/>(Paper 2)"),
    "C": ("model", "Prediction models<br/>subtype-aware vs subtype-agnostic"),
    "V": ("decision", "Leave-one-site-out<br/>evaluation"),
    "R": ("output", "Calibrated probability of<br/>SSRI response"),
}

#: The edge table, in the order the canonical Mermaid source lists them.
EDGES = (
    ("A", "C"),
    ("B", "C"),
    ("C", "V"),
    ("V", "R"),
)

#: The columns of the drawing, from left to right. A column may hold more
#: than one node; the nodes of a column are stacked and the column is
#: centred against the tallest column.
COLUMNS = (("A", "B"), ("C",), ("V",), ("R",))

#: The documents that embed the canonical Mermaid source. The figure and
#: the Mermaid must describe the same pipeline, so both are compared with
#: the table above rather than with each other.
MERMAID_EMBEDDER_RELPATHS = (
    Path("docs") / "figures" / "concept_figure.md",
    Path("docs") / "EXTENDED_INTRODUCTION.md",
)

FONT_SIZE = 14
LINE_HEIGHT = 21
CHAR_WIDTH_RATIO = 0.62  # A conservative width of one character per font size.
PAD_X = 16
PAD_Y = 18
COLUMN_GAP = 74
VERTICAL_GAP = 30
MARGIN = 28
HEX_INSET = 0.18  # The horizontal inset of the flat sides of a hexagon.

TEXT_COLOR = "#1f2933"
EDGE_COLOR = "#4b5563"
NODE_FILL = {
    "input": "#eef2f7",
    "model": "#e7eef7",
    "decision": "#f7f0e3",
    "output": "#eaf3ec",
}
NODE_STROKE = {
    "input": "#94a3b8",
    "model": "#7c9bc4",
    "decision": "#c2a76a",
    "output": "#7fae90",
}


def _lines(label):
    """Split a node label into its rendered lines.

    Args:
        label: The label of the node, with `<br/>` line separators.

    Returns:
        The lines of the label, without the separators.
    """
    return tuple(label.replace("<br/>", "\n").split("\n"))


def _text_width(lines):
    """Return the rendered width of the widest line of a label.

    Args:
        lines: The lines of the label.

    Returns:
        The width in user units.
    """
    return max(len(line) for line in lines) * FONT_SIZE * CHAR_WIDTH_RATIO


def _node_size(node_id):
    """Return the width and the height of a node.

    Args:
        node_id: The identifier of the node.

    Returns:
        The width and the height in user units.
    """
    lines = _lines(NODES[node_id][1])
    return _text_width(lines) + 2 * PAD_X, len(lines) * LINE_HEIGHT + 2 * PAD_Y


def _layout():
    """Compute the position of every node.

    Returns:
        A mapping from node identifier to its geometry. Every mapping holds
        the keys `x`, `y`, `w` and `h`.
    """
    column_widths = []
    for column in COLUMNS:
        column_widths.append(max(_node_size(node_id)[0] for node_id in column))
    column_heights = []
    for column in COLUMNS:
        heights = [_node_size(node_id)[1] for node_id in column]
        total = sum(heights) + VERTICAL_GAP * (len(column) - 1)
        column_heights.append(total)

    canvas_width = sum(column_widths) + COLUMN_GAP * (len(COLUMNS) - 1) + 2 * MARGIN
    canvas_height = max(column_heights) + 2 * MARGIN

    layout = {}
    x = MARGIN
    for index, column in enumerate(COLUMNS):
        column_width = column_widths[index]
        heights = [_node_size(node_id)[1] for node_id in column]
        total = sum(heights) + VERTICAL_GAP * (len(column) - 1)
        y = MARGIN + (canvas_height - 2 * MARGIN - total) / 2
        for node_id in column:
            width, height = _node_size(node_id)
            layout[node_id] = {
                "x": x + (column_width - width) / 2,
                "y": y,
                "w": width,
                "h": height,
            }
            y += height + VERTICAL_GAP
        x += column_width + COLUMN_GAP
    return layout


def _port_positions(layout):
    """Return the vertical position of every edge endpoint on a node.

    The edges that meet a node share its side, so their endpoints are
    spread evenly over it. A node with one incoming edge and one outgoing
    edge uses the middle of each side.

    Args:
        layout: The geometry of the nodes.

    Returns:
        A mapping from an edge endpoint to its vertical offset within the
        node it attaches to.
    """
    incoming = {node_id: [] for node_id in NODES}
    outgoing = {node_id: [] for node_id in NODES}
    for source, target in EDGES:
        outgoing[source].append(target)
        incoming[target].append(source)

    positions = {}
    for node_id in NODES:
        for side, neighbours in (("in", incoming[node_id]), ("out", outgoing[node_id])):
            count = len(neighbours)
            for index, neighbour in enumerate(neighbours):
                fraction = (index + 1) / (count + 1)
                key = (neighbour, node_id) if side == "in" else (node_id, neighbour)
                positions[key] = fraction
    return positions


def _escape(text):
    """Escape the characters that are special in XML text.

    Args:
        text: The text to escape.

    Returns:
        The escaped text.
    """
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _mermaid_node(node_id):
    """Return the Mermaid fragment that defines a node.

    Args:
        node_id: The identifier of the node.

    Returns:
        The Mermaid fragment, with the shape that matches the drawing.
    """
    shape, label = NODES[node_id]
    if shape == "decision":
        return '{}{{"{}"}}'.format(node_id, label)
    return '{}["{}"]'.format(node_id, label)


def canonical_mermaid():
    """Return the canonical Mermaid source of the concept figure.

    A node is labelled on its first appearance and referred to by its
    identifier afterwards, which is how the diagram was already written in
    the documents.

    Returns:
        The Mermaid block, without the surrounding fence.
    """
    defined = set()
    lines = ["flowchart LR"]
    for source, target in EDGES:
        left = _mermaid_node(source) if source not in defined else source
        right = _mermaid_node(target) if target not in defined else target
        defined.add(source)
        defined.add(target)
        lines.append("    {} --> {}".format(left, right))
    return "\n".join(lines)


def _node_shape(node_id, box):
    """Return the SVG element that draws a node.

    Args:
        node_id: The identifier of the node.
        box: The geometry of the node.

    Returns:
        The SVG element.
    """
    shape = NODES[node_id][0]
    fill = NODE_FILL[shape]
    stroke = NODE_STROKE[shape]
    if shape == "decision":
        inset = box["w"] * HEX_INSET
        middle = box["y"] + box["h"] / 2
        points = " ".join(
            [
                '{},{}'.format(box["x"], middle),
                '{},{}'.format(box["x"] + inset, box["y"]),
                '{},{}'.format(box["x"] + box["w"] - inset, box["y"]),
                '{},{}'.format(box["x"] + box["w"], middle),
                '{},{}'.format(box["x"] + box["w"] - inset, box["y"] + box["h"]),
                '{},{}'.format(box["x"] + inset, box["y"] + box["h"]),
            ]
        )
        return (
            '  <polygon points="{}" fill="{}" stroke="{}" stroke-width="1.6" />'.format(
                points, fill, stroke
            )
        )
    return (
        '  <rect x="{:.2f}" y="{:.2f}" width="{:.2f}" height="{:.2f}" rx="10" '
        'ry="10" fill="{}" stroke="{}" stroke-width="1.6" />'.format(
            box["x"], box["y"], box["w"], box["h"], fill, stroke
        )
    )


def _node_text(node_id, box):
    """Return the SVG element that writes the label of a node.

    Args:
        node_id: The identifier of the node.
        box: The geometry of the node.

    Returns:
        The SVG element.
    """
    lines = _lines(NODES[node_id][1])
    first = (
        box["y"]
        + box["h"] / 2
        - (len(lines) - 1) * LINE_HEIGHT / 2
        + FONT_SIZE * 0.36
    )
    spans = []
    for index, line in enumerate(lines):
        # Every span carries an absolute position: a relative `dy` offset
        # is not honoured by every SVG renderer, and a label that lands
        # outside its box is worse than no label.
        spans.append(
            '    <tspan x="{:.2f}" y="{:.2f}">{}</tspan>'.format(
                box["x"] + box["w"] / 2, first + index * LINE_HEIGHT, _escape(line)
            )
        )
    body = "\n".join(spans)
    return (
        '  <text text-anchor="middle" font-family="Helvetica, Arial, sans-serif" '
        'font-size="{}" fill="{}">\n{}\n  </text>'.format(FONT_SIZE, TEXT_COLOR, body)
    )


def _edge_path(source, target, layout, ports):
    """Return the SVG path that draws an edge.

    The edge leaves the source on its right side, runs to the middle of
    the gap between the two nodes, turns towards the target and enters the
    target on its left side.

    Args:
        source: The identifier of the source node.
        target: The identifier of the target node.
        layout: The geometry of the nodes.
        ports: The vertical position of every edge endpoint.

    Returns:
        The SVG path.
    """
    source_box = layout[source]
    target_box = layout[target]
    start_x = source_box["x"] + source_box["w"]
    start_y = source_box["y"] + ports[(source, target)] * source_box["h"]
    end_x = target_box["x"]
    end_y = target_box["y"] + ports[(source, target)] * target_box["h"]
    middle_x = (start_x + end_x) / 2
    return (
        '  <path d="M {:.2f},{:.2f} H {:.2f} V {:.2f} H {:.2f}" fill="none" '
        'stroke="{}" stroke-width="1.6" marker-end="url(#arrow)" />'.format(
            start_x, start_y, middle_x, end_y, end_x, EDGE_COLOR
        )
    )


def render_svg():
    """Render the concept figure as an SVG document.

    Returns:
        The SVG document, as text.
    """
    layout = _layout()
    ports = _port_positions(layout)
    column_widths = []
    for column in COLUMNS:
        column_widths.append(max(_node_size(node_id)[0] for node_id in column))
    column_heights = []
    for column in COLUMNS:
        heights = [_node_size(node_id)[1] for node_id in column]
        column_heights.append(sum(heights) + VERTICAL_GAP * (len(column) - 1))
    width = sum(column_widths) + COLUMN_GAP * (len(COLUMNS) - 1) + 2 * MARGIN
    height = max(column_heights) + 2 * MARGIN

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<!--",
        "  Generated by tools/render_concept_figure.py. Do not edit by hand:",
        "  run `python tools/render_concept_figure.py` instead. The tracked file",
        "  must stay byte-identical to a fresh rendering, which is what the",
        "  check mode of the renderer verifies.",
        "-->",
        (
            '<svg xmlns="http://www.w3.org/2000/svg" width="{:.2f}" '
            'height="{:.2f}" viewBox="0 0 {:.2f} {:.2f}" '
            'role="img" aria-labelledby="figure-title figure-description">'.format(
                width, height, width, height
            )
        ),
        '  <title id="figure-title">Concept schematic of the MDD SSRI response '
        "prediction pipeline</title>",
        '  <desc id="figure-description">Pre-treatment resting-state fMRI '
        "harmonized in Paper 1 and the subtype labels and normative-deviation "
        "scores of Paper 2 feed subtype-aware and subtype-agnostic prediction "
        "models, which are judged by leave-one-site-out evaluation and yield "
        "a calibrated probability of SSRI response.</desc>",
        "  <defs>",
        '    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">',
        '      <path d="M 0 0 L 10 5 L 0 10 z" fill="{}" />'.format(EDGE_COLOR),
        "    </marker>",
        "  </defs>",
    ]
    for source, target in EDGES:
        parts.append(_edge_path(source, target, layout, ports))
    for node_id in NODES:
        parts.append(_node_shape(node_id, layout[node_id]))
    for node_id in NODES:
        parts.append(_node_text(node_id, layout[node_id]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def figure_problems(root=None):
    """Report every way the tracked figure can disagree with its source.

    Args:
        root: The root of the repository to check. The repository this
            module lives in is used when it is omitted.

    Returns:
        The problems that were found.
    """
    base = Path(root) if root is not None else REPO_ROOT
    problems = []
    tracked = base / FIGURE_RELPATH
    if not tracked.exists():
        return ["{} is not tracked in the repository".format(FIGURE_RELPATH.as_posix())]
    expected = render_svg()
    actual = tracked.read_text(encoding="utf-8")
    if actual != expected:
        problems.append(
            "{} does not match a fresh rendering of "
            "tools/render_concept_figure.py; the tracked figure has drifted".format(
                FIGURE_RELPATH.as_posix()
            )
        )
    try:
        ElementTree.fromstring(actual)
    except ElementTree.ParseError as error:
        problems.append(
            "{} is not well-formed XML: {}".format(FIGURE_RELPATH.as_posix(), error)
        )
    for relpath in MERMAID_EMBEDDER_RELPATHS:
        path = base / relpath
        if not path.exists():
            problems.append("{} is not tracked in the repository".format(relpath.as_posix()))
            continue
        text = path.read_text(encoding="utf-8")
        if canonical_mermaid() not in text:
            problems.append(
                "{} does not carry the canonical Mermaid source of the "
                "concept figure".format(relpath.as_posix())
            )
    return problems


def check(root=None):
    """Verify the tracked figure against its source.

    Args:
        root: The root of the repository to check. The repository this
            module lives in is used when it is omitted.

    Returns:
        ``0`` when the figure is consistent, ``1`` otherwise.
    """
    problems = figure_problems(root)
    for problem in problems:
        print("FAIL: {}".format(problem))
    if problems:
        return 1
    print("ok: the tracked figure matches a fresh rendering of its source")
    return 0


def main(argv):
    """Render the figure or verify the tracked copy.

    Args:
        argv: The command-line arguments, excluding the program name.

    Returns:
        ``0`` on success, ``1`` when the check fails, ``2`` on a usage
        error.
    """
    if argv == ["--check"]:
        return check()
    if argv:
        print("usage: render_concept_figure.py [--check]", file=sys.stderr)
        return 2
    target = REPO_ROOT / FIGURE_RELPATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render_svg(), encoding="utf-8")
    print("wrote {}".format(FIGURE_RELPATH.as_posix()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
