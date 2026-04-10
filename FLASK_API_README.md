# 🔌 FLASK API + TAILWIND FRONTEND BRIEF
> READ THIS FULLY before writing any code.
> This brief covers building a Flask REST API backend and a
> Tailwind CSS frontend for the SMS Scam Detection System.
> The Naive Bayes model is already trained and saved.
> DO NOT retrain or modify the model.

---

## 🏗️ What You Are Building

A complete web application with two separate parts:

1. **Flask API (backend)** — Python server that loads the trained model
   and exposes a REST endpoint for predictions

2. **Tailwind CSS Frontend (frontend)** — Pure HTML/CSS/JS pages that
   call the Flask API and display results

These two parts communicate via HTTP requests (fetch API in JavaScript).

---

## 📁 Final Project Structure

```
Naive-Bayes-SMS-SCAM-Detection/
│
├── api/
│   ├── app.py                  ← Flask API server
│   └── __init__.py             ← Empty file
│
├── frontend/
│   ├── index.html              ← Page 1: Threat Scanner
│   ├── dashboard.html          ← Page 2: Stats & Charts
│   ├── history.html            ← Page 3: Scan History
│   └── about.html              ← Page 4: About
│
├── models/
│   ├── naive_bayes_model.pkl   ← Already exists ✅
│   └── tfidf_vectorizer.pkl    ← Already exists ✅
│
├── src/
│   ├── preprocess.py           ← Already exists ✅
│   ├── train.py                ← Already exists ✅
│   ├── evaluate.py             ← Already exists ✅
│   └── predict.py              ← Already exists ✅
│
├── main.py                     ← Already exists ✅
├── requirements.txt            ← Update to add Flask + flask-cors
├── CLAUDE.md                   ← Project briefing
└── README.md
```

---

## 🔌 PART 1: FLASK API

### File: `api/app.py`

Build a Flask REST API with these endpoints:

#### Endpoints:

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check — returns API status |
| POST | `/predict` | Takes SMS message, returns prediction |
| GET | `/stats` | Returns model performance statistics |
| GET | `/history` | Returns prediction history for session |
| DELETE | `/history` | Clears prediction history |

---

### `/predict` Endpoint (Most Important)

**Request:**
```json
POST /predict
Content-Type: application/json

{
  "message": "Congratulations! You have won a £1000 prize. Call now!"
}
```

**Response (SPAM):**
```json
{
  "success": true,
  "prediction": "spam",
  "verdict": "SCAM DETECTED",
  "confidence": 98.7,
  "threat_level": "HIGH",
  "message_preview": "Congratulations! You have won a £1000...",
  "timestamp": "2026-03-12 15:30:00",
  "indicators": [
    "Contains prize/reward language",
    "Contains urgency trigger",
    "Contains phone number"
  ]
}
```

**Response (HAM):**
```json
{
  "success": true,
  "prediction": "ham",
  "verdict": "NO THREAT DETECTED",
  "confidence": 96.2,
  "threat_level": "NONE",
  "message_preview": "Hey are we still meeting tomorrow...",
  "timestamp": "2026-03-12 15:30:00",
  "indicators": []
}
```

---

### `/stats` Endpoint

**Response:**
```json
{
  "success": true,
  "model": "Multinomial Naive Bayes",
  "dataset": "SMS Spam Collection",
  "total_samples": 5572,
  "training_samples": 4457,
  "testing_samples": 1115,
  "accuracy": 0.97,
  "metrics": {
    "ham": {
      "precision": 0.96,
      "recall": 1.00,
      "f1_score": 0.98,
      "support": 966
    },
    "spam": {
      "precision": 0.99,
      "recall": 0.76,
      "f1_score": 0.86,
      "support": 149
    }
  },
  "confusion_matrix": [[966, 0], [36, 113]],
  "class_distribution": {
    "ham": 4825,
    "spam": 747
  }
}
```

---

### Full `api/app.py` Code Structure:

