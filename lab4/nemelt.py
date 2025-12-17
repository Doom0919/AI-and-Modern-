"""
Lab 4 (Extra): Decision Tree on Movie Dataset
- Load/open IMDB-like dataset (flexible column mapping)
- Preprocess (clean, encode, split 80:20)
- Train DecisionTreeClassifier (entropy/gini)
- Compute entropy and information gain for the root split
- Visualize tree and explain first decision node
"""

import os
import re
import math
from typing import Tuple, List, Optional

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn import metrics
from sklearn.preprocessing import OneHotEncoder


# ----------------------------
# 1. Data Loading (flexible)
# ----------------------------

def find_column(df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
	cols_lower = {c.lower(): c for c in df.columns}
	for cand in candidates:
		if cand.lower() in cols_lower:
			return cols_lower[cand.lower()]
	return None


def to_numeric_safe(series: pd.Series) -> pd.Series:
	# Strip currency, commas, non-digits and convert
	def _clean(x):
		if pd.isna(x):
			return np.nan
		if isinstance(x, (int, float)):
			return x
		x = str(x)
		x = re.sub(r"[^0-9.]+", "", x)
		try:
			return float(x) if x != "" else np.nan
		except Exception:
			return np.nan
	return series.apply(_clean)


def load_imdb_dataframe(path_candidates: List[str]) -> pd.DataFrame:
	for p in path_candidates:
		if os.path.exists(p):
			return pd.read_csv(p)
	raise FileNotFoundError("IMDB-like CSV not found. Please place a CSV in lab4 folder.")


def build_dataset(df_raw: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series, List[str]]:
	# Flexible column discovery
	genre_col = find_column(df_raw, ["Genre", "genres", "genre"])
	budget_col = find_column(df_raw, ["Budget", "budget"]) 
	revenue_col = find_column(df_raw, ["Gross", "Revenue", "revenue", "box_office", "worldwide_gross"]) 
	rating_col = find_column(df_raw, ["IMDB Rating", "imdbRating", "imdb_rating", "rating"]) 

	if rating_col is None:
		raise ValueError("Could not locate IMDB rating column in dataset.")

	# Create a minimal dataset; some columns may be missing
	df = pd.DataFrame()
	if genre_col:
		df["Genre"] = df_raw[genre_col].astype(str).str.split(",").str[0].str.strip()
	else:
		df["Genre"] = "Unknown"

	df["Budget"] = to_numeric_safe(df_raw[budget_col]) if budget_col else np.nan
	df["Revenue"] = to_numeric_safe(df_raw[revenue_col]) if revenue_col else np.nan
	df["Rating"] = pd.to_numeric(df_raw[rating_col], errors="coerce")

	# Target: Success if rating > 7
	y = (df["Rating"] > 7).astype(int)

	# Handle missing numerics: fill with median
	for col in ["Budget", "Revenue", "Rating"]:
		if df[col].isna().any():
			df[col] = df[col].fillna(df[col].median())

	# Encode Genre
	ohe = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
	genre_encoded = ohe.fit_transform(df[["Genre"]])
	genre_names = [f"Genre={c}" for c in ohe.categories_[0]]

	# Feature matrix: include rating per assignment (note: leakage)
	X_num = df[["Budget", "Revenue", "Rating"]].values
	X = np.hstack([X_num, genre_encoded])
	feature_names = ["Budget", "Revenue", "Rating"] + genre_names

	return pd.DataFrame(X, columns=feature_names), y, feature_names


# ---------------------------------------
# 2. Entropy & Information Gain utilities
# ---------------------------------------

def entropy(y: np.ndarray) -> float:
	# y in {0,1}
	n = len(y)
	if n == 0:
		return 0.0
	p1 = y.sum() / n
	p0 = 1.0 - p1
	def h(p):
		return 0.0 if p <= 0.0 or p >= 1.0 else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))
	return h(p1)


def information_gain(y: np.ndarray, y_left: np.ndarray, y_right: np.ndarray) -> float:
	n = len(y)
	if n == 0:
		return 0.0
	h_parent = entropy(y)
	w_left = len(y_left) / n
	w_right = len(y_right) / n
	ig = h_parent - (w_left * entropy(y_left) + w_right * entropy(y_right))
	return ig


