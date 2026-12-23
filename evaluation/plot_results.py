import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve
 
from evaluate import MODELS, load_scores, split, best_threshold, evaluate_model
 
df = load_scores()
tune, test = split(df)
thresholds = {m: best_threshold(tune["is_faulty"], tune[m]) for m in MODELS}
 
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
 
# --- Left: ROC curves (closer to the top-left corner = better) ---
for name in MODELS:
    fpr, tpr, _ = roc_curve(test["is_faulty"], test[name])
    ax1.plot(fpr, tpr, label=name)
ax1.plot([0, 1], [0, 1], "--", color="gray", label="coin flip")
ax1.set_xlabel("healthy parts wrongly flagged (share)")
ax1.set_ylabel("faulty parts caught (share)")
ax1.set_title("ROC curves (test half)")
ax1.legend()
 
# --- Right: confusion matrix of final_score ---
r = evaluate_model(test["is_faulty"], test["final_score"], thresholds["final_score"])
grid = [[r["tn"], r["fp"]], [r["fn"], r["tp"]]]
ax2.imshow(grid, cmap="Blues")
for i in range(2):
    for j in range(2):
        ax2.text(j, i, grid[i][j], ha="center", va="center", fontsize=18)
ax2.set_xticks([0, 1], ["not flagged", "flagged"])
ax2.set_yticks([0, 1], ["really healthy", "really faulty"])
ax2.set_title("final_score: confusion matrix (test half)")
 
plt.tight_layout()
plt.show()