
-- ==========================================
-- SMARTBANK DATABASE SCHEMA
-- PostgreSQL Database
-- ==========================================

-- 1. ROLES
CREATE TABLE IF NOT EXISTS roles (
    role_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    role_name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 2. PERMISSIONS
CREATE TABLE IF NOT EXISTS permissions (
    permission_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    permission_name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT
);

-- 3. USERS
CREATE TABLE IF NOT EXISTS users (
    user_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(150) UNIQUE,
    is_active BOOLEAN DEFAULT TRUE,
    failed_login_attempts INTEGER DEFAULT 0
        CHECK (failed_login_attempts >= 0),
    locked_until TIMESTAMPTZ,
    last_login TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 4. USER ROLES
CREATE TABLE IF NOT EXISTS user_roles (
    user_id BIGINT REFERENCES users(user_id) ON DELETE CASCADE,
    role_id BIGINT REFERENCES roles(role_id) ON DELETE RESTRICT,
    PRIMARY KEY (user_id, role_id)
);

-- 5. ROLE PERMISSIONS
CREATE TABLE IF NOT EXISTS role_permissions (
    role_id BIGINT REFERENCES roles(role_id) ON DELETE CASCADE,
    permission_id BIGINT REFERENCES permissions(permission_id)
        ON DELETE CASCADE,
    PRIMARY KEY (role_id, permission_id)
);

-- 6. CUSTOMERS
CREATE TABLE IF NOT EXISTS customers (
    customer_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    father_name VARCHAR(150),
    cnic VARCHAR(15) UNIQUE NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(150),
    date_of_birth DATE,
    gender VARCHAR(20)
        CHECK (gender IN ('Male', 'Female', 'Other')),
    address TEXT,
    city VARCHAR(100),
    country VARCHAR(100) DEFAULT 'Pakistan',
    occupation VARCHAR(100),
    kyc_status VARCHAR(20) DEFAULT 'Pending'
        CHECK (kyc_status IN ('Pending', 'Verified', 'Rejected')),
    is_active BOOLEAN DEFAULT TRUE,
    registration_date TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 7. EMPLOYEES
CREATE TABLE IF NOT EXISTS employees (
    employee_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT UNIQUE REFERENCES users(user_id)
        ON DELETE SET NULL,
    employee_code VARCHAR(30) UNIQUE NOT NULL,
    employee_name VARCHAR(150) NOT NULL,
    cnic VARCHAR(15) UNIQUE NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(150),
    address TEXT,
    designation VARCHAR(100),
    department VARCHAR(100),
    salary NUMERIC(14,2) DEFAULT 0 CHECK (salary >= 0),
    joining_date DATE,
    employee_status VARCHAR(20) DEFAULT 'Active'
        CHECK (employee_status IN ('Active', 'Inactive', 'Resigned'))
);

-- 8. BANK ACCOUNTS
CREATE TABLE IF NOT EXISTS accounts (
    account_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(customer_id)
        ON DELETE RESTRICT,
    account_number VARCHAR(30) UNIQUE NOT NULL,
    account_type VARCHAR(30) NOT NULL
        CHECK (account_type IN ('Savings', 'Current', 'Fixed Deposit')),
    balance NUMERIC(18,2) NOT NULL DEFAULT 0
        CHECK (balance >= 0),
    minimum_balance NUMERIC(18,2) DEFAULT 0
        CHECK (minimum_balance >= 0),
    interest_rate NUMERIC(7,4) DEFAULT 0
        CHECK (interest_rate >= 0),
    account_status VARCHAR(20) DEFAULT 'Active'
        CHECK (account_status IN ('Active', 'Frozen', 'Closed')),
    opening_date TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    closed_at TIMESTAMPTZ
);

-- 9. TRANSACTIONS
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    reference_number VARCHAR(50) UNIQUE NOT NULL,
    transaction_type VARCHAR(30) NOT NULL
        CHECK (transaction_type IN
        ('Deposit', 'Withdrawal', 'Transfer', 'Interest', 'Charge', 'Loan Payment')),
    amount NUMERIC(18,2) NOT NULL CHECK (amount > 0),
    description TEXT,
    transaction_status VARCHAR(20) DEFAULT 'Pending'
        CHECK (transaction_status IN
        ('Pending', 'Completed', 'Failed', 'Reversed')),
    performed_by BIGINT REFERENCES users(user_id)
        ON DELETE SET NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 10. TRANSACTION ENTRIES
CREATE TABLE IF NOT EXISTS transaction_entries (
    entry_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    transaction_id BIGINT NOT NULL REFERENCES transactions(transaction_id)
        ON DELETE RESTRICT,
    account_id BIGINT NOT NULL REFERENCES accounts(account_id)
        ON DELETE RESTRICT,
    entry_type VARCHAR(10) NOT NULL
        CHECK (entry_type IN ('Debit', 'Credit')),
    amount NUMERIC(18,2) NOT NULL CHECK (amount > 0),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 11. BENEFICIARIES
CREATE TABLE IF NOT EXISTS beneficiaries (
    beneficiary_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(customer_id)
        ON DELETE CASCADE,
    beneficiary_name VARCHAR(150) NOT NULL,
    account_number VARCHAR(30) NOT NULL,
    bank_name VARCHAR(150) DEFAULT 'SmartBank',
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 12. LOANS
CREATE TABLE IF NOT EXISTS loans (
    loan_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(customer_id)
        ON DELETE RESTRICT,
    account_id BIGINT REFERENCES accounts(account_id)
        ON DELETE RESTRICT,
    loan_type VARCHAR(30) NOT NULL
        CHECK (loan_type IN ('Personal', 'Business', 'Home', 'Education')),
    loan_amount NUMERIC(18,2) NOT NULL CHECK (loan_amount > 0),
    interest_rate NUMERIC(7,4) NOT NULL CHECK (interest_rate >= 0),
    duration_months INTEGER NOT NULL CHECK (duration_months > 0),
    monthly_installment NUMERIC(18,2) DEFAULT 0
        CHECK (monthly_installment >= 0),
    outstanding_balance NUMERIC(18,2) NOT NULL
        CHECK (outstanding_balance >= 0),
    loan_status VARCHAR(20) DEFAULT 'Pending'
        CHECK (loan_status IN ('Pending', 'Approved', 'Rejected', 'Paid')),
    application_date DATE DEFAULT CURRENT_DATE,
    approval_date DATE
);

-- 13. LOAN PAYMENTS
CREATE TABLE IF NOT EXISTS loan_payments (
    payment_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    loan_id BIGINT NOT NULL REFERENCES loans(loan_id)
        ON DELETE RESTRICT,
    transaction_id BIGINT REFERENCES transactions(transaction_id)
        ON DELETE RESTRICT,
    payment_amount NUMERIC(18,2) NOT NULL
        CHECK (payment_amount > 0),
    payment_date TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    payment_status VARCHAR(20) DEFAULT 'Completed'
        CHECK (payment_status IN ('Pending', 'Completed', 'Failed'))
);

-- 14. BANK CARDS
CREATE TABLE IF NOT EXISTS bank_cards (
    card_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id BIGINT NOT NULL REFERENCES accounts(account_id)
        ON DELETE RESTRICT,
    masked_card_number VARCHAR(25) UNIQUE NOT NULL,
    card_type VARCHAR(20) DEFAULT 'Debit'
        CHECK (card_type IN ('Debit')),
    issue_date DATE DEFAULT CURRENT_DATE,
    expiry_date DATE NOT NULL,
    card_status VARCHAR(20) DEFAULT 'Active'
        CHECK (card_status IN ('Active', 'Blocked', 'Expired', 'Replaced'))
);

-- 15. CHEQUE BOOKS
CREATE TABLE IF NOT EXISTS cheque_books (
    cheque_book_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id BIGINT NOT NULL REFERENCES accounts(account_id)
        ON DELETE RESTRICT,
    book_number VARCHAR(50) UNIQUE NOT NULL,
    total_cheques INTEGER NOT NULL CHECK (total_cheques > 0),
    issue_date DATE DEFAULT CURRENT_DATE,
    book_status VARCHAR(20) DEFAULT 'Active'
        CHECK (book_status IN ('Active', 'Used', 'Cancelled'))
);

-- 16. CHEQUES
CREATE TABLE IF NOT EXISTS cheques (
    cheque_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    cheque_book_id BIGINT NOT NULL REFERENCES cheque_books(cheque_book_id)
        ON DELETE RESTRICT,
    cheque_number VARCHAR(50) UNIQUE NOT NULL,
    payee_name VARCHAR(150),
    amount NUMERIC(18,2) CHECK (amount > 0),
    issue_date DATE,
    cheque_status VARCHAR(20) DEFAULT 'Issued'
        CHECK (cheque_status IN
        ('Issued', 'Presented', 'Cleared', 'Bounced', 'Stopped'))
);

-- 17. INTEREST RECORDS
CREATE TABLE IF NOT EXISTS interest_records (
    interest_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id BIGINT NOT NULL REFERENCES accounts(account_id)
        ON DELETE RESTRICT,
    interest_amount NUMERIC(18,2) NOT NULL
        CHECK (interest_amount >= 0),
    interest_rate NUMERIC(7,4) NOT NULL
        CHECK (interest_rate >= 0),
    processing_date DATE DEFAULT CURRENT_DATE,
    description TEXT
);

-- 18. BANK CHARGES
CREATE TABLE IF NOT EXISTS bank_charges (
    charge_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_id BIGINT REFERENCES accounts(account_id)
        ON DELETE RESTRICT,
    charge_name VARCHAR(100) NOT NULL,
    charge_amount NUMERIC(18,2) NOT NULL
        CHECK (charge_amount >= 0),
    charge_date TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    description TEXT
);

-- 19. NOTIFICATIONS
CREATE TABLE IF NOT EXISTS notifications (
    notification_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT REFERENCES users(user_id)
        ON DELETE CASCADE,
    customer_id BIGINT REFERENCES customers(customer_id)
        ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 20. AUDIT LOGS
CREATE TABLE IF NOT EXISTS audit_logs (
    log_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT REFERENCES users(user_id)
        ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL,
    table_name VARCHAR(100),
    record_id BIGINT,
    details TEXT,
    ip_address INET,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================
-- INDEXES FOR BETTER PERFORMANCE
-- ==========================================

CREATE INDEX IF NOT EXISTS idx_customers_name
ON customers(full_name);

CREATE INDEX IF NOT EXISTS idx_customers_phone
ON customers(phone);

CREATE INDEX IF NOT EXISTS idx_accounts_customer
ON accounts(customer_id);

CREATE INDEX IF NOT EXISTS idx_accounts_status
ON accounts(account_status);

CREATE INDEX IF NOT EXISTS idx_transactions_date
ON transactions(created_at);

CREATE INDEX IF NOT EXISTS idx_transactions_status
ON transactions(transaction_status);

CREATE INDEX IF NOT EXISTS idx_entries_account
ON transaction_entries(account_id);

CREATE INDEX IF NOT EXISTS idx_entries_transaction
ON transaction_entries(transaction_id);

CREATE INDEX IF NOT EXISTS idx_loans_customer
ON loans(customer_id);

CREATE INDEX IF NOT EXISTS idx_employees_status
ON employees(employee_status);

CREATE INDEX IF NOT EXISTS idx_notifications_user
ON notifications(user_id);

CREATE INDEX IF NOT EXISTS idx_audit_logs_date
ON audit_logs(created_at);

-- ==========================================
-- SMARTBANK SCHEMA COMPLETED
-- ==========================================

CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
