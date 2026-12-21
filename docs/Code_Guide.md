# CrediCheck - Code Guide

A plain-language tour of every file. Use it to prepare for the viva.

## The big picture

The program decides whether a loan applicant is **APPROVED** or **REJECTED**.

1. DTI % = (existing monthly debt + requested payment) / monthly income x 100
2. If DTI <= threshold, the applicant is APPROVED. Otherwise REJECTED.
3. Threshold = 30 + group number = 31 (group number is 1).

How the files connect:

```
main.py  ->  asks the user what to do (the menu)
   |-- models.py    the "things" (applicant, decision, group of applicants)
   |-- utils.py     helpers (check input, make data, save/load file, print)
   |-- analysis.py  NumPy maths, charts, text report
   |-- config.py    settings (group number, threshold, folder names)
```

`run_tests.py` checks that everything works. `gui.py` is an optional window version and is not part of the submission zip.

---

## config.py - the settings

One place for values the whole program shares.

| Name | What it is |
|---|---|
| `GROUP_NUMBER` | Your group number (1). Everything unique to your group comes from it. |
| `THRESHOLD` | `30 + GROUP_NUMBER` = 31. The DTI limit. |
| `NUM_RECORDS` | How many sample applicants to create (40; the rules need at least 30). |
| `BASE_DIR`, `DATA_DIR`, `CHARTS_DIR`, `REPORTS_DIR` | Folder paths, built from the location of the file so it works from anywhere. |
| `DATA_FILE`, `REPORT_FILE` | The CSV file and the text report file. |

To change the threshold, you only edit this file.

---

## models.py - the classes

A class is a blueprint; an object is one thing built from it.

**`InvalidInputError`** - our own error type. It is raised whenever the user types something unacceptable, so we can catch only our own validation problems.

**`Applicant`** (class 1) - one person's four numbers: ID, income, monthly debt, requested payment.
- `calculate_dti()` - applies the formula and returns the percentage.
- `to_row()` - turns the applicant into a list so it can be written to the CSV.

**`LoanApplication(Applicant)`** (class 2) - an Applicant that also has a decision. This is **inheritance**: it gets everything from `Applicant` and adds more.
- Adds `dti`, `decision` and `reasons`.
- `evaluate(threshold)` - fills them in. If DTI is within the limit: APPROVED, with how much room is left. Otherwise REJECTED, with how far over the limit it is and either "existing debt alone is already X%" or the highest payment that would pass. If income is 0 it catches `ZeroDivisionError` and rejects.

**`LoanPortfolio`** (class 3) - holds all applications. This is **composition**: it "has" a list of applications.
- Holds a list (keeps order) and a dictionary by ID (fast search).
- `add()` - evaluates and stores an application. Refuses a duplicate ID.
- `find()` - looks up an ID, returns `None` if missing.
- `existing_ids()` - returns a **set** of used IDs (no duplicates).
- `count_by_decision()` - returns e.g. `{"APPROVED": 14, "REJECTED": 26}`.
- `clear()` - empties everything.

---

## utils.py - the helper functions

| Function | What it does |
|---|---|
| `ensure_folders()` | Creates `data/`, `charts/`, `reports/` if missing. |
| `validate_id(text, existing_ids)` | Cleans the ID (strip spaces, UPPERCASE) and checks: not empty, letters/digits only, max 10 characters, not already used. |
| `validate_amount(text, field_name, allow_zero)` | Turns typed text into a number. Allows `60,000`. Rejects empty, letters, `nan`/`inf`, negative, zero (unless allowed), and above 10,000,000. Rounds to 2 decimals. |
| `ask_valid(prompt, validator, *extra)` | Keeps asking until the validator accepts the answer. A function is passed in as a value. |
| `generate_sample_data(group_number, count)` | Makes fake applicants. `random.seed(G)` makes the data the same every run for your group but different for other groups. Returns tuples. |
| `save_applicants(portfolio, path)` | Writes all applicants to the CSV. |
| `load_applicants(path, threshold, group_number, count)` | Reads the CSV. If the file is missing (`FileNotFoundError`) it creates sample data on the first run. Bad rows are skipped, not crashed on. |
| `print_table(applications)` | Prints the neat table using f-string column widths. |
| `print_decision_details(application, threshold)` | Prints one applicant with the reasons. |

