"""Explanations and source-backed examples shared by the pipeline and audit."""

STEP_GUIDE = {
    1: (
        "A malformed CSV boundary or header can shift fields. Dates can then be mistaken for titles.",
        "Inspect logical records with csv.reader in strict mode, including multiline fields. Reject wrong widths, malformed quoting and NUL bytes before pandas can discard field content.",
        "source = inspect_csv(source_path)",
    ),
    2: (
        "A merged source header can shift later values. Steam Categories and Genres describe different attributes.",
        "Recognize the exact observed header and split its merged label in memory. pd.read_csv selects mapped columns and keeps strings and blanks for field-specific cleaning.",
        "effective, mapping, repairs = resolve_schema(header)\nchunks = read_chunks(source, chunk_size=10_000)",
    ),
    3: (
        "Blank and control-character titles compromise search and display. Date-only titles can indicate a column shift.",
        "Use str.strip to trim outer whitespace and reject invalid titles before accepting an AppID. Preserve display spelling. Unicode NFKC and case folding supply a separate search key.",
        "name = raw['name'].str.strip()\nsearch_name = name.str.normalize('NFKC').str.casefold()",
    ),
    4: (
        "Repeated IDs and source aliases can double-count games. Matching titles alone do not establish identity.",
        "Keep the first valid row per AppID across chunks. Resolve aliases using matching source metadata, reviewed redirects or verified configuration records. Preserve source AppIDs and their evidence in SQLite.",
        "valid = frame.loc[~frame['invalid']]\nduplicates = valid['appid'].duplicated(keep='first')",
    ),
    5: (
        "A malformed date or guessed year can put records into the wrong release-year group.",
        "Use str.fullmatch for English month and ISO formats. Check each distinct candidate per chunk with datetime.date and map the years back to the rows. Missing or invalid dates stay null.",
        "date_text = raw['release_date'].str.strip()\nyear = release_years(date_text)",
    ),
    6: (
        "A record can have several genres or no genre. Using only one label loses valid filter matches.",
        "Parse the source list, normalize whitespace and remove repeated normalized labels without changing their order. Derive the primary genre from the first valid label.",
        "genres = _genre_lists(raw['genres'])\nprimary = genres.str[0].astype('string[python]')",
    ),
    7: (
        "A source critic score of zero is a missing-value marker. Treating it as a real score would distort averages and distributions.",
        "Accept integral critic Metascores from 1 to 100. Keep unscored records searchable. Steam review counts remain separate.",
        "score = _integers(raw['metascore'].str.strip())\nmetascore = score.where(score.between(1, 100))",
    ),
    8: (
        "A parsed row can violate a cross-field rule. Unexplained record losses would make the cleaned count unreliable.",
        "Validate IDs, title and genre keys, dates and score bounds. Reconcile raw and retained counts and check the source SHA-256 before publication.",
        "validation = validate_cleaned(frame)\nsource_hash = sha256_file(source_path)",
    ),
    9: (
        "A partly written database could make the dashboard disagree with the cleaning report.",
        "Write a staged SQLite file, compare stored fields with the validated records, and check integrity and foreign keys before publication. Search and analytics read the canonical view.",
        "build_database(staged, frame, report)\nstaged.replace(database_path)",
    ),
}


def audit_examples(audit: dict) -> dict[int, list[str]]:
    """Build examples from stored source evidence and measured counts."""
    raw = audit["raw"]
    headers = raw["column_names"]
    effective = raw["effective_column_names"]
    accepted = [row for row in audit.get("representative_records", []) if row.get("cleaned") is not None]
    dispositions = audit["dispositions"]
    examples = {
        1: [f"Original header fields: {len(headers)}. Validated row width: {len(effective)}."],
        3: [f"Record {row['source_record']} | {row['raw_name']!r} → rejected ({', '.join(row['reasons'])})"
            for row in audit.get("rejected_records", []) if row["disposition"] == "invalid_record_removed"][:3],
        8: [f"{raw['record_count']:,} raw rows − {dispositions['invalid_records_removed']:,} invalid rows "
            f"− {dispositions['duplicate_records_removed']:,} duplicate rows = "
            f"{audit['final']['unique_games']:,} validated AppIDs."],
        9: [f"{audit['final']['unique_games']:,} stored AppIDs → "
            f"{audit['catalog']['unique_games']:,} entries in catalog_games."],
    }
    if "DiscountDLC count" in headers and {"Discount", "DLC count"}.issubset(effective):
        examples[2] = ["DiscountDLC count → Discount | DLC count"]
    aliases = audit.get("identity_resolution", {}).get("aliases", [])
    if aliases:
        alias = next((row for row in aliases if row.get("official_redirect_verification")), aliases[0])
        examples[4] = [f"{alias['name']!r} | source AppID {alias['alias_appid']} → "
                       f"canonical AppID {alias['canonical_appid']}. {alias['reason']}"]
    dated = next((row for row in accepted if row["cleaned"]["release_year"] is not None), None)
    if dated:
        examples[5] = [f"Record {dated['source_record']} | {dated['raw']['release_date']!r} → "
                       f"{dated['cleaned']['release_year']}"]
    multi = next((row for row in accepted if len(row["cleaned"]["genres"]) > 1), None)
    if multi:
        examples[6] = [f"Record {multi['source_record']} | {multi['raw']['genres']!r} → "
                       f"{list(multi['cleaned']['genres'])!r}. Primary: {multi['cleaned']['primary_genre']}."]
    blank = next((row for row in accepted if not row["raw"]["genres"]), None)
    if blank:
        examples.setdefault(6, []).append(f"Record {blank['source_record']} | blank → empty genre list.")
    zero = next((row for row in accepted if row["raw"]["metascore"] == "0" and row["cleaned"]["metascore"] is None), None)
    scored = next((row for row in accepted if row["cleaned"]["metascore"] is not None), None)
    examples[7] = [f"Record {row['source_record']} | {row['raw']['metascore']!r} → "
                   f"{row['cleaned']['metascore'] if row['cleaned']['metascore'] is not None else 'null'}"
                   for row in (zero, scored) if row]
    return examples