```python
"""
api/app.py
Flask REST API for SMS Scam Detection System
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import re
import string
import nltk
from nltk.corpus import stopwords
from datetime import datetime
import sys
import os

# Add parent directory to path so we can import from src/
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

app = Flask(__name__)
CORS(app)  # Allow frontend to call the API

# ── Load model and vectorizer ──────────────────────────
MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'models', 'naive_bayes_model.pkl')
VECTORIZER_PATH = os.path.join(os.path.dirname(__file__), '..', 'models', 'tfidf_vectorizer.pkl')

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)

# ── Session history (in-memory) ────────────────────────
prediction_history = []

# ── Text cleaning ──────────────────────────────────────
nltk.download('stopwords', quiet=True)

def clean_text(text):
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\d+', '', text)
    text = text.strip()
    stop_words = set(stopwords.words('english'))
    words = text.split()
    words = [w for w in words if w not in stop_words]
    return ' '.join(words)

def detect_indicators(message):
    """Detect common spam indicator patterns in message"""
    indicators = []
    message_lower = message.lower()
    if any(w in message_lower for w in ['won', 'winner', 'prize', 'reward', 'congratulations']):
        indicators.append("Contains prize/reward language")
    if any(w in message_lower for w in ['urgent', 'immediately', 'expire', 'now', 'limited']):
        indicators.append("Contains urgency trigger")
    if any(w in message_lower for w in ['free', 'cash', '£', '$', 'money', 'claim']):
        indicators.append("Contains financial bait")
    if re.search(r'\b\d{10,}\b', message):
        indicators.append("Contains suspicious phone number")
    if re.search(r'http[s]?://|www\.', message):
        indicators.append("Contains suspicious link")
    if any(w in message_lower for w in ['click', 'call', 'reply', 'text', 'verify']):
        indicators.append("Contains call-to-action trigger")
    return indicators

# ── Routes ─────────────────────────────────────────────

@app.route('/', methods=['GET'])
def health_check():
    return jsonify({
        "success": True,
        "status": "ONLINE",
        "message": "SMS Scam Detection API is running",
        "version": "1.0.0"
    })

@app.route('/predict', methods=['POST'])
def predict():
    # Get message from request
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({"success": False, "error": "No message provided"}), 400

    message = data['message'].strip()
    if not message:
        return jsonify({"success": False, "error": "Message is empty"}), 400

    # Clean and vectorize
    cleaned = clean_text(message)
    vectorized = vectorizer.transform([cleaned])

    # Predict
    prediction = model.predict(vectorized)[0]
    probability = model.predict_proba(vectorized)[0]
    confidence = round(max(probability) * 100, 2)

    # Build response
    is_spam = prediction == 'spam'
    result = {
        "success": True,
        "prediction": prediction,
        "verdict": "SCAM DETECTED" if is_spam else "NO THREAT DETECTED",
        "confidence": confidence,
        "threat_level": "HIGH" if is_spam else "NONE",
        "message_preview": message[:60] + "..." if len(message) > 60 else message,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "indicators": detect_indicators(message) if is_spam else []
    }

    # Save to history
    prediction_history.append(result)

    return jsonify(result)

@app.route('/stats', methods=['GET'])
def stats():
    return jsonify({
        "success": True,
        "model": "Multinomial Naive Bayes",
        "dataset": "SMS Spam Collection",
        "total_samples": 5572,
        "training_samples": 4457,
        "testing_samples": 1115,
        "accuracy": 0.97,
        "metrics": {
            "ham": {"precision": 0.96, "recall": 1.00, "f1_score": 0.98, "support": 966},
            "spam": {"precision": 0.99, "recall": 0.76, "f1_score": 0.86, "support": 149}
        },
        "confusion_matrix": [[966, 0], [36, 113]],
        "class_distribution": {"ham": 4825, "spam": 747}
    })

@app.route('/history', methods=['GET'])
def get_history():
    return jsonify({
        "success": True,
        "count": len(prediction_history),
        "history": prediction_history
    })

@app.route('/history', methods=['DELETE'])
def clear_history():
    prediction_history.clear()
    return jsonify({"success": True, "message": "History cleared"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

---

## 🎨 PART 2: TAILWIND FRONTEND

### Design Direction: Cybersecurity / Hacker Theme

- **Background:** #020c02 (near black)
- **Primary:** #00ff41 (Matrix green)
- **Danger:** #ff0033 (bright red)
- **Font:** Share Tech Mono + Orbitron (Google Fonts)
- **Style:** Dark, terminal-inspired, glowing borders

### Include in every HTML page `<head>`:

```html
<!-- Tailwind CSS CDN -->
<script src="https://cdn.tailwindcss.com"></script>

<!-- Google Fonts -->
<link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&family=Rajdhani:wght@400;600;700&display=swap" rel="stylesheet">

<!-- Tailwind Config -->
<script>
tailwind.config = {
    theme: {
        extend: {
            colors: {
                'matrix': '#00ff41',
                'matrix-dim': '#1a5c1a',
                'matrix-dark': '#0a1a0a',
                'danger': '#ff0033',
                'surface': '#0a1a0a',
                'bg': '#020c02',
            },
            fontFamily: {
                'mono': ['"Share Tech Mono"', 'monospace'],
                'orbitron': ['Orbitron', 'monospace'],
                'rajdhani': ['Rajdhani', 'sans-serif'],
            }
        }
    }
}
</script>

