# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Extract all translations into a language from a MediaWiki XML dump.
"""

import sys
from pathlib import Path

import click

from kamusi.translations.extract import extract_translations


def report_progress(count):
    """
    Print scan progress to stderr.
    """
    click.echo(f"Scanned {count} entries...", err=True)


@click.command()
@click.argument(
    "dump_file", type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
@click.option("--lang", required=True, help="Translation language code, e.g. sw")
@click.option(
    "--out",
    "out_file",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Output file (default: stdout)",
)
def main(dump_file, lang, out_file):
    """
    Extract all translations into a language from a MediaWiki XML dump.
    """
    if out_file:
        with open(out_file, "w", encoding="utf-8") as out:
            count = extract_translations(dump_file, lang, out, report_progress)
        click.echo(f"Finished. Wrote {count} translations to {out_file}", err=True)
    else:
        count = extract_translations(dump_file, lang, sys.stdout, report_progress)
        click.echo(f"Finished. Wrote {count} translations", err=True)


if __name__ == "__main__":
    main()  # pylint: disable=no-value-for-parameter
