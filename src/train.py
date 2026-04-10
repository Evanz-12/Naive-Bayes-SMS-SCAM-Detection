"""
train.py
--------
Trains a Multinomial Naive Bayes model on the SMS Spam Collection dataset.

Steps:
    1. Load and preprocess the dataset
    2. Split into training and test sets (80/20)
    3. Vectorize text using TF-IDF
    4. Train a Multinomial Naive Bayes classifier
    5. Save the trained model and vectorizer to disk
"""

import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB

from preprocess import preprocess


# Paths
DATA_PATH  = 'data/spam.csv'
MODEL_DIR  = 'models'
MODEL_PATH = os.path.join(MODEL_DIR, 'naive_bayes_model.pkl')
VECTORIZER_PATH = os.path.join(MODEL_DIR, 'tfidf_vectorizer.pkl')


def train(data_path=DATA_PATH):
    """
    Full training pipeline.

    Args:
        data_path (str): Path to the spam.csv dataset

    Returns:
        model: Trained MultinomialNB classifier
        vectorizer: Fitted TfidfVectorizer
        X_test: Test feature matrix
        y_test: Test labels
    """
    # Step 1: Load and preprocess data
    df = preprocess(data_path)

    # Step 2: Split into train and test sets (80% train, 20% test)
    X_train, X_test, y_train, y_test = train_test_split(
        df['cleaned_message'],
        df['label_num'],
        test_size=0.2,
        random_state=42,
        stratify=df['label_num']  # preserve class balance in both splits
    )

    print(f"[INFO] Training samples : {len(X_train)}")
    print(f"[INFO] Test samples     : {len(X_test)}")

    # Step 3: Vectorize text using TF-IDF
    # max_features limits vocabulary size; ngram_range captures word pairs too
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf  = vectorizer.transform(X_test)

    # Step 4: Train Multinomial Naive Bayes
    model = MultinomialNB()
    model.fit(X_train_tfidf, y_train)

    print("[INFO] Model training complete.")

    # Step 5: Save model and vectorizer to disk
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)

    print(f"[INFO] Model saved     -> {MODEL_PATH}")
    print(f"[INFO] Vectorizer saved-> {VECTORIZER_PATH}")

    return model, vectorizer, X_test_tfidf, y_test


# Run training when executed directly
if __name__ == '__main__':
    train()