<!-- Custom CSS (for effects Tailwind can't do) -->
<style>
    body {
        background-color: #020c02;
        background-image:
            repeating-linear-gradient(
                0deg,
                transparent,
                transparent 2px,
                rgba(0, 255, 65, 0.015) 2px,
                rgba(0, 255, 65, 0.015) 4px
            );
    }
    .glow-green { text-shadow: 0 0 20px rgba(0, 255, 65, 0.5); }
    .glow-red { text-shadow: 0 0 20px rgba(255, 0, 51, 0.8); }
    .border-glow { box-shadow: 0 0 15px rgba(0, 255, 65, 0.2); }
    .border-glow-red { box-shadow: 0 0 25px rgba(255, 0, 51, 0.3); }
    .scan-line::after {
        content: '';
        position: fixed;
        top: 0; left: 0;
        width: 100%; height: 100%;
        background: repeating-linear-gradient(
            0deg, rgba(0,0,0,0.03) 0px,
            rgba(0,0,0,0.03) 1px,
            transparent 1px, transparent 2px
        );
        pointer-events: none;
        z-index: 9999;
    }
    @keyframes blink {
        0%, 100% { opacity: 1; }
        50% { opacity: 0; }
    }
    .cursor-blink { animation: blink 1s infinite; }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .fade-in { animation: fadeIn 0.4s ease forwards; }
</style>
```

---

### Shared Navigation Bar (use in ALL pages):

```html
<nav class="border-b border-matrix-dim bg-surface px-6 py-4 flex items-center justify-between">
    <!-- Logo -->
    <div class="flex items-center gap-3">
        <span class="text-matrix font-orbitron font-black text-xl glow-green">SMS</span>
        <span class="text-matrix font-orbitron text-xl">SCAM DETECTOR</span>
        <span class="text-matrix-dim font-mono text-xs ml-2">v1.0</span>
    </div>

    <!-- Nav Links -->
    <div class="flex gap-6">
        <a href="index.html"
           class="font-mono text-sm text-matrix hover:text-white tracking-widest uppercase transition-colors">
            🔍 Scanner
        </a>
        <a href="dashboard.html"
           class="font-mono text-sm text-matrix hover:text-white tracking-widest uppercase transition-colors">
            📊 Stats
        </a>
        <a href="history.html"
           class="font-mono text-sm text-matrix hover:text-white tracking-widest uppercase transition-colors">
            📋 History
        </a>
        <a href="about.html"
           class="font-mono text-sm text-matrix hover:text-white tracking-widest uppercase transition-colors">
            ℹ️ About
        </a>
    </div>

    <!-- Status -->
    <div class="flex items-center gap-2">
        <span class="w-2 h-2 rounded-full bg-matrix animate-pulse"></span>
        <span class="font-mono text-xs text-matrix tracking-widest">SYSTEM ONLINE</span>
    </div>
</nav>
```

---

### Page 1: `index.html` — THREAT SCANNER

Key elements:
- Page title: "THREAT SCANNER" in Orbitron font with green glow
- Large textarea with terminal placeholder text
- "⚡ ANALYZE THREAT" button (green border, hover glow)
- 3 sample message buttons
- Result card (hidden by default, shown after prediction):
  - RED card with "⚠ SCAM DETECTED" for spam
  - GREEN card with "✓ NO THREAT DETECTED" for ham
  - Shows confidence %, threat level, indicators list
- JavaScript fetches `POST http://localhost:5000/predict`

```javascript
async function analyzeMessage() {
    const message = document.getElementById('messageInput').value.trim();
    if (!message) return;

    // Show loading state
    document.getElementById('analyzeBtn').textContent = '⟳ SCANNING...';

    try {
        const response = await fetch('http://localhost:5000/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message })
        });
        const data = await response.json();
        displayResult(data);
    } catch (error) {
        console.error('API Error:', error);
        alert('ERROR: Cannot connect to API. Make sure Flask is running on port 5000.');
    } finally {
        document.getElementById('analyzeBtn').textContent = '⚡ ANALYZE THREAT';
    }
}

function displayResult(data) {
    const resultCard = document.getElementById('resultCard');
    const isSpam = data.prediction === 'spam';

    resultCard.className = `fade-in border-l-4 p-6 rounded-sm mt-6 ${
        isSpam
        ? 'border-danger bg-red-950/20 border-glow-red'
        : 'border-matrix bg-matrix-dark border-glow'
    }`;

    resultCard.innerHTML = `
        <p class="font-mono text-xs tracking-widest mb-2 ${isSpam ? 'text-danger' : 'text-matrix-dim'}">
            // THREAT ANALYSIS COMPLETE
        </p>
        <h2 class="font-orbitron text-4xl font-black mb-3 ${isSpam ? 'text-danger glow-red' : 'text-matrix glow-green'}">
            ${isSpam ? '⚠ SCAM DETECTED' : '✓ NO THREAT DETECTED'}
        </h2>
        <p class="font-mono text-sm mb-4 ${isSpam ? 'text-red-400' : 'text-matrix'}">
            CONFIDENCE: ${data.confidence}% &nbsp;|&nbsp; THREAT LEVEL: ${data.threat_level}
        </p>
        ${data.indicators.length > 0 ? `
        <div class="mt-3">
            <p class="font-mono text-xs text-matrix-dim tracking-widest mb-2">// THREAT INDICATORS DETECTED:</p>
            ${data.indicators.map(i => `
                <p class="font-mono text-sm text-red-400 mb-1">▶ ${i}</p>
            `).join('')}
        </div>` : ''}
    `;

    resultCard.classList.remove('hidden');
}
```

---

### Page 2: `dashboard.html` — SYSTEM STATS

- Fetch stats from `GET http://localhost:5000/stats`
- Display 4 metric cards: Accuracy, Ham F1, Spam F1, Total Samples
- Render charts using **Chart.js** (CDN):

```html
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
```

Charts to include:
1. **Doughnut chart** — Ham vs Spam class distribution
2. **Bar chart** — Precision, Recall, F1 for Ham and Spam
3. **Confusion Matrix** — rendered as an HTML table (styled)

Chart.js dark theme config:
```javascript
Chart.defaults.color = '#00ff41';
Chart.defaults.borderColor = '#1a5c1a';
Chart.defaults.backgroundColor = '#0a1a0a';
```

---

### Page 3: `history.html` — SCAN HISTORY

- Fetch from `GET http://localhost:5000/history`
- Display as a styled table
- Color code rows: red for spam, green for ham
- Show summary counts (total scanned, scams found, clean)
- "CLEAR HISTORY" button calls `DELETE http://localhost:5000/history`
- Auto-refresh every 10 seconds using `setInterval`

---

### Page 4: `about.html` — ABOUT

Static page. Include these sections in styled info boxes:
- Project overview
- How Naive Bayes works (simple explanation)
- Dataset info (5,572 messages, 86.6% ham, 13.4% spam)
- Tech stack table (Python, Flask, scikit-learn, Tailwind, Chart.js)
- Model performance table
- Scope note (SMS-based communication systems)

---

## 📦 Updated `requirements.txt`

Add these to the existing requirements.txt:
```
flask
flask-cors
```

Install with:
```powershell
pip install flask flask-cors
```

---

## ▶️ How to Run

### Step 1 — Start the Flask API:
```powershell
cd "C:\Users\HP\Desktop\Page Innovation\Naive-Bayes-SMS-SCAM-Detection"
python api/app.py
```
API runs at: `http://localhost:5000`

### Step 2 — Open the Frontend:
Open `frontend/index.html` directly in your browser.
Or use VS Code Live Server / any static file server.

### Step 3 — Test the API directly:
```powershell
# Health check
curl http://localhost:5000/

# Test prediction
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"You have won a prize! Call now!\"}"
```

---

## ✅ Build Checklist

- [ ] `api/app.py` created and runs on port 5000
- [ ] `api/__init__.py` created (empty)
- [ ] `requirements.txt` updated with flask and flask-cors
- [ ] `frontend/index.html` — Scanner page complete
- [ ] `frontend/dashboard.html` — Stats page with charts
- [ ] `frontend/history.html` — History table with auto-refresh
- [ ] `frontend/about.html` — About page complete
- [ ] All pages share the same navbar and design theme
- [ ] Frontend successfully calls Flask API
- [ ] CORS is enabled so browser can call the API

---

## 💬 Prompt to Start

Say this to your Claude agent in Antigravity:

> "Read FLASK_API_README.md fully.
> Start with Step 1 — create api/app.py with all 5 endpoints.
> Test it runs on port 5000 before moving to the frontend.
> Then build each frontend page one at a time starting with index.html."

---

*This README was created to give the Claude agent complete
context for building the Flask API and Tailwind frontend.*
