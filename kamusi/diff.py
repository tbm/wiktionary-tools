# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Show colour diff
"""

__license__ = "GPL-3.0-or-later"

import difflib
from itertools import zip_longest
import re

RED, GREEN, CYAN, RESET = "\033[1;31m", "\033[1;32m", "\033[36m", "\033[0m"
RED_HL, GREEN_HL = "\033[1;37;41m", "\033[1;30;42m"

# wikitext-aware tokens: markup pieces, whitespace, words (unicode), other punctuation
TOKEN_RE = re.compile(r"\s+|\[\[|\]\]|\{\{|\}\}|==+|'{2,5}|\w+|[^\w\s]")


def tokens(s):
    """
    Split a line of wikitext into diffable tokens.

    Markup delimiters ([[ ]] {{ }} == and runs of quotes), whitespace runs,
    Unicode words and single punctuation characters each become one token,
    so a change inside a template highlights only the changed parameter.
    """
    return TOKEN_RE.findall(s)


def word_diff(old, new):
    """
    Return a (removed, added) pair of ANSI-coloured lines for two similar
    lines.

    Tokens that differ are shown with the highlight colours (RED_HL/GREEN_HL);
    unchanged tokens keep the plain line colour.  The leading '-' / '+' marker
    is included in the returned strings.
    """
    old_tokens, new_tokens = tokens(old), tokens(new)
    matcher = difflib.SequenceMatcher(None, old_tokens, new_tokens, autojunk=False)
    old_parts, new_parts = [], []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        old_span = "".join(old_tokens[i1:i2])
        new_span = "".join(new_tokens[j1:j2])
        if tag == "equal":
            old_parts.append(old_span)
            new_parts.append(new_span)
            continue
        if old_span:
            old_parts.append(f"{RESET}{RED_HL}{old_span}{RESET}{RED}")
        if new_span:
            new_parts.append(f"{RESET}{GREEN_HL}{new_span}{RESET}{GREEN}")
    return (
        f"{RED}-{''.join(old_parts)}{RESET}",
        f"{GREEN}+{''.join(new_parts)}{RESET}",
    )


def similar(a, b, threshold=0.5):
    """
    Return True if two strings have a similarity ratio >= threshold.

    Used to decide whether two lines in a changed block are worth a
    word-level diff or should just be shown as a plain removal and addition.
    """
    return difflib.SequenceMatcher(None, a, b).ratio() >= threshold


def format_replace(old_block, new_block):
    """
    Format a replaced block of lines as coloured removed/added lines.

    Lines at the same position are word-diffed if they are similar enough;
    otherwise they are shown as a plain removal and addition. All removed
    lines come first, followed by all added lines.
    """
    removed, added = [], []
    for old_line, new_line in zip_longest(old_block, new_block):
        if (
            old_line is not None
            and new_line is not None
            and similar(old_line, new_line)
        ):
            removed_line, added_line = word_diff(old_line, new_line)
            removed.append(removed_line)
            added.append(added_line)
            continue
        if old_line is not None:
            removed.append(f"{RED}-{old_line}{RESET}")
        if new_line is not None:
            added.append(f"{GREEN}+{new_line}{RESET}")
    return removed + added


def format_hunk(group, old_lines, new_lines):
    """
    Format one group of opcodes (a hunk with context) as a list of lines.
    """
    out = [f"{CYAN}@@ -{group[0][1] + 1} +{group[0][3] + 1} @@{RESET}"]
    for tag, i1, i2, j1, j2 in group:
        if tag == "equal":
            out += [f" {line}" for line in old_lines[i1:i2]]
        elif tag == "delete":
            out += [f"{RED}-{line}{RESET}" for line in old_lines[i1:i2]]
        elif tag == "insert":
            out += [f"{GREEN}+{line}{RESET}" for line in new_lines[j1:j2]]
        else:
            out += format_replace(old_lines[i1:i2], new_lines[j1:j2])
    return out


def colour_diff(old_text, new_text, context=3):
    """
    Build a coloured unified-style diff of two texts for terminal display.

    Changed hunks are shown with `context` lines around them. Within a
    replaced block, lines that are similar enough are paired and
    word-diffed; the rest appear as plain removed/added lines.
    Returns a single string containing ANSI escape codes.
    """
    old_lines, new_lines = old_text.splitlines(), new_text.splitlines()
    matcher = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False)
    out = []
    for group in matcher.get_grouped_opcodes(context):
        out += format_hunk(group, old_lines, new_lines)
    return "\n".join(out)
