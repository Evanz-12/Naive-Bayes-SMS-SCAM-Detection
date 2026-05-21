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


# Patterns that strongly suggest a legitimate Nigerian telecom / bank message
LEGITIMATE_PATTERNS = [
    'your balances are', 'weekly bundle', 'daily bundle', 'monthly bundle',
    'data balance', 'airtime balance', 'bundle expires', 'mb till',
    'gb till', 'to rollover', 'dial *312', 'dial *939', 'dial *123',
    'dial *131', 'dial *556', 'dial *310',
    'acct:', 'acc:', 'dr:', 'cr:', 'bal:', 'available balance',
    'transaction successful', 'transfer successful',
    'your account has been credited', 'has been debited',
    'atm withdrawal', 'pos purchase', 'web purchase',
]

OFFICIAL_BANK_DOMAINS = [
    'gtbank.com', 'guarantytrust.com', 'accessbankplc.com', 'zenithbank.com',
    'firstbanknigeria.com', 'ubagroup.com', 'fidelitybank.ng', 'sterlingbank.com',
    'unionbankng.com', 'fcmb.com', 'ecobank.com', 'stanbicibtc.com',
    'polarisbanklimited.com', 'wemabank.com', 'mtn.ng', 'airtel.com.ng',
]

NIGERIAN_BANKS = [
    'access bank', 'accessbank', 'gtbank', 'gtb', 'zenith', 'first bank',
    'firstbank', 'uba', 'fidelity', 'sterling', 'union bank', 'fcmb',
    'ecobank', 'stanbic', 'polaris', 'wema', 'jaiz', 'keystone',
]


def rule_based_boost(message, spam_prob):
    """
    Apply Nigerian-phishing-aware rule adjustments on top of Naive Bayes output.
    The UCI training data lacks Nigerian SMS patterns, so this catches what the
    model misses without retraining.
    Returns adjusted spam probability (capped at 0.98).
    """
    msg   = message.lower()
    boost = 0.0

    has_url      = bool(re.search(r'https?://|www\.', message))
    has_official = any(d in msg for d in OFFICIAL_BANK_DOMAINS)
    has_bank     = any(b in msg for b in NIGERIAN_BANKS)

    # Unofficial URL (not from a known legitimate domain)
    if has_url and not has_official:
        boost += 0.35

    # Bank name + unofficial URL — classic phishing combo
    if has_bank and has_url and not has_official:
        boost += 0.30

    # Credential harvesting
    if any(p in msg for p in ['pin', 'bvn', 'otp', 'password', 'card number', 'verify your', 'confirm your']):
        boost += 0.25

    # "Did not authorize / unauthorized" + action — standard phishing template
    if re.search(r'(did not authoriz|unauthoriz)', msg) and any(w in msg for w in ['click', 'call', 'verify', 'reverse']):
        boost += 0.30

    # Shortened / suspicious URLs
    if re.search(r'https?://(bit\.ly|goo\.gl|tinyurl|t\.co|ow\.ly|rb\.gy)', msg):
        boost += 0.25

    # Nigerian prize/money scam pattern (N + digits + prize keyword)
    if re.search(r'[nN][\d,]+', message) and any(w in msg for w in ['won', 'prize', 'reward', 'claim', 'congratulations']):
        boost += 0.35

    # "Send your … to" — social engineering
    if re.search(r'send (your )?(name|account|pin|bvn|card|details)', msg):
        boost += 0.40

    # Counter-boost: reduce score for legitimate Nigerian telecom/bank patterns
    legitimate_hits = sum(1 for p in LEGITIMATE_PATTERNS if p in msg)
    if legitimate_hits >= 2:
        boost -= 0.50   # strong telecom/bank signal — pull score back down
    elif legitimate_hits == 1:
        boost -= 0.20

    return min(max(spam_prob + boost, 0.0), 0.98)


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
    if any(w in msg for w in ['free', 'cash', '£', '$', 'money', 'claim', 'n500', 'n1,000', 'n75']):
        indicators.append("Contains financial bait")
    if re.search(r'\b\d{10,}\b', message):
        indicators.append("Contains suspicious phone number")
    if re.search(r'https?://|www\.', message):
        has_official = any(d in msg for d in OFFICIAL_BANK_DOMAINS)
        if not has_official:
            indicators.append("Contains suspicious link")
    if any(w in msg for w in ['click', 'call', 'reply', 'text', 'verify', 'reverse']):
        indicators.append("Contains call-to-action trigger")
    if any(p in msg for p in ['pin', 'bvn', 'otp', 'password']):
        indicators.append("Contains urgency trigger")
    if any(b in msg for b in NIGERIAN_BANKS) and re.search(r'https?://|www\.', message):
        has_official = any(d in msg for d in OFFICIAL_BANK_DOMAINS)
        if not has_official:
            indicators.append("Contains suspicious link")

    return list(set(indicators))


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route('/', methods=['GET'])
def health_check():
    """Health check — confirms the API is running."""
    return jsonify({
        "success": True,
        "status":  "ONLINE",
        "message": "SMS Scam Detection API is running",
        "version": "2.0-boost"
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
    probability  = model.predict_proba(vectorized)[0]
    classes      = list(model.classes_)
    spam_idx     = classes.index('spam') if 'spam' in classes else 1
    spam_prob    = float(probability[spam_idx])

    # Apply Nigerian-phishing rule booster on top of Naive Bayes
    spam_prob = rule_based_boost(message, spam_prob)

    # Require 60% confidence to classify as spam (reduces false positives)
    SPAM_THRESHOLD = 0.60
    is_spam = spam_prob >= SPAM_THRESHOLD

    confidence       = round(spam_prob * 100, 2)
    prediction_conf  = round(spam_prob * 100, 2) if is_spam else round((1 - spam_prob) * 100, 2)

    result = {
        "success":           True,
        "prediction":        "spam" if is_spam else "ham",
        "verdict":           "SCAM DETECTED" if is_spam else "LEGITIMATE MESSAGE",
        "confidence":        prediction_conf,   # confidence of prediction (always high)
        "spam_probability":  confidence,        # actual spam % (for the bar)
        "threat_level":      "HIGH" if is_spam else "NONE",
        "message_preview":   message[:60] + "..." if len(message) > 60 else message,
        "timestamp":         datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "indicators":        detect_indicators(message) if is_spam else [],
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
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    print(f"[INFO] Starting SMS Scam Detection API on port {port}")
    app.run(debug=debug, host='0.0.0.0', port=port)
