from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import Workbook, load_workbook

from ExcelCSVParseHelper import insert_data_to_excel, set_source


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

    # Keep existing template content in both spacer rows, including the one
    # after the second group of four records.
    source.write_text("value\n" + "\n".join(str(i) for i in range(1, 10)), encoding="utf-8")
    workbook = Workbook()
    workbook.active["A5"] = "first spacer"
    workbook.active["A10"] = "second spacer"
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
        skip_after_four=True,
    )
    insert_data_to_excel(data["file_path"], data["column_insert"], sheet_arg=sheet)

    workbook = load_workbook(output, read_only=True)
    try:
        assert list(workbook[sheet].values) == [
            (1,), (2,), (3,), (4,), ("first spacer",),
            (5,), (6,), (7,), (8,), ("second spacer",), (9,),
        ]
    finally:
        workbook.close()

print("Verified CSV-to-XLSX values and preserved spacer rows.")
