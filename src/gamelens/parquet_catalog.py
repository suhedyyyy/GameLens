"""Publish an optional analytical copy of the canonical catalog as Parquet."""

from pathlib import Path
from tempfile import TemporaryDirectory

from .pipeline import clean_source

_INTEGER_COLUMNS = ("appid", "source_record", "release_year", "metascore", "positive", "negative")
_TEXT_COLUMNS = ("name", "search_name", "primary_genre")
_COLUMNS = ("appid", "name", "search_name", "primary_genre", "genres", "release_year",
            "metascore", "positive", "negative", "source_record")
_REQUIRED_COLUMNS = {"appid", "source_record", "name", "search_name", "genres"}


def export_parquet(source: Path, output: Path) -> dict:
    from pyarrow import field, int64, list_, schema, string

    source, output = Path(source).resolve(), Path(output).resolve()
    if output.suffix.lower() != ".parquet" or output == source:
        raise ValueError("Choose a .parquet output distinct from the raw input.")
    frame, audit = clean_source(source)
    alias_ids = [entry["alias_appid"] for entry in audit["identity_resolution"]["aliases"]]
    catalog = frame.loc[~frame.appid.isin(alias_ids), list(_COLUMNS)].astype(
        {**dict.fromkeys(_INTEGER_COLUMNS, "Int64"), **dict.fromkeys(_TEXT_COLUMNS, "string")}
    )
    # Year-sorted row groups let a release-year predicate skip older groups.
    catalog = catalog.sort_values(["release_year", "appid"])
    types = {**dict.fromkeys(_INTEGER_COLUMNS, int64()), **dict.fromkeys(_TEXT_COLUMNS, string()),
             "genres": list_(string())}
    parquet_schema = schema([field(name, types[name], nullable=name not in _REQUIRED_COLUMNS) for name in _COLUMNS])
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="gamelens-parquet-", dir=output.parent) as directory:
        staged = Path(directory) / output.name
        catalog.to_parquet(staged, engine="pyarrow", index=False, schema=parquet_schema,
                           compression="snappy", row_group_size=8192)
        staged.replace(output)
    return audit["catalog"]
