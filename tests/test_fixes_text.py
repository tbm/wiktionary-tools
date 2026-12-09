# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tests for kamusi.fixes.text functions
"""

import pytest

from kamusi.fixes.text import (
    fix_stray_paren,
)


# ----------------------------------------------------------------
# fix_stray_paren()
# ----------------------------------------------------------------
class TestFixStrayParen:
    @pytest.mark.parametrize(
        "before, after",
        [
            ("# {{lb|ga|nautical}}) foo", "# {{lb|ga|nautical}} foo"),
            ("# {{taxlink|foo|species}})", "# {{taxlink|foo|species}}"),
            ("{{cog|id|masuk}})", "{{cog|id|masuk}}"),
        ],
    )
    def test_fix_stray_paren(self, before, after):
        """
        Test fix_stray_paren()
        """
        assert fix_stray_paren(before) == after
