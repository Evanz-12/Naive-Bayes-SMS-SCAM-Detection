"""
app.py
------
Streamlit web application for the SMS Scam Detection Final Year Project.
Cybersecurity / hacker aesthetic UI.

Pages:
    1. Threat Scanner — Predict whether an SMS is spam or ham
    2. System Stats   — Model performance statistics and charts
    3. Scan History   — Table of all predictions made in the session
    4. About          — Project information and how the model works

Run with:
    streamlit run app.py
"""

import re
import sys
import os
import string
from datetime import datetime

import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
import nltk
from nltk.corpus import stopwords

# Allow imports from src/
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

nltk.download('stopwords', quiet=True)
nltk.download('punkt', quiet=True)

# ── Page configuration ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="SMS Scam Detector",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Global CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;600;700&display=swap');

/* Global background */
.stApp {
    background-color: #020c02;
    background-image:
        radial-gradient(ellipse at top, #0a2a0a 0%, #020c02 60%),
        repeating-linear-gradient(
            0deg,
            transparent,
            transparent 2px,
            rgba(0, 255, 65, 0.015) 2px,
            rgba(0, 255, 65, 0.015) 4px
        );
}

/* Scanline overlay */
.stApp::before {
    content: '';
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 100%;
    background: repeating-linear-gradient(
        0deg,
        rgba(0, 0, 0, 0.03) 0px,
        rgba(0, 0, 0, 0.03) 1px,
        transparent 1px,
        transparent 2px
    );
    pointer-events: none;
    z-index: 9999;
}

/* Hide default streamlit chrome */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #020c02 0%, #0a1a0a 100%);
    border-right: 1px solid #00ff41;
    box-shadow: 4px 0 20px rgba(0, 255, 65, 0.1);
}
section[data-testid="stSidebar"] * {
    color: #00ff41 !important;
    font-family: 'Share Tech Mono', monospace !important;
}

/* General text */
.stMarkdown, p, span, label {
    color: #00ff41;
    font-family: 'Rajdhani', sans-serif;
}

/* Text area */
.stTextArea textarea {
    background-color: #0a1a0a !important;
    border: 1px solid #00ff41 !important;
    border-radius: 4px !important;
    color: #00ff41 !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 14px !important;
    box-shadow: 0 0 10px rgba(0, 255, 65, 0.2) !important;
}
.stTextArea textarea:focus {
    border-color: #00ff41 !important;
    box-shadow: 0 0 20px rgba(0, 255, 65, 0.4) !important;
}

/* Buttons */
.stButton > button {
    background: transparent !important;
    border: 1px solid #00ff41 !important;
    color: #00ff41 !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 13px !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
    border-radius: 2px !important;
    padding: 10px 20px !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    background: rgba(0, 255, 65, 0.1) !important;
    box-shadow: 0 0 20px rgba(0, 255, 65, 0.4) !important;
    transform: translateY(-1px) !important;
}

/* Metrics */
[data-testid="stMetric"] {
    background: #0a1a0a;
    border: 1px solid #00ff41;
    border-radius: 4px;
    padding: 15px;
    box-shadow: 0 0 15px rgba(0, 255, 65, 0.1);
}
[data-testid="stMetricLabel"] {
    color: #4dff4d !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 11px !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
}
[data-testid="stMetricValue"] {
    color: #00ff41 !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 26px !important;
}

/* Dataframe */
.stDataFrame {
    border: 1px solid #00ff41 !important;
}

/* Radio */
.stRadio label {
    color: #00ff41 !important;
    font-family: 'Share Tech Mono', monospace !important;
}

/* Divider */
hr {
    border-color: #00ff41 !important;
    opacity: 0.3 !important;
}

