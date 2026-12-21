"""
models.py - the CLASSES of the project.

A class is a blueprint. An "object" is one thing built from the blueprint.
Example: Applicant is the blueprint; "A01 earning 60000" is one object.

Contents:
    InvalidInputError  - our own custom exception (error type)
    Applicant          - one person's raw numbers (class 1)
    LoanApplication    - an Applicant that also gets a decision (class 2, INHERITANCE)
    LoanPortfolio      - a collection of LoanApplications (class 3, COMPOSITION)
"""


class InvalidInputError(Exception):
    """Custom exception: raised whenever the user types something unacceptable.

    It does nothing special; it simply gives us our own named error type so we
    can catch *only* our own validation problems with `except InvalidInputError`.
    """
    pass


class Applicant:
    """Stores the basic facts about one loan applicant."""

    def __init__(self, applicant_id, income, monthly_debt, requested_payment):
        """__init__ runs automatically when we write Applicant(...).
        'self' means "this particular object"; we attach the data to it."""
        self.applicant_id = applicant_id
        self.income = income
        self.monthly_debt = monthly_debt
        self.requested_payment = requested_payment

    def calculate_dti(self):
        """Return the debt-to-income ratio as a percentage.

        Formula from the card:
            (existing debt payment + requested payment) / income * 100
        If income were 0 Python raises ZeroDivisionError (handled by caller).
        """
        return (self.monthly_debt + self.requested_payment) / self.income * 100

    def to_row(self):
        """Return the applicant as a list, ready to be written into a CSV row."""
        return [self.applicant_id, self.income, self.monthly_debt,
                self.requested_payment]


class LoanApplication(Applicant):
    """An Applicant that also has a decision and reasons.

    INHERITANCE: writing (Applicant) means LoanApplication automatically has
    everything Applicant has (the 4 fields, calculate_dti, to_row) and we only
    add what is new.
    """

    def __init__(self, applicant_id, income, monthly_debt, requested_payment):
        # super().__init__ runs the parent's __init__ so the 4 fields are set
        super().__init__(applicant_id, income, monthly_debt, requested_payment)
        self.dti = 0.0
        self.decision = "PENDING"
        self.reasons = []          # a list of text sentences explaining why

    def evaluate(self, threshold):
        """Apply the threshold rule and fill in dti, decision and reasons.

        Rule: APPROVED if DTI <= threshold, otherwise REJECTED.
        """
        self.reasons = []
        try:
            self.dti = self.calculate_dti()
        except ZeroDivisionError:
            # Income of zero can never qualify. (Validation normally blocks
            # this, but a good program defends itself twice.)
            self.dti = float("inf")
            self.decision = "REJECTED"
            self.reasons.append("Income is zero, so the ratio cannot be calculated.")
            return self.decision

        if self.dti <= threshold:
            self.decision = "APPROVED"
            self.reasons.append(
                f"DTI {self.dti:.2f}% is within the {threshold}% limit.")
            self.reasons.append(
                f"Room left under the limit: {threshold - self.dti:.2f} percentage points.")
        else:
            self.decision = "REJECTED"
            self.reasons.append(
                f"DTI {self.dti:.2f}% is above the {threshold}% limit "
                f"(over by {self.dti - threshold:.2f} points).")
            debt_only = self.monthly_debt / self.income * 100
            if debt_only > threshold:
                self.reasons.append(
                    f"Existing debt alone is already {debt_only:.2f}% of income.")
            else:
                max_payment = self.income * threshold / 100 - self.monthly_debt
                self.reasons.append(
                    f"Highest monthly payment that would pass: {max_payment:,.2f}.")
        return self.decision


class LoanPortfolio:
    """Holds ALL applications together and answers questions about them.

    COMPOSITION: a LoanPortfolio is *made of* LoanApplication objects
    (it "has" a list of them) rather than being one.
    """

    def __init__(self, threshold):
        self.threshold = threshold
        self.applications = []     # LIST  : keeps the order of entry
        self.by_id = {}            # DICT  : ID -> application, for fast search

    def add(self, application):
        """Evaluate an application and store it. Refuse duplicate IDs."""
        if application.applicant_id in self.by_id:
            raise InvalidInputError(
                f"ID {application.applicant_id} already exists.")
        application.evaluate(self.threshold)
        self.applications.append(application)
        self.by_id[application.applicant_id] = application

    def find(self, applicant_id):
        """Look up one applicant by ID. Returns None if there is no such ID."""
        try:
            return self.by_id[applicant_id.strip().upper()]
        except KeyError:               # the dictionary has no such key
            return None

    def existing_ids(self):
        """Return the set of IDs already used (a SET has no duplicates)."""
        return set(self.by_id)

    def count_by_decision(self):
        """Return a dict like {'APPROVED': 12, 'REJECTED': 28}."""
        counts = {"APPROVED": 0, "REJECTED": 0}
        for application in self.applications:
            counts[application.decision] += 1
        return counts

    def clear(self):
        """Remove every record (used when regenerating sample data)."""
        self.applications = []
        self.by_id = {}
