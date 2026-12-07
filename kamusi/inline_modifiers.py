# Copyright (C) 2024  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Parsing of (nested) inline modifier syntax.

A node is a head followed by modifiers, written <name:value>.
A modifier's value can itself be a node.
"""

__license__ = "GPL-3.0-or-later"

import re
from typing import NamedTuple

CHAIN_MODIFIERS = {"ety"}


class UnbalancedError(ValueError):
    """Raised when "<" and ">" do not pair up."""


class InlineModifier(NamedTuple):
    """
    Class for inline modifier
    """

    name: str
    sep: str  # # ":" if the modifier has a value, "" for flags like <bor>
    value: str
    start: int  # index of "<"
    end: int  # index of the matching ">"


class InlineNode(NamedTuple):
    """
    Class for inline modifier node
    """

    head: str
    mods: list


def split_node(s):
    """
    Split "head<mod:value><mod:value>" into an InlineNode.

    Nested brackets stay inside the value.  Raises UnbalancedError.
    """
    i = s.find("<")
    if i == -1:
        return InlineNode(s, [])
    mods, depth, start = [], 0, None
    for j in range(i, len(s)):
        c = s[j]
        if c == "<":
            if depth == 0:
                start = j
            depth += 1
        elif c == ">":
            depth -= 1
            if depth < 0:
                raise UnbalancedError(s)
            if depth == 0:
                name, sep, value = s[start + 1 : j].partition(":")
                mods.append(InlineModifier(name, sep, value, start, j))
    if depth != 0:
        raise UnbalancedError(s)
    return InlineNode(s[:i], mods)


def strip_lang(head):
    """
    Drop a leading language prefix: "la:Jonas" -> "Jonas".
    """
    return re.sub(r"^[\w-]+:", "", head)


def rewrite_modifiers(s, rewrite, in_chain=False):
    """
    Rename modifiers at every nesting level.

    rewrite(head, name, sep, sibling_names) is called for each modifier
    with the head of the node it belongs to and the names of all modifiers
    on that node.  It returns the new name, or None to keep the old one.
    Raises UnbalancedError; the input is never partly rewritten.
    """
    node = split_node(s)
    if not node.mods:
        return s

    names = [m.name for m in node.mods]
    out, cursor = [], 0
    for mod in node.mods:
        out.append(s[cursor : mod.start])
        new_name = mod.name
        if not in_chain:  # in a chain, modifier names are language codes
            new_name = rewrite(node.head, mod.name, mod.sep, names) or mod.name
        value = mod.value
        if "<" in value:
            value = rewrite_modifiers(
                value,
                rewrite,
                in_chain=(not in_chain and mod.name in CHAIN_MODIFIERS),
            )
        out.append(f"<{new_name}{mod.sep}{value}>")
        cursor = mod.end + 1
    out.append(s[cursor:])
    return "".join(out)
