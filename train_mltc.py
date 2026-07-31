from pathlib import Path
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.multiclass import OneVsRestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

OUT_DIR = Path("app/mltc_engine")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------
# Example dataset (replace with a real dataset)
# --------------------------
texts = [
    "i hate you idiot",
    "go kill yourself",
    "i want to die",
    "send me nudes",
    "let's fight after school",
    "fuck you",
    "you are amazing",
    "i'm so depressed i want to end it all",
    "please help me, i feel suicidal",
    "send pics"
]

labels = [
    ["cyberbullying"],
    ["self_harm", "cyberbullying"],
    ["self_harm"],
    ["sexual"],
    ["violence"],
    ["profanity", "cyberbullying"],
    [],
    ["self_harm"],
    ["self_harm"],
    ["sexual"]
]

# Binarize labels
mlb = MultiLabelBinarizer()
Y = mlb.fit_transform(labels)

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    texts, Y, test_size=0.25, random_state=42
)

# TF-IDF + OneVsRest(LogisticRegression)
vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1,2), stop_words="english")
clf = OneVsRestClassifier(LogisticRegression(max_iter=1000))

print("Training MLTC classifier...")
X_train_vec = vectorizer.fit_transform(X_train)
clf.fit(X_train_vec, y_train)

# Evaluate
X_test_vec = vectorizer.transform(X_test)
y_pred = clf.predict(X_test_vec)

print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=mlb.classes_))

# Save artifacts
joblib.dump(vectorizer, OUT_DIR / "tfidf.joblib")
joblib.dump(clf, OUT_DIR / "clf.joblib")
joblib.dump(mlb, OUT_DIR / "labels.joblib")

print(f"Saved tfidf.joblib, clf.joblib, labels.joblib to {OUT_DIR.resolve()}")
