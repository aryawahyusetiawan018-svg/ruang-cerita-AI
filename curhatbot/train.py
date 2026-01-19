from pathlib import Path
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix

from bootstrap_data import ensure_dataset

DATA_PATH = Path("data/intents.csv")
MODEL_DIR = Path("models")
MODEL_PATH = MODEL_DIR / "curhat_intent.joblib"

def main():
    ensure_dataset()

    df = pd.read_csv(DATA_PATH)
    df["text"] = df["text"].astype(str)
    df["intent"] = df["intent"].astype(str)

    X = df["text"]
    y = df["intent"]

    # stratify kalau memungkinkan
    try:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
    except ValueError:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=20000)),
        ("clf", LogisticRegression(max_iter=400, class_weight="balanced"))
    ])

    model.fit(X_train, y_train)
    pred = model.predict(X_test)

    print("\n=== CLASSIFICATION REPORT ===")
    print(classification_report(y_test, pred))
    print("=== CONFUSION MATRIX ===")
    print(confusion_matrix(y_test, pred))

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"\n[OK] Model tersimpan: {MODEL_PATH.resolve()}")

if __name__ == "__main__":
    main()