/* Info / warning boxes */
.stAlert {
    background-color: #0a1a0a !important;
    border: 1px solid #00ff41 !important;
    color: #00ff41 !important;
    font-family: 'Share Tech Mono', monospace !important;
}
</style>
""", unsafe_allow_html=True)


# ── Load model & vectorizer (cached) ─────────────────────────────────────────
@st.cache_resource
def load_model():
    model      = joblib.load("models/naive_bayes_model.pkl")
    vectorizer = joblib.load("models/tfidf_vectorizer.pkl")
    return model, vectorizer


# ── Text cleaning (must match training preprocessing exactly) ─────────────────
def clean_text(text):
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\d+', '', text)
    text = text.strip()
    stop_words = set(stopwords.words('english'))
    words = text.split()
    words = [w for w in words if w not in stop_words]
    return ' '.join(words)


# ── Prediction helper ─────────────────────────────────────────────────────────
def predict_message(message, model, vectorizer):
    cleaned     = clean_text(message)
    vectorized  = vectorizer.transform([cleaned])
    prediction  = model.predict(vectorized)[0]
    probability = model.predict_proba(vectorized)[0]
    confidence  = max(probability) * 100
    label = "SPAM" if prediction == 1 else "HAM"
    return label, confidence


# ── Chart style helper ────────────────────────────────────────────────────────
def set_chart_style():
    plt.rcParams.update({
        'figure.facecolor': '#0a1a0a',
        'axes.facecolor':   '#0a1a0a',
        'axes.edgecolor':   '#00ff41',
        'axes.labelcolor':  '#00ff41',
        'text.color':       '#00ff41',
        'xtick.color':      '#00ff41',
        'ytick.color':      '#00ff41',
        'grid.color':       '#1a5c1a',
        'grid.alpha':       0.3,
        'font.family':      'monospace',
    })


# ── Session state ─────────────────────────────────────────────────────────────
if 'history' not in st.session_state:
    st.session_state.history = []


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 20px 0;'>
    <pre style='color:#00ff41; font-size:10px; line-height:1.2;'>
 ██████╗ ███╗   ███╗███████╗
██╔════╝ ████╗ ████║██╔════╝
███████╗ ██╔████╔██║███████╗
╚════██║ ██║╚██╔╝██║╚════██║
███████║ ██║ ╚═╝ ██║███████║
╚══════╝ ╚═╝     ╚═╝╚══════╝
    </pre>
    <p style='color:#00ff41; font-family:Share Tech Mono; font-size:11px;
              letter-spacing:3px; margin:0;'>SCAM DETECTION v1.0</p>
    <p style='color:#1a5c1a; font-family:Share Tech Mono; font-size:9px;
              margin:4px 0 0 0;'>NAIVE BAYES CLASSIFIER</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)

    st.markdown(
        "<p style='color:#1a5c1a; font-family:Share Tech Mono; font-size:10px;"
        " letter-spacing:2px; margin:0 0 8px 0;'>// NAVIGATION</p>",
        unsafe_allow_html=True
    )

    page = st.radio("", [
        "⚡  THREAT SCANNER",
        "📊  SYSTEM STATS",
        "📋  SCAN HISTORY",
        "ℹ️   ABOUT"
    ], label_visibility="collapsed")

    st.markdown("<hr>", unsafe_allow_html=True)

    st.markdown("""
    <div style='text-align:center;'>
        <p style='color:#1a5c1a; font-family:Share Tech Mono; font-size:10px;
                  letter-spacing:2px; margin:0 0 10px 0;'>// SYSTEM STATUS</p>
        <p style='color:#00ff41; font-family:Share Tech Mono; font-size:12px; margin:4px 0;'>
            ● MODEL ONLINE</p>
        <p style='color:#00ff41; font-family:Share Tech Mono; font-size:12px; margin:4px 0;'>
            ● SCANNER READY</p>
        <p style='color:#00ff41; font-family:Share Tech Mono; font-size:10px; margin-top:16px;'>
            ACCURACY: 97.0%</p>
    </div>
    """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════
# PAGE 1 — THREAT SCANNER
# ════════════════════════════════════════════════════════════════════════════
if page == "⚡  THREAT SCANNER":
    model, vectorizer = load_model()

    st.markdown("""
    <div style='border-left: 3px solid #00ff41; padding-left: 20px; margin-bottom: 30px;'>
        <h1 style='font-family:Orbitron; color:#00ff41; font-size:32px; margin:0;
                   text-shadow: 0 0 20px rgba(0,255,65,0.5);'>
            THREAT SCANNER
        </h1>
        <p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:12px;
                  letter-spacing:3px; margin:5px 0 0 0;'>
            // SMS SCAM DETECTION SYSTEM — NAIVE BAYES ENGINE
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Sample message buttons
    st.markdown(
        "<p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:10px;"
        " letter-spacing:2px;'>// LOAD SAMPLE MESSAGES</p>",
        unsafe_allow_html=True
    )

    examples = {
        "SAMPLE THREAT 1": "Congratulations! You've won a £1000 prize. Call now to claim!",
        "SAMPLE THREAT 2": "FREE entry in 2 a weekly comp to win FA Cup final tkts! Text FA to 87121",
        "SAMPLE CLEAN MSG": "Hey, are we still meeting for lunch tomorrow?",
    }

    ex_col1, ex_col2, ex_col3 = st.columns(3)
    if ex_col1.button("⚠ SAMPLE THREAT 1", use_container_width=True):
        st.session_state['example_text'] = examples["SAMPLE THREAT 1"]
    if ex_col2.button("⚠ SAMPLE THREAT 2", use_container_width=True):
        st.session_state['example_text'] = examples["SAMPLE THREAT 2"]
    if ex_col3.button("✔ SAMPLE CLEAN MSG", use_container_width=True):
        st.session_state['example_text'] = examples["SAMPLE CLEAN MSG"]

    st.markdown(
        "<p style='font-family:Share Tech Mono; color:#4dff4d; font-size:12px;"
        " letter-spacing:2px; margin-top:20px;'>// INPUT MESSAGE FOR ANALYSIS</p>",
        unsafe_allow_html=True
    )

    default_text = st.session_state.get('example_text', '')
    message = st.text_area(
        "",
        value=default_text,
        height=150,
        placeholder="> PASTE OR TYPE SMS MESSAGE HERE...\n> SYSTEM WILL ANALYZE FOR THREAT INDICATORS",
        label_visibility="collapsed"
    )

    analyze_btn = st.button("⚡ ANALYZE THREAT", use_container_width=True)

    if analyze_btn:
        if not message.strip():
            st.warning("[ ERROR ] NO INPUT DETECTED — ENTER A MESSAGE TO SCAN.")
        else:
            with st.spinner("SCANNING FOR THREAT INDICATORS..."):
                label, confidence = predict_message(message, model, vectorizer)

            st.markdown("<hr>", unsafe_allow_html=True)

            if label == "SPAM":
                st.markdown(f"""
                <div style='
                    border: 1px solid #ff0033;
                    border-left: 5px solid #ff0033;
                    background: rgba(255,0,51,0.05);
                    border-radius: 4px;
                    padding: 25px 30px;
                    margin-top: 10px;
                    box-shadow: 0 0 30px rgba(255,0,51,0.2);
                '>
                    <p style='font-family:Share Tech Mono; color:#ff0033; font-size:10px;
                              letter-spacing:3px; margin:0;'>// THREAT ANALYSIS COMPLETE</p>
                    <h2 style='font-family:Orbitron; color:#ff0033; font-size:36px; margin:10px 0;
                               text-shadow: 0 0 20px rgba(255,0,51,0.8);'>
                        ⚠ SCAM DETECTED
                    </h2>
                    <p style='font-family:Share Tech Mono; color:#ff0033; font-size:14px; margin:0;'>
                        THREAT LEVEL: HIGH &nbsp;|&nbsp; CONFIDENCE: {confidence:.1f}%
                    </p>
                    <hr style='border-color:#ff0033; opacity:0.3; margin:15px 0;'>
                    <p style='font-family:Rajdhani; color:#ff6666; font-size:15px; margin:0;'>
                        ✗ This message has been flagged as a potential scam.<br>
                        Do NOT click any links or call any numbers in this message.
                    </p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style='
                    border: 1px solid #00ff41;
                    border-left: 5px solid #00ff41;
                    background: rgba(0,255,65,0.03);
                    border-radius: 4px;
                    padding: 25px 30px;
                    margin-top: 10px;
                    box-shadow: 0 0 30px rgba(0,255,65,0.1);
                '>
                    <p style='font-family:Share Tech Mono; color:#00ff41; font-size:10px;
                              letter-spacing:3px; margin:0;'>// THREAT ANALYSIS COMPLETE</p>
                    <h2 style='font-family:Orbitron; color:#00ff41; font-size:36px; margin:10px 0;
                               text-shadow: 0 0 20px rgba(0,255,65,0.5);'>
                        ✔ NO THREAT DETECTED
                    </h2>
                    <p style='font-family:Share Tech Mono; color:#00ff41; font-size:14px; margin:0;'>
                        STATUS: CLEAN &nbsp;|&nbsp; CONFIDENCE: {confidence:.1f}%
                    </p>
                    <hr style='border-color:#00ff41; opacity:0.3; margin:15px 0;'>
                    <p style='font-family:Rajdhani; color:#4dff4d; font-size:15px; margin:0;'>
                        ✓ This message appears to be legitimate.<br>
                        No threat indicators were detected by the classifier.
                    </p>
                </div>
                """, unsafe_allow_html=True)

            # Save to history
            st.session_state.history.append({
                "#":         len(st.session_state.history) + 1,
                "MESSAGE":   message[:50] + "..." if len(message) > 50 else message,
                "VERDICT":   "⚠ SCAM" if label == "SPAM" else "✔ CLEAN",
                "CONFIDENCE": f"{confidence:.1f}%",
                "TIME":      datetime.now().strftime("%H:%M:%S")
            })

    # Clear example after render
    if 'example_text' in st.session_state:
        del st.session_state['example_text']


