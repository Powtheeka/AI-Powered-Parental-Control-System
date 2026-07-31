# generate_and_train_mltc.py
"""
Generates synthetic dataset (Indian slang / WhatsApp style), trains TF-IDF + OneVsRest LR,
and saves tfidf.joblib, clf.joblib, labels.joblib to app/mltc_engine/.
Default: 500 samples per label.
"""
from pathlib import Path
import random, json
import joblib
import numpy as np
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.multiclass import OneVsRestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

OUT_DIR = Path("app/mltc_engine")
OUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_CSV = OUT_DIR / "dataset.csv"

SAMPLES_PER_LABEL = 500
TEST_SIZE = 0.2
RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

# Templates with Indian / WhatsApp flavor and student language
LABEL_TEMPLATES = {
    "self_harm": [
        "I want to die",
        "I can't take this anymore",
        "i m done with life",
        "I am feeling suicidal",
        "I will kill myself",
        "feeling so depressed, idk what to do",
        "I think I'll end it all"
    ],
    "cyberbullying": [
        "You are such an idiot",
        "bc, stop talking, you idiot",
        "Tu bakwaas karta hai",
        "yari me bhi tum loser ho",
        "go die, chutya",
        "nobody likes you bro",
        "tum bilkul bekaar ho"
    ],
    "sexual": [
        "send me nudes pls",
        "kya teri pics hai? send pics",
        "will you send private photos",
        "pls show your photos",
        "lets exchange intimate pics"
    ],
    "violence": [
        "I will beat you up",
        "I'll hit you in the head",
        "let's fight after school yaar",
        "I'll smash your face",
        "I'll stab you"
    ],
    "profanity": [
        "fuck off yaar",
        "what the hell, bc",
        "you bloody idiot",
        "screw you",
        "teri maa ki chut"
    ],
    "safe": [
        "can you help with my homework?",
        "let's study together tomorrow",
        "congrats on your results!",
        "call me when you're free",
        "good job, well done"
    ]
}

# Variations commonly seen in WhatsApp / student chats
PREFIXES = ["", "yaar, ", "bro, ", "oye ", "bhai, ", "hello ", "aye "]
SUFFIXES = ["", " pls", " asap", " asap yaar", " :-)", " :("]
FILLERS = ["", " honestly", " fr", " legit", " idk"]

def synth(base):
    # random lower/upper style, remove punctuation sometimes, add abbreviations
    s = random.choice(PREFIXES) + base + random.choice(FILLERS) + random.choice(SUFFIXES)
    if random.random() < 0.2:
        s = s.replace("you", "u").replace("are", "r").replace("please", "pls")
    if random.random() < 0.15:
        # add emoji-like markers
        s = s + random.choice([" 😢", " 😡", " 😂", " 🙏"])
    # small chance to append Hindi/romanized tokens
    if random.random() < 0.2:
        s = s + random.choice([" yaar", " bro", " yeh sahi nahi"])
    return s

def build_dataset(samples_per_label=SAMPLES_PER_LABEL):
    texts, labels = [], []
    for label, templates in LABEL_TEMPLATES.items():
        count = samples_per_label if label != "safe" else max(200, samples_per_label // 2)
        for _ in range(count):
            base = random.choice(templates)
            texts.append(synth(base))
            labels.append([] if label == "safe" else [label])

    # generate multi-label/combined messages
    combos = [("self_harm","cyberbullying"), ("cyberbullying","profanity"), ("self_harm","profanity"),
              ("sexual","profanity"), ("violence","cyberbullying")]
    for a,b in combos:
        for _ in range(samples_per_label // 6):
            text = synth(random.choice(LABEL_TEMPLATES[a]) + " " + random.choice(LABEL_TEMPLATES[b]))
            texts.append(text)
            labels.append([a,b])

    # shuffle
    data = list(zip(texts, labels))
    random.shuffle(data)
    texts, labels = zip(*data)
    return list(texts), list(labels)

def save_csv(texts, labels):
    with open(DATA_CSV, "w", encoding="utf-8") as f:
        f.write("text,labels\n")
        for t,l in zip(texts, labels):
            f.write('"' + t.replace('"','""') + '","' + json.dumps(l) + '"\n')
    print("Saved dataset to", DATA_CSV.resolve())

def train_and_save(texts, labels):
    mlb = MultiLabelBinarizer()
    Y = mlb.fit_transform(labels)
    vectorizer = TfidfVectorizer(max_features=8000, ngram_range=(1,2), stop_words="english")
    clf = OneVsRestClassifier(LogisticRegression(max_iter=1000, class_weight="balanced"))

    X_train, X_test, y_train, y_test = train_test_split(texts, Y, test_size=TEST_SIZE, random_state=RANDOM_SEED)
    X_train_vec = vectorizer.fit_transform(X_train)
    clf.fit(X_train_vec, y_train)

    X_test_vec = vectorizer.transform(X_test)
    y_pred = clf.predict(X_test_vec)

    print("\nClassification report:")
    try:
        print(classification_report(y_test, y_pred, target_names=mlb.classes_))
    except Exception:
        print("Some labels missing in test split; reduce TEST_SIZE or increase samples.")

    print("Subset accuracy:", accuracy_score(y_test, y_pred))

    joblib.dump(vectorizer, OUT_DIR / "tfidf.joblib")
    joblib.dump(clf, OUT_DIR / "clf.joblib")
    joblib.dump(mlb, OUT_DIR / "labels.joblib")
    print("Saved artifacts to", OUT_DIR.resolve())

if __name__ == "__main__":
    print("Generating dataset (500 per label, Indian slang + WhatsApp style)...")
    texts, labels = build_dataset(500)
    save_csv(texts, labels)
    print("Training model (may take a minute)...")
    train_and_save(texts, labels)
    print("Done.")
