# 🎨 FRONTEND UI REDESIGN — GLASSMORPHISM
> READ THIS FULLY before touching any code.
> This is a COMPLETE visual overhaul of all frontend HTML files.
> DO NOT change any JavaScript API calls or logic.
> ONLY redesign the HTML structure and CSS styling.

---

## 🎯 Design Direction: Modern Glassmorphism

Think: clean, airy, professional web app.
Inspired by: Linear.app, Stripe Dashboard, Apple design language.

**One word: ELEGANT. This should feel like a premium SaaS product.**

---

## 🎨 Color Palette

```css
:root {
    /* Backgrounds */
    --bg-primary: #f0f4ff;          /* Soft white-blue page background */
    --bg-secondary: #e8eeff;        /* Slightly deeper background */

    /* Glass cards */
    --glass-bg: rgba(255, 255, 255, 0.6);
    --glass-bg-strong: rgba(255, 255, 255, 0.8);
    --glass-border: rgba(255, 255, 255, 0.8);
    --glass-shadow: 0 8px 32px rgba(99, 102, 241, 0.12);

    /* Accent colors */
    --primary: #6366f1;             /* Indigo */
    --primary-light: #818cf8;       /* Light indigo */
    --primary-dark: #4f46e5;        /* Dark indigo */

    /* Status colors */
    --danger: #ef4444;              /* Red for spam */
    --danger-light: #fef2f2;        /* Light red background */
    --danger-border: rgba(239, 68, 68, 0.2);
    --success: #10b981;             /* Green for ham */
    --success-light: #f0fdf4;       /* Light green background */
    --success-border: rgba(16, 185, 129, 0.2);

    /* Text */
    --text-primary: #1e1b4b;        /* Deep navy */
    --text-secondary: #6366f1;      /* Indigo */
    --text-muted: #94a3b8;          /* Slate */

    /* Gradient orbs (background decoration) */
    --orb-1: rgba(99, 102, 241, 0.15);
    --orb-2: rgba(168, 85, 247, 0.1);
    --orb-3: rgba(59, 130, 246, 0.1);
}
```

---

## 💅 Global CSS (inject in ALL pages)

```css
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Sora:wght@400;600;700;800&display=swap');

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Inter', sans-serif;
    background: #f0f4ff;
    min-height: 100vh;
    color: #1e1b4b;
    position: relative;
    overflow-x: hidden;
}

/* Gradient background orbs */
body::before {
    content: '';
    position: fixed;
    top: -20%;
    left: -10%;
    width: 600px;
    height: 600px;
    background: radial-gradient(circle, rgba(99,102,241,0.15) 0%, transparent 70%);
    border-radius: 50%;
    pointer-events: none;
    z-index: 0;
}

body::after {
    content: '';
    position: fixed;
    bottom: -20%;
    right: -10%;
    width: 500px;
    height: 500px;
    background: radial-gradient(circle, rgba(168,85,247,0.1) 0%, transparent 70%);
    border-radius: 50%;
    pointer-events: none;
    z-index: 0;
}

/* Glass card component */
.glass {
    background: rgba(255, 255, 255, 0.6);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.8);
    border-radius: 20px;
    box-shadow: 0 8px 32px rgba(99, 102, 241, 0.12);
}

.glass-strong {
    background: rgba(255, 255, 255, 0.85);
    backdrop-filter: blur(30px);
    -webkit-backdrop-filter: blur(30px);
    border: 1px solid rgba(255, 255, 255, 0.9);
    border-radius: 20px;
    box-shadow: 0 8px 40px rgba(99, 102, 241, 0.15);
}

/* Page wrapper */
.page-wrapper {
    position: relative;
    z-index: 1;
    min-height: 100vh;
}

/* Animations */
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes pulse-soft {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.6; }
}

.fade-in-up { animation: fadeInUp 0.5s ease forwards; }
.pulse-soft { animation: pulse-soft 2s infinite; }
```

---

## 🔝 Shared Navigation Bar

Use this navbar on ALL 4 pages:

