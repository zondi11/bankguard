-- ============================================================
-- BANKGUARD — FRAUD & CREDIT RISK ANALYSIS QUERIES
-- Author: Sithembele Zondi
-- ============================================================

-- 1. All flagged transactions with customer details
SELECT
    t.transaction_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    a.account_number,
    t.transaction_date,
    t.amount,
    t.transaction_type,
    t.location,
    t.risk_score,
    t.flag_reason
FROM transactions t
JOIN accounts a ON t.account_id = a.account_id
JOIN customers c ON a.customer_id = c.customer_id
WHERE t.is_flagged = 1
ORDER BY t.risk_score DESC;

-- 2. Fraud summary by transaction type
SELECT
    transaction_type,
    COUNT(*) AS total_transactions,
    SUM(CASE WHEN is_flagged = 1 THEN 1 ELSE 0 END) AS flagged_count,
    ROUND(100.0 * SUM(CASE WHEN is_flagged = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS flag_rate_pct,
    ROUND(SUM(CASE WHEN is_flagged = 1 THEN amount ELSE 0 END), 2) AS flagged_amount
FROM transactions
GROUP BY transaction_type
ORDER BY flagged_count DESC;

-- 3. High risk customers — customers with flagged transactions
SELECT
    c.customer_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    c.monthly_income,
    c.employment_status,
    COUNT(t.transaction_id) AS total_transactions,
    SUM(CASE WHEN t.is_flagged = 1 THEN 1 ELSE 0 END) AS flagged_transactions,
    MAX(t.risk_score) AS highest_risk_score
FROM customers c
JOIN accounts a ON c.customer_id = a.customer_id
JOIN transactions t ON a.account_id = t.account_id
GROUP BY c.customer_id
HAVING flagged_transactions > 0
ORDER BY highest_risk_score DESC;

-- 4. Total flagged amount at risk
SELECT
    COUNT(*) AS flagged_count,
    ROUND(SUM(amount), 2) AS total_flagged_amount,
    ROUND(AVG(amount), 2) AS avg_flagged_amount,
    MAX(amount) AS largest_flagged_amount
FROM transactions
WHERE is_flagged = 1;

-- 5. Transaction volume and risk by channel
SELECT
    channel,
    COUNT(*) AS total_transactions,
    SUM(CASE WHEN is_flagged = 1 THEN 1 ELSE 0 END) AS flagged_count,
    ROUND(AVG(risk_score), 1) AS avg_risk_score,
    ROUND(SUM(amount), 2) AS total_amount
FROM transactions
GROUP BY channel
ORDER BY avg_risk_score DESC;

-- 6. Loan applications by risk category with totals
SELECT
    risk_category,
    COUNT(*) AS application_count,
    ROUND(AVG(loan_amount), 2) AS avg_loan_amount,
    ROUND(SUM(loan_amount), 2) AS total_exposure,
    ROUND(AVG(credit_score), 0) AS avg_credit_score,
    SUM(CASE WHEN status = 'Approved' THEN 1 ELSE 0 END) AS approved,
    SUM(CASE WHEN status = 'Declined' THEN 1 ELSE 0 END) AS declined
FROM loan_applications
GROUP BY risk_category
ORDER BY CASE risk_category WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 WHEN 'Low' THEN 3 END;

-- 7. Customer debt-to-income analysis
SELECT
    c.first_name || ' ' || c.last_name AS customer_name,
    c.monthly_income,
    c.employment_status,
    l.loan_amount,
    l.existing_debt,
    l.credit_score,
    l.risk_category,
    l.status,
    ROUND(100.0 * (l.existing_debt / 36 + l.loan_amount / 36) / c.monthly_income, 1) AS dti_ratio_pct
FROM loan_applications l
JOIN customers c ON l.customer_id = c.customer_id
ORDER BY dti_ratio_pct DESC;

-- 8. Transactions occurring during high-risk hours (midnight to 5am)
SELECT
    t.transaction_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    t.transaction_date,
    CAST(strftime('%H', t.transaction_date) AS INTEGER) AS hour,
    t.amount,
    t.transaction_type,
    t.location,
    t.risk_score,
    t.is_flagged
FROM transactions t
JOIN accounts a ON t.account_id = a.account_id
JOIN customers c ON a.customer_id = c.customer_id
WHERE CAST(strftime('%H', t.transaction_date) AS INTEGER) < 5
ORDER BY t.transaction_date;

-- 9. Account balance vs transaction amount risk analysis
SELECT
    a.account_number,
    a.account_type,
    a.balance,
    c.first_name || ' ' || c.last_name AS customer_name,
    MAX(t.amount) AS largest_transaction,
    ROUND(MAX(t.amount) / NULLIF(a.balance, 0) * 100, 1) AS pct_of_balance,
    MAX(t.risk_score) AS highest_risk_score
FROM accounts a
JOIN customers c ON a.customer_id = c.customer_id
JOIN transactions t ON a.account_id = t.account_id
GROUP BY a.account_id
ORDER BY pct_of_balance DESC;

-- 10. Fraud rules effectiveness summary
SELECT
    fr.rule_name,
    fr.description,
    fr.risk_weight,
    COUNT(CASE WHEN t.flag_reason LIKE '%' || fr.rule_name || '%' THEN 1 END) AS transactions_triggered
FROM fraud_rules fr
LEFT JOIN transactions t ON t.is_flagged = 1
GROUP BY fr.rule_id
ORDER BY transactions_triggered DESC;

-- 11. Geographic risk analysis
SELECT
    location,
    COUNT(*) AS transaction_count,
    SUM(CASE WHEN is_flagged = 1 THEN 1 ELSE 0 END) AS flagged_count,
    ROUND(AVG(risk_score), 1) AS avg_risk_score,
    ROUND(SUM(amount), 2) AS total_amount
FROM transactions
GROUP BY location
ORDER BY avg_risk_score DESC;

-- 12. Executive fraud risk summary
SELECT
    (SELECT COUNT(*) FROM transactions) AS total_transactions,
    (SELECT COUNT(*) FROM transactions WHERE is_flagged = 1) AS flagged_transactions,
    (SELECT ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM transactions), 1)
     FROM transactions WHERE is_flagged = 1) AS flag_rate_pct,
    (SELECT ROUND(SUM(amount), 2) FROM transactions WHERE is_flagged = 1) AS total_at_risk,
    (SELECT COUNT(*) FROM loan_applications WHERE risk_category = 'High') AS high_risk_loans,
    (SELECT COUNT(*) FROM loan_applications WHERE risk_category = 'Medium') AS medium_risk_loans,
    (SELECT COUNT(*) FROM loan_applications WHERE risk_category = 'Low') AS low_risk_loans;