-- ============================================================
-- BANKGUARD — DATABASE SCHEMA
-- Author: Sithembele Zondi
-- ============================================================

CREATE TABLE customers (
    customer_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name        TEXT NOT NULL,
    last_name         TEXT NOT NULL,
    id_number         TEXT UNIQUE,
    date_of_birth     DATE,
    phone             TEXT,
    email             TEXT,
    address           TEXT,
    monthly_income    REAL,
    employment_status TEXT CHECK(employment_status IN ('Employed','Self-Employed','Unemployed','Retired')),
    customer_since    DATE
);

CREATE TABLE accounts (
    account_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id    INTEGER NOT NULL,
    account_number TEXT UNIQUE,
    account_type   TEXT CHECK(account_type IN ('Savings','Current','Credit Card')),
    balance        REAL DEFAULT 0,
    credit_limit   REAL DEFAULT 0,
    opened_date    DATE,
    status         TEXT CHECK(status IN ('Active','Frozen','Closed')) DEFAULT 'Active',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE transactions (
    transaction_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id       INTEGER NOT NULL,
    transaction_date DATETIME NOT NULL,
    amount           REAL NOT NULL,
    transaction_type TEXT CHECK(transaction_type IN ('ATM Withdrawal','EFT','POS Purchase','Online Purchase','Deposit')),
    merchant         TEXT,
    location         TEXT,
    channel          TEXT CHECK(channel IN ('Mobile App','Online Banking','ATM','In-Branch','Card')),
    is_flagged       INTEGER DEFAULT 0 CHECK(is_flagged IN (0,1)),
    risk_score       INTEGER DEFAULT 0,
    flag_reason      TEXT,
    FOREIGN KEY (account_id) REFERENCES accounts(account_id)
);

CREATE TABLE loan_applications (
    loan_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id      INTEGER NOT NULL,
    loan_amount      REAL NOT NULL,
    loan_purpose     TEXT,
    application_date DATE,
    existing_debt    REAL DEFAULT 0,
    credit_score     INTEGER,
    risk_score       INTEGER DEFAULT 0,
    risk_category    TEXT CHECK(risk_category IN ('Low','Medium','High')),
    status           TEXT CHECK(status IN ('Pending','Approved','Declined')) DEFAULT 'Pending',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE fraud_rules (
    rule_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    rule_name   TEXT NOT NULL,
    description TEXT,
    risk_weight INTEGER
);