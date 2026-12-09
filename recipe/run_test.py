from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import Workbook, load_workbook

from ExcelCSVParseHelper import insert_data_to_excel, prepare_cells, set_source


with TemporaryDirectory() as directory:
    source = Path(directory) / "input.csv"
    output = Path(directory) / "output.xlsx"
    city = "I\u011fd\u0131r; TR"
    source.write_text(f'label;value\nplace;"{city}"\namount;12,50\n', encoding="utf-8-sig")

    workbook = Workbook()
    sheet = workbook.active.title
    workbook.save(output)
    workbook.close()

    data = set_source(
        columns_to_keep=["value"],
        column_target="value",
        prefix_letter="A",
        start_int=0,
        base_path=str(source),
        sep=";",
        file_path=str(output),
    )
    insert_data_to_excel(data["file_path"], data["column_insert"], sheet_arg=sheet)

    workbook = load_workbook(output, read_only=True)
    try:
        assert list(workbook[sheet].values) == [(city,), (12.5,)]
    finally:
        workbook.close()

print("Verified CSV-to-XLSX text and numeric cell values.")

assert prepare_cells(prefix="A", leng=9, start=0, skip_after_four=True)[:9] == [
    "A1", "A2", "A3", "A4", "A6", "A7", "A8", "A9", "A11",
]
