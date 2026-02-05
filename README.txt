1. RUNNING CODE
Run all cells, and use the output of the final cell to use the program. The program's functionality is:
- Automates preprocessing of test CSVs.
- Loads them into a SQLite database.
- Provides an interactive UI for analysing student performance.
- Generates charts, tables, and comparisons.


2. STRUCTURE
/TestResult           – Raw CSV files
CWPreprocessing.py    - Cleans the CSV Files
studentPerformance.py – Plotting + analysis functions
testResults.py        – Database queries
main.ipynb            – Entry point for running the program


3. ADDING NEW TESTS
It should adapt for any new CSV files, provided they follow similar formatting, eg Formative_Test_5.csv and similar headings.

Process:
- Place the CSV in /TestResult
- Ensure the filename follows the pattern Formative_Test_X.csv
- Ensure the grade column follows the Grade/100 format
- Ensure the question column follows the Q#/### format.
- Add the corresponding preprocessing lines in CWPreprocessing.py.
- Re‑run the preprocessing cell.


4. ASSUMPTIONS
- Missing or malformed CSVs will cause preprocessing errors.
- Students without results will show empty tables or warnings.
- The UI does not validate CSV structure beyond column names.
- The system assumes unique research-id values per student.


5. HIDDEN CODE
All code is hidden for main menu usage, which does not affect functionality. 
The program is built through functional programming, so that individual functions can be altered without affecting the entire program.
They have comments on each function, so functionality from other users can be adjusted.


6. NOTES
Individual sections have been altered to use a tab system wherever suitable to improve functionality.
Student IDs have been made into a dropdown for easy selection.
CSVs must follow consistent formatting. 
Column names must include research-id and Grade/...
The UI is designed for Jupyter Notebook, not standalone execution.
Database is overwritten each time preprocessing runs.


7. FUTURE IMPROVEMENTS
- Insert every student as its own object, with the properties of ID, score mark per test, summative, etc, so that it can be normalised.
- Auto‑detect new test CSVs without editing code.
- Add validation for CSV structure before loading.
- Add export options (PDF/CSV summaries).