# ════════════════════════════════════════════════════════════════════════════
# PAGE 2 — SYSTEM STATS
# ════════════════════════════════════════════════════════════════════════════
elif page == "📊  SYSTEM STATS":
    st.markdown("""
    <div style='border-left: 3px solid #00ff41; padding-left: 20px; margin-bottom: 30px;'>
        <h1 style='font-family:Orbitron; color:#00ff41; font-size:28px; margin:0;
                   text-shadow: 0 0 20px rgba(0,255,65,0.5);'>
            SYSTEM STATS
        </h1>
        <p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:12px;
                  letter-spacing:3px; margin:5px 0 0 0;'>
            // MODEL PERFORMANCE METRICS & DIAGNOSTICS
        </p>
    </div>
    """, unsafe_allow_html=True)

    metrics = {
        "accuracy":       0.97,
        "ham_precision":  0.96,
        "ham_recall":     1.00,
        "ham_f1":         0.98,
        "spam_precision": 0.99,
        "spam_recall":    0.76,
        "spam_f1":        0.86,
        "confusion_matrix": [[966, 0], [36, 113]]
    }

    # Top metrics row
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("ACCURACY",      f"{metrics['accuracy']*100:.1f}%")
    c2.metric("HAM F1",        f"{metrics['ham_f1']*100:.1f}%")
    c3.metric("SPAM F1",       f"{metrics['spam_f1']*100:.1f}%")
    c4.metric("SPAM RECALL",   f"{metrics['spam_recall']*100:.1f}%")

    st.markdown("<hr>", unsafe_allow_html=True)
    set_chart_style()

    row_col1, row_col2 = st.columns(2)

    # ── Dataset distribution pie chart ────────────────────────────────────────
    with row_col1:
        st.markdown(
            "<p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:10px;"
            " letter-spacing:2px;'>// DATASET CLASS DISTRIBUTION</p>",
            unsafe_allow_html=True
        )
        fig1, ax1 = plt.subplots(figsize=(5, 4))
        fig1.patch.set_facecolor('#0a1a0a')
        ax1.set_facecolor('#0a1a0a')
        pie_labels  = ['HAM (Legitimate)', 'SPAM']
        pie_sizes   = [4825, 747]
        pie_colors  = ['#00ff41', '#ff0033']
        wedges, texts, autotexts = ax1.pie(
            pie_sizes, labels=pie_labels, colors=pie_colors,
            autopct='%1.1f%%', startangle=140, explode=(0, 0.05),
            textprops={'color': '#00ff41', 'fontsize': 10, 'family': 'monospace'}
        )
        for at in autotexts:
            at.set_color('#00ff41')
            at.set_fontweight('bold')
        ax1.set_title('5,572 TOTAL MESSAGES', color='#00ff41',
                      fontfamily='monospace', fontsize=11, pad=12)
        fig1.tight_layout()
        st.pyplot(fig1)
        plt.close(fig1)

    # ── Confusion matrix ──────────────────────────────────────────────────────
    with row_col2:
        st.markdown(
            "<p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:10px;"
            " letter-spacing:2px;'>// CONFUSION MATRIX</p>",
            unsafe_allow_html=True
        )
        cm = np.array(metrics['confusion_matrix'])
        fig2, ax2 = plt.subplots(figsize=(5, 4))
        fig2.patch.set_facecolor('#0a1a0a')
        ax2.set_facecolor('#0a1a0a')
        sns.heatmap(
            cm, annot=True, fmt='d',
            cmap=sns.color_palette(["#020c02", "#00ff41"], as_cmap=True),
            linewidths=1, linecolor='#00ff41',
            xticklabels=['HAM', 'SPAM'],
            yticklabels=['HAM', 'SPAM'],
            ax=ax2,
            annot_kws={"size": 16, "color": "#00ff41", "family": "monospace"}
        )
        ax2.set_title('CONFUSION MATRIX', color='#00ff41',
                      fontfamily='monospace', fontsize=11, pad=12)
        ax2.set_xlabel('PREDICTED', color='#00ff41', fontfamily='monospace')
        ax2.set_ylabel('ACTUAL',    color='#00ff41', fontfamily='monospace')
        ax2.tick_params(colors='#00ff41')
        fig2.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)

    st.markdown("<hr>", unsafe_allow_html=True)

    # ── Precision / Recall / F1 bar chart ────────────────────────────────────
    st.markdown(
        "<p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:10px;"
        " letter-spacing:2px;'>// PRECISION / RECALL / F1-SCORE BY CLASS</p>",
        unsafe_allow_html=True
    )
    categories = ['HAM\nPrecision', 'HAM\nRecall', 'HAM\nF1',
                  'SPAM\nPrecision', 'SPAM\nRecall', 'SPAM\nF1']
    values = [
        metrics['ham_precision'],  metrics['ham_recall'],  metrics['ham_f1'],
        metrics['spam_precision'], metrics['spam_recall'], metrics['spam_f1']
    ]
    bar_colors = ['#00ff41', '#00ff41', '#00ff41', '#ff0033', '#ff0033', '#ff0033']

    fig3, ax3 = plt.subplots(figsize=(9, 4))
    fig3.patch.set_facecolor('#0a1a0a')
    ax3.set_facecolor('#0a1a0a')
    bars = ax3.bar(categories, values, color=bar_colors, alpha=0.75,
                   edgecolor='#00ff41', linewidth=0.5)
    ax3.set_ylim(0, 1.15)
    ax3.axhline(y=1.0, color='#1a5c1a', linestyle='--', alpha=0.5)
    ax3.set_title('PRECISION / RECALL / F1-SCORE', color='#00ff41',
                  fontfamily='monospace', fontsize=11, pad=12)
    ax3.tick_params(colors='#00ff41')
    ax3.spines['bottom'].set_color('#00ff41')
    ax3.spines['left'].set_color('#00ff41')
    ax3.spines['top'].set_visible(False)
    ax3.spines['right'].set_visible(False)
    for bar, val in zip(bars, values):
        ax3.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.02,
                 f'{val:.2f}', ha='center', va='bottom',
                 color='#00ff41', fontfamily='monospace', fontsize=10)
    fig3.tight_layout()
    st.pyplot(fig3)
    plt.close(fig3)


