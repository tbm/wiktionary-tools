# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Fixes for Wiktionary
"""

from kamusi.fixes.lang_code import fix_lang_code
from kamusi.fixes.pos_labels import fix_gloss_to_pos
from kamusi.fixes.templates import convert_inline_params, convert_prefix_to_affix
from kamusi.fixes.transliteration import fix_tr_to_t

__all__ = [
    "fix_lang_code",
    "fix_gloss_to_pos",
    "convert_inline_params",
    "convert_prefix_to_affix",
    "fix_tr_to_t",
]
