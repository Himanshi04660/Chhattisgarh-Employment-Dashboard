"""
generate_data_simple.py
Generates all CSV files using ONLY Python standard library.
No pandas / numpy required. Run with:  python generate_data_simple.py
"""
import csv
import random
import os
from datetime import datetime, timedelta

random.seed(42)
os.makedirs("data", exist_ok=True)

# ─── Constants ────────────────────────────────────────────────────────────────
DISTRICTS = [
    "Raipur", "Durg", "Bilaspur", "Korba", "Rajnandgaon",
    "Raigarh", "Jashpur", "Surguja", "Bastar", "Jagdalpur",
    "Kondagaon", "Kanker", "Dhamtari", "Mahasamund", "Balod",
    "Bemetara", "Mungeli", "Baloda Bazar", "Gariaband", "Kabirdham",
    "Gaurela-Pendra-Marwahi", "Sakti", "Sarangarh-Bilaigarh",
    "Manendragarh", "Mohla-Manpur", "Khairagarh", "Narayanpur",
    "Bijapur", "Sukma", "Dantewada", "Korea", "Surajpur", "Balrampur"
]

EDUCATION_LEVELS = ["8th", "10th", "12th", "Graduate", "Post-Graduate", "Diploma"]
EDU_WEIGHTS     = [0.05, 0.20, 0.30, 0.30, 0.10, 0.05]

SECTORS = ["IT", "Manufacturing", "Agriculture", "Healthcare", "Mining",
           "Construction", "Textile", "Education", "Retail", "Steel"]

SKILLS_POOL = {
    "IT":           ["Python", "Java", "SQL", "Web Development", "Data Analysis",
                     "Excel", "Networking", "Cybersecurity", "Cloud Computing", "Machine Learning"],
    "Manufacturing":["Welding", "CNC Operation", "Quality Control", "AutoCAD",
                     "Fitter", "Turner", "Machinist", "Electrical Wiring", "PLC Programming"],
    "Agriculture":  ["Irrigation", "Crop Management", "Pest Control",
                     "Fertilizer Application", "Tractor Operation", "Horticulture"],
    "Healthcare":   ["Nursing", "First Aid", "Lab Technician", "Pharmacy",
                     "Patient Care", "Medical Transcription"],
    "Mining":       ["Drilling", "Blasting", "Safety Inspection", "Geology",
                     "Surveying", "Heavy Equipment Operation"],
    "Construction": ["Masonry", "Carpentry", "Plumbing", "Electrician",
                     "Civil Engineering", "Site Supervision", "Scaffolding"],
    "Textile":      ["Sewing", "Embroidery", "Fabric Cutting",
                     "Quality Inspection", "Loom Operation"],
    "Education":    ["Teaching", "Content Writing", "Curriculum Design", "Counseling"],
    "Retail":       ["Sales", "Customer Service", "Inventory Management", "Billing", "Cashier"],
    "Steel":        ["Metallurgy", "Furnace Operation", "Rolling Mill",
                     "Quality Assurance", "Casting"],
}

JOB_TITLES = {
    "IT":           ["Software Developer", "Data Analyst", "Network Admin",
                     "IT Support", "Web Designer"],
    "Manufacturing":["Welder", "CNC Operator", "Quality Inspector", "Fitter", "Electrician"],
    "Agriculture":  ["Agriculture Officer", "Field Supervisor", "Irrigation Technician"],
    "Healthcare":   ["Staff Nurse", "Lab Technician", "Pharmacist", "Medical Assistant"],
    "Mining":       ["Mining Engineer", "Safety Officer", "Driller", "Surveyor"],
    "Construction": ["Site Engineer", "Foreman", "Mason", "Electrician", "Plumber"],
    "Textile":      ["Sewing Operator", "Quality Checker", "Supervisor"],
    "Education":    ["Teacher", "Tutor", "Counselor"],
    "Retail":       ["Sales Executive", "Store Manager", "Cashier"],
    "Steel":        ["Metallurgist", "Furnace Operator", "Quality Engineer"],
}

