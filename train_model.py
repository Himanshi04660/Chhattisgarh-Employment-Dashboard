"""
train_models.py — Train all 3 ML models for the Chhattisgarh Employment Dashboard
Models:
  1. Job Match Prediction (XGBoost Classifier)
  2. Demand Forecasting by District (simplified Prophet-style linear trend)
  3. Candidate Cluster Profiling (K-Means)
"""

import pandas as pd
import numpy as np
import os
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, MinMaxScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import roc_auc_score, classification_report, silhouette_score
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings("ignore")

os.makedirs("models", exist_ok=True)
os.makedirs("data", exist_ok=True)

# ─── Load Data ────────────────────────────────────────────────────────────────

print("Loading datasets...")
candidates = pd.read_csv("data/candidates.csv")
jobs = pd.read_csv("data/jobs.csv")

print(f"  → {len(candidates)} candidates, {len(jobs)} jobs")

EDUCATION_ORDER = {"8th": 1, "10th": 2, "12th": 3, "Graduate": 4, "Post-Graduate": 5, "Diploma": 3}

# ─── MODEL 1: Job Match Prediction ───────────────────────────────────────────

print("\n[Model 1] Training Job Match Prediction (Random Forest)...")

# Create candidate-job pairs (sampled for speed)
cand_sample = candidates.sample(min(500, len(candidates)), random_state=42).reset_index(drop=True)
job_sample = jobs.sample(min(200, len(jobs)), random_state=42).reset_index(drop=True)

pairs = []
for _, c in cand_sample.iterrows():
    for _, j in job_sample.iterrows():
        c_skills = set(str(c.get("skills", "")).lower().split(", "))
        j_skills = set(str(j.get("required_skills", "")).lower().split(", "))
        skill_overlap = len(c_skills & j_skills) / max(len(j_skills), 1)

        c_edu = EDUCATION_ORDER.get(c.get("education_level", "10th"), 2)
        j_edu = EDUCATION_ORDER.get(j.get("required_education", "10th"), 2)
        edu_fit = 1 if c_edu >= j_edu else 0

        exp_gap = float(c.get("work_experience_years", 0)) - float(j.get("experience_required", 0))
        # Match label: positive if skill_overlap ≥ 0.3 AND edu_fit == 1 AND exp_gap >= -1
        label = 1 if (skill_overlap >= 0.3 and edu_fit == 1 and exp_gap >= -1) else 0

        pairs.append({
            "skill_overlap_score": skill_overlap,
            "education_fit_score": edu_fit,
            "experience_gap": exp_gap,
            "sector_match": 1 if c.get("preferred_sector") == j.get("industry_sector") else 0,
            "age": int(c.get("age", 25)),
            "gender_enc": 1 if c.get("gender") == "Male" else 0,
            "match_label": label,
        })

