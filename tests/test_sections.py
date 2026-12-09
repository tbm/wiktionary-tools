# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Test kamusi.sections functions
"""

from kamusi.sections import logical_lines, fix_scope, fix_blocks

ENTRY = """\
===Etymology 1===
{{af|sw|m-|pika|-aji}}

====Noun====
{{sw-noun}}

# [[cook]]
#: {{ux|sw|x}}
#* quote

=====Translations=====
{{trans-top|cook}}
* English: {{t|en|cook}}
{{trans-bottom}}

===Etymology 2===
From {{ety|sw|x}}.
{{col|sw
|a
|b
}}
"""


class TestLogicalLines:

    def scopes(self, text):
        return [(line, context.scope) for line, context in logical_lines(text, "sw")]

    def test_round_trip(self):
        assert "\n".join(l for l, _ in logical_lines(ENTRY, "sw")) == ENTRY

    def test_scopes(self):
        got = dict(self.scopes(ENTRY))
        assert got["{{af|sw|m-|pika|-aji}}"] == "etymology"
        assert got["{{sw-noun}}"] == "other"
        assert got["# [[cook]]"] == "sense"
        assert got["#: {{ux|sw|x}}"] == "example"
        assert got["#* quote"] == "quotation"
        assert got["* English: {{t|en|cook}}"] == "translation"
        assert got["{{trans-top|cook}}"] == "other"
        assert got["From {{ety|sw|x}}."] == "etymology"

    def test_multiline_template_is_one_line(self):
        lines = [l for l, _ in logical_lines(ENTRY, "sw")]
        assert "{{col|sw\n|a\n|b\n}}" in lines

    def test_pos_context(self):
        context = dict(logical_lines(ENTRY, "sw"))
        assert context["# [[cook]]"].pos == "Noun"


class TestFixScope:

    def test_fix_scope_identity_roundtrips(self):
        text = "===Etymology===\nFrom x\n\n===Noun===\n# s\n"
        assert fix_scope(text, "sw", "etymology", lambda line: line) == text

    def test_fix_scope_only_touches_scope(self):
        text = "===Etymology===\nFrom x\n\n===Noun===\n# From x\n"
        out = fix_scope(text, "sw", "etymology", lambda line: line.upper())
        assert out == "===Etymology===\nFROM X\n\n===Noun===\n# From x\n"

    def test_fix_scope_multiple_scopes(self):
        text = "===Etymology===\nFrom x\n\n===Noun===\n# From x\n"
        out = fix_scope(text, "sw", {"etymology", "sense"}, lambda line: line.upper())
        assert out == "===Etymology===\nFROM X\n\n===Noun===\n# FROM X\n"


class TestFixBlocks:

    def test_fix_blocks_identity_roundtrips(self):
        text = "===Etymology===\nFrom x\n\n===Noun===\n# s\n"
        assert fix_blocks(text, "sw", "etymology", lambda b: b) == text
