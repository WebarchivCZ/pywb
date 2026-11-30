"""Update editable catalogs from templates or compile them for pywb."""
import argparse
from datetime import datetime
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile

from babel.messages.catalog import Catalog
from babel.messages.extract import DEFAULT_KEYWORDS, extract
from babel.messages.mofile import write_mo
from babel.messages.pofile import read_po, write_po


ROOT = Path(__file__).resolve().parents[1]
CUSTOM = ROOT / "ci/files/templates"
TRANSLATIONS = ROOT / "i18n/translations"
TEAM = "Oddělení Webarchivu <webarchiv@nkp.cz>"


def add_template(catalog, path, stream):
    keywords = dict(DEFAULT_KEYWORDS, _Q=None)
    for line, message, comments, context in extract("jinja2", stream, keywords=keywords):
        catalog.add(message, locations=[(path, line)], auto_comments=comments, context=context)


def update(wheel, po):
    template = Catalog()
    with ZipFile(wheel) as archive:
        metadata = next(name for name in archive.namelist() if name.endswith(".dist-info/METADATA"))
        version = BytesParser().parsebytes(archive.read(metadata), headersonly=True)["Version"]
        for name in sorted(archive.namelist()):
            if name.startswith("pywb/templates/") and name.endswith(".html"):
                if not (CUSTOM / name.removeprefix("pywb/templates/")).exists():
                    with archive.open(name) as stream:
                        add_template(template, name, stream)
    for path in sorted(CUSTOM.rglob("*.html")):
        with path.open("rb") as stream:
            add_template(template, path.relative_to(ROOT).as_posix(), stream)
    if po.exists():
        with po.open("rb") as stream:
            catalog = read_po(stream, locale="cs")
    else:
        catalog = Catalog(
            locale="cs", project="pywb", fuzzy=False,
            header_comment="# Czech translations for pywb.\n# Maintained by Oddělení Webarchivu, Národní knihovna ČR.",
            msgid_bugs_address="webarchiv@nkp.cz", language_team=TEAM,
            last_translator=TEAM, revision_date=datetime.now().astimezone(),
        )
    catalog.version = version
    catalog.update(template, no_fuzzy_matching=True, update_creation_date=False)
    po.parent.mkdir(parents=True, exist_ok=True)
    with po.open("wb") as stream:
        write_po(stream, catalog, sort_output=True)


def compile_catalogs(po):
    with po.open("rb") as stream:
        czech = read_po(stream, locale="cs")
    for message, errors in czech.check():
        if errors:
            raise ValueError(f"{message.id}: {errors}")
    # pywb tries the default locale when a requested locale has no MO.
    # An English header-only catalog selects the English source messages.
    for catalog in (czech, Catalog(locale="en", fuzzy=False)):
        target = TRANSLATIONS / str(catalog.locale) / "LC_MESSAGES/messages.mo"
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("wb") as stream:
            write_mo(stream, catalog)


if __name__ == "__main__":
    commands = argparse.ArgumentParser()
    actions = commands.add_subparsers(dest="action", required=True)
    actions.add_parser("update").add_argument("wheel", type=Path)
    actions.add_parser("compile")
    args = commands.parse_args()
    po = TRANSLATIONS / "cs/LC_MESSAGES/messages.po"
    if args.action == "update":
        update(args.wheel, po)
    else:
        compile_catalogs(po)