```html
<nav class="glass-strong sticky top-0 z-50 mx-4 mt-4 px-6 py-4 flex items-center justify-between"
     style="border-radius: 16px; margin-bottom: 0;">

    <!-- Logo -->
    <div class="flex items-center gap-3">
        <div style="width:36px; height:36px; background: linear-gradient(135deg, #6366f1, #8b5cf6);
                    border-radius: 10px; display:flex; align-items:center; justify-content:center;">
            <span style="font-size:18px;">🛡️</span>
        </div>
        <div>
            <p style="font-family:'Sora',sans-serif; font-weight:700; font-size:16px;
                      color:#1e1b4b; line-height:1;">SMS Guard</p>
            <p style="font-size:10px; color:#94a3b8; letter-spacing:1px;">SCAM DETECTION</p>
        </div>
    </div>

    <!-- Nav Links -->
    <div style="display:flex; gap:8px;">
        <a href="index.html" class="nav-link">🔍 Scanner</a>
        <a href="dashboard.html" class="nav-link">📊 Dashboard</a>
        <a href="history.html" class="nav-link">📋 History</a>
        <a href="about.html" class="nav-link">ℹ️ About</a>
    </div>

    <!-- Status badge -->
    <div style="display:flex; align-items:center; gap:8px;
                background:rgba(16,185,129,0.1); border:1px solid rgba(16,185,129,0.2);
                border-radius:20px; padding:6px 14px;">
        <span style="width:8px; height:8px; background:#10b981; border-radius:50%;
                     display:inline-block;" class="pulse-soft"></span>
        <span style="font-size:12px; font-weight:500; color:#10b981;">System Online</span>
    </div>
</nav>

<style>
.nav-link {
    padding: 8px 16px;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 500;
    color: #64748b;
    text-decoration: none;
    transition: all 0.2s ease;
}
.nav-link:hover {
    background: rgba(99, 102, 241, 0.08);
    color: #6366f1;
}
.nav-link.active {
    background: rgba(99, 102, 241, 0.1);
    color: #6366f1;
}
</style>
```

---

## 🏠 Page 1: `index.html` — THREAT SCANNER

