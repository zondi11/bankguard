"""
BankGuard Credit Risk Scoring Engine
Author: Sithembele Zondi

Analyses loan applications and calculates a credit risk score based on
income, existing debt, credit score, and debt-to-income ratio.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "bankguard.db")


def get_connection():
    """Connect to the BankGuard database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def calculate_debt_to_income(monthly_income, existing_debt, loan_amount):
    """Calculate debt-to-income ratio including the new loan repayment estimate."""
    if monthly_income <= 0:
        return 100
    estimated_monthly_repayment = loan_amount / 36  # assume 3 year term
    total_monthly_debt = (existing_debt / 36) + estimated_monthly_repayment
    ratio = (total_monthly_debt / monthly_income) * 100
    return round(ratio, 1)


def score_credit_history(credit_score):
    """Score based on credit bureau score (300-850 range)."""
    if credit_score >= 700:
        return 0
    elif credit_score >= 650:
        return 15
    elif credit_score >= 600:
        return 30
    elif credit_score >= 550:
        return 45
    else:
        return 60


def score_employment(employment_status):
    """Score based on employment stability."""
    scores = {
        'Employed': 0,
        'Self-Employed': 15,
        'Retired': 20,
        'Unemployed': 50
    }
    return scores.get(employment_status, 25)


def score_debt_to_income(dti_ratio):
    """Score based on debt-to-income ratio."""
    if dti_ratio < 20:
        return 0
    elif dti_ratio < 35:
        return 10
    elif dti_ratio < 50:
        return 25
    else:
        return 40


def categorise_risk(score):
    """Convert numeric score into a risk category."""
    if score < 30:
        return "Low"
    elif score < 60:
        return "Medium"
    else:
        return "High"


def analyse_loan_application(conn, loan):
    """Calculate full risk score for a single loan application."""
    customer = conn.execute(
        'SELECT * FROM customers WHERE customer_id = ?',
        (loan['customer_id'],)
    ).fetchone()

    dti_ratio = calculate_debt_to_income(
        customer['monthly_income'],
        loan['existing_debt'],
        loan['loan_amount']
    )

    credit_component = score_credit_history(loan['credit_score'])
    employment_component = score_employment(customer['employment_status'])
    dti_component = score_debt_to_income(dti_ratio)

    total_score = credit_component + employment_component + dti_component
    total_score = min(total_score, 100)

    risk_category = categorise_risk(total_score)

    return total_score, risk_category, dti_ratio


def run_credit_analysis():
    """Run credit risk analysis on every loan application."""
    conn = get_connection()
    loans = conn.execute('SELECT * FROM loan_applications').fetchall()

    print("=" * 65)
    print("   BANKGUARD CREDIT RISK SCORING ENGINE")
    print("=" * 65)
    print(f"\nAnalysing {len(loans)} loan applications...\n")

    for loan in loans:
        score, category, dti = analyse_loan_application(conn, loan)

        customer = conn.execute(
            'SELECT first_name, last_name FROM customers WHERE customer_id = ?',
            (loan['customer_id'],)
        ).fetchone()

        print(f"Loan #{loan['loan_id']} - {customer['first_name']} {customer['last_name']}")
        print(f"    Amount: R{loan['loan_amount']:,.2f} | DTI Ratio: {dti}%")
        print(f"    Risk Score: {score} | Category: {category}")
        print()

        conn.execute('''
            UPDATE loan_applications
            SET risk_score = ?, risk_category = ?
            WHERE loan_id = ?
        ''', (score, category, loan['loan_id']))

    conn.commit()

    summary = conn.execute('''
        SELECT risk_category, COUNT(*) as count
        FROM loan_applications
        GROUP BY risk_category
    ''').fetchall()

    print("=" * 65)
    print("   ANALYSIS COMPLETE")
    for row in summary:
        print(f"   {row['risk_category']} Risk: {row['count']} applications")
    print("=" * 65)

    conn.close()


if __name__ == "__main__":
    run_credit_analysis()
