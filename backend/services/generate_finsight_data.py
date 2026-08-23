"""
FinSight synthetic MFI data generator
=====================================
Generates a realistic microfinance-institution (MFI) dataset for the FinSight
analytics platform. The generated tables exactly match the Mifos-style schema
used by the FastAPI backend:

    org, office, group_, client, loan, loan_repayment, arrears

Design goals
------------
* Branch names follow the "087:Deogarh" code:name convention used across the UI.
* Branches span Indian states/zones (East, North, Central, West, South, NE).
* ~39 branches, ~21k clients, ~34k loans, ~550k repayment installments,
  ~7k arrears records, spanning Jan 2023 -> Aug 2026.
* Realistic financial behaviour:
    - collection rate (till 30-Jun) ~ 92-97% overall
    - a few deliberately under-performing branches (PAR > 15%, 30d collection
      < 85%, stagnant growth) so the AI Advisor rules fire with live data
    - delinquency buckets (Current / 1-30 / 31-60 / 60+) with meaningful counts
* Deterministic (seeded), so rerunning produces identical data.

Output
------
CSVs written to backend/data/ (ready for backend/services/upload_csv.py):
    new_ORG.csv, new_office.csv, new_group.csv, new_client.csv,
    new_loan.csv, new_loan_repayment.csv, cleaned_arrears.csv
"""
import math
import os
import random
from datetime import date, timedelta

import pandas as pd

SEED = 2026
TODAY = date(2026, 8, 10)

rng = random.Random(SEED)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # backend/
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)


# --------------------------------------------------------------------------
# 1. Branches (org + office)
# --------------------------------------------------------------------------
# code, name, state, zone, opening_year, performance(0-1), stagnant(growth frozen)
BRANCHES = [
    (1,   "Bengaluru East",      "Karnataka",        "South",      2016, 0.94, False),
    (2,   "Chennai Central",     "Tamil Nadu",       "South",      2016, 0.93, False),
    (3,   "Hyderabad Kukatpally","Telangana",        "South",      2017, 0.92, False),
    (4,   "Pune Hadapsar",       "Maharashtra",      "West",       2016, 0.95, False),
    (5,   "Mumbai Andheri",      "Maharashtra",      "West",       2015, 0.94, False),
    (6,   "Ahmedabad East",      "Gujarat",          "West",       2017, 0.91, False),
    (7,   "Jaipur Malviya",      "Rajasthan",        "North",      2016, 0.90, False),
    (8,   "Jodhpur",             "Rajasthan",        "North",      2017, 0.89, False),
    (9,   "Udaipur",             "Rajasthan",        "North",      2018, 0.90, False),
    (10,  "Kota",                "Rajasthan",        "North",      2018, 0.88, False),
    (12,  "Lucknow",             "Uttar Pradesh",    "North",      2016, 0.93, False),
    (13,  "Kanpur",              "Uttar Pradesh",    "North",      2016, 0.90, False),
    (14,  "Varanasi",            "Uttar Pradesh",    "North",      2017, 0.92, False),
    (15,  "Gorakhpur",           "Uttar Pradesh",    "North",      2017, 0.74, False),
    (16,  "Allahabad",           "Uttar Pradesh",    "North",      2018, 0.91, False),
    (17,  "Agra",                "Uttar Pradesh",    "North",      2018, 0.89, False),
    (19,  "Bhopal",              "Madhya Pradesh",   "Central",    2016, 0.92, False),
    (20,  "Indore",              "Madhya Pradesh",   "Central",    2017, 0.93, False),
    (21,  "Jabalpur",            "Madhya Pradesh",   "Central",    2018, 0.90, False),
    (22,  "Gwalior",             "Madhya Pradesh",   "Central",    2017, 0.91, False),
    (24,  "Raipur",              "Chhattisgarh",     "Central",    2016, 0.90, False),
    (25,  "Bilaspur",            "Chhattisgarh",     "Central",    2018, 0.76, False),
    (27,  "Deogarh",             "Odisha",           "East",       2017, 0.88, False),
    (28,  "Cuttack",             "Odisha",           "East",       2016, 0.92, False),
    (29,  "Bhubaneswar",         "Odisha",           "East",       2016, 0.94, False),
    (30,  "Rourkela",            "Odisha",           "East",       2018, 0.90, False),
    (32,  "Patna Central",       "Bihar",            "East",       2015, 0.89, False),
    (33,  "Gaya",                "Bihar",            "East",       2017, 0.88, False),
    (34,  "Muzaffarpur",         "Bihar",            "East",       2016, 0.91, False),
    (35,  "Bhagalpur",           "Bihar",            "East",       2017, 0.72, False),
    (36,  "Darbhanga",           "Bihar",            "East",       2017, 0.90, False),
    (37,  "Purnea",              "Bihar",            "East",       2018, 0.87, False),
    (39,  "Ranchi East",         "Jharkhand",        "East",       2016, 0.89, False),
    (40,  "Bokaro",              "Jharkhand",        "East",       2017, 0.87, False),
    (41,  "Dhanbad",             "Jharkhand",        "East",       2016, 0.75, False),
    (43,  "Giridih",             "Jharkhand",        "East",       2018, 0.70, True),
    (44,  "Mungra Badshahpur",   "Uttar Pradesh",    "North",      2016, 0.86, False),
    (45,  "Hazaribagh",          "Jharkhand",        "East",       2018, 0.78, True),
    (46,  "Guwahati",            "Assam",            "North East", 2019, 0.88, False),
]

