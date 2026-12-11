
from pathlib import Path

import pandas as pd
import joblib

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
MODEL_DIR = PROJECT_ROOT / "models"

# Load original dataset
original = pd.read_csv(DATA_DIR / "spam_dataset.csv")

# Load moderator feedback
feedback = pd.read_csv(DATA_DIR / "feedback.csv")

# Combine datasets
data = pd.concat(
    [original, feedback],
    ignore_index=True
)

# Clean data
data = data.dropna(subset=["message", "label"])

data["message"] = data["message"].astype(str).str.strip()
data["label"] = data["label"].astype(str).str.strip().str.lower()

data = data[
    data["label"].isin(["spam", "normal"])
]

data = data[data["message"] != ""]

# Remove duplicate examples
data = data.drop_duplicates(
    subset=["message"],
    keep="last"
)

# Check dataset
if data["label"].nunique() < 2:
    raise ValueError("Both spam and normal examples are required.")

print("Training examples:", len(data))
print(data["label"].value_counts())

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    data["message"],
    data["label"],
    test_size=0.2,
    random_state=42,
    stratify=data["label"]
)

# Create model
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        max_features=10000
    )),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

# Train
model.fit(X_train, y_train)

# Evaluate
predictions = model.predict(X_test)

print("\nModel evaluation:")
print(classification_report(y_test, predictions))

# Save new model
MODEL_DIR.mkdir(parents=True, exist_ok=True)
joblib.dump(model, MODEL_DIR / "spam_model_new.pkl")

print("\nNew model saved!")