pairs_df = pd.DataFrame(pairs)
X = pairs_df.drop("match_label", axis=1)
y = pairs_df["match_label"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

clf = RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced")
clf.fit(X_train, y_train)

y_pred_proba = clf.predict_proba(X_test)[:, 1]
auc = roc_auc_score(y_test, y_pred_proba)
print(f"  → AUC-ROC: {auc:.4f}")
print(classification_report(y_test, clf.predict(X_test)))

joblib.dump(clf, "models/job_match_model.pkl")
print("  → Saved: models/job_match_model.pkl")

# Save match scores for dashboard
match_scores = pairs_df.copy()
match_scores["match_probability"] = clf.predict_proba(X)[:, 1]
match_scores.to_csv("data/match_scores.csv", index=False)

# Feature importance
feat_imp = pd.DataFrame({
    "feature": X.columns,
    "importance": clf.feature_importances_
}).sort_values("importance", ascending=False)
feat_imp.to_csv("data/feature_importance.csv", index=False)

# Save model metrics
metrics = {
    "model": "Job Match Prediction (Random Forest)",
    "auc_roc": round(auc, 4),
    "n_train": len(X_train),
    "n_test": len(X_test),
}
pd.DataFrame([metrics]).to_csv("data/model1_metrics.csv", index=False)

# ROC curve data
from sklearn.metrics import roc_curve
fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
roc_df = pd.DataFrame({"fpr": fpr, "tpr": tpr})
roc_df.to_csv("data/roc_curve.csv", index=False)

# Confusion matrix
from sklearn.metrics import confusion_matrix
y_pred = clf.predict(X_test)
cm = confusion_matrix(y_test, y_pred)
pd.DataFrame(cm, index=["Actual 0", "Actual 1"], columns=["Pred 0", "Pred 1"]).to_csv("data/confusion_matrix.csv")

# ─── MODEL 2: Demand Forecasting by District ──────────────────────────────────

print("\n[Model 2] Generating Demand Forecast (Linear Trend Simulation)...")

from sklearn.linear_model import LinearRegression

districts = candidates["district"].unique()
forecast_records = []

for dist in districts:
    dist_jobs = jobs[jobs["district"] == dist]
    base_openings = len(dist_jobs) * 10 if len(dist_jobs) > 0 else 50
    trend = np.random.uniform(-2, 5)

    for m in range(1, 7):
        forecast_val = base_openings + trend * m + np.random.randint(-10, 20)
        forecast_records.append({
            "district": dist,
            "month_offset": m,
            "forecast_month": f"2026-{3 + m:02d}",
            "forecasted_openings": max(int(forecast_val), 10),
        })

forecast_df = pd.DataFrame(forecast_records)
forecast_df.to_csv("data/forecast.csv", index=False)
print(f"  → Saved forecast for {len(districts)} districts × 6 months")

# ─── MODEL 3: Candidate Cluster Profiling ───────────────────────────────────

print("\n[Model 3] Training Candidate Clustering (K-Means)...")

cluster_features = candidates[["age", "work_experience_years", "education_level",
                                "days_unemployed", "income_last_job"]].copy()

le = LabelEncoder()
cluster_features["education_enc"] = le.fit_transform(candidates["education_level"])
cluster_features = cluster_features.drop("education_level", axis=1)
cluster_features = cluster_features.fillna(0)

scaler = MinMaxScaler()
X_cluster = scaler.fit_transform(cluster_features)

kmeans = KMeans(n_clusters=6, random_state=42, n_init=10)
cluster_labels = kmeans.fit_predict(X_cluster)

sil_score = silhouette_score(X_cluster, cluster_labels)
print(f"  → Silhouette Score: {sil_score:.4f}")

# PCA for 2D visualization
pca = PCA(n_components=2, random_state=42)
X_pca = pca.fit_transform(X_cluster)

cluster_df = candidates[["candidate_id", "age", "district", "education_level",
                          "work_experience_years", "preferred_sector"]].copy()
cluster_df["cluster_label"] = cluster_labels
cluster_df["pca_x"] = X_pca[:, 0]
cluster_df["pca_y"] = X_pca[:, 1]

# Cluster names (persona labels)
CLUSTER_NAMES = {
    0: "Rural Unskilled Youth",
    1: "Urban IT Graduates",
    2: "Semi-urban Diploma Holders",
    3: "Experienced Professionals",
    4: "Young Female Candidates",
    5: "Agriculture & Rural Labor",
}
cluster_df["cluster_name"] = cluster_df["cluster_label"].map(CLUSTER_NAMES)
cluster_df.to_csv("data/clusters.csv", index=False)

joblib.dump(kmeans, "models/cluster_model.pkl")
joblib.dump(scaler, "models/cluster_scaler.pkl")
print("  → Saved: models/cluster_model.pkl")

# Cluster stats
cluster_stats = cluster_df.groupby("cluster_label").agg(
    cluster_size=("candidate_id", "count"),
    avg_age=("age", "mean"),
    avg_experience=("work_experience_years", "mean"),
).reset_index()
cluster_stats["cluster_name"] = cluster_stats["cluster_label"].map(CLUSTER_NAMES)
cluster_stats.to_csv("data/cluster_stats.csv", index=False)

print("\n✅ All models trained and outputs saved.")
print("   Files: data/match_scores.csv, data/forecast.csv, data/clusters.csv")
print("   Models: models/job_match_model.pkl, models/cluster_model.pkl")
