"""
BankGuard Fraud Detection Engine
Author: Sithembele Zondi

Analyses transaction data and applies rule-based fraud detection logic,
calculating a risk score for each transaction based on multiple risk factors.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "bankguard.db")


def get_connection():
    """Connect to the BankGuard database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_account_average(conn, account_id):
    """Calculate the average transaction amount for an account, excluding flagged ones."""
    result = conn.execute('''
        SELECT AVG(amount) as avg_amount
        FROM transactions
        WHERE account_id = ? AND is_flagged = 0
    ''', (account_id,)).fetchone()
    return result['avg_amount'] if result['avg_amount'] else 0


def check_large_amount(amount, avg_amount):
    """Rule 1: Flag if amount exceeds 5x the account's average."""
    if avg_amount > 0 and amount > (avg_amount * 5):
        return True, 30, "Large Amount - exceeds 5x account average"
    return False, 0, None


def check_odd_hour(transaction_date):
    """Rule 2: Flag if transaction occurs between midnight and 5am."""
    dt = datetime.strptime(transaction_date, "%Y-%m-%d %H:%M:%S")
    if 0 <= dt.hour < 5:
        return True, 20, "Odd Hour - transaction between 00:00 and 05:00"
    return False, 0, None


def check_geographic_anomaly(location, customer_address):
    """Rule 3: Flag if transaction location differs from customer's home region."""
    foreign_keywords = ['Nigeria', 'Russia', 'China', 'Unknown']
    if any(keyword in location for keyword in foreign_keywords):
        return True, 35, f"Geographic Anomaly - unusual location: {location}"
    return False, 0, None


def check_low_balance_high_transaction(conn, account_id, amount):
    """Rule 6: Flag if the transaction amount is disproportionate to the account's current balance."""
    account = conn.execute(
        'SELECT balance FROM accounts WHERE account_id = ?', (account_id,)
    ).fetchone()
    if account and account['balance'] is not None and account['balance'] > 0:
        if amount > (account['balance'] * 0.9):
            return True, 25, "Balance Inconsistency - amount disproportionate to account balance"
    return False, 0, None


def check_velocity(conn, account_id, transaction_date, transaction_id):
    """Rule 4: Flag if more than 3 transactions occurred on the same account within 30 minutes."""
    dt = datetime.strptime(transaction_date, "%Y-%m-%d %H:%M:%S")

    all_txns = conn.execute('''
        SELECT transaction_id, transaction_date FROM transactions
        WHERE account_id = ?
        ORDER BY transaction_date
    ''', (account_id,)).fetchall()

    count_nearby = 0
    for txn in all_txns:
        txn_dt = datetime.strptime(txn['transaction_date'], "%Y-%m-%d %H:%M:%S")
        diff_minutes = abs((dt - txn_dt).total_seconds() / 60)
        if diff_minutes <= 30 and txn['transaction_id'] != transaction_id:
            count_nearby += 1

    if count_nearby >= 2:
        return True, 25, f"Velocity Check - {count_nearby + 1} transactions within 30 minutes"
    return False, 0, None


def check_merchant_unknown(merchant):
    """Rule 5: Flag transactions to unknown or unverified merchants."""
    if merchant and 'Unknown' in merchant:
        return True, 15, "Unknown Merchant - unverified beneficiary"
    return False, 0, None


def analyse_transaction(conn, transaction):
    """Run all fraud rules against a single transaction and return total risk score."""
    total_score = 0
    reasons = []

    avg_amount = get_account_average(conn, transaction['account_id'])

    customer = conn.execute('''
        SELECT c.address FROM customers c
        JOIN accounts a ON c.customer_id = a.customer_id
        WHERE a.account_id = ?
    ''', (transaction['account_id'],)).fetchone()
    customer_address = customer['address'] if customer else ""

    is_large, score, reason = check_large_amount(transaction['amount'], avg_amount)
    if is_large:
        total_score += score
        reasons.append(reason)

    is_odd, score, reason = check_odd_hour(transaction['transaction_date'])
    if is_odd:
        total_score += score
        reasons.append(reason)

    is_geo, score, reason = check_geographic_anomaly(transaction['location'], customer_address)
    if is_geo:
        total_score += score
        reasons.append(reason)

    is_velocity, score, reason = check_velocity(
        conn, transaction['account_id'],
        transaction['transaction_date'],
        transaction['transaction_id']
    )
    if is_velocity:
        total_score += score
        reasons.append(reason)

    is_unknown, score, reason = check_merchant_unknown(transaction['merchant'])
    if is_unknown:
        total_score += score
        reasons.append(reason)

    is_low_balance, score, reason = check_low_balance_high_transaction(
        conn, transaction['account_id'], transaction['amount']
    )
    if is_low_balance:
        total_score += score
        reasons.append(reason)

    return min(total_score, 100), reasons


def run_fraud_analysis():
    """Run fraud analysis on every transaction in the database and update risk scores."""
    conn = get_connection()
    transactions = conn.execute('SELECT * FROM transactions').fetchall()

    print("=" * 60)
    print("   BANKGUARD FRAUD DETECTION ENGINE")
    print("=" * 60)
    print(f"\nAnalysing {len(transactions)} transactions...\n")

    flagged_count = 0

    for txn in transactions:
        risk_score, reasons = analyse_transaction(conn, txn)
        is_flagged = 1 if risk_score >= 50 else 0

        if is_flagged:
            flagged_count += 1
            print(f"WARNING Transaction #{txn['transaction_id']} - R{txn['amount']:,.2f} - Risk Score: {risk_score}")
            for reason in reasons:
                print(f"    -> {reason}")
            print()

        flag_reason_text = " | ".join(reasons) if reasons else None

        conn.execute('''
            UPDATE transactions
            SET risk_score = ?, is_flagged = ?, flag_reason = ?
            WHERE transaction_id = ?
        ''', (risk_score, is_flagged, flag_reason_text, txn['transaction_id']))

    conn.commit()

    print("=" * 60)
    print(f"   ANALYSIS COMPLETE")
    print(f"   Total Transactions: {len(transactions)}")
    print(f"   Flagged as Suspicious: {flagged_count}")
    print(f"   Flag Rate: {round(flagged_count/len(transactions)*100, 1)}%")
    print("=" * 60)

    conn.close()


if __name__ == "__main__":
    run_fraud_analysis()