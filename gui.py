"""
gui.py - Tkinter window for the same project. Run with:   python gui.py

It reuses models.py, utils.py and analysis.py unchanged; only the input and
output (windows instead of input()/print()) are new.
"""
import os
import tkinter as tk
from tkinter import messagebox, ttk

import config
from analysis import (average_income_by_decision, chart_decision_counts,
                      chart_dti_histogram, chart_income_vs_dti,
                      chart_threshold_comparison, compare_thresholds,
                      summary_statistics, write_text_report)
from models import InvalidInputError, LoanApplication
from utils import (ensure_folders, generate_sample_data, load_applicants,
                   save_applicants, validate_amount, validate_id)

COLUMNS = ("id", "income", "debt", "request", "dti", "decision")
HEADINGS = ("ID", "Income", "Monthly debt", "Requested", "DTI %", "Decision")

# For sorting: column name -> function that picks the value to sort by
SORT_KEYS = {
    "id": lambda a: a.applicant_id,
    "income": lambda a: a.income,
    "debt": lambda a: a.monthly_debt,
    "request": lambda a: a.requested_payment,
    "dti": lambda a: a.dti,
    "decision": lambda a: a.decision,
}


def threshold_list():
    return [config.THRESHOLD + step for step in (-10, -5, 0, 5, 10)]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"Loan Eligibility Assessment - Group {config.GROUP_NUMBER} "
                   f"(threshold {config.THRESHOLD}% DTI)")
        self.geometry("900x620")
        ensure_folders()
        self.portfolio = load_applicants(config.DATA_FILE, config.THRESHOLD,
                                         config.GROUP_NUMBER, config.NUM_RECORDS)
        self.chart_image = None            # keep a reference or Tk drops the image
        self.sort_column = None            # which column the table is sorted by
        self.sort_descending = False

        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=8, pady=8)
        self.build_applicants_tab(tabs)
        self.build_summary_tab(tabs)
        self.build_charts_tab(tabs)
        self.build_report_tab(tabs)
        tabs.bind("<<NotebookTabChanged>>", lambda e: self.refresh_summary())
        self.refresh_table()
        ttk.Label(self, text="Fictional, educational screening only - "
                  "not a real lending decision.").pack(pady=(0, 6))

    # ------------------------------------------------------------ applicants
    def build_applicants_tab(self, tabs):
        tab = ttk.Frame(tabs)
        tabs.add(tab, text="Applicants")

        form = ttk.LabelFrame(tab, text="Add applicant")
        form.pack(fill="x", padx=6, pady=6)
        self.fields = {}
        for col, (key, label) in enumerate((("id", "ID (e.g. A41)"),
                                            ("income", "Monthly income"),
                                            ("debt", "Existing monthly debt"),
                                            ("request", "Requested payment"))):
            ttk.Label(form, text=label).grid(row=0, column=col, padx=6, sticky="w")
            entry = ttk.Entry(form, width=18)
            entry.grid(row=1, column=col, padx=6, pady=(0, 6))
            self.fields[key] = entry
        ttk.Button(form, text="Add & evaluate", command=self.add_applicant
                   ).grid(row=1, column=4, padx=6, pady=(0, 6))

        bar = ttk.Frame(tab)
        bar.pack(fill="x", padx=6)
        ttk.Label(bar, text="Search ID:").pack(side="left")
        self.search_var = tk.StringVar()
        ttk.Entry(bar, textvariable=self.search_var, width=14).pack(side="left", padx=4)
        ttk.Button(bar, text="Search", command=self.search).pack(side="left")
        ttk.Button(bar, text="Show all", command=self.show_all).pack(side="left", padx=4)
        ttk.Label(bar, text="Show:").pack(side="left", padx=(12, 2))
        self.filter_var = tk.StringVar(value="All")
        box = ttk.Combobox(bar, textvariable=self.filter_var, width=10, state="readonly",
                           values=("All", "APPROVED", "REJECTED"))
        box.pack(side="left")
        box.bind("<<ComboboxSelected>>", lambda e: self.refresh_table())
        ttk.Button(bar, text="Reset to sample data", command=self.reset_data
                   ).pack(side="right")

        self.table = ttk.Treeview(tab, columns=COLUMNS, show="headings", height=12)
        for col, heading in zip(COLUMNS, HEADINGS):
            self.table.heading(col, text=heading, command=lambda c=col: self.sort_by(c))
            self.table.column(col, width=110, anchor="e" if col not in ("id", "decision") else "w")
        self.table.tag_configure("APPROVED", foreground="#2e8b57")
        self.table.tag_configure("REJECTED", foreground="#c0392b")
        self.table.pack(fill="both", expand=True, padx=6, pady=6)
        self.table.bind("<<TreeviewSelect>>", self.show_details)

        self.details = tk.Text(tab, height=7, state="disabled", bg="#f5f6f8")
        self.details.pack(fill="x", padx=6, pady=(0, 6))

    def sort_by(self, column):
        """Click a column heading: sort by it; click again to reverse."""
        self.sort_descending = (column == self.sort_column) and not self.sort_descending
        self.sort_column = column
        self.refresh_table()

    def refresh_table(self, applications=None):
        shown = list(self.portfolio.applications if applications is None else applications)
        if self.filter_var.get() != "All":                       # filter
            shown = [a for a in shown if a.decision == self.filter_var.get()]
        if self.sort_column:                                     # sort
            shown.sort(key=SORT_KEYS[self.sort_column], reverse=self.sort_descending)
        self.table.delete(*self.table.get_children())
        for a in shown:
            self.table.insert("", "end", iid=a.applicant_id, tags=(a.decision,), values=(
                a.applicant_id, f"{a.income:,.2f}", f"{a.monthly_debt:,.2f}",
                f"{a.requested_payment:,.2f}", f"{a.dti:.2f}", a.decision))

    def set_details(self, text):
        self.details.config(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("end", text)
        self.details.config(state="disabled")

    def show_application(self, a):
        lines = [f"Applicant {a.applicant_id}: {a.decision}",
                 f"Income {a.income:,.2f} | Debt {a.monthly_debt:,.2f} | "
                 f"Requested {a.requested_payment:,.2f}",
                 f"Debt-to-income {a.dti:.2f}% (limit {config.THRESHOLD}%)", "Reasons:"]
        lines += [f"  - {r}" for r in a.reasons]
        self.set_details("\n".join(lines))

    def show_details(self, _event=None):
        selected = self.table.selection()
        if selected:
            self.show_application(self.portfolio.by_id[selected[0]])

    def add_applicant(self):
        try:
            applicant_id = validate_id(self.fields["id"].get(), self.portfolio.existing_ids())
            income = validate_amount(self.fields["income"].get(), "Income")
            debt = validate_amount(self.fields["debt"].get(), "Monthly debt", True)
            request = validate_amount(self.fields["request"].get(), "Requested payment")
            application = LoanApplication(applicant_id, income, debt, request)
            self.portfolio.add(application)
            save_applicants(self.portfolio, config.DATA_FILE)
        except InvalidInputError as error:
            messagebox.showerror("Invalid input", str(error))
            return
        except OSError as error:
            messagebox.showerror("File problem", str(error))
            return
        for entry in self.fields.values():
            entry.delete(0, "end")
        self.refresh_table()
        self.table.selection_set(applicant_id)
        self.table.see(applicant_id)
        self.show_application(application)

    def search(self):
        found = self.portfolio.find(self.search_var.get())
        if found is None:
            messagebox.showinfo("Search", f"No applicant with ID "
                                f"'{self.search_var.get().strip().upper()}' was found.")
            return
        self.refresh_table([found])
        self.table.selection_set(found.applicant_id)

    def show_all(self):
        self.search_var.set("")
        self.filter_var.set("All")
        self.refresh_table()

    def reset_data(self):
        if not messagebox.askyesno("Reset", "This deletes ALL current records and "
                                   "rebuilds the sample data. Continue?"):
            return
        self.portfolio.clear()
        for record in generate_sample_data(config.GROUP_NUMBER, config.NUM_RECORDS):
            self.portfolio.add(LoanApplication(*record))
        save_applicants(self.portfolio, config.DATA_FILE)
        self.show_all()
        self.set_details("")

    # --------------------------------------------------------------- summary
    def build_summary_tab(self, tabs):
        tab = ttk.Frame(tabs)
        tabs.add(tab, text="Summary")
        self.summary_text = tk.Text(tab, state="disabled", font=("Consolas", 11), bg="#f5f6f8")
        self.summary_text.pack(fill="both", expand=True, padx=6, pady=6)

    def refresh_summary(self):
        lines = []
        stats = summary_statistics(self.portfolio)
        if stats is None:
            lines.append("No records yet.")
        else:
            lines += ["SUMMARY",
                      f"  Threshold          : {self.portfolio.threshold}%",
                      f"  Total applicants   : {stats['total']}",
                      f"  Approved           : {stats['approved']} ({stats['approval_rate']:.1f}%)",
                      f"  Rejected           : {stats['rejected']}",
                      f"  Mean DTI           : {stats['mean_dti']:.2f}%",
                      f"  Median DTI         : {stats['median_dti']:.2f}%",
                      f"  Std deviation      : {stats['std_dti']:.2f}",
                      f"  Lowest / highest   : {stats['min_dti']:.2f}% / {stats['max_dti']:.2f}%"]
            if stats["correlation"] is not None:
                lines.append(f"  Income-DTI correl. : {stats['correlation']:.3f}")
            lines += ["", "AVERAGE INCOME BY DECISION"]
            for decision, value in average_income_by_decision(self.portfolio).items():
                lines.append(f"  {decision:<9}: {'no applicants' if value is None else f'{value:,.2f}'}")
            lines += ["", "COMPARE THRESHOLDS",
                      f"{'Threshold':>10}{'Approved':>10}{'Rejected':>10}{'Approval %':>12}"]
            total = len(self.portfolio.applications)
            for t, approved, rejected in compare_thresholds(self.portfolio, threshold_list()):
                marker = "  <- current" if t == config.THRESHOLD else ""
                lines.append(f"{t:>9}%{approved:>10}{rejected:>10}"
                             f"{approved / total * 100:>11.1f}%{marker}")
        self.summary_text.config(state="normal")
        self.summary_text.delete("1.0", "end")
        self.summary_text.insert("end", "\n".join(lines))
        self.summary_text.config(state="disabled")

    # ---------------------------------------------------------------- charts
    def build_charts_tab(self, tabs):
        tab = ttk.Frame(tabs)
        tabs.add(tab, text="Charts")
        bar = ttk.Frame(tab)
        bar.pack(fill="x", padx=6, pady=6)
        self.chart_makers = {
            "Decision counts": lambda: chart_decision_counts(self.portfolio, config.CHARTS_DIR),
            "DTI histogram": lambda: chart_dti_histogram(self.portfolio, config.CHARTS_DIR),
            "Income vs DTI": lambda: chart_income_vs_dti(self.portfolio, config.CHARTS_DIR),
            "Threshold comparison": lambda: chart_threshold_comparison(
                self.portfolio, threshold_list(), config.CHARTS_DIR),
        }
        for name in self.chart_makers:
            ttk.Button(bar, text=name, command=lambda n=name: self.show_chart(n)
                       ).pack(side="left", padx=2)
        self.chart_label = ttk.Label(tab, text="Pick a chart. It is also saved in charts/.")
        self.chart_label.pack(expand=True)

    def show_chart(self, name):
        if not self.portfolio.applications:
            messagebox.showinfo("Charts", "No records yet, nothing to plot.")
            return
        try:
            path = self.chart_makers[name]()
            self.chart_image = tk.PhotoImage(file=path)
        except (OSError, tk.TclError) as error:
            messagebox.showerror("Chart problem", str(error))
            return
        self.chart_label.config(image=self.chart_image, text="")

    # ---------------------------------------------------------------- report
    def build_report_tab(self, tabs):
        tab = ttk.Frame(tabs)
        tabs.add(tab, text="Report")
        ttk.Button(tab, text="Save and show report", command=self.save_report
                   ).pack(anchor="w", padx=6, pady=6)
        self.report_text = tk.Text(tab, state="disabled", font=("Consolas", 10), bg="#f5f6f8")
        self.report_text.pack(fill="both", expand=True, padx=6, pady=(0, 6))

    def save_report(self):
        try:
            path = write_text_report(self.portfolio, config.REPORT_FILE)
            with open(path) as file:
                content = file.read()
        except OSError as error:
            messagebox.showerror("File problem", str(error))
            return
        self.report_text.config(state="normal")
        self.report_text.delete("1.0", "end")
        self.report_text.insert("end", f"Saved: {os.path.abspath(path)}\n\n{content}")
        self.report_text.config(state="disabled")


if __name__ == "__main__":
    App().mainloop()