---

## analysis.py - NumPy, charts, report

| Function | What it does |
|---|---|
| `get_arrays(portfolio)` | Converts the portfolio into three NumPy arrays: incomes, DTIs, approved yes/no. |
| `summary_statistics(portfolio)` | Total, approved, rejected, approval rate, mean, median, standard deviation, min, max, and the correlation between income and DTI (`np.corrcoef`). |
| `average_income_by_decision(portfolio)` | Average income of approved vs rejected, using a True/False **mask** on the array. |
| `compare_thresholds(portfolio, thresholds)` | For each threshold, counts approvals with one comparison `dtis <= t` on the whole array. |
| `chart_decision_counts` | Bar chart: approved vs rejected. |
| `chart_dti_histogram` | Histogram of DTIs with a line at the threshold. |
| `chart_income_vs_dti` | Scatter plot of income against DTI, coloured by decision. |
| `chart_threshold_comparison` | Line chart: how approvals change with the threshold. |
| `write_text_report(portfolio, path)` | Writes `reports/summary_report.txt`. |

Every chart has a title, axis labels and a legend, and is saved as a PNG in `charts/`.

---

## main.py - the menu (entry point)

`main()` creates the folders, loads the data, then loops on the menu until the user picks 0. A dictionary `actions` maps each typed choice to the function to run.

| Menu option | Function |
|---|---|
| 1 Add applicant | `add_applicant` - asks with validation, evaluates, saves to the file at once |
| 2 View all | `view_all` |
| 3 Search by ID | `search_applicant` |
| 4 Summary | `show_summary` |
| 5 Average income | `show_average_income` |
| 6 Compare thresholds | `run_threshold_comparison` (uses `threshold_list`: current -10, -5, 0, +5, +10) |
| 7 Charts | `make_charts` |
| 8 Text report | `save_report` |
| 9 Reset data | `reset_data` - asks you to type YES first |
| 0 Exit | leaves the loop |

`show_menu()` prints the menu. The loop catches `InvalidInputError`, `OSError`, `KeyboardInterrupt` and `EOFError`, so bad input never crashes the program.

---

## run_tests.py - the test table

Runs 25 test cases against the real functions. Each one compares the **actual** result with the **expected** result and prints PASS or FAIL. Groups of tests:
- calculation tests (normal and boundary, for example DTI exactly at the limit)
- validation tests (invalid IDs and amounts)
- search tests
- file tests (save and load)
- dataset test (same data for the same group, at least 30 records)
- menu test (runs the whole program with typed input)

Run it with `python run_tests.py`. This is the test table for the report.

---

## gui.py - optional window version (not in the zip)

A Tkinter window with four tabs (Applicants, Summary, Charts, Report), plus a filter and clickable column sorting on the applicants table. It reuses `models.py`, `utils.py` and `analysis.py` without changes. The guidelines forbid GUI frameworks, so do not submit it.

---

## Where each required concept is used

| Concept | Where |
|---|---|
| Functions and modules | `utils.py`, `analysis.py`, `main.py` |
| Classes, inheritance, composition | `models.py` |
| List | `LoanPortfolio.applications` |
| Dictionary | `LoanPortfolio.by_id`, `actions` in `main.py` |
| Tuple | sample records from `generate_sample_data` |
| Set | `existing_ids()` |
| Strings | `validate_id`, `validate_amount`, f-strings in `print_table` |
| File handling | CSV in `save_applicants` / `load_applicants`, report in `write_text_report` |
| Exceptions | `ValueError`, `FileNotFoundError`, `KeyError`, `ZeroDivisionError`, `OSError` plus custom `InvalidInputError` |
| NumPy | `summary_statistics`, `average_income_by_decision`, `compare_thresholds` |
| Matplotlib | four charts in `analysis.py` |
