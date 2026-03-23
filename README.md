# 💹 Smart AI Finance Risk Analyzer

> An AI-powered personal finance risk assessment web application built with Flask, Pandas, and Chart.js.
> Designed as a Final Year / MCA College Project demonstrating FinTech + AI concepts.

---

## 🖥️ Demo Screenshot

Upload a CSV bank statement → get instant risk level, charts, and recommendations.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 📂 File Upload | CSV, Excel (.xlsx), or PDF bank statements |
| 🤖 AI Risk Engine | Weighted scoring model classifying Low / Medium / High risk |
| 📊 4 Interactive Charts | Expense pie, income/expense bar, monthly trend, savings line |
| 💡 Recommendations | Personalised financial improvement suggestions |
| 🧪 Demo Mode | Try instantly with built-in sample data |
| ☁️ Cloud Ready | Deployable to Render, Railway, or Heroku |

---

## 📁 Project Structure

```
smart_finance_analyzer/
├── app.py                    # Main Flask application (core logic)
├── requirements.txt          # Python dependencies
├── Procfile                  # Render / Heroku deployment config
├── templates/
│   ├── index.html            # Upload / landing page
│   ├── dashboard.html        # Results dashboard with charts
│   └── error.html            # Error page
├── static/
│   ├── css/                  # Custom stylesheets (if any)
│   └── js/                   # Custom scripts (if any)
├── uploads/                  # Temporary file storage (auto-cleared)
└── sample_data/
    └── sample_transactions.csv   # Example CSV to test the app
```

---

## ⚙️ Local Setup (Step by Step)

### 1. Clone / Download the project

```bash
git clone https://github.com/your-username/smart-finance-analyzer.git
cd smart-finance-analyzer
```

### 2. Create a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

### 5. Open in browser

```
http://localhost:5000
```

---

## 📂 How to Test

1. Open `http://localhost:5000`
2. Click **"Try with Sample Data (Demo)"** — no file needed!
3. Or upload `sample_data/sample_transactions.csv`

### CSV Format Expected

Your CSV should have these columns (names are flexible — the app auto-detects):

| Column | Description |
|---|---|
| `Date` | Transaction date |
| `Description` | Transaction narration / details |
| `Amount` | Positive = income, Negative = expense |
| `Category` | *(Optional)* Auto-inferred from description |

---

## 🧠 How the AI Risk Engine Works

The risk scoring system uses a **weighted rule-based model** with four financial health dimensions:

| Factor | Max Points | Description |
|---|---|---|
| Savings Rate | 35 | % of income saved each month |
| Expense-to-Income Ratio | 30 | What fraction of income is spent |
| Spending Volatility | 20 | Month-to-month expense variation |
| Large Transactions | 15 | Unusual / impulsive large spends |

**Risk Classification:**
- **Score 0–34** → 🟢 Low Risk
- **Score 35–59** → 🟡 Medium Risk  
- **Score 60–100** → 🔴 High Risk

---

## ☁️ Deployment (Render)

1. Push your code to GitHub
2. Create a new **Web Service** on [render.com](https://render.com)
3. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
4. Done! Your app is live.

---

## 🛠️ Tech Stack

- **Backend:** Python 3.10+, Flask 3.0
- **Data Processing:** Pandas, NumPy
- **ML / Scoring:** Scikit-learn (feature engineering), Rule-based scoring engine
- **File Parsing:** openpyxl (Excel), pdfplumber (PDF)
- **Frontend:** HTML5, CSS3, Chart.js 4
- **Fonts:** Syne + DM Sans (Google Fonts)
- **Deployment:** Gunicorn + Render

---

## 📋 Academic Use

This project demonstrates:
- **FinTech concepts** — personal finance management
- **AI/ML application** — risk scoring and classification
- **Data engineering** — CSV/Excel/PDF ingestion and preprocessing
- **Full-stack web development** — Flask + HTML/CSS/JS
- **Data visualisation** — Chart.js interactive dashboards

---

## 👨‍💻 Author

Final Year Computer Science / MCA Project  
*Smart AI Finance Risk Analyzer*

---

## 📄 License

MIT License — free for academic and personal use.