### Layout:
```html
<body>
<div class="page-wrapper">

    <!-- Navbar (shared) -->

    <!-- Main content -->
    <main style="max-width:800px; margin:0 auto; padding:40px 20px;">

        <!-- Page Header -->
        <div style="text-align:center; margin-bottom:48px;" class="fade-in-up">
            <span style="background:rgba(99,102,241,0.1); color:#6366f1; font-size:12px;
                         font-weight:600; letter-spacing:2px; padding:6px 16px;
                         border-radius:20px; text-transform:uppercase;">
                AI-Powered Detection
            </span>
            <h1 style="font-family:'Sora',sans-serif; font-size:42px; font-weight:800;
                       color:#1e1b4b; margin:16px 0 12px; line-height:1.2;">
                SMS Threat Scanner
            </h1>
            <p style="color:#64748b; font-size:16px; max-width:480px; margin:0 auto;">
                Paste any SMS message below and our Naive Bayes AI will instantly
                detect if it's a scam or legitimate.
            </p>
        </div>

        <!-- Input Card -->
        <div class="glass fade-in-up" style="padding:32px; margin-bottom:24px;">
            <label style="font-size:13px; font-weight:600; color:#64748b;
                          letter-spacing:1px; text-transform:uppercase; display:block;
                          margin-bottom:12px;">
                Message to Analyze
            </label>
            <textarea id="messageInput"
                placeholder="Paste or type your SMS message here..."
                style="width:100%; min-height:140px; padding:16px;
                       background:rgba(248,250,252,0.8); border:1.5px solid #e2e8f0;
                       border-radius:12px; font-size:15px; color:#1e1b4b;
                       font-family:'Inter',sans-serif; resize:vertical;
                       outline:none; transition:border-color 0.2s;"
                onfocus="this.style.borderColor='#6366f1'"
                onblur="this.style.borderColor='#e2e8f0'">
            </textarea>

            <!-- Action buttons -->
            <div style="display:flex; gap:12px; margin-top:16px; flex-wrap:wrap;">
                <button onclick="analyzeMessage()" id="analyzeBtn"
                    style="flex:1; padding:14px 28px; background:linear-gradient(135deg,#6366f1,#8b5cf6);
                           color:white; border:none; border-radius:12px; font-size:15px;
                           font-weight:600; cursor:pointer; transition:all 0.2s;
                           box-shadow:0 4px 15px rgba(99,102,241,0.35);">
                    ⚡ Analyze Message
                </button>
                <button onclick="clearInput()"
                    style="padding:14px 20px; background:rgba(241,245,249,0.8);
                           color:#64748b; border:1.5px solid #e2e8f0; border-radius:12px;
                           font-size:15px; font-weight:500; cursor:pointer;">
                    Clear
                </button>
            </div>
        </div>

        <!-- Sample Messages -->
        <div style="margin-bottom:32px;">
            <p style="font-size:12px; font-weight:600; color:#94a3b8;
                      letter-spacing:1px; text-transform:uppercase; margin-bottom:12px;">
                Try a sample message
            </p>
            <div style="display:flex; gap:10px; flex-wrap:wrap;">
                <button onclick="loadSample('spam1')" class="sample-btn">🚨 Spam Example 1</button>
                <button onclick="loadSample('spam2')" class="sample-btn">🚨 Spam Example 2</button>
                <button onclick="loadSample('ham1')" class="sample-btn">✅ Legitimate SMS</button>
            </div>
        </div>

        <!-- Result Card (hidden by default) -->
        <div id="resultCard" style="display:none;"></div>

    </main>
</div>
</body>

<style>
.sample-btn {
    padding: 8px 16px;
    background: rgba(255,255,255,0.7);
    border: 1.5px solid #e2e8f0;
    border-radius: 20px;
    font-size: 13px;
    color: #64748b;
    cursor: pointer;
    font-family: 'Inter', sans-serif;
    transition: all 0.2s;
}
.sample-btn:hover {
    border-color: #6366f1;
    color: #6366f1;
    background: rgba(99,102,241,0.05);
}
</style>
```

### Result Cards:

**SPAM result:**
```javascript
resultCard.innerHTML = `
<div class="glass fade-in-up" style="padding:32px; border-left:4px solid #ef4444;
     background:rgba(254,242,242,0.6);">
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:16px;">
        <div style="width:48px; height:48px; background:#ef4444; border-radius:12px;
                    display:flex; align-items:center; justify-content:center; font-size:24px;">
            ⚠️
        </div>
        <div>
            <p style="font-size:11px; font-weight:600; color:#ef4444;
                      letter-spacing:2px; text-transform:uppercase;">Threat Detected</p>
            <h2 style="font-family:'Sora',sans-serif; font-size:28px; font-weight:800;
                       color:#ef4444;">SCAM MESSAGE</h2>
        </div>
    </div>

    <!-- Confidence bar -->
    <div style="margin:20px 0;">
        <div style="display:flex; justify-content:space-between; margin-bottom:6px;">
            <span style="font-size:13px; color:#64748b; font-weight:500;">Confidence</span>
            <span style="font-size:13px; font-weight:700; color:#ef4444;">${confidence}%</span>
        </div>
        <div style="height:6px; background:#fecaca; border-radius:3px;">
            <div style="height:6px; width:${confidence}%; background:#ef4444;
                        border-radius:3px; transition:width 0.8s ease;"></div>
        </div>
    </div>

    <!-- Warning message -->
    <div style="background:rgba(239,68,68,0.08); border:1px solid rgba(239,68,68,0.2);
                border-radius:12px; padding:16px;">
        <p style="font-size:14px; color:#b91c1c; line-height:1.6;">
            ⛔ <strong>Do not</strong> click any links, call any numbers,
            or share personal information from this message.
        </p>
    </div>

    <!-- Indicators -->
    ${indicators.length > 0 ? `
    <div style="margin-top:16px;">
        <p style="font-size:12px; font-weight:600; color:#94a3b8;
                  letter-spacing:1px; text-transform:uppercase; margin-bottom:10px;">
            Threat Indicators
        </p>
        ${indicators.map(i => `
        <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
            <span style="width:6px; height:6px; background:#ef4444;
                         border-radius:50%; flex-shrink:0;"></span>
            <span style="font-size:14px; color:#64748b;">${i}</span>
        </div>`).join('')}
    </div>` : ''}
