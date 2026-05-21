"""
evaluate_threshold.py
----------------------
Re-evaluates the model using the 60% spam threshold (not the default 50%)
so the reported metrics match real-world app behaviour.
"""
import os, joblib, pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import (classification_report, accuracy_score,
                             confusion_matrix, roc_auc_score)
import numpy as np, re
import nltk
from nltk.corpus import stopwords
nltk.download('stopwords', quiet=True)
STOP = set(stopwords.words('english'))

BASE   = os.path.join(os.path.dirname(__file__), '..')
MODELS = os.path.join(BASE, 'models')
DATA   = os.path.join(BASE, 'data')
THRESHOLD = 0.60   # must match api/app.py

def clean(text):
    text = str(text).lower()
    text = re.sub(r'http\S+|www\S+', ' url ', text)
    text = re.sub(r'\d+', ' num ', text)
    text = re.sub(r'[^a-z\s]', ' ', text)
    return ' '.join(w for w in text.split() if w not in STOP and len(w) > 1)

def load_data():
    orig = pd.read_csv(os.path.join(DATA, 'spam.csv'), encoding='latin-1')[['v1','v2']]
    orig.columns = ['label','message']
    nga  = pd.read_csv(os.path.join(DATA, 'nigeria_sms_labeled.csv'))[['label','message']]
    nga  = nga[nga['label'].isin(['ham','spam'])]
    return pd.concat([orig, nga], ignore_index=True)

model = joblib.load(os.path.join(MODELS, 'naive_bayes_model.pkl'))
vec   = joblib.load(os.path.join(MODELS, 'tfidf_vectorizer.pkl'))

df = load_data()
df['clean'] = df['message'].apply(clean)

_, X_test, _, y_test = train_test_split(
    df['clean'], df['label'], test_size=0.2, random_state=42, stratify=df['label']
)

X_te   = vec.transform(X_test)
probs  = model.predict_proba(X_te)
classes = list(model.classes_)
spam_idx = classes.index('spam')
spam_probs = probs[:, spam_idx]

# Apply threshold
y_pred_50 = ['spam' if p >= 0.50 else 'ham' for p in spam_probs]
y_pred_60 = ['spam' if p >= THRESHOLD else 'ham' for p in spam_probs]

print("=" * 58)
print("  METRICS AT DEFAULT 50% THRESHOLD")
print("=" * 58)
print(f"  Accuracy : {accuracy_score(y_test, y_pred_50)*100:.2f}%")
print(classification_report(y_test, y_pred_50))

print("=" * 58)
print(f"  METRICS AT {int(THRESHOLD*100)}% THRESHOLD  (used in the app)")
print("=" * 58)
print(f"  Accuracy : {accuracy_score(y_test, y_pred_60)*100:.2f}%")
print(classification_report(y_test, y_pred_60))

cm = confusion_matrix(y_test, y_pred_60, labels=['spam','ham'])
print("  Confusion Matrix (rows=actual, cols=predicted):")
print(f"              Spam    Ham")
print(f"  Actual Spam  {cm[0][0]:4d}   {cm[0][1]:4d}   ← missed scams (false negatives)")
print(f"  Actual Ham   {cm[1][0]:4d}   {cm[1][1]:4d}   ← false alarms (false positives)")

auc = roc_auc_score((np.array(y_test)=='spam').astype(int), spam_probs)
print(f"\n  ROC-AUC Score : {auc:.4f}")
print("\n  WHY 60% THRESHOLD?")
print("  Raising the threshold trades some recall for higher precision.")
print("  In a scam detector, false alarms (flagging your bank as scam)")
print("  are more damaging to user trust than missing a borderline message.")