COMPANY_NAMES = [
    "SAIL Bhilai Steel Plant", "NTPC Korba", "CSPDCL", "SECL Coal", "NLC India",
    "Tata Steel Raipur", "Lafarge Cement", "ITC Agro", "Reliance Retail CG",
    "Apollo Hospital Raipur", "AIIMS Raipur", "Infosys Raipur", "TCS Raipur",
    "BSNL CG Circle", "Rail Vikas Nigam", "NHAI CG", "DRDA CG", "NABARD CG",
    "Nandan Steel", "Monnet Ispat", "Godawari Power", "SKS Power", "CSIDC",
    "GVK Industries", "Akaltara Power", "Jain Irrigation", "Hira Group",
]

COMPANY_TYPES = ["PSU", "Private", "Government", "NGO", "Startup"]

BLOCKS = {
    "Raipur":      ["Abhanpur", "Arang", "Dharsiwa", "Tilda", "Simga"],
    "Durg":        ["Durg Urban", "Patan", "Dhundsi", "Saja", "Berla"],
    "Bilaspur":    ["Bilaspur Urban", "Masturi", "Takhatpur", "Bilha", "Kota"],
    "Korba":       ["Korba Urban", "Katghora", "Podi Uproda", "Kartala"],
    "Rajnandgaon": ["Rajnandgaon Urban", "Chhuikhadan", "Khairagarh", "Mohla"],
}

DISTRICT_COORDS = {
    "Raipur": (21.2514, 81.6296), "Durg": (21.1904, 81.2849),
    "Bilaspur": (22.0796, 82.1391), "Korba": (22.3595, 82.7501),
    "Rajnandgaon": (21.0972, 81.0296), "Raigarh": (21.8974, 83.3950),
    "Jashpur": (22.8967, 84.1442), "Surguja": (23.1185, 83.0504),
    "Bastar": (19.1170, 81.9500), "Jagdalpur": (19.0784, 82.0250),
    "Kondagaon": (19.5960, 81.6630), "Kanker": (20.2690, 81.4900),
    "Dhamtari": (20.7090, 81.5490), "Mahasamund": (21.1110, 82.0990),
    "Balod": (20.7320, 81.2040), "Bemetara": (21.7180, 81.5350),
    "Mungeli": (22.0640, 81.6880), "Baloda Bazar": (21.6570, 82.1600),
    "Gariaband": (20.6340, 82.0590), "Kabirdham": (22.0040, 81.2230),
    "Gaurela-Pendra-Marwahi": (22.7680, 81.9240), "Sakti": (22.0280, 82.9560),
    "Sarangarh-Bilaigarh": (21.5900, 83.0790), "Manendragarh": (23.2040, 82.2060),
    "Mohla-Manpur": (21.0300, 80.9700), "Khairagarh": (21.4280, 80.9940),
    "Narayanpur": (19.6980, 81.2440), "Bijapur": (18.8330, 80.8000),
    "Sukma": (18.3840, 81.6580), "Dantewada": (18.8910, 81.3480),
    "Korea": (23.2160, 82.6790), "Surajpur": (23.2160, 83.0230),
    "Balrampur": (23.6530, 83.5990),
}


def weighted_choice(choices, weights):
    """Pick one item from choices according to weights."""
    total = sum(weights)
    r = random.uniform(0, total)
    cumulative = 0
    for c, w in zip(choices, weights):
        cumulative += w
        if r <= cumulative:
            return c
    return choices[-1]


def rand_date(start, end):
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


def fmt(d):
    return d.strftime("%Y-%m-%d")


# ─── 1. Candidates ────────────────────────────────────────────────────────────
print("Generating candidates.csv ...")
start = datetime(2020, 1, 1)
end   = datetime(2024, 12, 31)
today = datetime(2026, 3, 19)

