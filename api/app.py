"""
api/app.py
----------
Flask REST API for the SMS Scam Detection System.

Endpoints:
    GET  /           — Health check
    POST /predict    — Predict spam or ham for a given message
    GET  /stats      — Return model performance statistics
    GET  /history    — Return prediction history for this session
    DELETE /history  — Clear prediction history

Run with:
    python api/app.py

API will be available at: http://localhost:5000
"""

import os
import re
import sys
import string
from datetime import datetime

import joblib
import nltk
from nltk.corpus import stopwords
from flask import Flask, request, jsonify
from flask_cors import CORS

# Allow imports from project root and src/
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

nltk.download('stopwords', quiet=True)

# ── Flask app setup ───────────────────────────────────────────────────────────
app = Flask(__name__)
CORS(app)  # Allow browser frontend to call this API

# ── Load model and vectorizer at startup ──────────────────────────────────────
MODEL_PATH      = os.path.join(BASE_DIR, 'models', 'naive_bayes_model.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, 'models', 'tfidf_vectorizer.pkl')

model      = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)

print(f"[INFO] Model loaded from      : {MODEL_PATH}")
print(f"[INFO] Vectorizer loaded from : {VECTORIZER_PATH}")

# ── In-memory session history ─────────────────────────────────────────────────
prediction_history = []


# ── Helpers ───────────────────────────────────────────────────────────────────
def clean_text(text):
    """Clean input text to match the preprocessing used during training."""
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\d+', '', text)
    text = text.strip()
    stop_words = set(stopwords.words('english'))
    words = [w for w in text.split() if w not in stop_words]
    return ' '.join(words)


def detect_indicators(message):
    """
    Scan the raw message for common spam pattern indicators.

    Returns:
        list[str]: Human-readable indicator descriptions
    """
    indicators = []
    msg = message.lower()

    if any(w in msg for w in ['won', 'winner', 'prize', 'reward', 'congratulations']):
        indicators.append("Contains prize/reward language")
    if any(w in msg for w in ['urgent', 'immediately', 'expire', 'now', 'limited']):
        indicators.append("Contains urgency trigger")
    if any(w in msg for w in ['free', 'cash', '£', '$', 'money', 'claim']):
        indicators.append("Contains financial bait")
    if re.search(r'\b\d{10,}\b', message):
        indicators.append("Contains suspicious phone number")
    if re.search(r'https?://|www\.', message):
        indicators.append("Contains suspicious link")
    if any(w in msg for w in ['click', 'call', 'reply', 'text', 'verify']):
        indicators.append("Contains call-to-action trigger")

    return indicators


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route('/', methods=['GET'])
def health_check():
    """Health check — confirms the API is running."""
    return jsonify({
        "success": True,
        "status":  "ONLINE",
        "message": "SMS Scam Detection API is running",
        "version": "1.0.0"
    })


@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict whether a given SMS message is spam or ham.

    Request body (JSON):
        { "message": "Your SMS text here" }

    Returns:
        JSON with prediction, confidence, verdict, and threat indicators.
    """
    data = request.get_json()

    if not data or 'message' not in data:
        return jsonify({"success": False, "error": "No message provided"}), 400

    message = data['message'].strip()
    if not message:
        return jsonify({"success": False, "error": "Message is empty"}), 400

    # Preprocess and predict
    cleaned    = clean_text(message)
    vectorized = vectorizer.transform([cleaned])
    prediction = model.predict(vectorized)[0]
    probability = model.predict_proba(vectorized)[0]
    confidence  = round(float(max(probability)) * 100, 2)

    # Map numeric label (0/1) or string label to is_spam boolean
    is_spam = (prediction == 1 or prediction == 'spam')

    result = {
        "success":        True,
        "prediction":     "spam" if is_spam else "ham",
        "verdict":        "SCAM DETECTED" if is_spam else "NO THREAT DETECTED",
        "confidence":     confidence,
        "threat_level":   "HIGH" if is_spam else "NONE",
        "message_preview": message[:60] + "..." if len(message) > 60 else message,
        "timestamp":      datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "indicators":     detect_indicators(message) if is_spam else []
    }

    # Store in session history
    prediction_history.append(result)

    return jsonify(result)


@app.route('/stats', methods=['GET'])
def stats():
    """Return hardcoded model performance statistics."""
    return jsonify({
        "success":          True,
        "model":            "Multinomial Naive Bayes",
        "dataset":          "SMS Spam Collection",
        "total_samples":    5572,
        "training_samples": 4457,
        "testing_samples":  1115,
        "accuracy":         0.97,
        "metrics": {
            "ham":  {"precision": 0.96, "recall": 1.00, "f1_score": 0.98, "support": 966},
            "spam": {"precision": 0.99, "recall": 0.76, "f1_score": 0.86, "support": 149}
        },
        "confusion_matrix":    [[966, 0], [36, 113]],
        "class_distribution":  {"ham": 4825, "spam": 747}
    })


@app.route('/history', methods=['GET'])
def get_history():
    """Return all predictions made in the current session."""
    return jsonify({
        "success": True,
        "count":   len(prediction_history),
        "history": prediction_history
    })


@app.route('/history', methods=['DELETE'])
def clear_history():
    """Clear all prediction history for this session."""
    prediction_history.clear()
    return jsonify({"success": True, "message": "History cleared"})


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == '__main__':
    print("[INFO] Starting SMS Scam Detection API on http://localhost:5000")
    app.run(debug=True, port=5000)
