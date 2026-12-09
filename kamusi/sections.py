# Copyright (C) 2024  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Classify the lines of a language entry by section, so that fixes can
declare which kind of line they apply to.
"""

__license__ = "GPL-3.0-or-later"

import re
from dataclasses import dataclass
from itertools import groupby
from typing import Iterator, Optional

from kamusi.translations.parser import TRANS_TOP_RE, TRANS_BOTTOM_RE

HEADING_RE = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$")

# Headings that are not parts of speech (POS)
NON_POS = {
    "etymology",
    "pronunciation",
    "alternative forms",
    "further reading",
    "references",
    "see also",
    "anagrams",
    "usage notes",
    "synonyms",
    "antonyms",
    "derived terms",
    "related terms",
    "descendants",
    "translations",
    "declension",
    "conjugation",
    "inflection",
}


@dataclass(frozen=True)
class Context:
    """
    Define context of a line
    """

    scope: str  # etymology, sense, example, quotation, translation, other
    lang: str
    heading: str  # nearest heading text, e.g. "Noun"
    pos: Optional[str] = None  # current part of speech, if any


def _classify_heading(text):
    """
    Return "etymology", "pos", or "other" for a heading's text.
    """
    name = re.sub(r"\s+\d+$", "", text.strip().lower())  # "Etymology 2"
    if name == "etymology":
        return "etymology"
    if name in NON_POS:
        return "other"
    return "pos"


def _brace_delta(line):
    return line.count("{{") - line.count("}}")


def logical_lines(text, lang) -> Iterator[tuple[str, Context]]:
    """
    Yield (logical_line, context) for every line of text.

    A logical line joins physical lines until {{ and }} balance, so
    multi-line templates reach a fix whole.
    """
    heading, section, pos = "", "other", None
    in_trans = False
    pending, depth = [], 0

    for physical in text.split("\n"):
        if pending:
            pending.append(physical)
            depth += _brace_delta(physical)
            if depth > 0:
                continue
            line, pending, depth = "\n".join(pending), [], 0
        else:
            depth = _brace_delta(physical)
            if depth > 0:
                pending = [physical]
                continue
            line = physical

        match = HEADING_RE.match(line)
        if match:
            heading = match.group(2)
            kind = _classify_heading(heading)
            section = kind if kind != "pos" else "pos"
            if kind == "pos":
                pos = heading
            in_trans = False
            yield line, Context("other", lang, heading, pos)
            continue

        if in_trans:
            if TRANS_BOTTOM_RE.search(line):
                in_trans = False
                scope = "other"
            else:
                scope = "translation"
        elif TRANS_TOP_RE.search(line):
            in_trans = True
            scope = "other"
        else:
            scope = _line_scope(line, section)

        yield line, Context(scope, lang, heading, pos)

    # Unbalanced template at the end
    if pending:
        yield "\n".join(pending), Context("other", lang, heading, pos)


def _line_scope(line, section):
    if section == "etymology":
        return "etymology" if line.strip() else "other"
    if section == "pos":
        if line.startswith("#:"):
            return "example"
        if line.startswith("#*"):
            return "quotation"
        if line.startswith("#") and not line.startswith("##"):
            return "sense"
    return "other"


def fix_scope(text, lang, scopes, line_fix):
    """
    Apply line_fix(line) to every logical line of the given scope.
    """
    if isinstance(scopes, str):
        scopes = {scopes}
    out = []
    for line, context in logical_lines(text, lang):
        out.append(line_fix(line) if context.scope in scopes else line)
    return "\n".join(out)


def fix_blocks(text, lang, scope, block_fix):
    """
    Apply block_fix(block: str) -> str to each run of consecutive
    logical lines of the given scope.

    The block is the logical lines joined, with no trailing newline.
    block_fix may change, drop or add lines, but must return
    the string unchanged when it doesn't recognize it.
    """
    out = []
    pairs = list(logical_lines(text, lang))
    for (in_scope, _heading), group in groupby(
        pairs, key=lambda p: (p[1].scope == scope, p[1].heading)
    ):
        lines = [line for line, _ctx in group]
        if in_scope:
            new = block_fix("\n".join(lines))
            out.extend(new.split("\n"))
        else:
            out.extend(lines)
    return "\n".join(out)
