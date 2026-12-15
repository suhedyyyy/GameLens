"""Bounded source and SQLite evidence for the Data Quality page."""

from pathlib import Path

import pandas as pd
import streamlit as st

from .database import open_readonly
from .pipeline_steps import STEP_GUIDE, audit_examples


def show_overview() -> None:
    st.session_state.page = "Overview"


def render_pipeline_evidence(audit: dict, database: Path) -> None:
    st.subheader("Messy source preview", anchor=False)
    st.caption("Original CSV field values under the verified column mapping. The preview comes from the embedded audit.")
    samples = audit.get("representative_records", [])[:6]
    if samples:
        preview = [{"Source row": row["source_record"], "AppID": row["raw"]["appid"],
                    "Name": row["raw"]["name"], "Release date": row["raw"]["release_date"],
                    "Genres": row["raw"]["genres"], "Source score": row["raw"]["metascore"]}
                   for row in samples]
        st.dataframe(pd.DataFrame(preview), hide_index=True)

    st.subheader("Step-by-step evidence", anchor=False)
    st.caption("Counts refer to the source snapshot. A zero means the check found no such case in this dataset.")
    examples = audit_examples(audit)
    for step in audit["steps"]:
        number = step["step"]
        problem, method, snippet = STEP_GUIDE[number]
        with st.expander(f"{number}. {step['name']}"):
            st.markdown("**Problem and impact**")
            st.write(problem)
            st.markdown("**Detection and correction**")
            st.write(method)
            st.code(snippet, language="python")
            if examples.get(number):
                st.markdown("**Source examples**")
                for example in examples[number]:
                    st.text(example)
            st.markdown("**Recorded result**")
            st.json(step["result"])

    st.subheader("Cleaned SQLite preview", anchor=False)
    st.caption("The first six canonical records in source order, read from the catalog_games view used for analytics.")
    connection = open_readonly(database)
    try:
        cleaned = pd.read_sql_query(
            'SELECT source_record AS "Source row", appid AS AppID, name AS Name, release_year AS Year, '
            'primary_genre AS "Primary genre", '
            "genres_json AS Genres, metascore AS Metascore FROM catalog_games ORDER BY source_record LIMIT 6",
            connection, dtype_backend="numpy_nullable",
        )
    finally:
        connection.close()
    st.dataframe(cleaned, hide_index=True)
    st.button("Open Catalog Overview", on_click=show_overview)
