from flask import Flask, render_template, request, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), "python", "bankguard.db")

# For Render deployment — use environment variable if set
if os.environ.get("RENDER"):
    DB_PATH = os.path.join(os.path.dirname(__file__), "python", "bankguard.db")


def get_db():
    """Connect to the BankGuard database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route('/')
def dashboard():
    """Main dashboard — fraud and risk overview."""
    conn = get_db()

    total_customers = conn.execute('SELECT COUNT(*) FROM customers').fetchone()[0]
    total_transactions = conn.execute('SELECT COUNT(*) FROM transactions').fetchone()[0]
    flagged_transactions = conn.execute('SELECT COUNT(*) FROM transactions WHERE is_flagged = 1').fetchone()[0]
    total_loans = conn.execute('SELECT COUNT(*) FROM loan_applications').fetchone()[0]
    high_risk_loans = conn.execute("SELECT COUNT(*) FROM loan_applications WHERE risk_category = 'High'").fetchone()[0]
    total_flagged_amount = conn.execute('SELECT ROUND(SUM(amount), 2) FROM transactions WHERE is_flagged = 1').fetchone()[0]

    risk_distribution = conn.execute('''
        SELECT risk_category, COUNT(*) as count
        FROM loan_applications
        GROUP BY risk_category
    ''').fetchall()

    transaction_types = conn.execute('''
        SELECT transaction_type, COUNT(*) as count
        FROM transactions
        GROUP BY transaction_type
    ''').fetchall()

    conn.close()

    return render_template('dashboard.html',
        total_customers=total_customers,
        total_transactions=total_transactions,
        flagged_transactions=flagged_transactions,
        total_loans=total_loans,
        high_risk_loans=high_risk_loans,
        total_flagged_amount=total_flagged_amount or 0,
        risk_distribution=[dict(row) for row in risk_distribution],
        transaction_types=[dict(row) for row in transaction_types]
    )


@app.route('/transactions')
def transactions():
    """All transactions page with fraud flags."""
    conn = get_db()
    txns = conn.execute('''
        SELECT 
            t.*,
            c.first_name || ' ' || c.last_name AS customer_name,
            a.account_number
        FROM transactions t
        JOIN accounts a ON t.account_id = a.account_id
        JOIN customers c ON a.customer_id = c.customer_id
        ORDER BY t.risk_score DESC, t.transaction_date DESC
    ''').fetchall()
    conn.close()
    return render_template('transactions.html', transactions=txns)


@app.route('/customers')
def customers():
    """Customer list page."""
    conn = get_db()
    custs = conn.execute('''
        SELECT 
            c.*,
            COUNT(DISTINCT a.account_id) as account_count,
            COALESCE(SUM(a.balance), 0) as total_balance
        FROM customers c
        LEFT JOIN accounts a ON c.customer_id = a.customer_id
        GROUP BY c.customer_id
        ORDER BY c.customer_id
    ''').fetchall()
    conn.close()
    return render_template('customers.html', customers=custs)


@app.route('/customer/<int:customer_id>')
def customer_profile(customer_id):
    """Individual customer risk profile page."""
    conn = get_db()

    customer = conn.execute(
        'SELECT * FROM customers WHERE customer_id = ?', (customer_id,)
    ).fetchone()

    accounts = conn.execute(
        'SELECT * FROM accounts WHERE customer_id = ?', (customer_id,)
    ).fetchall()

    account_ids = [a['account_id'] for a in accounts]
    txns = []
    if account_ids:
        placeholders = ','.join('?' for _ in account_ids)
        txns = conn.execute(f'''
            SELECT * FROM transactions 
            WHERE account_id IN ({placeholders})
            ORDER BY transaction_date DESC
        ''', account_ids).fetchall()

    loans = conn.execute(
        'SELECT * FROM loan_applications WHERE customer_id = ?', (customer_id,)
    ).fetchall()

    conn.close()
    return render_template('customer_profile.html',
        customer=customer, accounts=accounts, transactions=txns, loans=loans)


@app.route('/loans')
def loans():
    """Loan applications page with credit risk scores."""
    conn = get_db()
    loan_list = conn.execute('''
        SELECT 
            l.*,
            c.first_name || ' ' || c.last_name AS customer_name,
            c.monthly_income,
            c.employment_status
        FROM loan_applications l
        JOIN customers c ON l.customer_id = c.customer_id
        ORDER BY l.risk_score DESC
    ''').fetchall()
    conn.close()
    return render_template('loans.html', loans=loan_list)


@app.route('/rules')
def rules():
    """Fraud rules documentation page."""
    conn = get_db()
    fraud_rules = conn.execute('SELECT * FROM fraud_rules').fetchall()
    conn.close()
    return render_template('rules.html', rules=fraud_rules)


if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)