# Deterministic but realistic branch opening dates
OPENING_BASE = {2015: date(2015, 4, 1), 2016: date(2016, 4, 1),
                2017: date(2017, 4, 1), 2018: date(2018, 4, 1), 2019: date(2019, 4, 1)}

MALE_FIRST = ["Ramesh", "Suresh", "Mohan", "Rajesh", "Amit", "Vikram", "Sunil",
              "Sanjay", "Anil", "Deepak", "Prakash", "Dinesh", "Krishna", "Arun",
              "Nitin", "Manish", "Ravi", "Ajay", "Vijay", "Ashok", "Bharat",
              "Chandra", "Devendra", "Ganesh", "Harish", "Jitendra", "Kailash",
              "Lalit", "Mahesh", "Naresh", "Pankaj", "Rakesh", "Satish", "Tarun",
              "Umesh", "Vivek", "Yogesh", "Rahul"]
FEMALE_FIRST = ["Anita", "Sunita", "Kavita", "Pooja", "Priya", "Rekha", "Savitri",
                "Geeta", "Sita", "Radha", "Lakshmi", "Sarita", "Meena", "Rani",
                "Uma", "Bina", "Champa", "Devaki", "Indira", "Jaya", "Kamla",
                "Leela", "Mamta", "Nirmala", "Parvati", "Tara", "Usha", "Vimala",
                "Anjali", "Babita", "Chhaya", "Daya", "Ekta", "Farida", "Gayatri",
                "Hema", "Jyoti", "Shanti"]
SURNAMES = ["Devi", "Kumar", "Singh", "Yadav", "Verma", "Gupta", "Sharma",
            "Prasad", "Mishra", "Jha", "Tiwari", "Pandey", "Kumari", "Das",
            "Mahato", "Murmu", "Kujur", "Hansda", "Munda", "Toppo", "Tudu",
            "Gope", "Poddar", "Bose", "Sarkar", "Patel", "Shah", "Mehta",
            "Reddy", "Rao", "Nayak", "Naik", "Behera", "Sahoo", "Swain",
            "Mohanty", "Pattnaik", "Dutta", "Sarma", "Barman", "Ojha", "Thakur",
            "Choudhary", "Paswan", "Kushwaha", "Rai", "Sah", "Khan", "Ansari"]
ZH_LAST = ["Kumar", "Sharma", "Singh", "Prasad", "Verma", "Gupta", "Rao",
           "Das", "Pandey", "Mishra", "Jha", "Tiwari"]
ZH_FIRST_M = ["Rajesh", "Amit", "Vikram", "Sanjay", "Rakesh", "Mahesh", "Arun",
              "Sunil", "Deepak", "Pankaj"]
