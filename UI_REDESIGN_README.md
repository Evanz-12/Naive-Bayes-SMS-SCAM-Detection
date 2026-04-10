# 🎨 UI REDESIGN BRIEF: SMS Scam Detector
> READ THIS FULLY before touching any code.
> This is a complete UI overhaul of app.py.
> Do NOT change any logic, model loading, or prediction code.
> ONLY change the visual design and layout.

---

## 🎯 Design Direction: Tech / Cybersecurity

Think: terminal hacker aesthetic meets modern security dashboard.
Inspired by: cybersecurity tools, Matrix, Kali Linux, threat detection software.

**One word: MENACING. This app should feel like a serious security tool.**

---

## 🎨 Color Palette

```python
colors = {
    "background":     "#020c02",   # Near black with green tint
    "surface":        "#0a1a0a",   # Dark green-black cards
    "surface_light":  "#0f2b0f",   # Slightly lighter cards
    "border":         "#00ff41",   # Matrix green border
    "primary":        "#00ff41",   # Matrix green (main accent)
    "primary_dim":    "#00cc33",   # Dimmer green
    "danger":         "#ff0033",   # Bright red for spam
    "danger_dim":     "#cc0022",   # Dimmer red
    "safe":           "#00ff41",   # Green for ham
    "text_primary":   "#00ff41",   # Green text
    "text_secondary": "#4dff4d",   # Lighter green text
    "text_muted":     "#1a5c1a",   # Muted green
    "warning":        "#ffcc00",   # Yellow for warnings
}
```

---

## 💅 Global CSS Styling

Inject this at the top of app.py using `st.markdown()`:

```css
/* Import fonts */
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

/* Scanline effect overlay */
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

/* Hide default streamlit elements */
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

/* All text */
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
    font-size: 14px !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
    border-radius: 2px !important;
    padding: 10px 30px !important;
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
    font-size: 28px !important;
}

/* Dataframe */
.stDataFrame {
    border: 1px solid #00ff41 !important;
}

/* Radio buttons */
.stRadio label {
    color: #00ff41 !important;
    font-family: 'Share Tech Mono', monospace !important;
}

/* Divider */
hr {
    border-color: #00ff41 !important;
    opacity: 0.3 !important;
}
```

---

## 🖥️ Sidebar Design

```python
# Sidebar content
with st.sidebar:
    # ASCII Logo
    st.markdown("""
    <div style='text-align:center; padding: 20px 0;'>
    <pre style='color:#00ff41; font-size:10px; line-height:1.2;'>
 ███████╗███╗   ███╗███████╗
 ██╔════╝████╗ ████║██╔════╝
 ███████╗██╔████╔██║███████╗
 ╚════██║██║╚██╔╝██║╚════██║
 ███████║██║ ╚═╝ ██║███████║
 ╚══════╝╚═╝     ╚═╝╚══════╝
    </pre>
    <p style='color:#00ff41; font-family:Share Tech Mono; font-size:11px; letter-spacing:3px;'>SCAM DETECTION v1.0</p>
    <p style='color:#1a5c1a; font-family:Share Tech Mono; font-size:9px;'>NAIVE BAYES CLASSIFIER</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)

    # Navigation
    st.markdown("<p style='color:#1a5c1a; font-family:Share Tech Mono; font-size:10px; letter-spacing:2px;'>// NAVIGATION</p>", unsafe_allow_html=True)

    page = st.radio("", [
        "🔍  THREAT SCANNER",
        "📊  SYSTEM STATS",
        "📋  SCAN HISTORY",
        "ℹ️   ABOUT"
    ], label_visibility="collapsed")

    st.markdown("<hr>", unsafe_allow_html=True)

    # Status indicator
    st.markdown("""
    <div style='text-align:center;'>
        <p style='color:#1a5c1a; font-family:Share Tech Mono; font-size:10px; letter-spacing:2px;'>// SYSTEM STATUS</p>
        <p style='color:#00ff41; font-family:Share Tech Mono; font-size:12px;'>● MODEL ONLINE</p>
        <p style='color:#00ff41; font-family:Share Tech Mono; font-size:12px;'>● SCANNER READY</p>
        <p style='color:#00ff41; font-family:Share Tech Mono; font-size:10px; margin-top:20px;'>ACCURACY: 97.0%</p>
    </div>
    """, unsafe_allow_html=True)
```

---

## 🏠 Page 1: THREAT SCANNER (Home)

### Header:
```python
st.markdown("""
<div style='border-left: 3px solid #00ff41; padding-left: 20px; margin-bottom: 30px;'>
    <h1 style='font-family: Orbitron; color: #00ff41; font-size: 32px; margin:0;
               text-shadow: 0 0 20px rgba(0,255,65,0.5);'>
        THREAT SCANNER
    </h1>
    <p style='font-family: Share Tech Mono; color: #1a5c1a; font-size: 12px;
              letter-spacing: 3px; margin:5px 0 0 0;'>
        // SMS SCAM DETECTION SYSTEM — NAIVE BAYES ENGINE
    </p>
</div>
""", unsafe_allow_html=True)
```

