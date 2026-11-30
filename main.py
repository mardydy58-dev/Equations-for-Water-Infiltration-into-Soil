import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import calc
import db
import excel_io


DB_PATH = os.path.join(db.app_dir(), "infiltration.db")
LOG_PATH = os.path.join(db.app_dir(), "results_log.xlsx")
OUT_DIR = os.path.join(db.app_dir(), "outputs")


METHODS = {
    "Kostiakov": (calc.kostiakov, ["k", "a", "t"], "I = k·t^a     i = a·k·t^(a-1)"),
    "Philip": (calc.philip, ["S", "K", "t"], "I = S·t^0.5 + K·t     i = 0.5·S·t^-0.5 + K"),
    "SCS": (calc.scs, ["k", "a", "c", "t"], "I = k·t^a + c     i = a·k·t^(a-1)"),
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Soil Infiltration Calculator")
        self.geometry("620x440")
        self.minsize(560, 400)

        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")
        ttk.Label(top, text="Method:").pack(side="left")
        self.method = tk.StringVar(value="Kostiakov")
        box = ttk.Combobox(top, textvariable=self.method, values=list(METHODS),
                           state="readonly", width=14)
        box.pack(side="left", padx=8)
        box.bind("<<ComboboxSelected>>", lambda e: self.build_fields())
        self.formula = ttk.Label(top, text="")
        self.formula.pack(side="left", padx=10)

        self.fields = ttk.LabelFrame(self, text="Inputs (type a value, or choose an Excel file)",
                                     padding=10)
        self.fields.pack(fill="x", padx=10, pady=5)

        ttk.Button(self, text="Calculate", command=self.calculate).pack(pady=8)
        self.result = ttk.Label(self, text="", font=("Segoe UI", 11), justify="left")
        self.result.pack(padx=10, pady=5, anchor="w")

        self.entries, self.paths, self.file_labels = {}, {}, {}
        self.build_fields()

    def build_fields(self):
        for w in self.fields.winfo_children():
            w.destroy()
        self.entries.clear()
        self.paths.clear()
        self.file_labels.clear()
        _, names, formula = METHODS[self.method.get()]
        self.formula.config(text=formula)
        self.result.config(text="")
        for r, name in enumerate(names):
            ttk.Label(self.fields, text=name, width=4).grid(row=r, column=0, pady=3)
            e = ttk.Entry(self.fields, width=14)
            e.grid(row=r, column=1, padx=5)
            self.entries[name] = e
            self.paths[name] = ""
            ttk.Button(self.fields, text="Excel file...",
                       command=lambda n=name: self.pick_file(n)).grid(row=r, column=2, padx=5)
            lbl = ttk.Label(self.fields, text="(no file)", width=32)
            lbl.grid(row=r, column=3, sticky="w")
            self.file_labels[name] = lbl
            ttk.Button(self.fields, text="Clear", width=6,
                       command=lambda n=name: self.clear_file(n)).grid(row=r, column=4)

    def pick_file(self, name):
        path = filedialog.askopenfilename(title=f"Excel file for {name}",
                                          filetypes=[("Excel", "*.xlsx *.xlsm")])
        if path:
            self.paths[name] = path
            self.file_labels[name].config(text=path.replace("\\", "/").split("/")[-1])
            self.entries[name].config(state="disabled")

    def clear_file(self, name):
        self.paths[name] = ""
        self.file_labels[name].config(text="(no file)")
        self.entries[name].config(state="normal")

    def calculate(self):
        func, names, _ = METHODS[self.method.get()]
        try:
            if any(self.paths.values()):
                self.calculate_excel(func, names)
            else:
                self.calculate_manual(func, names)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Unexpected error: {e}")

    def read_constants(self, names):
        values = {}
        for n in names:
            if self.paths[n]:
                continue
            text = self.entries[n].get().strip().replace(",", ".")
            try:
                values[n] = float(text)
            except ValueError:
                raise ValueError(f"Enter a valid number for {n}.")
        return values

    def calculate_manual(self, func, names):
        v = self.read_constants(names)
        values = [v[n] for n in names]
        I, i = func(*values)
        note = self.save_manual(names, values, I, i)
        self.result.config(text=f"I (cumulative) = {I:.6g}\ni (rate) = {i:.6g}\n{note}")

    def save_manual(self, names, values, I, i):

        method = self.method.get()
        columns = {n: [x] for n, x in zip(names, values)}
        problems = []
        try:
            db.save_run(DB_PATH, method, "manual", names, columns, [(I, i)])
        except Exception as e:
            problems.append(f"Database: {e}")

        shown = LOG_PATH
        fallback = False
        try:
            excel_io.append_log(LOG_PATH, method, names, values, I, i)
        except PermissionError:

            try:
                shown = excel_io.make_output_path(OUT_DIR, method)
                excel_io.write_results(shown, names, columns, [(I, i)])
                fallback = True
            except Exception as e:
                shown = None
                problems.append(f"Excel: {e}")
        except Exception as e:
            shown = None
            problems.append(f"Excel log: {e}")

        if problems:
            messagebox.showwarning("Result not fully saved", "\n".join(problems))
            return ""
        opened = excel_io.open_file(shown)
        name = os.path.basename(shown)
        if fallback:
            note = f"results_log.xlsx was open, so this result was saved as {name}."
        else:
            note = "Saved to results_log.xlsx and the database."
        return note + (" The file was opened." if opened else "")

    def calculate_excel(self, func, names):
        constants = self.read_constants(names)
        columns = excel_io.build_columns(self.paths, constants)
        size = len(columns[names[0]])
        results = []
        for idx in range(size):
            try:
                results.append(func(*(columns[n][idx] for n in names)))
            except ValueError as e:
                raise ValueError(f"Row {idx + 1}: {e}")
        out = excel_io.make_output_path(OUT_DIR, self.method.get())
        excel_io.write_results(out, names, columns, results)
        try:
            db.save_run(DB_PATH, self.method.get(), "excel", names, columns, results)
            note = "Also saved to the database."
        except Exception as e:
            note = f"Database error: {e}"
        opened = excel_io.open_file(out)
        tail = "The file was opened." if opened else "Open it from the path above."
        self.result.config(text=f"{size} rows calculated.\nSaved: {out}\n{note} {tail}")


if __name__ == "__main__":
    App().mainloop()