</div>`;
```

**HAM result:**
```javascript
resultCard.innerHTML = `
<div class="glass fade-in-up" style="padding:32px; border-left:4px solid #10b981;
     background:rgba(240,253,244,0.6);">
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:16px;">
        <div style="width:48px; height:48px; background:#10b981; border-radius:12px;
                    display:flex; align-items:center; justify-content:center; font-size:24px;">
            ✅
        </div>
        <div>
            <p style="font-size:11px; font-weight:600; color:#10b981;
                      letter-spacing:2px; text-transform:uppercase;">Message Clear</p>
            <h2 style="font-family:'Sora',sans-serif; font-size:28px; font-weight:800;
                       color:#10b981;">LEGITIMATE SMS</h2>
        </div>
    </div>

    <!-- Confidence bar -->
    <div style="margin:20px 0;">
        <div style="display:flex; justify-content:space-between; margin-bottom:6px;">
            <span style="font-size:13px; color:#64748b; font-weight:500;">Confidence</span>
            <span style="font-size:13px; font-weight:700; color:#10b981;">${confidence}%</span>
        </div>
        <div style="height:6px; background:#bbf7d0; border-radius:3px;">
            <div style="height:6px; width:${confidence}%; background:#10b981;
                        border-radius:3px; transition:width 0.8s ease;"></div>
        </div>
    </div>

    <div style="background:rgba(16,185,129,0.08); border:1px solid rgba(16,185,129,0.2);
                border-radius:12px; padding:16px;">
        <p style="font-size:14px; color:#065f46; line-height:1.6;">
            ✅ This message appears to be <strong>legitimate</strong>.
            No scam indicators were detected by the classifier.
        </p>
    </div>
</div>`;
```

---

## 📊 Page 2: `dashboard.html` — STATS

### Metric Cards (4 across top):
```html
<div style="display:grid; grid-template-columns:repeat(4,1fr); gap:20px; margin-bottom:32px;">

    <!-- Card template -->
    <div class="glass" style="padding:24px;">
        <p style="font-size:12px; font-weight:600; color:#94a3b8;
                  letter-spacing:1px; text-transform:uppercase; margin-bottom:8px;">
            Accuracy
        </p>
        <p style="font-family:'Sora',sans-serif; font-size:36px; font-weight:800;
                  color:#6366f1; line-height:1;">97%</p>
        <p style="font-size:12px; color:#10b981; margin-top:4px;">↑ Excellent</p>
    </div>

    <!-- Repeat for: Ham F1 (98%), Spam Precision (99%), Total Samples (5,572) -->
</div>
```

### Chart.js Styling:
```javascript
// Light theme for all charts
const chartDefaults = {
    responsive: true,
    plugins: {
        legend: {
            labels: {
                font: { family: 'Inter', size: 13 },
                color: '#64748b',
                padding: 20
            }
        }
    },
    scales: {
        x: {
            grid: { color: 'rgba(0,0,0,0.05)' },
            ticks: { color: '#94a3b8', font: { family: 'Inter' } }
        },
        y: {
            grid: { color: 'rgba(0,0,0,0.05)' },
            ticks: { color: '#94a3b8', font: { family: 'Inter' } }
        }
    }
};

// Doughnut — Class Distribution
new Chart(ctx, {
    type: 'doughnut',
    data: {
        labels: ['Legitimate (Ham)', 'Spam'],
        datasets: [{
            data: [4825, 747],
            backgroundColor: ['#6366f1', '#ef4444'],
            borderColor: ['#fff', '#fff'],
            borderWidth: 3,
            hoverOffset: 8
        }]
    },
    options: {
        cutout: '70%',
        plugins: {
            legend: { position: 'bottom' }
        }
    }
});

// Bar — Metrics
new Chart(ctx2, {
    type: 'bar',
    data: {
        labels: ['Precision', 'Recall', 'F1-Score'],
        datasets: [
            {
                label: 'Ham',
                data: [0.96, 1.00, 0.98],
                backgroundColor: 'rgba(99,102,241,0.7)',
                borderRadius: 8,
                borderSkipped: false
            },
            {
                label: 'Spam',
                data: [0.99, 0.76, 0.86],
                backgroundColor: 'rgba(239,68,68,0.7)',
                borderRadius: 8,
                borderSkipped: false
            }
        ]
    }
});
```

