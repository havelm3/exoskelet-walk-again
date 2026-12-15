"""Ověří formát a odkazy v katalogu kompatibility artiklů."""

import argparse
import json
import math
import re
import sys
from pathlib import Path


VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
ARTICLE_ID = re.compile(r"[0-9]+")


def version_tuple(value):
    match = VERSION.fullmatch(value) if isinstance(value, str) else None
    return tuple(map(int, match.groups())) if match else None


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def check_entry(entry, source, catalog, dependency):
    if not isinstance(entry, dict):
        return ["záznam musí být objekt"]

    errors = []
    target_id = entry.get("article_id")
    target = None
    if not isinstance(target_id, str) or not ARTICLE_ID.fullmatch(target_id):
        errors.append("article_id musí být řetězec s číselným ID artiklu")
    elif catalog is not None:
        target = catalog.get(target_id)
        if target is None:
            errors.append(f"protilehlý artikl {target_id} v katalogu chybí")

    for field, article in (("variant", source), ("target_variant", target)):
        value = entry.get(field)
        if field not in entry or (value is not None and not nonempty(value)):
            errors.append(f"{field} musí být název varianty nebo null")
        elif value is not None and article is not None:
            if Path(value).name != value or value in {".", ".."} or not (article / "varianty" / value).is_dir():
                errors.append(f"{field} odkazuje na neexistující variantu {value!r}")

    versions = {field: version_tuple(entry.get(field)) for field in ("version", "min_version", "before_version")}
    for field, version in versions.items():
        if (field != "before_version" or field in entry) and version is None:
            errors.append(f"{field} musí mít formát major.minor.fix")
    minimum, upper = versions["min_version"], versions["before_version"]
    if minimum is not None and upper is not None and minimum >= upper:
        errors.append("before_version musí být vyšší než min_version")

    for field in ("interface", "evidence"):
        if not nonempty(entry.get(field)):
            errors.append(f"{field} musí obsahovat text")

    if dependency:
        if type(entry.get("required")) is not bool:
            errors.append("required musí být true nebo false")
        when = entry.get("when", {})
        if not isinstance(when, dict):
            errors.append("when musí být objekt")
        else:
            for key, value in when.items():
                if not nonempty(key) or type(value) not in (str, bool, int, float):
                    errors.append(f"neplatný parametr podmínky {key!r}")
                elif isinstance(value, float) and not math.isfinite(value):
                    errors.append(f"parametr podmínky {key!r} musí mít konečnou hodnotu")
    return errors


def check_file(path, source_id=None, catalog=None):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, ValueError) as error:
        return [str(error)]
    if not isinstance(data, dict):
        return ["kořen JSON musí být objekt"]

    errors = []
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        errors.append("schema_version musí být 1")
    article_id = data.get("article_id")
    if not isinstance(article_id, str) or not ARTICLE_ID.fullmatch(article_id):
        errors.append("article_id musí být řetězec s číselným ID artiklu")
    elif source_id is not None and article_id != source_id:
        errors.append(f"article_id musí odpovídat adresáři ({source_id})")

    for field in ("compatible_with", "dependencies"):
        entries = data.get(field, [] if field == "dependencies" else None)
        if not isinstance(entries, list):
            errors.append(f"{field} musí být pole")
            continue
        source = path.parent if catalog is not None else None
        for index, entry in enumerate(entries):
            for error in check_entry(entry, source, catalog, dependency=field == "dependencies"):
                errors.append(f"{field}[{index}] — {error}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--example", action="store_true", help="ověří pouze formát ukázky se smyšlenými ID")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1] / "completation"
    catalog = {}
    if not args.example:
        for path in sorted(root.iterdir()):
            article_id, _, slug = path.name.partition("_")
            if path.is_dir() and slug and ARTICLE_ID.fullmatch(article_id):
                if article_id in catalog:
                    print(f"Duplicitní ID artiklu {article_id}", file=sys.stderr)
                    return 1
                catalog[article_id] = path
        if not catalog:
            print("Katalog neobsahuje žádné artikly.", file=sys.stderr)
            return 1
    files = [(root / "compatibility.example.json", None)] if args.example else [
        (path / "compatibility.json", article_id) for article_id, path in catalog.items()
    ]
    error_count = 0
    for path, article_id in files:
        errors = check_file(path, article_id, None if args.example else catalog)
        for error in errors:
            print(f"{path.relative_to(root)} — {error}", file=sys.stderr)
        error_count += len(errors)
    if error_count:
        return 1
    print(f"Ověřeno souborů: {len(files)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
