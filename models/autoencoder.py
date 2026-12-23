import pandas as pd
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
 
from common import load_features
 
 
def autoencoder_scores(X, seed=42):
    """Score every component by how badly a small neural network can rebuild it."""
    # Put all features on the same scale (temperature_max is ~70, a slope is ~0.001)
    Xs = StandardScaler().fit_transform(X)
 
    # Squeeze the numbers down to 4 and rebuild them: 19 -> 12 -> 4 -> 12 -> 19
    model = MLPRegressor(hidden_layer_sizes=(12, 4, 12), max_iter=2000,
                         random_state=seed)
    model.fit(Xs, Xs)                  # the target is the input itself
 
    rebuilt = model.predict(Xs)
    return ((Xs - rebuilt) ** 2).mean(axis=1)    # rebuild error of each component
 
 
if __name__ == "__main__":
    ids, X = load_features()
    scores = autoencoder_scores(X)
 
    result = pd.DataFrame({"component_id": ids, "score": scores.round(2)})
    print(result.sort_values("score", ascending=False).head(5).to_string(index=False))