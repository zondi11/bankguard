# BankGuard — Fraud Detection & Credit Risk Platform

> A full-stack risk intelligence platform simulating real banking fraud detection and credit risk scoring — built with Python, Flask, SQLite, and a glassmorphic dark fintech UI.

---

## Project Overview

BankGuard simulates the kind of risk monitoring system used by South African banks to detect suspicious transactions and assess loan applicant creditworthiness. This project was built to demonstrate practical skills directly relevant to bank graduate programmes across IT, Data Analytics, and Business Analysis streams.

The platform combines a **rule-based fraud detection engine**, a **credit risk scoring engine**, and a **live web dashboard** — covering the full stack from database design to deployed web application.

---

## Why This Project Matters for Banking

South African banks (Standard Bank, FNB, Nedbank, Absa, Investec) deal with fraud detection and credit risk assessment as core daily operations. This project demonstrates:

- Understanding of **how fraud detection rules work** in practice
- Ability to **translate business rules into code** (BA and IT crossover)
- **Data analysis** skills applied to a financial services context
- **Full-stack development** capability from database to web interface
- **Risk scoring methodology** aligned with real banking practice

---

## Features

### Fraud Detection Engine
Rule-based transaction monitoring that evaluates every transaction against 6 fraud detection rules:

| Rule | Trigger | Risk Weight |
|---|---|---|
| Large Amount | Transaction exceeds 5x account average | +30 pts |
| Odd Hour | Transaction between 00:00 and 05:00 | +20 pts |
| Geographic Anomaly | Transaction in foreign or unusual location | +35 pts |
| Velocity Check | 3+ transactions within 30 minutes | +25 pts |
| Unknown Merchant | Unverified beneficiary | +15 pts |
| Balance Inconsistency | Amount disproportionate to account balance | +25 pts |

Transactions scoring 50 or above are automatically flagged for review.

### Credit Risk Scoring Engine
Scores loan applications based on three weighted factors:
- **Credit bureau score** (300-850 range)
- **Employment stability** (Employed / Self-Employed / Retired / Unemployed)
- **Debt-to-income ratio** (existing debt plus new loan repayment vs monthly income)

Output: risk score (0-100) and category (Low / Medium / High)

### Web Dashboard
A full-stack Flask application with 5 pages:
- **Dashboard** — KPI overview, fraud and loan risk charts
- **Transactions** — full transaction list sorted by risk score, flagged rows highlighted
- **Customers** — registered customers with account counts and balances
- **Customer Profile** — individual risk profile, transaction history, loan applications
- **Fraud Rules** — methodology documentation with risk scale explanation

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.13 — Flask |
| Database | SQLite (5 tables, 12 SQL analysis queries) |
| Fraud Engine | Python — rule-based scoring system |
| Credit Engine | Python — multi-factor risk scoring |
| Frontend | HTML5, CSS3 (glassmorphic design), JavaScript |
| Charts | Chart.js |
| Fonts | Sora, Inter, JetBrains Mono |

---

## Database Schema

5 tables covering the full banking risk data model:

```
customers ──< accounts ──< transactions
customers ──< loan_applications
fraud_rules (rule documentation)
```

| Table | Records | Description |
|---|---|---|
| customers | 12 | SA customer profiles with income and employment |
| accounts | 17 | Savings, Current, and Credit Card accounts |
| transactions | 27 | Mix of normal and suspicious transactions |
| loan_applications | 12 | Applications with credit scores and risk ratings |
| fraud_rules | 6 | Documented detection rules with risk weights |

---

## Key Results from Analysis

### Fraud Detection
- 27 transactions analysed
- 3 flagged as suspicious (11.1% flag rate)
- Highest risk transaction: R18,500 EFT to Lagos, Nigeria — Risk Score 100
- Rules triggered: Large Amount + Odd Hour + Geographic Anomaly + Unknown Merchant

### Credit Risk
- 12 loan applications scored
- 5 Low risk — approved
- 5 Medium risk — approved with monitoring
- 2 High risk — declined
- Total loan exposure analysed: R739,000

---

## SQL Analysis

12 analytical queries covering:
- Flagged transactions with customer details
- Fraud summary by transaction type
- High-risk customer identification
- Channel risk analysis
- Loan risk by category with exposure totals
- Debt-to-income ratio analysis
- Geographic risk mapping
- Fraud rules effectiveness summary
- Executive risk summary

See [sql/bankguard_queries.sql](sql/bankguard_queries.sql)

---

## Project Structure

```
bankguard/
├── app.py                        # Flask backend — routes and DB queries
├── templates/
│   ├── base.html                 # Sidebar, topbar, shared layout
│   ├── dashboard.html            # KPI cards and charts
│   ├── transactions.html         # Transaction list with fraud flags
│   ├── customers.html            # Customer list
│   ├── customer_profile.html     # Individual risk profile
│   ├── loans.html                # Loan applications with risk scores
│   └── rules.html                # Fraud rules documentation
├── static/
│   ├── css/style.css             # Glassmorphic dark fintech design
│   └── js/                       # JavaScript
├── python/
│   ├── fraud_engine.py           # Rule-based fraud detection
│   ├── credit_risk_engine.py     # Credit risk scoring
│   └── bankguard.db              # SQLite database
├── sql/
│   ├── schema.sql                # Table creation scripts
│   └── bankguard_queries.sql     # 12 analytical queries
├── requirements.txt
└── README.md
```

---

## How to Run Locally

1. Clone the repository:
```bash
git clone https://github.com/zondi11/bankguard.git
cd bankguard
```

2. Install dependencies:
```bash
pip install flask
```

3. Run the fraud detection engine first:
```bash
python python/fraud_engine.py
```

4. Run the credit risk engine:
```bash
python python/credit_risk_engine.py
```

5. Start the web app:
```bash
python app.py
```

6. Open your browser at:
```
http://127.0.0.1:5000
```

---

## Skills Demonstrated

| Skill | Evidence |
|---|---|
| SQL and Database Design | 5-table normalised schema, 12 analytical queries |
| Python | Two rule-based scoring engines |
| Flask and Full-Stack | 5-page web application |
| Business Analysis | Fraud rules documentation, risk methodology |
| Banking Domain Knowledge | Fraud patterns, credit scoring, DTI ratios |
| Data Analysis | Transaction pattern analysis, risk distributions |

---

## Author

**Sithembele Zondi**
BCom IS&T · BCom Honours in Management — UKZN

- Email: sithezondi19@gmail.com
- LinkedIn: https://www.linkedin.com/in/sithembele-zondi
- GitHub: https://github.com/zondi11
```