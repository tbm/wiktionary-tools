# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tests for kamusi.fixes.inline_modifiers
"""

import pytest

from kamusi.inline_modifiers import (
    InlineNode,
    UnbalancedError,
    MissingColonError,
    rewrite_modifiers,
    split_node,
    strip_lang,
)


def test_split_plain():
    assert split_node("Grub") == InlineNode("Grub", [])


def test_split_nested_keeps_inner_brackets_in_value():
    node = split_node("la:Jonas<ety:uder<grc:Ἰωνᾶς<tr:Ionas>>><id:x>")
    assert node.head == "la:Jonas"
    assert [(m.name, m.value) for m in node.mods] == [
        ("ety", "uder<grc:Ἰωνᾶς<tr:Ionas>>"),
        ("id", "x"),
    ]


@pytest.mark.parametrize("s", ["a<b:c", "a<b:c>>"])
def test_unbalanced(s):
    with pytest.raises(UnbalancedError):
        split_node(s)


def test_missing_colon_raises():
    with pytest.raises(MissingColonError):
        split_node("a<foo>")


def test_strip_lang():
    assert strip_lang("la:Jonas") == "Jonas"
    assert strip_lang("Jonas") == "Jonas"


def test_rewrite_sees_own_head_and_siblings():
    seen = []

    def rewrite(head, name, siblings):
        seen.append((head, name, tuple(siblings)))

    rewrite_modifiers("a<x:b<y:c>><z:d>", rewrite)
    assert seen == [
        ("a", "x", ("x", "z")),
        ("b", "y", ("y",)),
        ("a", "z", ("x", "z")),
    ]


def test_rewrite_renames_at_depth():
    out = rewrite_modifiers("a<x:b<y:c>>", lambda h, n, s: "q" if n == "y" else None)
    assert out == "a<x:b<q:c>>"
