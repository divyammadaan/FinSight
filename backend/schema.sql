-- FinSight schema (MySQL / MariaDB). Column names match the CSVs in data/.
CREATE TABLE IF NOT EXISTS org (
  zone VARCHAR(50), branch VARCHAR(100), branch_name VARCHAR(100),
  zonal_head VARCHAR(100), cm_id INT, circle_manager VARCHAR(100),
  actual_state VARCHAR(100), zh_id INT
);
CREATE TABLE IF NOT EXISTS office (
  id INT PRIMARY KEY, hierarchy VARCHAR(100), name VARCHAR(100),
  opening_date DATE, bm_staff_id INT, activation_date DATE,
  activatedby_userid INT, version INT
);
CREATE TABLE IF NOT EXISTS group_ (
  id INT PRIMARY KEY, status_enum INT, activation_date DATE, office_id INT,
  staff_id INT, display_name VARCHAR(200), hierarchy VARCHAR(100),
  closedon_date DATE, account_no VARCHAR(50), version INT
);
CREATE TABLE IF NOT EXISTS client (
  id INT PRIMARY KEY, account_no VARCHAR(50), office_joining_date DATE,
  office_id INT, staff_id INT, display_name VARCHAR(200), date_of_birth DATE,
  submittedon_date DATE, activatedon_userid INT, closedon_userid INT,
  client_classification_cv_id INT, reactivated_on_date DATE,
  reactivated_on_userid INT,
  INDEX idx_client_office (office_id)
);
CREATE TABLE IF NOT EXISTS loan (
  id INT PRIMARY KEY, account_no VARCHAR(50), client_id INT, group_id INT,
  product_id INT, loan_officer_id INT,
  principal_amount_proposed DECIMAL(14,2), approved_principal DECIMAL(14,2),
  annual_nominal_interest_rate DECIMAL(8,4), number_of_repayments INT,
  submittedon_date DATE, approvedon_date DATE,
  principal_disbursed_derived DECIMAL(14,2), principal_outstanding_derived DECIMAL(14,2),
  interest_charged_derived DECIMAL(14,2), interest_outstanding_derived DECIMAL(14,2),
  fee_charges_charged_derived DECIMAL(14,2), total_expected_repayment_derived DECIMAL(14,2),
  total_outstanding_derived DECIMAL(14,2), fixed_emi_amount DECIMAL(14,2),
  broken_period_interest DECIMAL(14,2), calculated_maturedon_date DATE,
  INDEX idx_loan_client (client_id)
);
CREATE TABLE IF NOT EXISTS loan_repayment (
  id INT PRIMARY KEY, loan_id INT, fromdate DATE, duedate DATE, installment INT,
  principal_amount DECIMAL(14,2), principal_completed_derived DECIMAL(14,2),
  interest_amount DECIMAL(14,2), interest_completed_derived DECIMAL(14,2),
  completed_derived TINYINT, createdby_id INT, created_date DATE,
  lastmodifiedby_id INT, lastmodified_date DATE, emi_cleared_on DATE,
  INDEX idx_lr_loan (loan_id), INDEX idx_lr_due (duedate)
);
CREATE TABLE IF NOT EXISTS arrears (
  loan_id INT, principal_overdue_derived DECIMAL(14,2), interest_overdue_derived DECIMAL(14,2),
  fee_charges_overdue_derived DECIMAL(14,2), penalty_charges_overdue_derived DECIMAL(14,2),
  total_overdue_derived DECIMAL(14,2), overdue_since_date_derived DATE, dpd_days INT,
  INDEX idx_arrears_loan (loan_id)
);