### Input Section:
```python
st.markdown("<p style='font-family:Share Tech Mono; color:#4dff4d; font-size:12px; letter-spacing:2px;'>// INPUT MESSAGE FOR ANALYSIS</p>", unsafe_allow_html=True)

message = st.text_area(
    "",
    placeholder="> PASTE OR TYPE SMS MESSAGE HERE...\n> SYSTEM WILL ANALYZE FOR THREAT INDICATORS",
    height=150,
    label_visibility="collapsed"
)

col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    analyze_btn = st.button("⚡ ANALYZE THREAT", use_container_width=True)
```

### Example Messages:
```python
st.markdown("<p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:10px; letter-spacing:2px; margin-top:20px;'>// LOAD SAMPLE MESSAGES</p>", unsafe_allow_html=True)

ex_col1, ex_col2, ex_col3 = st.columns(3)
with ex_col1:
    if st.button("🚨 SAMPLE THREAT 1", use_container_width=True):
        # set session state to load example
        pass
with ex_col2:
    if st.button("🚨 SAMPLE THREAT 2", use_container_width=True):
        pass
with ex_col3:
    if st.button("✅ SAMPLE CLEAN MSG", use_container_width=True):
        pass
```

### Result Card — SCAM:
```python
# If prediction is SPAM:
st.markdown(f"""
<div style='
    border: 1px solid #ff0033;
    border-left: 5px solid #ff0033;
    background: rgba(255,0,51,0.05);
    border-radius: 4px;
    padding: 25px 30px;
    margin-top: 20px;
    box-shadow: 0 0 30px rgba(255,0,51,0.2);
'>
    <p style='font-family:Share Tech Mono; color:#ff0033; font-size:10px;
              letter-spacing:3px; margin:0;'>// THREAT ANALYSIS COMPLETE</p>
    <h2 style='font-family:Orbitron; color:#ff0033; font-size:36px; margin:10px 0;
               text-shadow: 0 0 20px rgba(255,0,51,0.8);'>
        ⚠ SCAM DETECTED
    </h2>
    <p style='font-family:Share Tech Mono; color:#ff0033; font-size:14px;'>
        THREAT LEVEL: HIGH &nbsp;|&nbsp; CONFIDENCE: {confidence:.1f}%
    </p>
    <hr style='border-color:#ff0033; opacity:0.3;'>
    <p style='font-family:Rajdhani; color:#ff6666; font-size:14px;'>
        ⛔ This message has been flagged as a potential scam.<br>
        Do NOT click any links or call any numbers in this message.
    </p>
</div>
""", unsafe_allow_html=True)
```

### Result Card — HAM:
```python
# If prediction is HAM:
st.markdown(f"""
<div style='
    border: 1px solid #00ff41;
    border-left: 5px solid #00ff41;
    background: rgba(0,255,65,0.03);
    border-radius: 4px;
    padding: 25px 30px;
    margin-top: 20px;
    box-shadow: 0 0 30px rgba(0,255,65,0.1);
'>
    <p style='font-family:Share Tech Mono; color:#00ff41; font-size:10px;
              letter-spacing:3px; margin:0;'>// THREAT ANALYSIS COMPLETE</p>
    <h2 style='font-family:Orbitron; color:#00ff41; font-size:36px; margin:10px 0;
               text-shadow: 0 0 20px rgba(0,255,65,0.5);'>
        ✓ NO THREAT DETECTED
    </h2>
    <p style='font-family:Share Tech Mono; color:#00ff41; font-size:14px;'>
        STATUS: CLEAN &nbsp;|&nbsp; CONFIDENCE: {confidence:.1f}%
    </p>
    <hr style='border-color:#00ff41; opacity:0.3;'>
    <p style='font-family:Rajdhani; color:#4dff4d; font-size:14px;'>
        ✅ This message appears to be legitimate.<br>
        No threat indicators were detected by the classifier.
    </p>
</div>
""", unsafe_allow_html=True)
```

---

## 📊 Page 2: SYSTEM STATS (Dashboard)

### Chart Styling:
All matplotlib/seaborn charts must use this style:

```python
def set_chart_style():
    plt.rcParams.update({
        'figure.facecolor': '#0a1a0a',
        'axes.facecolor': '#0a1a0a',
        'axes.edgecolor': '#00ff41',
        'axes.labelcolor': '#00ff41',
        'text.color': '#00ff41',
        'xtick.color': '#00ff41',
        'ytick.color': '#00ff41',
        'grid.color': '#1a5c1a',
        'grid.alpha': 0.3,
        'font.family': 'monospace',
    })
```

