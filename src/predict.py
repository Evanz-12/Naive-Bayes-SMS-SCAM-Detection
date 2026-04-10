"""
predict.py
----------
Loads the saved Naive Bayes model and vectorizer to predict whether
a new SMS message is spam or ham.
"""

import joblib
from preprocess import clean_text


# Paths to saved model and vectorizer
MODEL_PATH      = 'models/naive_bayes_model.pkl'
VECTORIZER_PATH = 'models/tfidf_vectorizer.pkl'


def load_model():
    """
    Load the trained model and vectorizer from disk.

    Returns:
        model: Trained MultinomialNB classifier
        vectorizer: Fitted TfidfVectorizer
    """
    model      = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)
    return model, vectorizer


def predict_message(message, model, vectorizer):
    """
    Predict whether a single SMS message is spam or ham.

    Args:
        message (str): Raw SMS text entered by the user
        model: Trained MultinomialNB classifier
        vectorizer: Fitted TfidfVectorizer

    Returns:
        dict: {
            'label': 'SPAM' or 'HAM',
            'confidence': float (probability of predicted class)
        }
    """
    # Clean the input message using the same preprocessing steps
    cleaned = clean_text(message)

    # Vectorize using the fitted TF-IDF vectorizer
    features = vectorizer.transform([cleaned])

    # Predict class (0=ham, 1=spam)
    prediction = model.predict(features)[0]

    # Get confidence score (probability of the predicted class)
    proba = model.predict_proba(features)[0]
    confidence = proba[prediction] * 100

    label = 'SPAM' if prediction == 1 else 'HAM'

    return {'label': label, 'confidence': round(confidence, 2)}


# Interactive demo when run directly
if __name__ == '__main__':
    model, vectorizer = load_model()

    print("=" * 50)
    print("  SMS Scam Detector — Naive Bayes")
    print("  Type 'quit' to exit")
    print("=" * 50)

    while True:
        message = input("\nEnter an SMS message: ").strip()

        if message.lower() == 'quit':
            print("Exiting. Goodbye!")
            break

        if not message:
            print("Please enter a message.")
            continue

        result = predict_message(message, model, vectorizer)
        print(f"\n  Result    : {result['label']}")
        print(f"  Confidence: {result['confidence']}%")
