# Copyright (C) 2024  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Download pages
"""

__license__ = "GPL-3.0-or-later"

import os
from pathlib import Path
import time

import pywikibot
from pywikibot import pagegenerators

import kamusi
from kamusi.filenames import safe_filename


def get_text(page, delay=20):
    """
    Get the text of a page, retrying after a server error.
    """
    while True:
        try:
            return page.text
        except pywikibot.exceptions.ServerError:
            print("Sleeping before trying again...")
            time.sleep(delay)


def delete_stale_files(out_dir, seen):
    """
    Delete stales files, i.e. those that were not seen during download
    """
    for path in sorted(out_dir.glob("*")):
        if path.name.startswith("."):
            continue
        if path.name not in seen:
            print("Removing stale file:", path.name)
            path.unlink()


def download_lemmas(lang, out_dir):
    """
    Downlodad lemmas and store them in a directory
    """
    out_dir = Path(out_dir)
    Path.mkdir(out_dir, exist_ok=True)
    site = pywikibot.Site("en", "wiktionary")
    lemmas = pywikibot.Category(site, kamusi.code_to_name(lang) + "_lemmas")
    cat_gen = pagegenerators.CategorizedPageGenerator(lemmas)
    seen = set()
    for page in pagegenerators.PreloadingGenerator(cat_gen, quiet=True):
        prefix = kamusi.code_to_name(lang) + "/"
        title = page.title(with_ns=False).removeprefix(prefix)
        print(title)
        output_file = out_dir / safe_filename(title)
        seen.add(output_file.name)
        remote_mtime = page.latest_revision.timestamp.posix_timestamp()
        if output_file.exists():
            # Compare timestamp of local file and latest MediaWiki revision
            local_mtime = output_file.stat().st_mtime
            if local_mtime >= remote_mtime:
                continue
        text = kamusi.get_entry(get_text(page), lang, strip=True)
        if not text:
            print("Can't get entry for", page.title())
            continue
        with open(output_file, "w", encoding="utf-8") as f:
            print(text, file=f)
        # Stamp the file with the revision time instead of the current time
        os.utime(output_file, (remote_mtime, remote_mtime))
    delete_stale_files(out_dir, seen)
