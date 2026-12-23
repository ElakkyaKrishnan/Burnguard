import pandas as pd
 
from common import load_features, to_0_1
from isolation_forest import isolation_forest_scores
from autoencoder import autoencoder_scores
 
ids, X = load_features()
 
scores = pd.DataFrame({"component_id": ids})
scores["isolation_forest"] = to_0_1(isolation_forest_scores(X)).round(4)
scores["autoencoder"] = to_0_1(autoencoder_scores(X)).round(4)
average = (scores["isolation_forest"] + scores["autoencoder"]) / 2
scores["final_score"] = average.round(4)
rank = scores["final_score"].rank(ascending=False, method="first")
scores["rank"] = rank.astype(int)
 
scores.to_csv("data/scores.csv", index=False)
 
print("Scored", len(scores), "components")
print(scores.sort_values("rank").head(5).to_string(index=False))
print("Saved data/scores.csv")