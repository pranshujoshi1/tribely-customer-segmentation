import joblib

artifacts = joblib.load("tribely_model.pkl")

scaler = artifacts["scaler"]
pca = artifacts["pca"]
knn = artifacts["knn"]
ohe = artifacts["ohe"]

feature_columns = artifacts["feature_columns"]

print("========== TRIBELY MODEL VERIFICATION ==========")

print("Total Features:", len(feature_columns))
print("Scaler Input Features:", scaler.n_features_in_)
print("PCA Input Features:", pca.n_features_in_)
print("PCA Components:", pca.n_components_)
print("KNN Input Features:", knn.n_features_in_)
print("KNN Classes:", knn.classes_)

assert len(feature_columns) == 17
assert scaler.n_features_in_ == 17
assert pca.n_features_in_ == 17
assert pca.n_components_ == 3
assert knn.n_features_in_ == 3
assert set(knn.classes_) == {0, 1, 2, 3}

print("\nAll model checks passed!")