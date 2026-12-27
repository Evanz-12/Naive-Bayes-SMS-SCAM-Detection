# SMS Guard — SMS Scam Detection

**Python · Flask REST API · TF-IDF · Multinomial Naive Bayes**

An SMS classification project that analyses message text and predicts whether it is likely spam or legitimate. The repository includes a machine-learning pipeline, saved model artifacts, a Flask API and web interfaces.

[API reference](#api-reference) · [Local setup](#run-locally) · [Model evaluation](#model-evaluation) · [Portfolio](https://evansthedev.vercel.app)

## What this project demonstrates

- Text preprocessing and TF-IDF feature extraction.
- Multinomial Naive Bayes classification with serialized model and vectorizer.
- Flask REST API exposing predictions, confidence and detection indicators.
- Browser-based interfaces for inspecting classifications and statistics.
- Separation of data, model training, evaluation, inference and presentation.

## Architecture

```mermaid
flowchart LR
    A[SMS text] --> B[Text preprocessing]
    B --> C[TF-IDF vectorizer]
    C --> D[Naive Bayes classifier]
    D --> E[Prediction and confidence]
    E --> F[Flask API]
    F --> G[Web or mobile API consumer]
```

## Repository structure

| Path | Purpose |
| --- | --- |
| `api/app.py` | Flask REST API |
| `frontend/` | Browser interface |
| `app.py` | Streamlit interface |
| `main.py`, `src/` | Training, preprocessing, evaluation and inference |
| `models/` | Serialized classifier and TF-IDF vectorizer |
| `data/` | Training dataset |
| `requirements.txt` | Python dependencies |

The standalone React Native client is not included in this repository. The Flask API can be integrated with a separate mobile app.

## Run locally

Use a Python environment compatible with the saved scikit-learn artifacts. From the repository root:

```bash
git clone https://github.com/Evanz-12/Naive-Bayes-SMS-SCAM-Detection.git
cd Naive-Bayes-SMS-SCAM-Detection
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python api/app.py
```

The API defaults to port 5000. Use the bundled model and vectorizer for inference; running the training pipeline is optional. For the Streamlit interface, use `streamlit run app.py` in the activated environment.

## API reference

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/` | API health |
| POST | `/predict` | Classify submitted SMS text |
| GET | `/stats` | Report model statistics |
| GET | `/history` | Retrieve prediction history |
| DELETE | `/history` | Clear prediction history |

Prediction requests accept JSON with a `message` field. Use fictional examples when testing; do not submit personal messages or sensitive data.

## Model evaluation

The API reports approximately **97% classification accuracy** for the documented SMS Spam Collection evaluation. This is a reported historical result, not a newly reproduced benchmark. Classification accuracy is not a guarantee that a particular message is safe. False positives and false negatives remain possible.

This project is an educational prototype, not a replacement for professional fraud prevention. The API and prediction history require further privacy and deployment hardening before use with real user data.

## Additional documentation

The repository retains its original implementation briefs:

- [Flask API brief](FLASK_API_README.md)
- [Web application brief](WEB_APP_README.md)
- [UI redesign brief](UI_REDESIGN_README.md)
- [UI design brief](GLASSMORPHISM_UI_README.md)

## Author

**Evans Onosetale Aikhenomian** · [GitHub](https://github.com/Evanz-12) · [Portfolio](https://evansthedev.vercel.app)