# ----------------------------
# 3. Train & Analyze Decision
# ----------------------------

def train_and_analyze_tree(X: pd.DataFrame, y: pd.Series, feature_names: List[str], criterion: str = "entropy"):
	X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

	clf = DecisionTreeClassifier(criterion=criterion, max_depth=None, random_state=42)
	clf.fit(X_train, y_train)
	y_pred = clf.predict(X_test)

	acc = metrics.accuracy_score(y_test, y_pred)
	print(f"\nAccuracy (test): {acc:.4f}")
	print(metrics.classification_report(y_test, y_pred, target_names=["Unsuccessful", "Successful"]))

	# Root split analysis
	tree_ = clf.tree_
	root_feat_idx = tree_.feature[0]
	root_threshold = tree_.threshold[0]

	root_feat_name = feature_names[root_feat_idx] if root_feat_idx >= 0 else "<leaf>"
	print(f"\nRoot decision node: feature='{root_feat_name}', threshold={root_threshold:.4f}")

	# Compute IG at root using the full training set split
	Xtrain_np = X_train.values
	ytrain_np = y_train.values
	left_mask = Xtrain_np[:, root_feat_idx] <= root_threshold
	y_left = ytrain_np[left_mask]
	y_right = ytrain_np[~left_mask]

	h_parent = entropy(ytrain_np)
	h_left = entropy(y_left)
	h_right = entropy(y_right)
	ig_root = information_gain(ytrain_np, y_left, y_right)

	print(f"Entropy (parent): {h_parent:.4f}")
	print(f"Entropy (left):   {h_left:.4f} | n={len(y_left)}")
	print(f"Entropy (right):  {h_right:.4f} | n={len(y_right)}")
	print(f"Information Gain at root: {ig_root:.4f}")

	# Visualize tree
	plt.figure(figsize=(14, 8))
	plot_tree(clf, feature_names=feature_names, class_names=["Unsuccessful", "Successful"], filled=True, rounded=True, max_depth=3)
	plt.title("Decision Tree (Top Levels)")
	plt.tight_layout()
	out_path = "decision_tree.png"
	plt.savefig(out_path, dpi=200)
	print(f"\nTree visualization saved to: {out_path}")


def main():
	print("\n=== Decision Tree on Movie Dataset ===")
	print("Dataset: IMDB-like CSV (place in lab4 folder)")

	# Try common filenames in lab4 folder
	folder = os.path.dirname(__file__)
	candidates = [
		os.path.join(folder, "imdb-data.csv"),
		os.path.join(folder, "IMDb_top_5000.csv"),
		os.path.join(folder, "IMDB.csv"),
		os.path.join(folder, "movies.csv"),
	]

	try:
		df_raw = load_imdb_dataframe(candidates)
		print(f"Loaded dataset with shape: {df_raw.shape}")
	except FileNotFoundError as e:
		print("\n⚠️ Dataset not found. Creating a small synthetic sample for demo...")
		df_raw = pd.DataFrame({
			"Title": ["A", "B", "C", "D", "E", "F", "G", "H"],
			"Genre": ["Action", "Drama", "Comedy", "Action", "Thriller", "Drama", "Comedy", "Action"],
			"Budget": [50e6, 10e6, 5e6, 80e6, 40e6, 12e6, 6e6, 100e6],
			"Revenue": [150e6, 20e6, 12e6, 200e6, 60e6, 18e6, 10e6, 300e6],
			"IMDB Rating": [7.5, 6.2, 6.8, 7.9, 7.1, 6.5, 6.9, 8.2],
		})

	X, y, feature_names = build_dataset(df_raw)
	print(f"Prepared features: {len(feature_names)} | samples: {len(X)}")
	print(f"Features: {feature_names[:8]}{'...' if len(feature_names)>8 else ''}")

	# Train & analyze with entropy criterion
	train_and_analyze_tree(X, y, feature_names, criterion="entropy")

	print("\n=== Conclusion ===")
	print("- Decision trees can capture simple thresholds (e.g., Rating > 7) for success.")
	print("- Root node shows the strongest split by Information Gain among available features.")
	print("- Including Rating as a feature while using it to define target causes leakage in real tasks.")
	print("- Consider removing Rating from features or redefining success with revenue thresholds in practice.")


if __name__ == "__main__":
	main()

