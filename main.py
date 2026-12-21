"""
main.py - the ENTRY POINT. Run with:   python main.py

It shows a menu, asks what you want, and calls the right function. The menu
repeats (a loop) until you choose 0 (Exit).
"""
import config
from analysis import (average_income_by_decision, chart_decision_counts,
                      chart_dti_histogram, chart_income_vs_dti,
                      chart_threshold_comparison, compare_thresholds,
                      summary_statistics, write_text_report)
from models import InvalidInputError, LoanApplication
from utils import (ask_valid, ensure_folders, generate_sample_data,
                   load_applicants, print_decision_details, print_table,
                   save_applicants, validate_amount, validate_id)


def show_menu():
    """Print the list of options."""
    print("\n" + "=" * 52)
    print("   LOAN ELIGIBILITY ASSESSMENT SYSTEM")
    print(f"   Group {config.GROUP_NUMBER} | Threshold {config.THRESHOLD}% DTI")
    print("   (fictional - educational use only)")
    print("=" * 52)
    print(" 1. Add a new applicant")
    print(" 2. View all applicants")
    print(" 3. Search applicant by ID")
    print(" 4. Summary counts and statistics")
    print(" 5. Average income by decision")
    print(" 6. Compare thresholds")
    print(" 7. Create charts (PNG)")
    print(" 8. Save text report")
    print(" 9. Reset to fresh sample data")
    print(" 0. Exit")


def add_applicant(portfolio):
    """Option 1: read, validate, evaluate and save a new applicant."""
    print("\n--- Add applicant ---")
    applicant_id = ask_valid("Applicant ID (e.g. A41): ", validate_id,
                             portfolio.existing_ids())
    income = ask_valid("Monthly income: ", validate_amount, "Income")
    debt = ask_valid("Existing monthly debt payment (0 if none): ",
                     validate_amount, "Monthly debt", True)
    request = ask_valid("Requested monthly payment: ", validate_amount,
                        "Requested payment")
    application = LoanApplication(applicant_id, income, debt, request)
    portfolio.add(application)
    save_applicants(portfolio, config.DATA_FILE)       # persist immediately
    print_decision_details(application, portfolio.threshold)
    print("  (Saved to file.)")


def view_all(portfolio):
    """Option 2: show every applicant in a table."""
    print("\n--- All applicants ---")
    print_table(portfolio.applications)


def search_applicant(portfolio):
    """Option 3: find one applicant and show the reasons."""
    print("\n--- Search applicant ---")
    wanted = input("Enter applicant ID: ")
    application = portfolio.find(wanted)
    if application is None:
        print(f"  No applicant with ID '{wanted.strip().upper()}' was found.")
    else:
        print_decision_details(application, portfolio.threshold)


def show_summary(portfolio):
    """Option 4: counts and NumPy statistics."""
    stats = summary_statistics(portfolio)
    print("\n--- Summary ---")
    if stats is None:
        print("  No records yet.")
        return
    print(f"  Threshold          : {portfolio.threshold}%")
    print(f"  Total applicants   : {stats['total']}")
    print(f"  Approved           : {stats['approved']} ({stats['approval_rate']:.1f}%)")
    print(f"  Rejected           : {stats['rejected']}")
    print(f"  Mean DTI           : {stats['mean_dti']:.2f}%")
    print(f"  Median DTI         : {stats['median_dti']:.2f}%")
    print(f"  Std deviation      : {stats['std_dti']:.2f}")
    print(f"  Lowest / highest   : {stats['min_dti']:.2f}% / {stats['max_dti']:.2f}%")
    if stats["correlation"] is not None:
        print(f"  Income-DTI correl. : {stats['correlation']:.3f}")


def show_average_income(portfolio):
    """Option 5: average income of approved vs rejected applicants."""
    print("\n--- Average income by decision ---")
    for decision, value in average_income_by_decision(portfolio).items():
        text = "no applicants" if value is None else f"{value:,.2f}"
        print(f"  {decision:<9}: {text}")


def threshold_list():
    """Return the thresholds to compare: current -10, -5, 0, +5, +10."""
    return [config.THRESHOLD + step for step in (-10, -5, 0, 5, 10)]


def run_threshold_comparison(portfolio):
    """Option 6: show how many would pass at different thresholds."""
    print("\n--- Compare thresholds ---")
    if not portfolio.applications:
        print("  No records yet.")
        return
    total = len(portfolio.applications)
    print(f"{'Threshold':>10}{'Approved':>10}{'Rejected':>10}{'Approval %':>12}")
    for t, approved, rejected in compare_thresholds(portfolio, threshold_list()):
        marker = "  <- current" if t == config.THRESHOLD else ""
        print(f"{t:>9}%{approved:>10}{rejected:>10}"
              f"{approved / total * 100:>11.1f}%{marker}")


def make_charts(portfolio):
    """Option 7: create all four PNG charts."""
    print("\n--- Creating charts ---")
    if not portfolio.applications:
        print("  No records yet, nothing to plot.")
        return
    paths = [
        chart_decision_counts(portfolio, config.CHARTS_DIR),
        chart_dti_histogram(portfolio, config.CHARTS_DIR),
        chart_income_vs_dti(portfolio, config.CHARTS_DIR),
        chart_threshold_comparison(portfolio, threshold_list(), config.CHARTS_DIR),
    ]
    for path in paths:
        print(f"  Saved: {path}")


def save_report(portfolio):
    """Option 8: write the text report file."""
    path = write_text_report(portfolio, config.REPORT_FILE)
    print(f"\n  Report saved: {path}")


def reset_data(portfolio):
    """Option 9: throw away all records and rebuild the sample dataset."""
    answer = input("This deletes ALL current records. Type YES to continue: ")
    if answer.strip().upper() != "YES":
        print("  Cancelled.")
        return
    portfolio.clear()
    for record in generate_sample_data(config.GROUP_NUMBER, config.NUM_RECORDS):
        portfolio.add(LoanApplication(*record))
    save_applicants(portfolio, config.DATA_FILE)
    print(f"  Fresh sample data created ({len(portfolio.applications)} records).")


def main():
    """Set everything up, then loop on the menu until the user exits."""
    ensure_folders()
    portfolio = load_applicants(config.DATA_FILE, config.THRESHOLD,
                                config.GROUP_NUMBER, config.NUM_RECORDS)
    print(f"Loaded {len(portfolio.applications)} applicant records.")

    # a DICTIONARY that maps the typed choice to the function to run
    actions = {
        "1": add_applicant, "2": view_all, "3": search_applicant,
        "4": show_summary, "5": show_average_income,
        "6": run_threshold_comparison, "7": make_charts,
        "8": save_report, "9": reset_data,
    }

    while True:
        show_menu()
        try:
            choice = input("Choose an option (0-9): ").strip()
            if choice == "0":
                print("Goodbye!")
                break
            if choice in actions:
                actions[choice](portfolio)
            else:
                print("  Please type a number from 0 to 9.")
        except InvalidInputError as error:
            print(f"  Invalid input: {error}")
        except OSError as error:            # file could not be written/read
            print(f"  File problem: {error}")
        except (KeyboardInterrupt, EOFError):
            print("\nInput closed - exiting safely. Goodbye!")
            break


if __name__ == "__main__":
    main()
