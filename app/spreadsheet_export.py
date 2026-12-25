"""Export an imported CSV to an Excel workbook without interpreting its text."""

import csv
import io

import xlsxwriter

from app.validation import MAX_BYTES, CsvProfile


def csv_to_xlsx(raw: bytes, profile: CsvProfile) -> bytes:
    if len(raw) > MAX_BYTES:
        raise ValueError("Plik przekracza limit 100 MiB.")
    profile.validate()

    output = io.BytesIO()
    with io.TextIOWrapper(io.BytesIO(raw), encoding=profile.encoding, newline="") as source:
        rows = csv.reader(source, delimiter=profile.delimiter, strict=True)
        with xlsxwriter.Workbook(output, {"constant_memory": True}) as workbook:
            sheet = workbook.add_worksheet("Dane")
            for row_index, row in enumerate(rows):
                if row_index >= 1_048_576 or len(row) > 16_384:
                    raise ValueError("Dane przekraczają limit wierszy lub kolumn XLSX.")
                for column, value in enumerate(row):
                    if sheet.write_string(row_index, column, value) != 0:
                        raise ValueError("Wartość komórki przekracza limit tekstu XLSX.")
    return output.getvalue()
