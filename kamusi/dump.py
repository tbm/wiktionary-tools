# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Extract entries from a MediaWiki XML dump.
"""

__license__ = "GPL-3.0-or-later"

import bz2
import lzma
import os
from pathlib import Path

import mwxml

import kamusi
from kamusi.filenames import safe_filename


def open_dump(path):
    """
    Open a dump file for binary reading, decompressing by suffix.
    """
    path = Path(path)
    if path.suffix == ".bz2":
        return bz2.open(path, "rb")
    if path.suffix == ".xz":
        return lzma.open(path, "rb")
    return open(path, "rb")


def extract_entries(dump_file, lang, out_dir, progress=None):
    """
    Write each entry for lang to out_dir.  Returns the number extracted.

    progress, if given, is called with the running count every 1000 entries.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    with open_dump(dump_file) as source:
        for page in mwxml.Dump.from_file(source):
            revision = next(iter(page), None)
            if revision is None or revision.text is None:
                continue
            entry = kamusi.get_entry(revision.text, lang, strip=True)
            if not entry:
                continue
            output_file = out_dir / safe_filename(page.title)
            output_file.write_text(entry + "\n", encoding="utf-8")
            rev_ts = float(revision.timestamp)
            os.utime(output_file, (rev_ts, rev_ts))
            count += 1
            if progress and count % 1000 == 0:
                progress(count)
    return count
