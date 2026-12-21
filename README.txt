LOAN ELIGIBILITY ASSESSMENT SYSTEM  -  BS FinTech, Programming Fundamentals
Project 11  |  Group number G = see config.py (GROUP_NUMBER)
Members: <Name 1 / Reg. No.>   <Name 2 / Reg. No.>

(Fictional, rule-based screening tool. Educational only - not a real lending decision.)

HOW TO RUN
1. Install Python 3 plus the packages numpy and matplotlib
   (pip install numpy matplotlib).
2. Open a terminal in the project root and type:   python src/main.py
   Or, for the window (Tkinter) version:   python src/gui.py
3. On the first run the program creates the folders data/, charts/ and reports/
   and generates 40 sample applicants (random.seed(G)) in data/applicants.csv.

MENU GUIDE
 1  Add a new applicant (validated, evaluated, saved to the CSV file at once)
 2  View all applicants in a table
 3  Search an applicant by ID and see the decision reasons
 4  Summary counts and NumPy statistics
 5  Average income of approved vs rejected applicants
 6  Compare thresholds (current -10, -5, 0, +5, +10)
 7  Create 4 charts as PNG files in charts/
 8  Save a text report in reports/summary_report.txt
 9  Reset to fresh sample data (asks for confirmation)
 0  Exit

FILES
 src/main.py       menu and program flow (entry point)
 src/config.py     group number, threshold, folder and file names
 src/models.py     classes: InvalidInputError, Applicant, LoanApplication, LoanPortfolio
 src/utils.py      validation, data generation, file saving/loading, printing
 src/analysis.py   NumPy statistics, Matplotlib charts, text report
 src/gui.py        Tkinter window version of the menu (python src/gui.py)
 tests/run_tests.py  runs the test table (python tests/run_tests.py)

RULES AND ASSUMPTIONS
 DTI % = (existing monthly debt + requested monthly payment) / monthly income x 100
 Threshold = 30 + G (%). Decision: APPROVED if DTI <= threshold, else REJECTED.
 Income and requested payment must be > 0; existing debt may be 0.
 Applicant IDs are unique, letters/digits only, stored in UPPERCASE.
 Delete the data/ folder to start again from freshly generated sample data.
