Soil Infiltration Calculator
A desktop application for calculating cumulative infiltration (I)
and infiltration rate (i) using three commonly used infiltration
models: Kostiakov, Philip, and SCS. The app supports manual
input and batch calculations from Excel files, with results exported to
Excel and calculation history stored in SQLite.
Features
- Three infiltration models
  - Kostiakov
  - Philip
  - SCS
- Manual calculations: enter model parameters and time directly in
  the GUI.
- Batch calculations: import parameter/time data from Excel
  spreadsheets.
- Excel output: export batch results to a formatted spreadsheet.
- Calculation history: store calculation runs and result rows in
  an SQLite database.
- Excel log: append manual calculations to a log workbook.
- Error handling: validation for input values and Excel data.
Models
Kostiakov
\(I = k t\^a\)

\(i = a k t\^{a-1}\)
Philip
\(I = S t\^{0.5} + K t\)

\(i = 0.5 S t\^{-0.5} + K\)
SCS
\(I = k t\^a + c\)

\(i = a k t\^{a-1}\)

Where: - I --- cumulative infiltration - i --- infiltration
rate - t --- time - k, a, S, K, c --- model parameters
Requirements
- Python 3
- openpyxl
Tkinter is included with many Python installations. On some Linux
distributions, it may need to be installed separately.
Installation
1. Clone the repository:
   [https://github.com/mardydy58-dev/turtle-crossing.git](https://github.com/mardydy58-dev/Equations-for-Water-Infiltration-into-Soil/tree/main)
   cd YOUR_REPOSITORY
2. (Optional) Create and activate a virtual environment:
   python -m venv .venv
   Windows:
   .venv\Scripts\activate
   macOS/Linux:
   source .venv/bin/activate
3. Install dependencies:
   pip install openpyxl
Run the application
python main.py
Excel input
- Select an Excel file for any model variable using the file picker.
- Input spreadsheets should contain values in the first column.
- A header in the first row is tolerated.
- Selected input files must contain the same number of numeric
  entries.
- For variables without a selected file, enter a constant value in the
  app; that value is used for each row in the batch.
Supported Excel input extensions in the app: .xlsx and .xlsm.
Output and history
The application writes files and database records alongside the
application (or executable):
- outputs/ --- batch calculation Excel files, and fallback output
  files when the log workbook cannot be written.
- results_log.xlsx --- appended manual-calculation log.
- infiltration.db --- SQLite database containing run metadata and
  results.
Batch result workbooks contain the input variables, cumulative
infiltration (I), and infiltration rate (i). Manual calculation
history is recorded in both the Excel log and SQLite database when
saving succeeds.
Project structure
.
├── main.py        # GUI and application workflow
├── calc.py        # Model equations and input validation
├── excel_io.py    # Excel input/output and logging
├── db.py          # SQLite schema and persistence
└── README.md
Notes
- Kostiakov and SCS model validation requires t > 0 and 0 < a
  < 1.
- Philip model validation requires t > 0.
- If the Excel log file is open and cannot be updated, the application
  attempts to save the manual result to a separate Excel output file.
License
No license has been specified yet. Add a license file if you intend to
make this project available for reuse.
