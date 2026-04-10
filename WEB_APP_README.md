# 🌐 SMS Scam Detector - Streamlit Web App
> READ THIS FULLY before writing any code.
> This is a detailed brief for building the Streamlit web application
> for the SMS Scam Detection Final Year Project.

---

## 📌 What You Are Building

A full-featured **Streamlit web application** that serves as the frontend
for a trained Naive Bayes SMS scam detection model.

The app allows users to:
- Type or paste an SMS message and get an instant scam/ham prediction
- View model performance statistics and charts
- See a history of all predictions made in the session
- Learn about the project and how the model works

---

## 📁 Where This File Lives

This file (app.py) goes in the **ROOT** of the project directory:

```
Naive-Bayes-SMS-SCAM-Detection/
│
├── app.py                        ← YOU ARE BUILDING THIS FILE
├── main.py                       ← Already done (trains the model)
├── requirements.txt              ← Already done
├── CLAUDE.md                     ← Project briefing
├── WEB_APP_README.md             ← This file
│
├── data/
│   └── spam.csv                  ← Dataset
│
├── models/
│   ├── naive_bayes_model.pkl     ← Trained model (ALREADY EXISTS)
│   └── tfidf_vectorizer.pkl      ← Vectorizer (ALREADY EXISTS)
│
├── src/
│   ├── preprocess.py             ← Already done
│   ├── train.py                  ← Already done
│   ├── evaluate.py               ← Already done
│   └── predict.py                ← Already done
│
└── report/
    └── FYP_Report.docx           ← Academic report
```

---

## 🔗 How the Frontend Links to the Model

This is the most important part. The app loads the pre-trained model
and vectorizer from the `models/` folder using joblib:

```python
import joblib

# Load the trained Naive Bayes model
model = joblib.load("models/naive_bayes_model.pkl")

# Load the TF-IDF vectorizer
vectorizer = joblib.load("models/tfidf_vectorizer.pkl")
```

When a user types an SMS message:
1. The text is cleaned (lowercase, remove punctuation, remove stopwords)
2. The cleaned text is transformed using the vectorizer into TF-IDF features
3. The model predicts whether it is spam or ham
4. The confidence score (probability) is extracted
5. The result is displayed to the user

```python
def predict_message(message, model, vectorizer):
    # Step 1: Clean the text
    cleaned = clean_text(message)

    # Step 2: Vectorize using the SAME vectorizer used during training
    vectorized = vectorizer.transform([cleaned])

    # Step 3: Predict
    prediction = model.predict(vectorized)[0]

    # Step 4: Get confidence probability
    probability = model.predict_proba(vectorized)[0]
    confidence = max(probability) * 100

    return prediction, confidence
```

⚠️ CRITICAL: Always use `tfidf_vectorizer.pkl` NOT `vectorizer.pkl`
The file is named `tfidf_vectorizer.pkl` in the models/ folder.

---

## 🎨 App Structure & Pages

Build the app as a **single file (app.py)** with a sidebar for navigation.
Use `st.sidebar.radio()` to switch between pages.

### Page 1 — 🏠 Home (Predict)
This is the main page. It must have:
- A title and subtitle
- A large text area for the user to paste/type an SMS
- A "Check Message" button
- A result card showing:
  - ✅ LEGITIMATE if ham
  - 🚨 SCAM DETECTED if spam
  - Confidence percentage (e.g. "Confidence: 98.3%")
  - A color-coded display (green for ham, red for spam)
- Example messages the user can click to test

### Page 2 — 📊 Dashboard (Statistics)
Show model performance using charts:
- Pie chart or bar chart of dataset class distribution (Ham vs Spam)
- Confusion matrix heatmap
- Bar chart of precision, recall, F1-score for Ham and Spam
- Accuracy score displayed as a big metric