---

## 📋 Page 3: `history.html` — HISTORY

### Table Styling:
```html
<table style="width:100%; border-collapse:collapse;">
    <thead>
        <tr style="border-bottom:2px solid #e2e8f0;">
            <th style="text-align:left; padding:12px 16px; font-size:12px;
                       font-weight:600; color:#94a3b8; letter-spacing:1px;
                       text-transform:uppercase;">#</th>
            <th style="text-align:left; padding:12px 16px; ...">Message</th>
            <th style="text-align:left; padding:12px 16px; ...">Verdict</th>
            <th style="text-align:left; padding:12px 16px; ...">Confidence</th>
            <th style="text-align:left; padding:12px 16px; ...">Time</th>
        </tr>
    </thead>
    <tbody id="historyBody">
        <!-- Rows injected by JavaScript -->
        <!-- SPAM row background: rgba(254,242,242,0.5) -->
        <!-- HAM row background: rgba(240,253,244,0.5) -->
    </tbody>
</table>
```

### Verdict badges:
```html
<!-- Spam badge -->
<span style="background:#fef2f2; color:#ef4444; border:1px solid rgba(239,68,68,0.2);
             padding:4px 12px; border-radius:20px; font-size:12px; font-weight:600;">
    🚨 SCAM
</span>

<!-- Ham badge -->
<span style="background:#f0fdf4; color:#10b981; border:1px solid rgba(16,185,129,0.2);
             padding:4px 12px; border-radius:20px; font-size:12px; font-weight:600;">
    ✅ CLEAN
</span>
```

---

## ℹ️ Page 4: `about.html` — ABOUT

### Info box template:
```html
<div class="glass" style="padding:28px; margin-bottom:20px;">
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:16px;">
        <div style="width:40px; height:40px; background:rgba(99,102,241,0.1);
                    border-radius:10px; display:flex; align-items:center;
                    justify-content:center; font-size:20px;">
            🧠
        </div>
        <h3 style="font-family:'Sora',sans-serif; font-size:18px;
                   font-weight:700; color:#1e1b4b;">How Naive Bayes Works</h3>
    </div>
    <p style="color:#64748b; font-size:15px; line-height:1.7;">
        Naive Bayes is a probabilistic classifier based on Bayes' Theorem.
        It calculates the probability that a message is spam given the words it contains...
    </p>
</div>
```

---

## ⚠️ CRITICAL RULES

1. **DO NOT** change any `fetch()` API calls
2. **DO NOT** change endpoint URLs
3. **DO NOT** change any JavaScript logic
4. **ONLY** replace HTML structure and CSS styling
5. Use **Inter** as body font and **Sora** for headings
6. All cards must use the **glass** or **glass-strong** class
7. Background must be **#f0f4ff** (soft white-blue), NOT pure white
8. Keep all 4 pages fully functional after redesign
9. Test each page in browser after completing it

---

## ▶️ How to Run After Redesign

```powershell
# Terminal 1 - Start Flask API
cd "C:\Users\HP\Desktop\Page Innovation\Naive-Bayes-SMS-SCAM-Detection"
python api/app.py

# Then open in browser
start frontend/index.html
```

---

## 💬 Prompt for Your Claude Agent

> "Read GLASSMORPHISM_UI_README.md fully.
> Redesign all 4 frontend HTML files with the modern glassmorphism aesthetic.
> Use Inter + Sora fonts, indigo as the primary color, white-blue background.
> Do NOT change any JavaScript API calls or logic.
> Start with index.html, test it, then move to the next page."
