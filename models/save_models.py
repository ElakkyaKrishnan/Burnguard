import os 
 
import joblib 
import numpy as np 
import pandas as pd 
from sklearn.ensemble import IsolationForest 
from sklearn.neural_network import MLPRegressor 
from sklearn.preprocessing import StandardScaler 
 
from common import load_features 
 
SAVE_PATH = "models/saved/live_models.joblib" 
 
 
def scale_limits(raw): 
    """The two numbers that to_0_1 used in Phase 4: the lowest and the top 1%.""" 
    return float(raw.min()), float(np.percentile(raw, 99)) 
 
 
def train(): 
    """Train the two Phase 4 models again and pack everything a new test needs.""" 
    ids, X = load_features() 
 
    forest = IsolationForest(n_estimators=200, random_state=42).fit(X) 
    forest_raw = -forest.score_samples(X) 
 
    scaler = StandardScaler().fit(X) 
    Xs = scaler.transform(X) 
    autoencoder = MLPRegressor(hidden_layer_sizes=(12, 4, 12), max_iter=2000, 
                               random_state=42).fit(Xs, Xs) 
    auto_raw = ((Xs - autoencoder.predict(Xs)) ** 2).mean(axis=1) 
 
    comparison = pd.read_csv("data/model_comparison.csv", index_col=0) 
    cutoff = float(comparison.loc["final_score", "threshold"]) 
 
    # what "normal" looks like: only the components that were NOT flagged 
    final = pd.read_csv("data/scores.csv").set_index("component_id")["final_score"] 
    normal = X[(final.loc[ids] < cutoff).values] 
 
    return { 
        "columns": list(X.columns), 
        "forest": forest, "forest_limits": scale_limits(forest_raw), 
        "scaler": scaler, 
        "autoencoder": autoencoder, "auto_limits": scale_limits(auto_raw), 
        "cutoff": cutoff, 
        "normal_mean": normal.mean(), "normal_std": normal.std(), 
    } 
 
 
if __name__ == "__main__": 
    pack = train() 
    os.makedirs("models/saved", exist_ok=True) 
    joblib.dump(pack, SAVE_PATH) 
    size = os.path.getsize(SAVE_PATH) / 1_000_000 
    print("Features :", len(pack["columns"])) 
    print("Cut-off  :", pack["cutoff"]) 
    print(f"Saved {SAVE_PATH} ({size:.1f} MB)") 