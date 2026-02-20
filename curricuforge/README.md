# CurricuForge 🎓
**Generative AI–Powered Curriculum Design System**

## 🚀 Quick Start (3 Steps)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) Set Gemini API key for real AI generation
#    Without it, the app runs in Demo Mode — still fully functional!
set GEMINI_API_KEY=your_key_here        # Windows
export GEMINI_API_KEY=your_key_here     # Mac/Linux

# 3. Run the app
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

## 📁 Project Structure
```
curricuforge/
├── app.py                    ← Flask backend + SQLite DB + Auth + API routes
├── curricuforge.db           ← Auto-created SQLite database (no setup needed)
├── requirements.txt
├── README.md
├── templates/
│   ├── base.html             ← Shared nav, canvas bg
│   ├── landing.html          ← Public landing page
│   ├── auth.html             ← Login + Register
│   ├── dashboard.html        ← User dashboard with library
│   ├── forge.html            ← AI curriculum generator
│   └── view_curriculum.html  ← Detailed curriculum view
└── static/
    ├── css/style.css         ← Complete premium UI
    └── js/
        ├── bg.js             ← Animated canvas background
        └── main.js           ← Shared scroll/reveal utilities
```

## ✨ Features
- 🔐 User auth (register / login) — SQLite, zero config
- 📚 Personal curriculum library with search, filter, sort
- ⭐ Favourite & delete curricula
- ⚡ AI generation via Gemini (+ demo fallback)
- 📊 Full module breakdown with topics & outcomes
- 📥 Export reports as .txt
- 🎨 Premium liquid-glass dark UI

## 🏆 Tech Stack
- Python 3.10+ · Flask 3 · Flask-Login · Werkzeug
- SQLite (Python stdlib — no SQL server needed)
- Google Gemini 1.5 Flash (optional)
- HTML5 · CSS3 · Vanilla JS