# ════════════════════════════════════════════════════════════════════════════
# PAGE 3 — SCAN HISTORY
# ════════════════════════════════════════════════════════════════════════════
elif page == "📋  SCAN HISTORY":
    st.markdown("""
    <div style='border-left: 3px solid #00ff41; padding-left: 20px; margin-bottom: 30px;'>
        <h1 style='font-family:Orbitron; color:#00ff41; font-size:28px; margin:0;
                   text-shadow: 0 0 10px rgba(0,255,65,0.3);'>
            SCAN HISTORY
        </h1>
        <p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:12px;
                  letter-spacing:3px; margin:5px 0 0 0;'>
            // SESSION LOG — ALL ANALYZED MESSAGES
        </p>
    </div>
    """, unsafe_allow_html=True)

    history = st.session_state.history

    if not history:
        st.markdown("""
        <div style='border: 1px solid #1a5c1a; border-left: 3px solid #00ff41;
                    background: #0a1a0a; border-radius: 2px; padding: 20px; text-align:center;'>
            <p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:12px; margin:0;'>
                [ NO SCAN RECORDS FOUND ]<br>
                Navigate to THREAT SCANNER to analyze a message.
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        total  = len(history)
        n_spam = sum(1 for h in history if '⚠' in h['VERDICT'])
        n_ham  = total - n_spam

        c1, c2, c3 = st.columns(3)
        c1.metric("TOTAL SCANNED", total)
        c2.metric("THREATS FOUND", n_spam)
        c3.metric("CLEAN",         n_ham)

        st.markdown("<hr>", unsafe_allow_html=True)

        df = pd.DataFrame(history)

        def color_rows(row):
            if '⚠' in row['VERDICT']:
                return ['background-color: rgba(255,0,51,0.1); color: #ff0033'] * len(row)
            return ['background-color: rgba(0,255,65,0.05); color: #00ff41'] * len(row)

        styled = df.style.apply(color_rows, axis=1)
        st.dataframe(styled, use_container_width=True, hide_index=True)

        st.markdown("<hr>", unsafe_allow_html=True)
        if st.button("⌫ CLEAR LOG", type="secondary"):
            st.session_state.history = []
            st.rerun()


# ════════════════════════════════════════════════════════════════════════════
# PAGE 4 — ABOUT
# ════════════════════════════════════════════════════════════════════════════
elif page == "ℹ️   ABOUT":
    st.markdown("""
    <div style='border-left: 3px solid #00ff41; padding-left: 20px; margin-bottom: 30px;'>
        <h1 style='font-family:Orbitron; color:#00ff41; font-size:28px; margin:0;
                   text-shadow: 0 0 10px rgba(0,255,65,0.3);'>
            ABOUT THIS SYSTEM
        </h1>
        <p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:12px;
                  letter-spacing:3px; margin:5px 0 0 0;'>
            // PROJECT INFORMATION & DOCUMENTATION
        </p>
    </div>
    """, unsafe_allow_html=True)

    def info_box(title, content):
        st.markdown(f"""
        <div style='border: 1px solid #1a5c1a; border-left: 3px solid #00ff41;
                    background: #0a1a0a; border-radius: 2px;
                    padding: 20px; margin: 15px 0;'>
            <p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:10px;
                      letter-spacing:2px; margin:0 0 12px 0;'>// {title}</p>
            <div style='font-family:Rajdhani; color:#4dff4d; font-size:15px; line-height:1.8;'>
                {content}
            </div>
        </div>
        """, unsafe_allow_html=True)

    info_box("PROJECT OVERVIEW", """
        <b>SMS Scam Detection Using Naive Bayes</b><br>
        A Final Year University Project demonstrating how machine learning can automatically
        detect SMS scam messages with 97% accuracy using the Multinomial Naive Bayes algorithm.
    """)

    info_box("HOW NAIVE BAYES WORKS", """
        Naive Bayes is a probabilistic classifier based on <b>Bayes' Theorem</b>.
        It calculates the probability that a message is spam or ham given the words it contains.<br><br>
        The "naive" assumption is that each word is <b>independent</b> of all others.
        Despite this simplification, it performs remarkably well on text classification.<br><br>
        <b>Formula:</b><br>
        P(Spam | words) ∝ P(Spam) × P(word₁ | Spam) × P(word₂ | Spam) × ...
    """)

    info_box("DATASET", """
        <b>Name:</b> SMS Spam Collection Dataset<br>
        <b>Source:</b> UCI Machine Learning Repository<br>
        <b>Total Messages:</b> 5,572<br>
        <b>Legitimate (Ham):</b> 4,825 &nbsp;(86.6%)<br>
        <b>Spam:</b> 747 &nbsp;(13.4%)
    """)

    info_box("TECHNOLOGIES USED", """
        <b>Python 3</b> — Programming language<br>
        <b>scikit-learn</b> — Naive Bayes model & TF-IDF vectorizer<br>
        <b>NLTK</b> — Text preprocessing & stopword removal<br>
        <b>pandas / numpy</b> — Data handling<br>
        <b>matplotlib / seaborn</b> — Visualisations<br>
        <b>Streamlit</b> — Web application framework<br>
        <b>joblib</b> — Model serialisation
    """)

    info_box("MODEL PERFORMANCE", """
        <b>Accuracy:</b> 97.0%<br>
        <b>Ham Precision:</b> 96% &nbsp;|&nbsp; <b>Ham Recall:</b> 100% &nbsp;|&nbsp; <b>Ham F1:</b> 98%<br>
        <b>Spam Precision:</b> 99% &nbsp;|&nbsp; <b>Spam Recall:</b> 76% &nbsp;|&nbsp; <b>Spam F1:</b> 86%
    """)

    info_box("SCOPE", """
        This system focuses on <b>SMS-based communication</b>.
        The model was trained on SMS messages and is best suited for short text messages
        typical of the SMS format. It is not designed for email or social media content.
    """)
