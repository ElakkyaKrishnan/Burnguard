import pandas as pd
from sklearn.ensemble import IsolationForest
 
from common import load_features
 
 
def isolation_forest_scores(X, seed=42):
    """Score every component. Higher = easier to isolate = more unusual."""
    model = IsolationForest(n_estimators=200, random_state=seed)
    model.fit(X)
    return -model.score_samples(X)     # flip the sign: higher = more unusual
 
 
if __name__ == "__main__":
    ids, X = load_features()
    scores = isolation_forest_scores(X)
 
    result = pd.DataFrame({"component_id": ids, "score": scores.round(3)})
    print(result.sort_values("score", ascending=False).head(5).to_string(index=False))