Use these hardcoded evaluation values from the trained model:
```python
metrics = {
    "accuracy": 0.97,
    "ham_precision": 0.96,
    "ham_recall": 1.00,
    "ham_f1": 0.98,
    "spam_precision": 0.99,
    "spam_recall": 0.76,
    "spam_f1": 0.86,
    "confusion_matrix": [[966, 0], [36, 113]]
}
```

### Page 3 — 📋 Prediction History
- Show a table of all predictions made during the current session
- Columns: #, Message (truncated), Prediction, Confidence, Time
- Color code rows (green for ham, red for spam)
- Show total count of ham vs spam checked
- Add a "Clear History" button
- If no predictions yet, show a friendly message

### Page 4 — ℹ️ About
- Project title and description
- How Naive Bayes works (simple explanation)
- Dataset information (SMS Spam Collection, 5572 messages)
- Technologies used (Python, scikit-learn, Streamlit, NLTK, pandas)
- Model performance summary
- A note about the scope (SMS-based communication systems)

---

## 🧹 Text Cleaning Function

Use this EXACT cleaning function. It must match what was used during training:

```python
import re
import string
import nltk
from nltk.corpus import stopwords

nltk.download('stopwords', quiet=True)
nltk.download('punkt', quiet=True)

def clean_text(text):
    # Lowercase
    text = text.lower()
    # Remove punctuation
    text = text.translate(str.maketrans('', '', string.punctuation))
    # Remove numbers
    text = re.sub(r'\d+', '', text)
    # Remove extra whitespace
    text = text.strip()
    # Remove stopwords
    stop_words = set(stopwords.words('english'))
    words = text.split()
    words = [w for w in words if w not in stop_words]
    return ' '.join(words)
```

---

## 💅 Design Requirements

- **Theme**: Dark theme with professional look
- **Colors**:
  - Background: #0f1117
  - Spam/Danger: #ff4b4b (red)
  - Ham/Safe: #00c853 (green)
  - Accent: #4fc3f7 (light blue)
- **Font**: Use Streamlit defaults (clean and readable)
- **Layout**: Wide layout with sidebar navigation
- Use `st.columns()` for side-by-side metrics
- Use `st.metric()` for displaying accuracy and scores
- Use `st.dataframe()` for the history table
- Use `st.pyplot()` for matplotlib/seaborn charts
- Use `st.spinner()` while processing predictions

---

## ⚙️ Session State (For History)

Use Streamlit session state to store prediction history:

```python
# Initialize session state
if 'history' not in st.session_state:
    st.session_state.history = []

# Add to history after each prediction
st.session_state.history.append({
    "message": message[:50] + "..." if len(message) > 50 else message,
    "prediction": prediction,
    "confidence": f"{confidence:.1f}%",
    "time": datetime.now().strftime("%H:%M:%S")
})
```

---

## 📦 Dependencies Already Installed

All these are already installed — do NOT ask the user to install anything:
- streamlit
- scikit-learn
- pandas
- numpy
- matplotlib
- seaborn
- nltk
- joblib

---

## ▶️ How to Run the App

After building app.py, the user runs:

```powershell
streamlit run app.py
```

The app will open automatically in the browser at:
```
http://localhost:8501
```

---

## ✅ Build Checklist

- [ ] app.py created in project root
- [ ] Model loads correctly from models/naive_bayes_model.pkl
- [ ] Vectorizer loads correctly from models/tfidf_vectorizer.pkl
- [ ] clean_text() function matches training preprocessing
- [ ] Page 1: Home/Predict works end to end
- [ ] Page 2: Dashboard shows all charts
- [ ] Page 3: History table updates after each prediction
- [ ] Page 4: About page is complete
- [ ] App runs with `streamlit run app.py` without errors

---

## 💬 Prompt to Get Started

Once you have read this file, say:

> "I have read WEB_APP_README.md. 
> I will now build app.py in the project root.
> Starting with Page 1 - Home/Predict page."

Then build the complete app.py file.

---

*This README was created to give the Claude agent full context
for building the Streamlit web application.*
