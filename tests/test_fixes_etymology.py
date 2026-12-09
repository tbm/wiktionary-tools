# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tests for kamusi.fixes.etymology functions
"""

import pytest

from kamusi.fixes.etymology import (
    fix_ety_remove_from,
    fix_ety_duplicate_from,
    fix_ety_double_period,
)


# ----------------------------------------------------------------
# fix_ety_remove_from()
# ----------------------------------------------------------------
class TestFixEtyRemoveFrom:
    @pytest.mark.parametrize(
        "before, after",
        [
            ("From {{bor+|ast|la|violentus}}.", "{{bor+|ast|la|violentus}}."),
            ("From {{inh+|en|ang|ysel,ysle}}.", "{{inh+|en|ang|ysel,ysle}}."),
        ],
    )
    def test_fix_ety_remove_from(self, before, after):
        """
        Test fix_ety_remove_from()
        """
        assert fix_ety_remove_from(before) == after


# ----------------------------------------------------------------
# fix_ety_duplicate_from()
# ----------------------------------------------------------------
class TestFixEtyRemoveFrom:
    @pytest.mark.parametrize(
        "before, after",
        [
            ("From\nFrom {{af|id|...}}.", "From {{af|id|...}}."),
            ("From\nfrom {{af|id|...}}.", "From {{af|id|...}}."),
            (
                "From {{af|id|...}}, from\nFrom {{compound|id|...}}.",
                "From {{af|id|...}}, from {{compound|id|...}}.",
            ),
            (
                "From {{af|id|...}}, from\nfrom {{compound|id|...}}.",
                "From {{af|id|...}}, from {{compound|id|...}}.",
            ),
        ],
    )
    def test_fix_ety_duplicate_from(self, before, after):
        """
        Test fix_ety_duplicate_from()
        """
        assert fix_ety_duplicate_from(before) == after


# fix_ety_double_period()
# ----------------------------------------------------------------
class TestEtyDoublePeriod:
    def test_fix_ety_double_period(self):
        """
        Test fix_ety_double_period()
        """
        before = "From {{af|sw|...}}.. Cognate with {{cog|foo|bar}}."
        after = "From {{af|sw|...}}. Cognate with {{cog|foo|bar}}."
        assert fix_ety_double_period(before) == after

    def test_ellipsis(self):
        """
        Test fix_ety_double_period()
        """
        before = "From unknown..."
        assert fix_ety_double_period(before) == before

    def test_dont_touch_template(self):
        """
        Test fix_ety_double_period()
        """
        before = "From {{af|sw|..}}."
        after = "From {{af|sw|..}}."
        assert fix_ety_double_period(before) == after
