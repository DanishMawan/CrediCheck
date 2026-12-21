"""
run_tests.py - runs the test cases and prints the test table (Appendix A).

Run with:   python tests/run_tests.py
Each test calls a real function from the project with chosen input, compares
the ACTUAL result with the EXPECTED result and prints PASS or FAIL.
"""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import config
from models import InvalidInputError, LoanApplication, LoanPortfolio
from utils import load_applicants, save_applicants, validate_amount, validate_id

results = []       # list of (number, description, input, expected, actual, passed)


def record(description, test_input, expected, actual):
    """Store one test result."""
    passed = (str(expected) == str(actual))
    results.append((len(results) + 1, description, test_input, expected,
                    actual, "PASS" if passed else "FAIL"))


def run_evaluate(income, debt, request):
    """Helper: evaluate an application and return 'DTI / DECISION'."""
    app = LoanApplication("T", income, debt, request)
    app.evaluate(config.THRESHOLD)
    return f"{app.dti:.2f} / {app.decision}"


def amount_result(text, name="Income", allow_zero=False):
    """Helper: return the validated number or the name of the error raised."""
    try:
        return validate_amount(text, name, allow_zero)
    except InvalidInputError:
        return "InvalidInputError"


def id_result(text, existing):
    """Helper: return the cleaned ID or the name of the error raised."""
    try:
        return validate_id(text, existing)
    except InvalidInputError:
        return "InvalidInputError"


T = config.THRESHOLD
# ---- calculation tests (normal and boundary) ----
record("Normal case, approved", "income 60000, debt 10000, request 8000",
       "30.00 / APPROVED", run_evaluate(60000, 10000, 8000))
record("Normal case, rejected", "income 40000, debt 15000, request 10000",
       "62.50 / REJECTED", run_evaluate(40000, 15000, 10000))
record(f"Boundary: DTI exactly {T}%", f"income 100000, debt 20000, request {T*1000-20000}",
       f"{T:.2f} / APPROVED", run_evaluate(100000, 20000, T * 1000 - 20000))
record(f"Boundary: DTI just above {T}%", f"income 100000, debt 20000, request {T*1000-20000+100}",
       f"{T+0.1:.2f} / REJECTED", run_evaluate(100000, 20000, T * 1000 - 20000 + 100))
record("Zero existing debt", "income 50000, debt 0, request 5000",
       "10.00 / APPROVED", run_evaluate(50000, 0, 5000))
record("Income zero (defensive ZeroDivisionError)", "income 0, debt 100, request 100",
       "inf / REJECTED", run_evaluate(0, 100, 100))

# ---- validation tests (invalid) ----
record("Income typed as text", "'abc'", "InvalidInputError", amount_result("abc"))
record("Negative income", "'-500'", "InvalidInputError", amount_result("-500"))
record("Income zero", "'0'", "InvalidInputError", amount_result("0"))
record("Empty amount", "''", "InvalidInputError", amount_result("   "))
record("'nan' typed as amount", "'nan'", "InvalidInputError", amount_result("nan"))
record("Debt of 0 is allowed", "'0' with allow_zero", "0.0",
       amount_result("0", "Debt", True))
record("Commas and spaces cleaned", "' 60,000 '", "60000.0", amount_result(" 60,000 "))
record("Empty ID", "''", "InvalidInputError", id_result("  ", set()))
record("ID with symbols", "'A#1'", "InvalidInputError", id_result("A#1", set()))
record("Duplicate ID", "'a01' when A01 exists", "InvalidInputError",
       id_result("a01", {"A01"}))
record("ID cleaned to uppercase", "'  b07 '", "B07", id_result("  b07 ", set()))

# ---- search tests ----
portfolio = LoanPortfolio(T)
portfolio.add(LoanApplication("A01", 60000, 10000, 8000))
record("Search existing ID (lowercase typed)", "'a01'", "A01",
       portfolio.find("a01").applicant_id)
record("Search missing ID (KeyError handled)", "'ZZ9'", "None", portfolio.find("ZZ9"))

# ---- file tests ----
with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, "applicants.csv")
    loaded = load_applicants(path, T, config.GROUP_NUMBER, config.NUM_RECORDS)
    record("Missing data file is created on first run (FileNotFoundError)",
           "no file present", f"{config.NUM_RECORDS} records, file exists",
           f"{len(loaded.applications)} records, file exists"
           if os.path.exists(path) else "file missing")
    with open(path, "a") as f:
        f.write("BAD1,notanumber,1,1\n")
    loaded_again = load_applicants(path, T, config.GROUP_NUMBER, config.NUM_RECORDS)
    record("Corrupted CSV row is skipped (ValueError)", "row 'BAD1,notanumber,1,1'",
           f"{config.NUM_RECORDS} records", f"{len(loaded_again.applications)} records")
    loaded.add(LoanApplication("NEW1", 80000, 5000, 5000))
    save_applicants(loaded, path)
    reloaded = load_applicants(path, T, config.GROUP_NUMBER, config.NUM_RECORDS)
    record("Data persists between runs (save then load)", "add NEW1, save, reload",
           "NEW1 found", "NEW1 found" if reloaded.find("NEW1") else "NEW1 missing")

# ---- dataset test ----
from utils import generate_sample_data
first = generate_sample_data(config.GROUP_NUMBER, 40)
second = generate_sample_data(config.GROUP_NUMBER, 40)
record("Generator gives same data for same G (seeded)", "run twice",
       "identical", "identical" if first == second else "different")
record("Dataset has at least 30 records", "NUM_RECORDS", ">= 30",
       ">= 30" if len(first) >= 30 else "too few")

# ---- menu test (runs the whole program with typed input) ----
menu_run = subprocess.run(
    [sys.executable, os.path.join(config.BASE_DIR, "src", "main.py")], input="x\nabc\n7\n0\n", capture_output=True,
    text=True, cwd=config.BASE_DIR)
ok = ("Please type a number from 0 to 9." in menu_run.stdout
      and "Goodbye!" in menu_run.stdout and menu_run.returncode == 0)
record("Invalid menu choices do not crash; Exit works", "'x', 'abc', '7', '0'",
       "message shown, clean exit", "message shown, clean exit" if ok else "problem")

# ---- print the table ----
print(f"{'#':<3}{'Test description':<58}{'Result':<6}")
print("-" * 70)
for number, desc, inp, exp, act, status in results:
    print(f"{number:<3}{desc[:56]:<58}{status}")
    print(f"     input   : {inp}\n     expected: {exp}\n     actual  : {act}")
passed = sum(1 for r in results if r[-1] == "PASS")
print("-" * 70)
print(f"{passed} of {len(results)} tests passed.")
