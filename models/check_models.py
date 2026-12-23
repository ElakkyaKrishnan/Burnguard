import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score
 
scores = pd.read_csv("data/scores.csv")
labels = pd.read_csv("data/labels.csv")
df = scores.merge(labels, on="component_id")
 
n_faulty = int(df["is_faulty"].sum())
models = ["isolation_forest", "autoencoder", "final_score"]
 
# --- 1. Numbers: how well does each score separate faulty from healthy? ---
for name in models:
    auc = roc_auc_score(df["is_faulty"], df[name])
    top = df.sort_values(name, ascending=False).head(n_faulty)   # most suspicious
    hits = int(top["is_faulty"].sum())
    print(f"{name:17s} AUC: {auc:.3f}   truly faulty in top {n_faulty}: {hits}")
 
# --- 2. Picture: scores of healthy parts versus faulty parts ---
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for ax, name in zip(axes, ["isolation_forest", "autoencoder"]):
    ax.hist(df[df.is_faulty == 0][name], bins=30, alpha=0.7, label="healthy")
    ax.hist(df[df.is_faulty == 1][name], bins=30, alpha=0.7, label="faulty")
    ax.set_title(name)
    ax.set_xlabel("score (0 = normal, 1 = unusual)")
    ax.set_ylabel("number of components")
    ax.legend()
plt.tight_layout()
plt.show()