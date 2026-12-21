"""
utils.py - helper FUNCTIONS: validation, data generation, files, printing.

A function is a named, reusable block of code:
    def name(parameters):   <- the things you give it
        ...
        return result       <- the thing it gives back
"""
import csv
import math
import os
import random

import config
from models import InvalidInputError, LoanApplication, LoanPortfolio


def ensure_folders():
    """Create the data, charts and reports folders if they do not exist yet."""
    for folder in (config.DATA_DIR, config.CHARTS_DIR, config.REPORTS_DIR):
        os.makedirs(folder, exist_ok=True)     # exist_ok: no error if present


def validate_id(text, existing_ids):
    """Clean and check an applicant ID. Return the cleaned ID or raise error."""
    cleaned = text.strip().upper()             # remove spaces, make UPPERCASE
    if cleaned == "":
        raise InvalidInputError("ID cannot be empty.")
    if not cleaned.isalnum():                  # only letters and digits allowed
        raise InvalidInputError("ID may contain only letters and digits.")
    if len(cleaned) > 10:
        raise InvalidInputError("ID must be 10 characters or fewer.")
    if cleaned in existing_ids:
        raise InvalidInputError(f"ID {cleaned} already exists.")
    return cleaned


def validate_amount(text, field_name, allow_zero=False):
    """Turn typed text into a positive number, or raise InvalidInputError."""
    cleaned = text.strip().replace(",", "")    # allow 60,000 as well as 60000
    if cleaned == "":
        raise InvalidInputError(f"{field_name} cannot be empty.")
    try:
        value = float(cleaned)                 # text -> decimal number
    except ValueError:                         # e.g. the user typed "abc"
        raise InvalidInputError(
            f"{field_name} must be a number (you typed '{text.strip()}').")
    if not math.isfinite(value):               # float() accepts "nan" and "inf"
        raise InvalidInputError(f"{field_name} must be a real number.")
    if value < 0 or (value == 0 and not allow_zero):
        raise InvalidInputError(f"{field_name} must be greater than zero.")
    if value > 10_000_000:
        raise InvalidInputError(f"{field_name} is unrealistically large.")
    return round(value, 2)


def ask_valid(prompt, validator, *extra):
    """Keep asking the user until `validator` accepts the answer.

    `validator` is itself a function (functions can be passed around like
    values). `*extra` forwards any additional arguments to it.
    """
    while True:
        text = input(prompt)
        try:
            return validator(text, *extra)
        except InvalidInputError as error:
            print(f"  Invalid input: {error} Please try again.")


def generate_sample_data(group_number, count):
    """Create `count` fake applicants. Returns a list of tuples.

    random.seed(G) makes the 'random' numbers the SAME every time for the same
    group number, but different for every other group.
    """
    random.seed(group_number)
    records = []
    for number in range(1, count + 1):
        applicant_id = f"A{number:02d}"                       # A01, A02, ...
        income = random.randrange(20000, 200001, 500)         # multiples of 500
        debt = int(round(income * random.uniform(0.0, 0.40), -2))
        request = max(500, int(round(income * random.uniform(0.05, 0.25), -2)))
        records.append((applicant_id, income, debt, request))  # a TUPLE
    return records


def save_applicants(portfolio, path):
    """Write all applicants to a CSV file (overwrites the old file)."""
    with open(path, "w", newline="") as file:   # 'with' closes the file for us
        writer = csv.writer(file)
        writer.writerow(["id", "income", "monthly_debt", "requested_payment"])
        for application in portfolio.applications:
            writer.writerow(application.to_row())


def load_applicants(path, threshold, group_number, count):
    """Read the CSV into a LoanPortfolio. Creates sample data on first run."""
    portfolio = LoanPortfolio(threshold)
    try:
        with open(path, newline="") as file:
            reader = csv.DictReader(file)       # each row becomes a dictionary
            for row_number, row in enumerate(reader, start=2):
                try:
                    application = LoanApplication(
                        row["id"].strip().upper(),
                        float(row["income"]),
                        float(row["monthly_debt"]),
                        float(row["requested_payment"]))
                    portfolio.add(application)
                except (KeyError, ValueError, InvalidInputError) as error:
                    print(f"  Skipped bad row {row_number} in file: {error!r}")
    except FileNotFoundError:
        print("  No data file found - creating sample data for the first run...")
        for record in generate_sample_data(group_number, count):
            portfolio.add(LoanApplication(*record))   # * unpacks the tuple
        save_applicants(portfolio, path)
    return portfolio


def print_table(applications):
    """Print a neat table of applications using f-string column formatting."""
    if not applications:
        print("  (no records to show)")
        return
    header = (f"{'ID':<8}{'Income':>14}{'Monthly debt':>14}"
              f"{'Requested':>12}{'DTI %':>9}  Decision")
    print(header)
    print("-" * len(header))
    for app in applications:
        print(f"{app.applicant_id:<8}{app.income:>14,.2f}"
              f"{app.monthly_debt:>14,.2f}{app.requested_payment:>12,.2f}"
              f"{app.dti:>9.2f}  {app.decision}")


def print_decision_details(application, threshold):
    """Print one application with the reasons behind its decision."""
    print(f"\n  Applicant ID        : {application.applicant_id}")
    print(f"  Monthly income      : {application.income:,.2f}")
    print(f"  Existing debt       : {application.monthly_debt:,.2f}")
    print(f"  Requested payment   : {application.requested_payment:,.2f}")
    print(f"  Debt-to-income      : {application.dti:.2f}%  (limit {threshold}%)")
    print(f"  DECISION            : {application.decision}")
    print("  Reasons:")
    for reason in application.reasons:
        print(f"    - {reason}")
