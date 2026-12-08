# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Extract translations of one language from a dump.
"""

from kamusi.dump import iter_dump_entries
from kamusi.lang import code_to_name
from kamusi.translations.parser import parse_translations


def extract_translations(dump_file, lang, out_file, progress=None):
    """
    For every translation box with a line containing a translation into
    lang, write the translation gloss followed by the translation line.

    Returns the number of lines written.
    """
    lang_name = code_to_name(lang) or lang
    written = scanned = 0
    for scanned, entry in enumerate(iter_dump_entries(dump_file, "en"), start=1):
        if progress and scanned % 10000 == 0:
            progress(scanned)
        if "trans-top" not in entry.text:
            continue
        for box in parse_translations(entry.text):
            for line in box.lines:
                by_code = any(item.lang_code == lang for item in line.items)
                by_name = line.language.strip().casefold() == lang_name.casefold()
                if by_code or by_name:
                    print("#", entry.title, "|", box.gloss or "", file=out_file)
                    print(line.raw, file=out_file)
                    print(file=out_file)
                    written += 1
    return written
