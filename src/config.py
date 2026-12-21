"""
config.py - all the "settings" of the project live here, in ONE place.

If your teacher says "change the threshold" or "use a different data file",
this is the first file you open.
"""
import os

# ---------------------------------------------------------------------------
# !!! CHANGE THIS to YOUR real group number (e.g. 7). Everything unique to
# your group (threshold, random data, charts) is built from this one number.
# ---------------------------------------------------------------------------
GROUP_NUMBER = 1

# The project card says: Threshold = 30 + G %
THRESHOLD = 30 + GROUP_NUMBER

# How many sample applicants the data generator creates (needs to be >= 30)
NUM_RECORDS = 40

# Folder paths. __file__ is "this file", so BASE_DIR is the project folder.
# This makes the program work no matter where you start it from.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CHARTS_DIR = os.path.join(BASE_DIR, "charts")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

DATA_FILE = os.path.join(DATA_DIR, "applicants.csv")
REPORT_FILE = os.path.join(REPORTS_DIR, "summary_report.txt")
