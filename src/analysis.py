"""
analysis.py - NumPy calculations, Matplotlib charts and the text report.

NumPy gives us "arrays": lists of numbers that can be calculated on all at
once (mean, comparison, correlation) without writing loops.
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")                # draw straight into PNG files, no window
import matplotlib.pyplot as plt


def get_arrays(portfolio):
    """Convert the portfolio into three NumPy arrays: incomes, DTIs, approved?"""
    incomes = np.array([a.income for a in portfolio.applications])
    dtis = np.array([a.dti for a in portfolio.applications])
    approved = np.array([a.decision == "APPROVED" for a in portfolio.applications])
    return incomes, dtis, approved


def summary_statistics(portfolio):
    """Return a dictionary of summary numbers, or None if there is no data."""
    if not portfolio.applications:
        return None
    incomes, dtis, approved = get_arrays(portfolio)
    total = len(dtis)
    counts = portfolio.count_by_decision()
    try:
        approval_rate = counts["APPROVED"] / total * 100
    except ZeroDivisionError:        # cannot happen here, but we stay safe
        approval_rate = 0.0
    # correlation needs at least 2 records and some variation in both arrays
    if total >= 2 and incomes.std() > 0 and dtis.std() > 0:
        correlation = float(np.corrcoef(incomes, dtis)[0, 1])
    else:
        correlation = None
    return {
        "total": total,
        "approved": counts["APPROVED"],
        "rejected": counts["REJECTED"],
        "approval_rate": approval_rate,
        "mean_dti": float(np.mean(dtis)),
        "median_dti": float(np.median(dtis)),
        "std_dti": float(np.std(dtis)),
        "min_dti": float(np.min(dtis)),
        "max_dti": float(np.max(dtis)),
        "correlation": correlation,
    }


def average_income_by_decision(portfolio):
    """Return {'APPROVED': average income or None, 'REJECTED': ...}."""
    incomes, dtis, approved = get_arrays(portfolio) if portfolio.applications \
        else (np.array([]), np.array([]), np.array([], dtype=bool))
    result = {"APPROVED": None, "REJECTED": None}
    if approved.any():                       # at least one True
        result["APPROVED"] = float(incomes[approved].mean())   # boolean mask
    if (~approved).any():                    # ~ flips True/False
        result["REJECTED"] = float(incomes[~approved].mean())
    return result


def compare_thresholds(portfolio, thresholds):
    """For each threshold return a tuple (threshold, approved, rejected).

    `dtis <= t` compares EVERY DTI to t in one step (vectorised) and gives an
    array of True/False; np.sum counts the Trues.
    """
    _, dtis, _ = get_arrays(portfolio)
    total = len(dtis)
    results = []
    for t in thresholds:
        approved = int(np.sum(dtis <= t))
        results.append((t, approved, total - approved))
    return results


# ---------------------------- charts ---------------------------------------

def chart_decision_counts(portfolio, folder):
    """Bar chart: number of approved vs rejected applicants."""
    counts = portfolio.count_by_decision()
    plt.figure(figsize=(6, 4.5))
    bars = plt.bar(["Approved", "Rejected"],
                   [counts["APPROVED"], counts["REJECTED"]],
                   color=["#2e8b57", "#c0392b"], label="Applicants")
    for bar in bars:                         # write the number on each bar
        plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.2,
                 str(int(bar.get_height())), ha="center")
    plt.title(f"Loan Decisions (threshold {portfolio.threshold}%)")
    plt.xlabel("Decision")
    plt.ylabel("Number of applicants")
    plt.legend()
    path = os.path.join(folder, "decision_counts.png")
    plt.savefig(path, dpi=120, bbox_inches="tight")
    plt.close()
    return path


def chart_dti_histogram(portfolio, folder):
    """Histogram of DTI values with a vertical line at the threshold."""
    _, dtis, _ = get_arrays(portfolio)
    plt.figure(figsize=(7, 4.5))
    plt.hist(dtis, bins=10, color="#3b7dd8", edgecolor="white",
             label="Applicants")
    plt.axvline(portfolio.threshold, color="red", linestyle="--",
                label=f"Threshold {portfolio.threshold}%")
    plt.title("Distribution of Debt-to-Income Ratios")
    plt.xlabel("DTI (%)")
    plt.ylabel("Number of applicants")
    plt.legend()
    path = os.path.join(folder, "dti_histogram.png")
    plt.savefig(path, dpi=120, bbox_inches="tight")
    plt.close()
    return path


def chart_income_vs_dti(portfolio, folder):
    """Scatter plot of income against DTI, coloured by decision."""
    incomes, dtis, approved = get_arrays(portfolio)
    plt.figure(figsize=(7, 4.5))
    plt.scatter(incomes[approved], dtis[approved], color="#2e8b57",
                label="Approved")
    plt.scatter(incomes[~approved], dtis[~approved], color="#c0392b",
                label="Rejected")
    plt.axhline(portfolio.threshold, color="black", linestyle="--",
                label=f"Threshold {portfolio.threshold}%")
    plt.title("Monthly Income vs Debt-to-Income Ratio")
    plt.xlabel("Monthly income")
    plt.ylabel("DTI (%)")
    plt.legend()
    path = os.path.join(folder, "income_vs_dti.png")
    plt.savefig(path, dpi=120, bbox_inches="tight")
    plt.close()
    return path


def chart_threshold_comparison(portfolio, thresholds, folder):
    """Line chart: how approvals change when the threshold changes."""
    results = compare_thresholds(portfolio, thresholds)
    xs = [r[0] for r in results]
    plt.figure(figsize=(7, 4.5))
    plt.plot(xs, [r[1] for r in results], marker="o", color="#2e8b57",
             label="Approved")
    plt.plot(xs, [r[2] for r in results], marker="s", color="#c0392b",
             label="Rejected")
    plt.axvline(portfolio.threshold, color="grey", linestyle=":",
                label="Current threshold")
    plt.title("Effect of the Threshold on Decisions")
    plt.xlabel("Threshold (%)")
    plt.ylabel("Number of applicants")
    plt.legend()
    path = os.path.join(folder, "threshold_comparison.png")
    plt.savefig(path, dpi=120, bbox_inches="tight")
    plt.close()
    return path


# ---------------------------- text report ----------------------------------

def write_text_report(portfolio, path):
    """Write a plain-text summary report file. Returns the path."""
    stats = summary_statistics(portfolio)
    averages = average_income_by_decision(portfolio)
    with open(path, "w") as file:
        file.write("LOAN ELIGIBILITY ASSESSMENT - SUMMARY REPORT\n")
        file.write("(Fictional, educational screening only - not real lending)\n")
        file.write("=" * 60 + "\n")
        file.write(f"Threshold used : {portfolio.threshold}% debt-to-income\n")
        if stats is None:
            file.write("No applicant records available.\n")
            return path
        file.write(f"Applicants     : {stats['total']}\n")
        file.write(f"Approved       : {stats['approved']} "
                   f"({stats['approval_rate']:.1f}%)\n")
        file.write(f"Rejected       : {stats['rejected']}\n\n")
        file.write("DTI statistics (%)\n")
        file.write(f"  Mean {stats['mean_dti']:.2f} | Median {stats['median_dti']:.2f}"
                   f" | Std dev {stats['std_dti']:.2f}\n")
        file.write(f"  Min {stats['min_dti']:.2f} | Max {stats['max_dti']:.2f}\n")
        if stats["correlation"] is not None:
            file.write(f"  Correlation (income vs DTI): {stats['correlation']:.3f}\n")
        file.write("\nAverage income by decision\n")
        for decision, value in averages.items():
            text = "n/a" if value is None else f"{value:,.2f}"
            file.write(f"  {decision:<9}: {text}\n")
        file.write("\nDETAILED DECISIONS\n" + "-" * 60 + "\n")
        for app in portfolio.applications:
            file.write(f"{app.applicant_id:<6} income {app.income:>11,.2f} "
                       f"DTI {app.dti:>6.2f}%  {app.decision}\n")
            for reason in app.reasons:
                file.write(f"         - {reason}\n")
    return path
