# ==========================================
# model.py — Final Training Script
# ==========================================

import numpy as np
import pandas as pd
import xgboost as xgb
import joblib

from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score


# ==========================================
# 1. Load Data
# ==========================================
df = pd.read_csv('clean_icu.csv')

X = df.drop('in-hospital_death', axis=1)
y = df['in-hospital_death']


# ==========================================
# 2. Train-Test Split (STRATIFIED)
# ==========================================
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.25,
    random_state=42,
    stratify=y   # 🔥 IMPORTANT
)


# ==========================================
# 3. Handle Class Imbalance (NO SMOTE)
# ==========================================
scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()


# ==========================================
# 4. Model + Hyperparameter Grid
# ==========================================
xgb_model = xgb.XGBClassifier(
    scale_pos_weight=scale_pos_weight,
    random_state=42,
    n_jobs=-1,
    eval_metric="logloss"
)

param_grid = {
    "max_depth": [3, 4, 5],
    "learning_rate": [0.03, 0.05, 0.1],
    "n_estimators": [200, 300],
    "subsample": [0.8, 1.0],
    "colsample_bytree": [0.8, 1.0]
}


# ==========================================
# 5. Grid Search (Recall Focused)
# ==========================================
grid = GridSearchCV(
    xgb_model,
    param_grid,
    scoring="recall",   # 🔥 IMPORTANT
    cv=3,
    n_jobs=-1
)

grid.fit(X_train, y_train)

best_xgb = grid.best_estimator_

print("Best Parameters:", grid.best_params_)


# ==========================================
# 6. Predictions + Threshold Tuning
# ==========================================
y_prob = best_xgb.predict_proba(X_test)[:, 1]

threshold = 0.35   # 🔥 tuned threshold
y_pred = (y_prob > threshold).astype(int)


# ==========================================
# 7. Evaluation
# ==========================================
print("\n=== MODEL PERFORMANCE ===")
print("Threshold:", threshold)

print("\nClassification Report:\n")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:\n")
print(confusion_matrix(y_test, y_pred))

print("\nROC-AUC:", roc_auc_score(y_test, y_prob))



# ==========================================
# 8. Save Model + Features
# ==========================================
joblib.dump(best_xgb, "model.pkl")
joblib.dump(X_train.columns.tolist(), "features.pkl")

print("\n✅ Model saved as model.pkl")
print("✅ Feature list saved as features.pkl")