import numpy as np
import pandas as pd
 
 
def load_features():
    """Read features.csv. Returns the component ids and the table of numbers."""
    features = pd.read_csv("data/features.csv")
    ids = features["component_id"]
    X = features.drop(columns=["component_id"])
    return ids, X
 
 
def to_0_1(scores):
    """Squeeze any scores onto a 0 to 1 scale (0 = most normal, 1 = most unusual).
    The top 1% are capped at 1, so a few extreme scores cannot squash all the rest."""
    scores = np.asarray(scores, dtype=float)
    top = np.percentile(scores, 99)
    scores = np.minimum(scores, top)
    return (scores - scores.min()) / (top - scores.min())
 
 
if __name__ == "__main__":
    ids, X = load_features()
    print("Components:", len(ids), " Features:", X.shape[1])
    print("0-1 example:", to_0_1(list(range(101)))[[0, 50, 100]].round(2))