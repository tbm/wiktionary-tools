# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tests for kamusi.fixes.translations functions
"""

import pytest

from kamusi.fixes.translations import (
    fix_trans_line_syntax,
    fix_trans_line_cosmetic,
    fix_trans_line_spacing,
    fix_trans_non_standard_symbols,
)


# ----------------------------------------------------------------
# fix_trans_line_syntax()
# ----------------------------------------------------------------
class TestFixTransLineSyntax:
    @pytest.mark.parametrize(
        "before, after",
        [
            # Fix level indicator
            ("** Swahili: {{t|sw|mti}}", "*: Swahili: {{t|sw|mti}}"),
            ("*** Swahili: {{t|sw|mti}}", "*:: Swahili: {{t|sw|mti}}"),
            ("**Swahili: {{t|sw|mti}}", "*: Swahili: {{t|sw|mti}}"),
        ],
    )
    def test_fix_trans_line_syntax(self, before, after):
        """
        Test fix_trans_line_syntax()
        """
        assert fix_trans_line_syntax(before) == after


# ----------------------------------------------------------------
# fix_trans_line_cosmetic()
# ----------------------------------------------------------------
class TestFixTransLineCosmetic:
    @pytest.mark.parametrize(
        "before, after",
        [
            # Remove trailing comma
            ("* Swahili: {{t|sw|mti}},", "* Swahili: {{t|sw|mti}}"),
            ("* Swahili: {{t|sw|mti}} ,", "* Swahili: {{t|sw|mti}}"),
            ("* Swahili: {{t|sw|mti}} , ", "* Swahili: {{t|sw|mti}}"),
        ],
    )
    def test_fix_trans_line_cosmetic(self, before, after):
        """
        Test fix_trans_line_cosmetic()
        """
        assert fix_trans_line_cosmetic(before) == after


# ----------------------------------------------------------------
# fix_trans_line_spacing()
# ----------------------------------------------------------------
class TestFixTransLineAddSpacing:
    @pytest.mark.parametrize(
        "before, after",
        [
            (
                "* French: {{t+|fr|sagacité|f}},{{t+|fr|acuité|f}}",
                "* French: {{t+|fr|sagacité|f}}, {{t+|fr|acuité|f}}",
            ),
            ("* a: {{t|sw|foo}} , {{t|sw|bar}}", "* a: {{t|sw|foo}}, {{t|sw|bar}}"),
            ("* a: {{t|sw|foo}} ,{{t|sw|bar}}", "* a: {{t|sw|foo}}, {{t|sw|bar}}"),
            ("* a: {{t|sw|foo}}  , {{t|sw|bar}}", "* a: {{t|sw|foo}}, {{t|sw|bar}}"),
            ("* a: {{t|sw|foo}}  {{q|bar}}", "* a: {{t|sw|foo}} {{q|bar}}"),
            ("* French : {{t+|fr|sagacité|f}}", "* French: {{t+|fr|sagacité|f}}"),
            ("*French : {{t+|fr|sagacité|f}}", "* French: {{t+|fr|sagacité|f}}"),
            ("*:Tunisian Arabic: {{t|aeb|foo}}", "*: Tunisian Arabic: {{t|aeb|foo}}"),
            ("*::Foo: {{t|foo|bar}}", "*:: Foo: {{t|foo|bar}}"),
        ],
    )
    def test_fix_trans_line_spacing(self, before, after):
        """
        Test fix_trans_line_spacing()
        """
        assert fix_trans_line_spacing(before) == after


# ----------------------------------------------------------------
# fix_trans_non_standard_symbols()
# ----------------------------------------------------------------
class TestFixNonStandardSymbols:
    @pytest.mark.parametrize(
        "before, after",
        [
            ("* Swahili： {{t|sw|mti}}", "* Swahili: {{t|sw|mti}}"),
            ("* a: {{t|sw|foo}}， {{t|sw|bar}}", "* a: {{t|sw|foo}}, {{t|sw|bar}}"),
            ("* a: {{t|sw|foo}}、 {{t|sw|bar}}", "* a: {{t|sw|foo}}, {{t|sw|bar}}"),
        ],
    )
    def test_fix_trans_non_standard_symbols(self, before, after):
        """
        Test fix_trans_non_standard_symbols()
        """
        assert fix_trans_non_standard_symbols(before) == after