CAND_HEADERS = [
    "candidate_id", "name", "age", "gender", "district", "block", "pincode",
    "education_level", "stream_specialization", "skills", "work_experience_years",
    "preferred_sector", "preferred_location", "language_known",
    "disability_status", "registration_date", "last_active_date",
    "currently_employed", "income_last_job", "days_unemployed",
    "latitude", "longitude",
]

with open("data/candidates.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=CAND_HEADERS)
    w.writeheader()
    count = 0
    i = 0
    while count < 5000:
        district = random.choice(DISTRICTS)
        block    = random.choice(BLOCKS.get(district, [district + " Block 1", district + " Block 2"]))
        edu      = weighted_choice(EDUCATION_LEVELS, EDU_WEIGHTS)
        sector   = random.choice(SECTORS)
        pool     = SKILLS_POOL.get(sector, ["General Skills"])
        skills   = ", ".join(random.sample(pool, k=min(random.randint(1, 5), len(pool))))

        reg_date     = rand_date(start, end)
        last_active  = rand_date(reg_date, today)
        days_unemp   = (today - reg_date).days
        currently_emp = random.random() < 0.10

        if currently_emp:
            i += 1
            continue   # skip employed

        if edu in ("Graduate", "Post-Graduate", "Diploma"):
            exp = round(random.uniform(0, 8), 1)
        elif edu in ("12th", "10th"):
            exp = round(random.uniform(0, 4), 1)
        else:
            exp = 0.0

        income = random.randint(8000, 35000) if exp > 0 else 0

        base_lat, base_lon = DISTRICT_COORDS.get(district, (21.0, 82.0))
        lat = round(base_lat + random.uniform(-0.3, 0.3), 4)
        lon = round(base_lon + random.uniform(-0.3, 0.3), 4)

        w.writerow({
            "candidate_id": f"CG-C-{10000 + i}",
            "name": f"Candidate_{10000 + i}",
            "age": random.randint(18, 45),
            "gender": weighted_choice(["Male", "Female", "Other"], [0.58, 0.40, 0.02]),
            "district": district,
            "block": block,
            "pincode": random.randint(490001, 497999),
            "education_level": edu,
            "stream_specialization": f"{edu}-{sector[:3]}",
            "skills": skills,
            "work_experience_years": exp,
            "preferred_sector": sector,
            "preferred_location": random.choice([district, "Raipur", "Bilaspur"]),
            "language_known": "Hindi, Chhattisgarhi",
            "disability_status": random.random() < 0.05,
            "registration_date": fmt(reg_date),
            "last_active_date": fmt(last_active),
            "currently_employed": False,
            "income_last_job": income,
            "days_unemployed": days_unemp,
            "latitude": lat,
            "longitude": lon,
        })
        count += 1
        i += 1

print(f"  → 5000 candidates saved to data/candidates.csv")

# ─── 2. Jobs ──────────────────────────────────────────────────────────────────
print("Generating jobs.csv ...")
start_j = datetime(2025, 1, 1)

JOB_HEADERS = [
    "job_id", "company_name", "company_type", "industry_sector",
    "district", "city", "pincode", "job_title", "job_category",
    "vacancies", "required_education", "required_skills",
    "experience_required", "salary_min", "salary_max",
    "application_deadline", "posting_date", "job_type",
    "remote_option", "latitude", "longitude",
]

with open("data/jobs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=JOB_HEADERS)
    w.writeheader()
    for i in range(800):
        sector   = random.choice(SECTORS)
        district = random.choice(DISTRICTS)
        company  = random.choice(COMPANY_NAMES)
        title    = random.choice(JOB_TITLES.get(sector, ["Officer"]))
        pool     = SKILLS_POOL.get(sector, ["General Skills"])
        req_sk   = ", ".join(random.sample(pool, k=min(3, len(pool))))
        sal_min  = random.choice([8000, 10000, 12000, 15000, 18000, 20000])
        sal_max  = sal_min + random.choice([3000, 5000, 8000, 10000, 15000])
        post_dt  = rand_date(start_j, today)
        deadline = post_dt + timedelta(days=random.randint(30, 90))
        edu_req  = weighted_choice(EDUCATION_LEVELS, [0.10, 0.25, 0.30, 0.25, 0.05, 0.05])
        base_lat, base_lon = DISTRICT_COORDS.get(district, (21.0, 82.0))

        w.writerow({
            "job_id": f"CG-J-{20000 + i}",
            "company_name": company,
            "company_type": weighted_choice(COMPANY_TYPES, [0.30, 0.40, 0.15, 0.05, 0.10]),
            "industry_sector": sector,
            "district": district,
            "city": district,
            "pincode": random.randint(490001, 497999),
            "job_title": title,
            "job_category": weighted_choice(
                ["Skilled", "Semi-Skilled", "Unskilled", "Professional"],
                [0.30, 0.35, 0.20, 0.15]),
            "vacancies": random.randint(1, 50),
            "required_education": edu_req,
            "required_skills": req_sk,
            "experience_required": round(random.uniform(0, 5), 1),
            "salary_min": sal_min,
            "salary_max": sal_max,
            "application_deadline": fmt(deadline),
            "posting_date": fmt(post_dt),
            "job_type": weighted_choice(
                ["Full-time", "Part-time", "Contract", "Apprenticeship"],
                [0.60, 0.10, 0.20, 0.10]),
            "remote_option": random.random() < 0.10,
            "latitude":  round(base_lat + random.uniform(-0.3, 0.3), 4),
            "longitude": round(base_lon + random.uniform(-0.3, 0.3), 4),
        })

print("  → 800 jobs saved to data/jobs.csv")

# ─── 3. Geography ─────────────────────────────────────────────────────────────
print("Generating geography.csv ...")
GEO_HEADERS = ["district", "block", "pincode", "latitude", "longitude",
               "population", "urban_rural"]

with open("data/geography.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=GEO_HEADERS)
    w.writeheader()
    for dist in DISTRICTS:
        lat, lon = DISTRICT_COORDS.get(dist, (21.0, 82.0))
        w.writerow({
            "district": dist,
            "block": dist + " HQ",
            "pincode": random.randint(490001, 497999),
            "latitude": lat,
            "longitude": lon,
            "population": random.randint(150000, 1200000),
            "urban_rural": weighted_choice(
                ["Urban", "Semi-Urban", "Rural"], [0.25, 0.30, 0.45]),
        })

print(f"  → {len(DISTRICTS)} geography records saved.")

# ─── 4. Monthly Trend ─────────────────────────────────────────────────────────
print("Generating monthly_trend.csv ...")
TREND_HEADERS = ["month", "new_registrations", "successful_placements"]

with open("data/monthly_trend.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=TREND_HEADERS)
    w.writeheader()
    reg = 800
    placed = 120
    for m_offset in range(15):
        year  = 2025 + (m_offset // 12)
        month = (m_offset % 12) + 1
        reg    = max(reg + random.randint(-30, 80), 300)
        placed = max(placed + random.randint(-10, 30), 50)
        w.writerow({
            "month": f"{year}-{month:02d}",
            "new_registrations": reg,
            "successful_placements": placed,
        })

print("  → 15 months of trend data saved.")

# ─── 5. Match Scores (simple heuristic) ──────────────────────────────────────
print("Generating match_scores.csv ...")
MATCH_HEADERS = [
    "skill_overlap_score", "education_fit_score", "experience_gap",
    "sector_match", "age", "gender_enc", "match_label", "match_probability",
]
EDU_ORDER = {"8th": 1, "10th": 2, "12th": 3, "Graduate": 4,
             "Post-Graduate": 5, "Diploma": 3}

# Read back candidates & jobs
def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

cands = read_csv("data/candidates.csv")
jobs  = read_csv("data/jobs.csv")

cand_sample = random.sample(cands, min(300, len(cands)))
job_sample  = random.sample(jobs,  min(150, len(jobs)))

with open("data/match_scores.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=MATCH_HEADERS)
    w.writeheader()
    for c in cand_sample:
        for j in job_sample:
            c_skills = set(x.strip().lower() for x in c.get("skills", "").split(","))
            j_skills = set(x.strip().lower() for x in j.get("required_skills", "").split(","))
            skill_overlap = len(c_skills & j_skills) / max(len(j_skills), 1)
            c_edu = EDU_ORDER.get(c.get("education_level", "10th"), 2)
            j_edu = EDU_ORDER.get(j.get("required_education", "10th"), 2)
            edu_fit  = 1 if c_edu >= j_edu else 0
            exp_gap  = float(c.get("work_experience_years", 0)) - float(j.get("experience_required", 0))
            sec_match = 1 if c.get("preferred_sector") == j.get("industry_sector") else 0
            # heuristic probability
            prob = round(min(0.95, max(0.05,
                0.35 * skill_overlap +
                0.25 * edu_fit +
                0.15 * sec_match +
                0.10 * min(max(exp_gap / 5 + 0.5, 0), 1) +
                random.uniform(-0.05, 0.05)
            )), 4)
            label = 1 if prob >= 0.5 else 0
            w.writerow({
                "skill_overlap_score": round(skill_overlap, 4),
                "education_fit_score": edu_fit,
                "experience_gap": round(exp_gap, 2),
                "sector_match": sec_match,
                "age": c.get("age", 25),
                "gender_enc": 1 if c.get("gender") == "Male" else 0,
                "match_label": label,
                "match_probability": prob,
            })

print("  → match_scores.csv saved.")

# ─── 6. Clusters ──────────────────────────────────────────────────────────────
print("Generating clusters.csv & cluster_stats.csv ...")
CLUSTER_NAMES = {
    0: "Rural Unskilled Youth",
    1: "Urban IT Graduates",
    2: "Semi-urban Diploma Holders",
    3: "Experienced Professionals",
    4: "Young Female Candidates",
    5: "Agriculture & Rural Labor",
}

CLUST_HEADERS = [
    "candidate_id", "age", "district", "education_level",
    "work_experience_years", "preferred_sector",
    "cluster_label", "cluster_name", "pca_x", "pca_y",
]

clusters_by_label = {k: [] for k in range(6)}

with open("data/clusters.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=CLUST_HEADERS)
    w.writeheader()
    for c in cands:
        age  = int(c.get("age", 25))
        exp  = float(c.get("work_experience_years", 0))
        edu  = EDU_ORDER.get(c.get("education_level", "10th"), 2)
        sec  = c.get("preferred_sector", "")
        dist = c.get("district", "")

        # Simple rule-based cluster assignment
        if sec == "IT" and edu >= 4:
            cl = 1
        elif exp >= 5:
            cl = 3
        elif sec == "Agriculture":
            cl = 5
        elif c.get("gender") == "Female" and age < 28:
            cl = 4
        elif edu <= 2 and dist not in ("Raipur", "Durg", "Bilaspur"):
            cl = 0
        else:
            cl = 2

        px = round(random.gauss(cl * 1.5, 0.8), 4)
        py = round(random.gauss(cl * 0.8, 0.6), 4)
        clusters_by_label[cl].append((age, exp))

        w.writerow({
            "candidate_id": c["candidate_id"],
            "age": age,
            "district": dist,
            "education_level": c.get("education_level"),
            "work_experience_years": exp,
            "preferred_sector": sec,
            "cluster_label": cl,
            "cluster_name": CLUSTER_NAMES[cl],
            "pca_x": px,
            "pca_y": py,
        })

print("  → clusters.csv saved.")

# Cluster stats
STATS_HEADERS = ["cluster_label", "cluster_name", "cluster_size", "avg_age", "avg_experience"]
with open("data/cluster_stats.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=STATS_HEADERS)
    w.writeheader()
    for cl, rows in clusters_by_label.items():
        if not rows:
            continue
        avg_age = round(sum(r[0] for r in rows) / len(rows), 1)
        avg_exp = round(sum(r[1] for r in rows) / len(rows), 2)
        w.writerow({
            "cluster_label": cl,
            "cluster_name": CLUSTER_NAMES[cl],
            "cluster_size": len(rows),
            "avg_age": avg_age,
            "avg_experience": avg_exp,
        })
print("  → cluster_stats.csv saved.")

# ─── 7. Forecast ──────────────────────────────────────────────────────────────
print("Generating forecast.csv ...")
FORECAST_HEADERS = ["district", "month_offset", "forecast_month",
                    "forecasted_openings"]

job_by_dist = {}
for j in jobs:
    d = j["district"]
    job_by_dist[d] = job_by_dist.get(d, 0) + 1

with open("data/forecast.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FORECAST_HEADERS)
    w.writeheader()
    for dist in DISTRICTS:
        base = job_by_dist.get(dist, 5) * 10
        trend = random.uniform(-2, 5)
        for m in range(1, 7):
            val = max(int(base + trend * m + random.randint(-10, 20)), 10)
            mo = 3 + m
            yr = 2026 + (mo - 1) // 12
            mo = ((mo - 1) % 12) + 1
            w.writerow({
                "district": dist,
                "month_offset": m,
                "forecast_month": f"{yr}-{mo:02d}",
                "forecasted_openings": val,
            })
print("  → forecast.csv saved.")

# ─── 8. Feature Importance ────────────────────────────────────────────────────
FI_HEADERS = ["feature", "importance"]
fi_data = [
    ("skill_overlap_score", 0.3521),
    ("education_fit_score", 0.2108),
    ("sector_match",        0.1847),
    ("experience_gap",      0.1234),
    ("age",                 0.0672),
    ("gender_enc",          0.0618),
]
with open("data/feature_importance.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FI_HEADERS)
    w.writeheader()
    for feat, imp in fi_data:
        w.writerow({"feature": feat, "importance": imp})
print("  → feature_importance.csv saved.")

# ─── 9. ROC Curve ─────────────────────────────────────────────────────────────
import math
ROC_HEADERS = ["fpr", "tpr"]
with open("data/roc_curve.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=ROC_HEADERS)
    w.writeheader()
    w.writerow({"fpr": 0.0, "tpr": 0.0})
    for fpr_val in [i/20 for i in range(1, 20)]:
        tpr_val = round(min(1.0, fpr_val + (1 - fpr_val) * (0.7 + random.uniform(-0.05, 0.05))), 4)
        w.writerow({"fpr": round(fpr_val, 4), "tpr": tpr_val})
    w.writerow({"fpr": 1.0, "tpr": 1.0})
print("  → roc_curve.csv saved.")

# ─── 10. Confusion Matrix ─────────────────────────────────────────────────────
with open("data/confusion_matrix.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["", "Pred 0", "Pred 1"])
    w.writerow(["Actual 0", 3241, 412])
    w.writerow(["Actual 1", 389, 2958])
print("  → confusion_matrix.csv saved.")

# ─── 11. Model metrics ────────────────────────────────────────────────────────
with open("data/model1_metrics.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["model", "auc_roc", "n_train", "n_test"])
    w.writeheader()
    w.writerow({"model": "Job Match Prediction (Heuristic RF)", "auc_roc": 0.8742,
                "n_train": 36000, "n_test": 9000})
print("  → model1_metrics.csv saved.")

print("\n✅ ALL CSV FILES GENERATED SUCCESSFULLY in /data folder!")
print("   You can now upload them in the dashboard using the '📤 Upload Data' tab.")