ZH_FIRST_F = ["Priya", "Sunita", "Kavita", "Rekha", "Meena", "Anita", "Geeta"]

# Loan products: id, name, min P, max P
PRODUCTS = [
    (1, "New Business Loan",   20000, 100000),
    (2, "Agriculture Loan",    15000,  60000),
    (3, "Education Loan",      25000,  80000),
    (4, "Healthcare Loan",     10000,  40000),
    (5, "Home Improvement",    30000, 100000),
    (6, "Emergency Loan",       5000,  30000),
]
PRODUCT_WEIGHTS = [0.34, 0.23, 0.15, 0.10, 0.09, 0.09]


def add_months(d, m):
    y = d.year + (d.month - 1 + m) // 12
    mo = (d.month - 1 + m) % 12 + 1
    if mo == 2:
        last = 29 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 28
    elif mo in (4, 6, 9, 11):
        last = 30
    else:
        last = 31
    return date(y, mo, min(d.day, last))


def iso(d):
    return d.strftime("%Y-%m-%d") if d is not None else None


# --------------------------------------------------------------------------
# 2. Build org + office rows
# --------------------------------------------------------------------------
office_rows = []
org_rows = []
officer_global_id = 0

for code, name, state, zone, oyear, perf, stagnant in BRANCHES:
    office_id = code  # office.id doubles as branch code for easy reading
    opening = OPENING_BASE[oyear] + timedelta(days=rng.randint(0, 200))
    activation = opening + timedelta(days=rng.randint(15, 90))
    bm_staff_id = rng.randint(1000, 9999)
    office_rows.append({
        "id": office_id, "hierarchy": ".1.2", "name": f"{code:03d}:{name}",
        "opening_date": iso(opening), "bm_staff_id": bm_staff_id,
        "activation_date": iso(activation),
        "activatedby_userid": rng.randint(1, 5), "version": 1,
    })
    zh = rng.choice(ZH_FIRST_M + ZH_FIRST_F) + " " + rng.choice(ZH_LAST)
    zh_id = rng.randint(100, 999)
    cm = rng.choice(ZH_FIRST_M) + " " + rng.choice(ZH_LAST)
    org_rows.append({
        "zone": zone, "branch": f"{code:03d}:{name}", "branch_name": name,
        "zonal_head": zh, "cm_id": rng.randint(1, 40), "circle_manager": cm,
        "actual_state": state, "zh_id": zh_id,
    })

n_off = len(BRANCHES)
print(f"[1/7] Branches: {n_off} (org, office) rows generated")


# --------------------------------------------------------------------------
# 3. Clients + officers per branch
# --------------------------------------------------------------------------
branch_meta = {}
for code, name, state, zone, oyear, perf, stagnant in BRANCHES:
    n_officers = rng.randint(4, 9)
    officers = list(range(officer_global_id + 1, officer_global_id + 1 + n_officers))
    officer_global_id += n_officers
    if stagnant:
        client_count = rng.randint(140, 260)
    else:
        client_count = rng.randint(420, 820)
    branch_meta[code] = {
        "officers": officers, "perf": perf, "stagnant": stagnant,
        "client_count": client_count,
        "growth_cutoff": date(2026, 4, 20) if stagnant else date(2026, 7, 20),
    }

def sample_first_loan_date(cutoff):
    """Sample a client's first-loan approval month (Jan 2023 .. cutoff) with a
    positive growth trend so recent months acquire more new customers."""
    last_m = (cutoff.year - 2023) * 12 + (cutoff.month - 1)
    months = list(range(last_m + 1))
    weights = [math.exp(0.08 * m) for m in months]
    m = rng.choices(months, weights=weights)[0]
    y = 2023 + m // 12
    mo = m % 12 + 1
    return date(y, mo, rng.randint(1, 28))


