from openpyxl import load_workbook


REQUIRED_COLUMNS = ["USN", "Name", "Email", "Phone", "Semester", "Batch"]


def parse_student_workbook(file):
    workbook = load_workbook(file, data_only=True)
    sheet = workbook.active
    headers = [str(cell.value).strip() if cell.value else "" for cell in sheet[1]]
    missing = [column for column in REQUIRED_COLUMNS if column not in headers]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    rows = []
    for values in sheet.iter_rows(min_row=2, values_only=True):
        row = dict(zip(headers, values))
        if row.get("USN") and row.get("Name"):
            rows.append(row)
    return rows
