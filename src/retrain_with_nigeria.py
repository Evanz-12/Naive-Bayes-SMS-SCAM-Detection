"""
retrain_with_nigeria.py
------------------------
Merges the original UCI dataset with your labeled Nigerian SMS data,
then retrains the Naive Bayes model and saves new model files.

Run with:  python src/retrain_with_nigeria.py
"""

import os, joblib, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import nltk, re
from nltk.corpus import stopwords

nltk.download('stopwords', quiet=True)
STOP = set(stopwords.words('english'))

BASE   = os.path.dirname(os.path.dirname(__file__))
DATA   = os.path.join(BASE, 'data')
MODELS = os.path.join(BASE, 'models')

def clean(text):
    text = str(text).lower()
    text = re.sub(r'http\S+|www\S+', ' url ', text)   # keep URL as token, not noise
    text = re.sub(r'\d+', ' num ', text)               # keep NUM token
    text = re.sub(r'[^a-z\s]', ' ', text)
    return ' '.join(w for w in text.split() if w not in STOP and len(w) > 1)

def load_original():
    path = os.path.join(DATA, 'spam.csv')
    df = pd.read_csv(path, encoding='latin-1')[['v1', 'v2']]
    df.columns = ['label', 'message']
    print(f"Original dataset : {len(df)} rows  (spam={sum(df.label=='spam')}, ham={sum(df.label=='ham')})")
    return df

def load_nigeria():
    path = os.path.join(DATA, 'nigeria_sms_labeled.csv')
    if not os.path.exists(path):
        print(f"WARNING: {path} not found — skipping Nigerian data.")
        return pd.DataFrame(columns=['label','message'])
    df = pd.read_csv(path)[['label','message']]
    df = df[df['label'].isin(['ham','spam'])].dropna()
    print(f"Nigerian dataset : {len(df)} rows  (spam={sum(df.label=='spam')}, ham={sum(df.label=='ham')})")
    return df

def main():
    original = load_original()
    nigeria  = load_nigeria()

    combined = pd.concat([original, nigeria], ignore_index=True)
    combined['clean'] = combined['message'].apply(clean)
    print(f"Combined dataset : {len(combined)} rows\n")

    X_train, X_test, y_train, y_test = train_test_split(
        combined['clean'], combined['label'], test_size=0.2, random_state=42, stratify=combined['label']
    )

    vec   = TfidfVectorizer(max_features=8000, ngram_range=(1,2))
    X_tr  = vec.fit_transform(X_train)
    X_te  = vec.transform(X_test)

    model = MultinomialNB(alpha=0.1)
    model.fit(X_tr, y_train)

    preds = model.predict(X_te)
    print(f"Accuracy : {accuracy_score(y_test, preds)*100:.2f}%\n")
    print(classification_report(y_test, preds))

    os.makedirs(MODELS, exist_ok=True)
    joblib.dump(model, os.path.join(MODELS, 'naive_bayes_model.pkl'))
    joblib.dump(vec,   os.path.join(MODELS, 'tfidf_vectorizer.pkl'))
    print("Model saved to models/naive_bayes_model.pkl")
    print("Vectorizer saved to models/tfidf_vectorizer.pkl")
    print("\nRestart the Flask API to load the new model.")

if __name__ == '__main__':
    main()