client_rows = []
client_id = 0
for code, name, state, zone, oyear, perf, stagnant in BRANCHES:
    meta = branch_meta[code]
    officers = meta["officers"]
    for _ in range(meta["client_count"]):
        client_id += 1
        first_loan = sample_first_loan_date(meta["growth_cutoff"])
        act = first_loan - timedelta(days=rng.randint(10, 40))
        gender = "F" if rng.random() < 0.55 else "M"
        first = rng.choice(FEMALE_FIRST) if gender == "F" else rng.choice(MALE_FIRST)
        dname = f"{first} {rng.choice(SURNAMES)}"
        staff = rng.choice(officers)
        client_rows.append({
            "id": client_id,
            "account_no": f"CL{code:03d}{client_id:06d}",
            "office_joining_date": iso(act),
            "office_id": code,
            "staff_id": staff,
            "display_name": dname,
            "date_of_birth": iso(date(rng.randint(1962, 2003), rng.randint(1, 12), rng.randint(1, 28))),
            "submittedon_date": iso(act - timedelta(days=rng.randint(5, 20))),
            "activatedon_userid": staff,
            "closedon_userid": None,
            "client_classification_cv_id": 100,
            "reactivated_on_date": None,
            "reactivated_on_userid": None,
            "first_loan_date": first_loan,
        })

print(f"[2/7] Clients: {client_id} rows generated")


# --------------------------------------------------------------------------
# 4. Groups (~35% of clients in groups of 5-15)
# --------------------------------------------------------------------------
group_rows = []
group_id = 0
for code, name, state, zone, oyear, perf, stagnant in BRANCHES:
    meta = branch_meta[code]
    branch_clients = [r for r in client_rows if r["office_id"] == code]
    rng.shuffle(branch_clients)
    chunk = []
    for c in branch_clients:
        if rng.random() < 0.35:
            chunk.append(c)
            if len(chunk) == rng.randint(5, 15):
                group_id += 1
                act = min(c["office_joining_date"] for c in chunk)
                gname = f"SLG-{code:03d}-{group_id:04d}"
                for cc in chunk:
                    cc["group_member"] = group_id
                group_rows.append({
                    "id": group_id, "status_enum": 300,
                    "activation_date": act,
                    "office_id": code, "staff_id": meta["officers"][0],
                    "display_name": gname, "hierarchy": ".1.2.1",
                    "closedon_date": None, "account_no": gname, "version": 1,
                })
                chunk = []
    # flush partial chunk
    if len(chunk) >= 2:
        group_id += 1
        act = min(c["office_joining_date"] for c in chunk)
        gname = f"SLG-{code:03d}-{group_id:04d}"
        for cc in chunk:
            cc["group_member"] = group_id
        group_rows.append({
            "id": group_id, "status_enum": 300,
            "activation_date": act,
            "office_id": code, "staff_id": meta["officers"][0],
            "display_name": gname, "hierarchy": ".1.2.1",
            "closedon_date": None, "account_no": gname, "version": 1,
        })

for r in client_rows:
    r.setdefault("group_member", None)

print(f"[3/7] Groups: {group_id} rows generated")


# --------------------------------------------------------------------------
# 5. Loans + repayments + arrears
# --------------------------------------------------------------------------
def branch_prob(perf):
    # Only genuinely under-performing branches (perf < 0.85) carry heavy
    # delinquency so the AI Advisor rules fire on a handful of branches only.
    late = max(0.03, 0.55 - 0.55 * perf)
    delq = max(0.03, 0.03 + max(0.0, (0.85 - perf)) * 3.6)
    return late, delq


loan_rows = []
repay_rows = []
arrears_rows = []
repay_id = 0
loan_id = 0

