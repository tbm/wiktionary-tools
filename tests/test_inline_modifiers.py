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


def test_strip_lang():
    assert strip_lang("la:Jonas") == "Jonas"
    assert strip_lang("Jonas") == "Jonas"


def test_rewrite_sees_own_head_and_siblings():
    seen = []

    def rewrite(head, name, sep, siblings):
        seen.append((head, name, sep, tuple(siblings)))

    rewrite_modifiers("a<x:b<y:c>><z:d>", rewrite)
    assert seen == [
        ("a", "x", ":", ("x", "z")),
        ("b", "y", ":", ("y",)),
        ("a", "z", ":", ("x", "z")),
    ]


def test_rewrite_renames_at_depth():
    out = rewrite_modifiers(
        "a<x:b<y:c>>", lambda head, name, sep, siblings: "q" if name == "y" else None
    )
    assert out == "a<x:b<q:c>>"


def test_split_flag_modifier():
    node = split_node("en:Greek<bor>")
    assert node.head == "en:Greek"
    assert [(m.name, m.sep, m.value) for m in node.mods] == [("bor", "", "")]


def test_split_flag_and_valued_modifiers():
    node = split_node("en:camb<unc>")
    assert [(m.name, m.sep, m.value) for m in node.mods] == [
        ("unc", "", ""),
    ]


def test_empty_value_is_not_a_flag():
    node = split_node("Greek<id:>")
    assert [(m.name, m.sep, m.value) for m in node.mods] == [("id", ":", "")]


def test_rewrite_receives_sep_for_valued_and_flag_modifiers():
    seen = []

    def rewrite(head, name, sep, siblings):
        seen.append((name, sep))

    rewrite_modifiers("Greek<bor><id:x><n:>", rewrite)
    assert seen == [("bor", ""), ("id", ":"), ("n", ":")]


def test_rewrite_flag_round_trips():
    """
    A callback that renames nothing must leave flags unchanged
    """
    out = rewrite_modifiers("Greek<bor>", lambda h, n, sep, s: None)
    assert out == "Greek<bor>"


def test_rewrite_empty_value_round_trips():
    out = rewrite_modifiers("Greek<id:>", lambda h, n, sep, s: None)
    assert out == "Greek<id:>"


def test_rewrite_renames_flag_without_adding_colon():
    out = rewrite_modifiers(
        "Greek<bor>", lambda h, n, sep, s: "calque" if n == "bor" else None
    )
    assert out == "Greek<calque>"


def test_rewrite_skips_names_inside_chain():
    seen = []

    def rewrite(head, name, sep, siblings):
        seen.append(name)

    rewrite_modifiers("a<ety:uder<tr:bozuk<t:x>>>", rewrite)
    assert seen == ["ety", "t"]


def test_rewrite_chain_value_is_walked_as_term_again():
    """
    Inside a chain, "la" is a language code (a modifier name), so the
    term it introduces has the head "Jonas".
    """
    seen = []

    def rewrite(head, name, sep, siblings):
        seen.append((head, name))

    rewrite_modifiers("a<ety:uder<la:Jonas<tr:x>>>", rewrite)
    assert seen == [("a", "ety"), ("Jonas", "tr")]


def test_rewrite_non_chain_modifier_value_is_not_a_chain():
    """
    Only CHAIN_MODIFIERS switch to chain mode; "tr" here is offered
    """
    seen = []

    def rewrite(head, name, sep, siblings):
        seen.append(name)

    rewrite_modifiers("a<id:b<tr:c>>", rewrite)
    assert seen == ["id", "tr"]


def test_stray_gt_in_head_is_part_of_head():
    node = split_node("a>b<tr:x>")
    assert node.head == "a>b"
    assert [m.name for m in node.mods] == ["tr"]