### Confusion Matrix:
```python
fig, ax = plt.subplots(figsize=(6, 5))
fig.patch.set_facecolor('#0a1a0a')
ax.set_facecolor('#0a1a0a')

cm = np.array([[966, 0], [36, 113]])
sns.heatmap(
    cm, annot=True, fmt='d',
    cmap=sns.color_palette(["#020c02", "#00ff41"], as_cmap=True),
    linewidths=1, linecolor='#00ff41',
    xticklabels=['HAM', 'SPAM'],
    yticklabels=['HAM', 'SPAM'],
    ax=ax,
    annot_kws={"size": 16, "color": "#00ff41", "family": "monospace"}
)
ax.set_title('CONFUSION MATRIX', color='#00ff41',
             fontfamily='monospace', fontsize=12, letterSpacing=3, pad=15)
ax.set_xlabel('PREDICTED', color='#00ff41', fontfamily='monospace')
ax.set_ylabel('ACTUAL', color='#00ff41', fontfamily='monospace')
```

### Bar Chart (Precision/Recall/F1):
```python
fig, ax = plt.subplots(figsize=(8, 4))
fig.patch.set_facecolor('#0a1a0a')
ax.set_facecolor('#0a1a0a')

categories = ['HAM\nPrecision', 'HAM\nRecall', 'HAM\nF1',
              'SPAM\nPrecision', 'SPAM\nRecall', 'SPAM\nF1']
values = [0.96, 1.00, 0.98, 0.99, 0.76, 0.86]
colors = ['#00ff41', '#00ff41', '#00ff41', '#ff0033', '#ff0033', '#ff0033']

bars = ax.bar(categories, values, color=colors, alpha=0.7,
              edgecolor='#00ff41', linewidth=0.5)
ax.set_ylim(0, 1.1)
ax.axhline(y=1.0, color='#1a5c1a', linestyle='--', alpha=0.5)
ax.set_title('PRECISION / RECALL / F1-SCORE', color='#00ff41',
             fontfamily='monospace', fontsize=11, pad=15)

# Add value labels on bars
for bar, val in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
            f'{val:.2f}', ha='center', va='bottom',
            color='#00ff41', fontfamily='monospace', fontsize=10)
```

---

## 📋 Page 3: SCAN HISTORY

```python
st.markdown("""
<h2 style='font-family:Orbitron; color:#00ff41; font-size:24px;
           text-shadow: 0 0 10px rgba(0,255,65,0.3);'>
    SCAN HISTORY
</h2>
<p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:10px; letter-spacing:3px;'>
    // SESSION LOG — ALL ANALYZED MESSAGES
</p>
""", unsafe_allow_html=True)

# Color code the dataframe
def color_rows(row):
    if row['VERDICT'] == '🚨 SCAM':
        return ['background-color: rgba(255,0,51,0.1); color: #ff0033'] * len(row)
    else:
        return ['background-color: rgba(0,255,65,0.05); color: #00ff41'] * len(row)
```

---

## ℹ️ Page 4: ABOUT

```python
st.markdown("""
<h2 style='font-family:Orbitron; color:#00ff41; font-size:24px;'>ABOUT THIS SYSTEM</h2>
<p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:10px; letter-spacing:3px;'>
    // PROJECT INFORMATION & DOCUMENTATION
</p>
""", unsafe_allow_html=True)
```

Use bordered info boxes like this for each section:
```python
def info_box(title, content):
    st.markdown(f"""
    <div style='border: 1px solid #1a5c1a; border-left: 3px solid #00ff41;
                background: #0a1a0a; border-radius: 2px;
                padding: 20px; margin: 15px 0;'>
        <p style='font-family:Share Tech Mono; color:#1a5c1a; font-size:10px;
                  letter-spacing:2px; margin:0 0 10px 0;'>// {title}</p>
        <div style='font-family:Rajdhani; color:#4dff4d; font-size:15px;'>
            {content}
        </div>
    </div>
    """, unsafe_allow_html=True)
```

---

## ⚠️ CRITICAL RULES

1. **DO NOT change** any model loading code
2. **DO NOT change** the `clean_text()` function
3. **DO NOT change** the prediction logic
4. **ONLY change** CSS, HTML markdown, layout, and chart styling
5. Keep all 4 pages fully functional
6. Keep session state history working
7. The app must still run with `streamlit run app.py`
8. Test after every page — do not build all 4 then test

---

## ▶️ How to Apply This

1. Open `app.py` in the editor
2. Read it fully first to understand current structure
3. Apply the CSS at the top
4. Rebuild each page's visual layout one at a time
5. Keep all logic intact
6. Run with:

```powershell
python -m streamlit run app.py
```

---

## 💬 Prompt to Start

> "Read UI_REDESIGN_README.md fully.
> Now redesign app.py with the cybersecurity hacker aesthetic.
> Start with the global CSS and sidebar, then do each page one by one.
> Do NOT change any prediction or model logic."
