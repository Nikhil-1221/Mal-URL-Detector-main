from pathlib import Path
import pickle

import numpy as np
import pandas as pd
import shap
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

from feature_utils import feature_vector


ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "dataset" / "urls.csv"
MODEL_DIR = Path(__file__).resolve().parent


if __name__ == "__main__":
    df = pd.read_csv(DATA_PATH).dropna()
    urls = df["url"].astype(str).tolist()
    labels = df["label"].astype(int).values

    X_train_urls, X_test_urls, y_train, y_test = train_test_split(
        urls,
        labels,
        test_size=0.2,
        random_state=42,
        stratify=labels,
    )

    feature_names, X_train_feat = feature_vector(X_train_urls)
    _, X_test_feat = feature_vector(X_test_urls)

    rf_model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
    rf_model.fit(X_train_feat, y_train)

    gb_model = GradientBoostingClassifier(n_estimators=100, random_state=42, learning_rate=0.05)
    gb_model.fit(X_train_feat, y_train)

    rf_probs = rf_model.predict_proba(X_test_feat)[:, 1]
    gb_probs = gb_model.predict_proba(X_test_feat)[:, 1]

    ensemble_probs = 0.6 * rf_probs + 0.4 * gb_probs
    ensemble_pred = (ensemble_probs > 0.5).astype(int)

    print("Ensemble Accuracy:", round(accuracy_score(y_test, ensemble_pred), 4))
    print(classification_report(y_test, ensemble_pred, target_names=["Safe", "Malicious"]))

    with open(MODEL_DIR / "rf_model.pkl", "wb") as rf_file:
        pickle.dump(rf_model, rf_file)

    with open(MODEL_DIR / "gb_model.pkl", "wb") as gb_file:
        pickle.dump(gb_model, gb_file)

    with open(MODEL_DIR / "feature_names.pkl", "wb") as names_file:
        pickle.dump(feature_names, names_file)

    explainer = shap.TreeExplainer(rf_model)
    with open(MODEL_DIR / "shap_explainer.pkl", "wb") as explainer_file:
        pickle.dump(explainer, explainer_file)

    print("Saved: rf_model.pkl, gb_model.pkl, feature_names.pkl, shap_explainer.pkl")
