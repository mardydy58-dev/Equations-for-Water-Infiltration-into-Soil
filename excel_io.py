import os
from datetime import datetime

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font


def read_column(path, label):

    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    values = []
    for row_no, row in enumerate(ws.iter_rows(min_col=1, max_col=1, values_only=True), start=1):
        cell = row[0]
        if cell is None or (isinstance(cell, str) and not cell.strip()):
            continue
        if isinstance(cell, bool):
            raise ValueError(f"Row {row_no} of file {label} is not a number.")
        if isinstance(cell, (int, float)):
            values.append(float(cell))
            continue
        try:
            values.append(float(str(cell).strip().replace(",", ".")))
        except ValueError:
            if row_no == 1:
                continue
            raise ValueError(f"Row {row_no} of file {label} is not a number: {cell!r}")
    wb.close()
    if not values:
        raise ValueError(f"File {label} has no numbers.")
    return values


def build_columns(files, constants):

    columns = {n: read_column(p, n) for n, p in files.items() if p}
    if not columns:
        raise ValueError("No Excel file selected.")
    lengths = {n: len(v) for n, v in columns.items()}
    if len(set(lengths.values())) != 1:
        detail = ", ".join(f"{n}: {c}" for n, c in lengths.items())
        raise ValueError(f"Files must have the same number of rows ({detail}).")
    size = next(iter(lengths.values()))
    result = {}
    for name in files:
        result[name] = columns[name] if name in columns else [constants[name]] * size
    return result


def write_results(path, names, columns, results):

    wb = Workbook()
    ws = wb.active
    ws.title = "Results"
    ws.append(["Row", *names, "I (cumulative)", "i (rate)"])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for idx, (I, i) in enumerate(results):
        ws.append([idx + 1, *(columns[n][idx] for n in names), I, i])
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = 16
    wb.save(path)


def make_output_path(folder, method):

    os.makedirs(folder, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(folder, f"results_{method}_{stamp}.xlsx")


def open_file(path):

    try:
        os.startfile(path)
        return True
    except (AttributeError, OSError):
        return False


def append_log(path, method, names, values, I, i):

    if os.path.exists(path):
        wb = load_workbook(path)
        ws = wb.active
    else:
        wb = Workbook()
        ws = wb.active
        ws.title = "Log"
        ws.append(["Time", "Method", "Inputs", "I (cumulative)", "i (rate)"])
        for cell in ws[1]:
            cell.font = Font(bold=True)
        for letter, width in zip("ABCDE", (20, 12, 34, 16, 16)):
            ws.column_dimensions[letter].width = width
    inputs = ", ".join(f"{n}={v:g}" for n, v in zip(names, values))
    ws.append([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), method, inputs, I, i])
    wb.save(path)
