# 📌 PROJECT BRIEFING: SMS Scam Detection System
> This file is the master context document for this project.
> Read this fully before taking any action.

---

## 🎯 Project Overview

You are helping build a **Final Year University Project** titled:

**"SMS Scam Detection Using Naive Bayes Machine Learning Algorithm"**

This is a complete, academic-grade project that includes:
1. A working Python application (the SMS scam detector)
2. A full final year project report in Word (.docx) format

The project has already been discussed and planned. Your job is to help implement it step by step as instructed.

---

## 👤 Context

- This project is being built on behalf of a university student
- It must meet academic final year project standards
- The code must be clean, well-commented, and easy to demonstrate
- The report must follow a standard academic structure (see below)

---

## 🧠 Algorithm & Approach

| Item | Detail |
|------|--------|
| Algorithm | Naive Bayes (Multinomial) |
| Task | Binary Text Classification (Spam vs Ham) |
| Dataset | SMS Spam Collection Dataset (UCI / Kaggle) |
| Language | Python 3 |
| Libraries | scikit-learn, pandas, numpy, matplotlib, seaborn |

### Why Naive Bayes?
- Simple, efficient, and effective for text classification
- Performs well on moderate-sized datasets
- Easy to explain and demonstrate in academic settings
- Probabilistic model that works well with bag-of-words features

---

## 📁 Project Structure

```
sms-scam-detector/
│
├── data/
│   └── spam.csv                  # SMS Spam Collection dataset
│
├── models/
│   └── naive_bayes_model.pkl     # Saved trained model
│
├── src/
│   ├── preprocess.py             # Data cleaning & preprocessing
│   ├── train.py                  # Model training
│   ├── evaluate.py               # Model evaluation & metrics
│   └── predict.py                # Predict new SMS messages
│
├── notebooks/
│   └── sms_spam_detection.ipynb  # Jupyter notebook (full pipeline)
│
├── report/
│   └── FYP_Report.docx           # Full academic report (Word format)
│
├── main.py                       # Main entry point / demo script
├── requirements.txt              # Python dependencies
├── README.md                     # This file
└── .gitignore
```

---

## 🐍 Python Code Requirements

### main.py — must do the following:
1. Load the SMS Spam Collection dataset
2. Preprocess the text (lowercase, remove punctuation, stopwords)
3. Split data into training and test sets (80/20)
4. Vectorize text using TF-IDF or CountVectorizer
5. Train a Multinomial Naive Bayes model
6. Evaluate using accuracy, precision, recall, F1-score
7. Display a confusion matrix
8. Allow user to input a custom SMS and get a prediction

### Key evaluation metrics to include:
- Accuracy score
- Classification report (precision, recall, F1)
- Confusion matrix (visualized with seaborn heatmap)
- ROC curve (optional but impressive)

---

## 📄 Report Structure (Word Document)

The report must follow this academic chapter structure:

### Chapter 1 — Introduction
- Background of the study
- Problem statement
- Aim and objectives
- Significance of the study
- Scope and limitations
- Definition of terms

### Chapter 2 — Literature Review
- Overview of SMS and communication systems
- Types of communication systems (SMS, Email, WhatsApp, MMS, etc.)
- SMS scam/spam: definition, types, impact
- Machine learning for text classification
- Review of related works (prior studies on SMS spam detection)
- Why Naive Bayes was chosen over other algorithms

### Chapter 3 — Methodology
- Research design
- Dataset description (SMS Spam Collection — 5,572 messages)
- Data preprocessing steps
- Feature extraction (TF-IDF / Bag of Words)
- Model training and validation
- Tools and technologies used

### Chapter 4 — Results and Discussion
- Dataset analysis (class distribution)
- Model performance metrics
- Confusion matrix interpretation
- Comparison with other algorithms (brief)
- Discussion of findings

### Chapter 5 — Conclusion and Recommendations
- Summary of findings
- Objectives achieved
- Limitations of the study
- Recommendations for future work

### References
- IEEE or APA citation format
- Minimum 15 references

### Appendix
- Code listings
- Dataset sample

---

## ⚙️ Dataset Information

**Name:** SMS Spam Collection Dataset
**Source:** UCI Machine Learning Repository / Kaggle
**Size:** 5,572 SMS messages
**Classes:**
- `ham` = legitimate message (4,825 messages ~86.6%)
- `spam` = scam/spam message (747 messages ~13.4%)

**Columns:**
- `label` — ham or spam
- `message` — the SMS text

**Download link:** https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset

---

## 🔧 Setup Instructions

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/sms-scam-detector.git
cd sms-scam-detector

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the main script
python main.py
```

### requirements.txt
```
pandas
numpy
scikit-learn
matplotlib
seaborn
nltk
joblib
jupyter
```

---

## ✅ Build Order (Step by Step)

Follow this exact order when building:

1. [ ] Set up project folder structure and Git repo
2. [ ] Create requirements.txt
3. [ ] Download and place dataset in /data folder
4. [ ] Write preprocess.py
5. [ ] Write train.py
6. [ ] Write evaluate.py
7. [ ] Write predict.py
8. [ ] Write main.py (ties everything together)
9. [ ] Test and verify all code runs correctly
10. [ ] Write the full FYP report in Word format
11. [ ] Final review and cleanup

---

## 📌 Important Notes

- **Do NOT use deep learning** — this project specifically uses Naive Bayes
- **Keep code well-commented** — it will be demonstrated to a supervisor
- **The report must be professional** — written in formal academic English
- **Build one step at a time** — confirm each step works before moving to the next
- **The student must be able to explain the code** — keep it clean and readable

---

## 💬 How to Work With Me

- Tell me which step you are on and I will help with that specific step
- Say **"next step"** to move to the next item in the build order
- Say **"show me the code for [file]"** to get a specific file written
- Say **"write the report chapter [X]"** to get a specific chapter written
- Say **"explain [concept]"** if you need something clarified

---

*This briefing was prepared to ensure the Claude agent has full context of the project before starting work.*
