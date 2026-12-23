import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, roc_auc_score, confusion_matrix
from sklearn.model_selection import train_test_split
 
MODELS = ["isolation_forest", "autoencoder", "final_score"]
FAULTS = ["drift", "thermal_runaway", "spikes", "intermittent"]
 
 
def load_scores():
    """Scores from the models, joined with the true labels (the answer sheet)."""
    scores = pd.read_csv("data/scores.csv")
    labels = pd.read_csv("data/labels.csv")
    return scores.merge(labels, on="component_id")
 
 
def split(df):
    """Split into a tuning half and a test half, with the same share of faulty."""
    return train_test_split(df, test_size=0.5, stratify=df["is_faulty"],
                            random_state=42)
 
 
def best_threshold(y, score):
    """Try many cut-offs and return the one with the best F1."""
    best_t, best_f1 = 0.5, -1.0
    for t in np.arange(0.05, 1.0, 0.01):
        f1 = f1_score(y, score >= t, zero_division=0)
        if f1 > best_f1:
            best_t, best_f1 = t, f1
    return round(float(best_t), 2)

def evaluate_model(y, score, threshold):
    """Mark one model at one cut-off."""
    flagged = score >= threshold
    tn, fp, fn, tp = confusion_matrix(y, flagged).ravel()
    return {
        "threshold": threshold,
        "precision": tp / (tp + fp) if tp + fp else 0.0,
        "recall": tp / (tp + fn),
        "f1": f1_score(y, flagged),
        "auc": roc_auc_score(y, score),
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
    }



def recall_by_fault(df, thresholds):
    """For each fault type: the share of those components that each model flags."""
    rows = {}
    for kind in FAULTS:
        part = df[df.fault_type == kind]
        rows[kind] = {m: (part[m] >= thresholds[m]).mean() for m in MODELS}
    return pd.DataFrame(rows).T
def auc_by_fault(df):
    """For each fault type: how well each model ranks it above the healthy parts."""
    rows = {}
    for kind in FAULTS:
        part = df[(df.fault_type == kind) | (df.fault_type == "none")]
        y = (part.fault_type == kind).astype(int)
        rows[kind] = {m: roc_auc_score(y, part[m]) for m in MODELS}
    return pd.DataFrame(rows).T

if __name__ == "__main__":
    df = load_scores()
    tune, test = split(df)
    thresholds = {m: best_threshold(tune["is_faulty"], tune[m]) for m in MODELS}
 
    results = {}
    for m in MODELS:
        results[m] = evaluate_model(test["is_faulty"], test[m], thresholds[m])
    table = pd.DataFrame(results).T
    show = ["threshold", "precision", "recall", "f1", "auc"]
    print("RESULTS ON THE TEST HALF")
    print(table[show].round(3).to_string())
 
    print("\nSHARE OF EACH FAULT TYPE FLAGGED (all components)")
    print(recall_by_fault(df, thresholds).round(2).to_string())
 
    print("\nAUC FOR EACH FAULT TYPE (all components)")
    print(auc_by_fault(df).round(3).to_string())
 
    table.to_csv("data/model_comparison.csv")
    print("\nSaved data/model_comparison.csv")