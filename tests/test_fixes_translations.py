# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tests for kamusi.fixes.translations functions
"""

import pytest

from kamusi.fixes.translations import fix_trans_line_spacing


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
            ("* French : {{t+|fr|sagacité|f}}", "* French: {{t+|fr|sagacité|f}}"),
            ("*French : {{t+|fr|sagacité|f}}", "* French: {{t+|fr|sagacité|f}}"),
        ],
    )
    def test_fix_trans_line_spacing(self, before, after):
        """
        Test fix_trans_line_spacing()
        """
        assert fix_trans_line_spacing(before) == after
