import io
import unittest
from xml.etree import ElementTree
from zipfile import ZipFile

from app.spreadsheet_export import csv_to_xlsx
from app.validation import CsvProfile


class SpreadsheetExportTests(unittest.TestCase):
    def test_imported_fields_are_text_instead_of_formulas_or_links(self):
        source = b"date,value,category,note,id\n2026-10-01,10,A,= imported text,00123\n"
        with ZipFile(io.BytesIO(csv_to_xlsx(source, CsvProfile()))) as workbook:
            sheet = ElementTree.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
        cells = {cell.get("r"): cell for cell in sheet.findall(".//{*}c")}
        self.assertEqual(cells["D2"].get("t"), "inlineStr")
        self.assertEqual(cells["D2"].find(".//{*}t").text, "= imported text")
        self.assertEqual(cells["E2"].find(".//{*}t").text, "00123")
        self.assertIsNone(sheet.find(".//{*}f"))
