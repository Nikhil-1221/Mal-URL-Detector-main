import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, roc_curve, auc, confusion_matrix

from feature_utils import feature_vector

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "dataset" / "urls.csv"
MODEL_DIR = Path(__file__).resolve().parent

# We will save to artifact directory for easy embedding
ARTIFACT_DIR = Path("/home/shivam-bhardwaj/.gemini/antigravity/brain/f798496f-e15e-4832-8bd9-ed1f2daf18cf")

def main():
    print("Loading dataset...")
    df = pd.read_csv(DATA_PATH).dropna()
    urls = df["url"].astype(str).tolist()
    labels = df["label"].astype(int).values

    print("Splitting...")
    # Same random state as training script to ensure we get same test set
    X_train_urls, X_test_urls, y_train, y_test = train_test_split(
        urls, labels, test_size=0.2, random_state=42, stratify=labels
    )

    print("Extracting features...")
    _, X_test_feat = feature_vector(X_test_urls)

    print("Loading models...")
    with open(MODEL_DIR / "rf_model.pkl", "rb") as rf_file:
        rf_model = pickle.load(rf_file)
    with open(MODEL_DIR / "gb_model.pkl", "rb") as gb_file:
        gb_model = pickle.load(gb_file)

    print("Predicting...")
    rf_probs = rf_model.predict_proba(X_test_feat)[:, 1]
    gb_probs = gb_model.predict_proba(X_test_feat)[:, 1]
    ensemble_probs = 0.6 * rf_probs + 0.4 * gb_probs
    ensemble_pred = (ensemble_probs > 0.5).astype(int)

    acc = accuracy_score(y_test, ensemble_pred)
    print(f"Accuracy: {acc:.4f}")

    # Generate ROC and AUC
    fpr, tpr, thresholds = roc_curve(y_test, ensemble_probs)
    roc_auc = auc(fpr, tpr)
    print(f"AUC: {roc_auc:.4f}")

    # Plot ROC
    plt.figure(figsize=(8, 6))
    plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.4f})')
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate', fontsize=12)
    plt.ylabel('True Positive Rate', fontsize=12)
    plt.title('Receiver Operating Characteristic (ROC)', fontsize=14)
    plt.legend(loc="lower right", fontsize=12)
    plt.grid(alpha=0.3)
    roc_path = ARTIFACT_DIR / "roc_curve.png"
    plt.savefig(roc_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved ROC plot to {roc_path}")

    # Plot Confusion Matrix
    cm = confusion_matrix(y_test, ensemble_pred)
    plt.figure(figsize=(7, 6))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
                xticklabels=["Safe", "Malicious"],
                yticklabels=["Safe", "Malicious"], annot_kws={"size": 16})
    plt.xlabel('Predicted Label', fontsize=14)
    plt.ylabel('True Label', fontsize=14)
    plt.title('Confusion Matrix', fontsize=16)
    cm_path = ARTIFACT_DIR / "confusion_matrix.png"
    plt.savefig(cm_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved Confusion Matrix to {cm_path}")

if __name__ == "__main__":
    main()
