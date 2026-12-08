# Copyright (C) 2026  Martin Michlmayr <tbm@cyrius.com>
# License: GNU General Public License (GPL), version 3 or above
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Extract entries for a specific entry from a MediaWiki XML dump.

We use enwiktionary-latest-pages-articles.xml.bz2 which can be
downloaded from https://dumps.wikimedia.org/enwiktionary/latest/
"""

from pathlib import Path

import click

from kamusi.dump import extract_entries


@click.command()
@click.argument(
    "dump_file", type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
@click.option("--lang", required=True, help="Language code, e.g. sw for Swahili")
@click.option(
    "--out",
    "out_dir",
    required=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="Directory for output",
)
def main(dump_file, lang, out_dir):
    """
    Extract language entries from a MediaWiki XML dump.
    """
    count = extract_entries(
        dump_file,
        lang,
        out_dir,
        progress=lambda n: click.echo(f"Extracted {n} entries...", err=True),
    )
    click.echo(f"Finished. Extracted {count} entries to {out_dir}")


if __name__ == "__main__":
    main()  # pylint: disable=no-value-for-parameter