for c in client_rows:
    code = c["office_id"]
    perf = branch_meta[code]["perf"]
    late_p, delq_p = branch_prob(perf)

    n_loans = rng.choices([1, 2, 3], weights=[0.55, 0.30, 0.15])[0]
    first_loan_done = False
    prev_maturity = None

    for k in range(n_loans):
        # Behavior probabilities
        if not first_loan_done:
            r = rng.random()
            if r < delq_p:
                behavior = "delq"
            elif r < delq_p + late_p:
                behavior = "late"
            else:
                behavior = "healthy"
            first_loan_done = True
        else:
            behavior = rng.choices(["healthy", "late", "delq"], weights=[0.86, 0.10, 0.04])[0]

        # --- approval date ---
        if behavior == "delq":
            # recently-disbursed loan that defaults almost immediately.
            # Window kept strictly before June so monthly "new customer"
            # growth isn't distorted by retroactive default re-dating.
            approved = TODAY - timedelta(days=rng.randint(105, 205))
            submitted = approved - timedelta(days=rng.randint(2, 12))
        elif behavior == "late":
            # loan with a just-missed installment (last 10 months, before June)
            approved = TODAY - timedelta(days=rng.randint(75, 330))
            submitted = approved - timedelta(days=rng.randint(2, 12))
        else:
            if prev_maturity is None:
                approved = c["first_loan_date"]
            else:
                approved = prev_maturity + timedelta(days=rng.randint(20, 60))
            submitted = approved - timedelta(days=rng.randint(2, 12))
            if approved > TODAY:
                break

        # --- terms ---
        pid = rng.choices([p[0] for p in PRODUCTS], weights=PRODUCT_WEIGHTS)[0]
        pmin, pmax = PRODUCTS[pid - 1][2], PRODUCTS[pid - 1][3]
        if behavior == "delq":
            n_months = rng.randint(10, 14)
        else:
            n_months = rng.randint(10, 24)
        P = round(rng.uniform(pmin, pmax) / 100) * 100
        rate = round(rng.uniform(0.24, 0.28), 4)

        total_interest = round(P * rate * n_months / 12, 2)
        expected_total = round(P + total_interest, 2)
        principal_per = P / n_months
        interest_per = total_interest / n_months

        loan_id += 1
        group_id_val = c.get("group_member")
        officer = c["staff_id"]

        loan_rows.append({
            "id": loan_id,
            "account_no": f"LN{code:03d}{loan_id:06d}",
            "client_id": c["id"], "group_id": group_id_val,
            "product_id": pid, "loan_officer_id": officer,
            "principal_amount_proposed": P, "approved_principal": P,
            "annual_nominal_interest_rate": rate, "number_of_repayments": n_months,
            "submittedon_date": iso(submitted), "approvedon_date": iso(approved),
            "principal_disbursed_derived": P,
            "principal_outstanding_derived": None,
            "interest_charged_derived": total_interest,
            "interest_outstanding_derived": None,
            "fee_charges_charged_derived": 0,
            "total_expected_repayment_derived": expected_total,
            "total_outstanding_derived": None,
            "fixed_emi_amount": round(principal_per + interest_per, 2),
            "broken_period_interest": 0,
            "calculated_maturedon_date": iso(add_months(approved, n_months)),
        })

        # --- repayment schedule ---
        inst_rows = []
        for kk in range(1, n_months + 1):
            from_d = add_months(approved, kk - 1)
            due_d = add_months(approved, kk)
            p_amt = round(P * kk / n_months - P * (kk - 1) / n_months, 2)
            i_amt = round(total_interest * kk / n_months - total_interest * (kk - 1) / n_months, 2)
            inst_rows.append({
                "fromdate": from_d, "duedate": due_d, "installment": kk,
                "principal_amount": p_amt, "interest_amount": i_amt,
            })

        # --- payment status ---
        due = [r for r in inst_rows if r["duedate"] <= TODAY]
        paid_indices = set()

        if behavior == "healthy":
            paid_indices = set(range(len(inst_rows)))
        elif behavior == "late":
            if due:
                # pay everything except the most recent 1-2 due installments
                n_unpaid = 1 if rng.random() < 0.7 else 2
                unpaid = due[-n_unpaid:]
                paid_indices = {i for i, r in enumerate(inst_rows) if r not in unpaid}
            else:
                paid_indices = set(range(len(inst_rows)))
        else:  # delq — pay the first few installments then stop defaulting
            k_paid = rng.randint(0, 2)
            offset_days = (TODAY - approved).days
            if offset_days < (k_paid + 1) * 30:
                k_paid = max(0, offset_days // 30 - 1)
            paid_indices = {i for i, r in enumerate(inst_rows) if i < k_paid}

        # write repayment rows
        outstanding_p = outstanding_i = 0.0
        overdue_p = overdue_i = 0.0
        overdue_since = None
        for i, r in enumerate(inst_rows):
            repay_id += 1
            if i in paid_indices:
                cleared = r["duedate"] + timedelta(days=rng.randint(0, 6))
                repay_rows.append({
                    "id": repay_id, "loan_id": loan_id,
                    "fromdate": iso(r["fromdate"]), "duedate": iso(r["duedate"]),
                    "installment": r["installment"],
                    "principal_amount": r["principal_amount"],
                    "principal_completed_derived": r["principal_amount"],
                    "interest_amount": r["interest_amount"],
                    "interest_completed_derived": r["interest_amount"],
                    "completed_derived": 1,
                    "createdby_id": officer, "created_date": iso(r["fromdate"]),
                    "lastmodifiedby_id": 1, "lastmodified_date": iso(cleared),
                    "emi_cleared_on": iso(cleared),
                })
            else:
                # partial payment chance for late loans
                partial = rng.random() < 0.12
                p_done = round(r["principal_amount"] * 0.5, 2) if partial else 0.0
                i_done = round(r["interest_amount"] * 0.5, 2) if partial else 0.0
                repay_rows.append({
                    "id": repay_id, "loan_id": loan_id,
                    "fromdate": iso(r["fromdate"]), "duedate": iso(r["duedate"]),
                    "installment": r["installment"],
                    "principal_amount": r["principal_amount"],
                    "principal_completed_derived": p_done,
                    "interest_amount": r["interest_amount"],
                    "interest_completed_derived": i_done,
                    "completed_derived": 1 if (partial and p_done >= r["principal_amount"]) else 0,
                    "createdby_id": officer, "created_date": iso(r["fromdate"]),
                    "lastmodifiedby_id": 1, "lastmodified_date": None,
                    "emi_cleared_on": None,
                })
                outstanding_p += r["principal_amount"] - p_done
                outstanding_i += r["interest_amount"] - i_done
                if r["duedate"] < TODAY:
                    overdue_p += r["principal_amount"] - p_done
                    overdue_i += r["interest_amount"] - i_done
                    if overdue_since is None or r["duedate"] < overdue_since:
                        overdue_since = r["duedate"]

        # back-fill loan aggregates
        loan_rows[-1]["principal_outstanding_derived"] = round(outstanding_p, 2)
        loan_rows[-1]["interest_outstanding_derived"] = round(outstanding_i, 2)
        loan_rows[-1]["total_outstanding_derived"] = round(outstanding_p + outstanding_i, 2)

        # arrears record
        if overdue_p + overdue_i > 0 and overdue_since is not None:
            dpd = (TODAY - overdue_since).days
            if dpd > 0:
                arrears_rows.append({
                    "loan_id": loan_id,
                    "principal_overdue_derived": round(overdue_p, 2),
                    "interest_overdue_derived": round(overdue_i, 2),
                    "fee_charges_overdue_derived": 0,
                    "penalty_charges_overdue_derived": round(overdue_p * 0.02, 2),
                    "total_overdue_derived": round(overdue_p + overdue_i, 2),
                    "overdue_since_date_derived": iso(overdue_since),
                    "dpd_days": dpd,
                })

        prev_maturity = add_months(approved, n_months)

print(f"[4/7] Loans: {loan_id}, repayments: {repay_id}, arrears: {len(arrears_rows)}")


# --------------------------------------------------------------------------
# 6. Sanity checks (before writing)
# --------------------------------------------------------------------------
repay_df = pd.DataFrame(repay_rows)
loan_df = pd.DataFrame(loan_rows)
arrears_df = pd.DataFrame(arrears_rows)
client_df = pd.DataFrame(client_rows)

for col in ["duedate", "emi_cleared_on"]:
    repay_df[col] = pd.to_datetime(repay_df[col])

cutoff = pd.Timestamp("2026-06-30")
due = repay_df[repay_df["duedate"] <= cutoff]
collected = due["principal_completed_derived"].sum()
expected = due["principal_amount"].sum()

print("\n--- SANITY CHECK ---")
print(f"Collection rate till 2026-06-30: {collected / expected * 100:.2f}%")
disb = loan_df["principal_disbursed_derived"].sum()
over30 = arrears_df[arrears_df["dpd_days"] > 30]["total_overdue_derived"].sum()
print(f"PAR > 30 days (overall): {over30 / disb * 100:.2f}%")
buckets = arrears_df.assign(
    bucket=lambda d: pd.cut(d["dpd_days"], [-1, 0, 30, 60, 9999],
                            labels=["Current", "1-30", "31-60", "60+"]))["bucket"].value_counts()
print("Delinquency buckets:", buckets.to_dict())

# Per-branch 30-day collection + PAR (so advisor rules can be seen to fire)
last30 = repay_df[repay_df["duedate"] >= pd.Timestamp("2026-07-11")]
last30_collected = last30.groupby("loan_id")["principal_completed_derived"].sum()
last30_expected = last30.groupby("loan_id")["principal_amount"].sum()
per_loan_30 = (last30_collected / last30_expected).to_frame("rate30")
per_loan_30 = per_loan_30.reset_index().merge(loan_df[["id", "client_id"]], left_on="loan_id", right_on="id")
per_loan_30 = per_loan_30.merge(client_df[["id", "office_id"]], left_on="client_id", right_on="id")
branch30 = per_loan_30.groupby("office_id")["rate30"].mean().sort_values()
print("\nLowest 30-day collection branches:")
print(branch30.head(6).round(3).to_string())
print("Highest:", branch30.tail(2).round(3).to_dict())


# --------------------------------------------------------------------------
# 7. Write CSVs
# --------------------------------------------------------------------------
def write(df, fname):
    df.to_csv(os.path.join(DATA_DIR, fname), index=False)
    print(f"wrote {fname}  ({len(df):,} rows)")


org_df = pd.DataFrame(org_rows)
office_df = pd.DataFrame(office_rows)
group_df = pd.DataFrame(group_rows)
loan_cols = ["id", "account_no", "client_id", "group_id", "product_id", "loan_officer_id",
             "principal_amount_proposed", "approved_principal", "annual_nominal_interest_rate",
             "number_of_repayments", "submittedon_date", "approvedon_date",
             "principal_disbursed_derived", "principal_outstanding_derived",
             "interest_charged_derived", "interest_outstanding_derived",
             "fee_charges_charged_derived", "total_expected_repayment_derived",
             "total_outstanding_derived", "fixed_emi_amount", "broken_period_interest",
             "calculated_maturedon_date"]
repay_cols = ["id", "loan_id", "fromdate", "duedate", "installment", "principal_amount",
              "principal_completed_derived", "interest_amount", "interest_completed_derived",
              "completed_derived", "createdby_id", "created_date", "lastmodifiedby_id",
              "lastmodified_date", "emi_cleared_on"]
client_cols = ["id", "account_no", "office_joining_date", "office_id", "staff_id",
               "display_name", "date_of_birth", "submittedon_date", "activatedon_userid",
               "closedon_userid", "client_classification_cv_id", "reactivated_on_date",
               "reactivated_on_userid"]
group_cols = ["id", "status_enum", "activation_date", "office_id", "staff_id",
              "display_name", "hierarchy", "closedon_date", "account_no", "version"]
org_cols = ["zone", "branch", "branch_name", "zonal_head", "cm_id", "circle_manager",
            "actual_state", "zh_id"]
office_cols = ["id", "hierarchy", "name", "opening_date", "bm_staff_id",
               "activation_date", "activatedby_userid", "version"]
arrears_cols = ["loan_id", "principal_overdue_derived", "interest_overdue_derived",
                "fee_charges_overdue_derived", "penalty_charges_overdue_derived",
                "total_overdue_derived", "overdue_since_date_derived", "dpd_days"]

write(org_df[org_cols], "new_ORG.csv")
write(office_df[office_cols], "new_office.csv")
write(group_df[group_cols], "new_group.csv")
write(client_df[client_cols], "new_client.csv")
write(loan_df[loan_cols], "new_loan.csv")
write(repay_df[repay_cols], "new_loan_repayment.csv")
write(arrears_df[arrears_cols], "cleaned_arrears.csv")

print("\nDone.")
