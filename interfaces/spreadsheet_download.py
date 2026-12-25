import csv

import streamlit as st

from app.spreadsheet_export import csv_to_xlsx


def render_spreadsheet_download(raw, profile, identity, *, key):
    stored = st.session_state.get(key)
    if stored is not None and stored[0] != identity:
        st.session_state.pop(key)
        stored = None

    if st.button("Przygotuj kopię danych do Excela", key=key + "_prepare"):
        try:
            with st.spinner("Zapisuję kopię XLSX…"):
                stored = (identity, csv_to_xlsx(raw, profile))
                st.session_state[key] = stored
        except (csv.Error, ValueError, OSError) as exc:
            st.error(f"Nie udało się przygotować kopii XLSX. {exc}")

    if stored is not None:
        st.download_button(
            "Pobierz kopię danych (XLSX)",
            stored[1],
            file_name="AutoReport-kopia-danych.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key=key + "_download",
            on_click="ignore",
        )
