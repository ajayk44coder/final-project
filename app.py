"""
Smart AI Finance Risk Analyzer - Main Flask Application
Author: Final Year Project
Description: AI-powered personal finance risk assessment system
"""

import os
import json
import uuid
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from werkzeug.utils import secure_filename
import warnings
warnings.filterwarnings('ignore')

# ── App Configuration ──────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'finance-risk-analyzer-secret-2024')
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max upload
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls', 'pdf'}

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ── Helper: Allowed File Check ─────────────────────────────────────────────────
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ── Data Parsing ───────────────────────────────────────────────────────────────
def parse_uploaded_file(filepath):
    """
    Parse uploaded CSV / Excel / PDF into a Pandas DataFrame.
    Returns a DataFrame with at minimum: Date, Description, Amount columns.
    """
    ext = filepath.rsplit('.', 1)[1].lower()

    if ext == 'csv':
        df = pd.read_csv(filepath)

    elif ext in ('xlsx', 'xls'):
        df = pd.read_excel(filepath)

    elif ext == 'pdf':
        # Minimal PDF text extraction via pdfplumber; fall back to sample data
        try:
            import pdfplumber
            rows = []
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    tables = page.extract_tables()
                    for table in tables:
                        for row in table:
                            rows.append(row)
            if rows:
                df = pd.DataFrame(rows[1:], columns=rows[0])
            else:
                df = generate_sample_dataframe()
        except Exception:
            df = generate_sample_dataframe()
    else:
        df = generate_sample_dataframe()

    return df

def generate_sample_dataframe():
    """Return a realistic sample transaction dataset for demo / fallback."""
    np.random.seed(42)
    dates = pd.date_range('2024-01-01', periods=90, freq='D')
    categories = ['Food', 'Transport', 'Shopping', 'Entertainment',
                  'Utilities', 'Healthcare', 'Education', 'Income', 'Rent']
    weights    = [0.25, 0.10, 0.15, 0.10, 0.08, 0.05, 0.05, 0.12, 0.10]

    records = []
    for date in dates:
        n_tx = np.random.randint(1, 5)
        for _ in range(n_tx):
            cat    = np.random.choice(categories, p=weights)
            amount = (np.random.uniform(2000, 8000) if cat == 'Income'
                      else np.random.uniform(50, 3000) * (-1))
            records.append({'Date': date, 'Description': f'{cat} transaction',
                            'Category': cat, 'Amount': round(amount, 2)})

    return pd.DataFrame(records)

# ── Data Preprocessing ─────────────────────────────────────────────────────────
def preprocess_data(df):
    """
    Standardise column names, infer missing categories, and compute
    summary financial metrics used for risk prediction.
    """
    # Normalise column names
    df.columns = [c.strip().title() for c in df.columns]

    # Map common column name variants
    rename_map = {
        'Transaction Date': 'Date', 'Trans Date': 'Date', 'Txn Date': 'Date',
        'Debit/Credit': 'Amount', 'Transaction Amount': 'Amount', 'Value': 'Amount',
        'Narration': 'Description', 'Particulars': 'Description', 'Details': 'Description',
        'Type': 'Category', 'Trans Type': 'Category',
    }
    df.rename(columns=rename_map, inplace=True)

    # Ensure essential columns exist
    if 'Date' not in df.columns:
        df['Date'] = pd.date_range('2024-01-01', periods=len(df), freq='D')
    if 'Amount' not in df.columns:
        # Try to create Amount from Debit/Credit columns
        if 'Debit' in df.columns and 'Credit' in df.columns:
            df['Debit']  = pd.to_numeric(df['Debit'],  errors='coerce').fillna(0)
            df['Credit'] = pd.to_numeric(df['Credit'], errors='coerce').fillna(0)
            df['Amount'] = df['Credit'] - df['Debit']
        else:
            df['Amount'] = np.random.uniform(-500, 500, len(df))

    if 'Description' not in df.columns:
        df['Description'] = 'Transaction'

    # Type conversions
    df['Date']   = pd.to_datetime(df['Date'], errors='coerce')
    df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce').fillna(0)
    df.dropna(subset=['Date'], inplace=True)

    # Infer Category if absent
    if 'Category' not in df.columns:
        df['Category'] = df['Description'].apply(infer_category)

    return df

def infer_category(description):
    """Rule-based keyword matching to assign a spending category."""
    desc = str(description).lower()
    rules = {
        'Food':          ['food', 'restaurant', 'swiggy', 'zomato', 'cafe', 'hotel', 'dining', 'grocery'],
        'Transport':     ['uber', 'ola', 'metro', 'fuel', 'petrol', 'bus', 'auto', 'taxi', 'train'],
        'Shopping':      ['amazon', 'flipkart', 'myntra', 'shop', 'mall', 'store', 'purchase'],
        'Entertainment': ['netflix', 'prime', 'spotify', 'movie', 'game', 'entertainment'],
        'Utilities':     ['electric', 'water', 'gas', 'internet', 'phone', 'mobile', 'bill'],
        'Healthcare':    ['hospital', 'clinic', 'pharmacy', 'medicine', 'doctor', 'health'],
        'Education':     ['school', 'college', 'course', 'book', 'tuition', 'education'],
        'Rent':          ['rent', 'lease', 'housing', 'accommodation'],
        'Income':        ['salary', 'income', 'credit', 'deposit', 'refund', 'cashback'],
    }
    for category, keywords in rules.items():
        if any(kw in desc for kw in keywords):
            return category
    return 'Other'

# ── Financial Metrics ──────────────────────────────────────────────────────────
def extract_financial_metrics(df):
    """
    Compute all key financial metrics from the cleaned transaction DataFrame.
    Returns a dict of metrics and the per-category expense breakdown.
    """
    income_df  = df[df['Amount'] > 0]
    expense_df = df[df['Amount'] < 0].copy()
    expense_df['Amount'] = expense_df['Amount'].abs()

    total_income  = income_df['Amount'].sum()
    total_expense = expense_df['Amount'].sum()
    net_savings   = total_income - total_expense
    savings_rate  = (net_savings / total_income * 100) if total_income > 0 else 0

    # Category-wise expenses
    cat_expenses = (expense_df.groupby('Category')['Amount']
                              .sum()
                              .sort_values(ascending=False)
                              .to_dict())

    # Monthly averages
    df['Month'] = df['Date'].dt.to_period('M')
    monthly_income  = income_df.groupby(income_df['Date'].dt.to_period('M'))['Amount'].sum()
    monthly_expense = expense_df.groupby(expense_df['Date'].dt.to_period('M'))['Amount'].sum()

    avg_monthly_income  = monthly_income.mean()  if len(monthly_income)  > 0 else 0
    avg_monthly_expense = monthly_expense.mean() if len(monthly_expense) > 0 else 0

    # Spending volatility (std dev of monthly expense)
    expense_volatility = monthly_expense.std() if len(monthly_expense) > 1 else 0

    # Expense-to-income ratio
    expense_ratio = (total_expense / total_income * 100) if total_income > 0 else 100

    # Top spending category
    top_category = max(cat_expenses, key=cat_expenses.get) if cat_expenses else 'N/A'

    # Irregular large transactions (> 2× std dev above mean expense)
    if len(expense_df) > 1:
        threshold    = expense_df['Amount'].mean() + 2 * expense_df['Amount'].std()
        large_tx     = (expense_df['Amount'] > threshold).sum()
    else:
        large_tx = 0

    return {
        'total_income':         round(total_income, 2),
        'total_expense':        round(total_expense, 2),
        'net_savings':          round(net_savings, 2),
        'savings_rate':         round(savings_rate, 2),
        'expense_ratio':        round(expense_ratio, 2),
        'avg_monthly_income':   round(avg_monthly_income, 2),
        'avg_monthly_expense':  round(avg_monthly_expense, 2),
        'expense_volatility':   round(float(expense_volatility), 2),
        'top_category':         top_category,
        'large_transactions':   int(large_tx),
        'transaction_count':    len(df),
        'cat_expenses':         {k: round(v, 2) for k, v in cat_expenses.items()},
    }

# ── Risk Prediction ────────────────────────────────────────────────────────────
def predict_risk(metrics):
    """
    Rule-based + weighted scoring risk engine.
    Returns: risk_level (str), risk_score (0-100), risk_color, explanation list.
    """
    score        = 0      # higher score → higher risk
    explanations = []

    # 1. Savings Rate (0-35 pts)
    sr = metrics['savings_rate']
    if sr < 0:
        score += 35
        explanations.append("🔴 You are spending MORE than you earn – critically unsustainable.")
    elif sr < 10:
        score += 28
        explanations.append("🔴 Savings rate below 10% – extremely low financial buffer.")
    elif sr < 20:
        score += 18
        explanations.append("🟡 Savings rate between 10-20% – aim for at least 20%.")
    elif sr < 30:
        score += 8
        explanations.append("🟢 Savings rate 20-30% – decent but room to improve.")
    else:
        explanations.append("🟢 Excellent savings rate (>30%) – keep it up!")

    # 2. Expense-to-Income Ratio (0-30 pts)
    er = metrics['expense_ratio']
    if er >= 100:
        score += 30
        explanations.append("🔴 Expenses equal or exceed income – immediate action needed.")
    elif er >= 85:
        score += 22
        explanations.append("🔴 Expense ratio >85% – very little room for savings or emergencies.")
    elif er >= 70:
        score += 12
        explanations.append("🟡 Expense ratio 70-85% – moderate risk; review discretionary spending.")
    elif er >= 50:
        score += 5
        explanations.append("🟢 Expense ratio 50-70% – manageable, keep controlling costs.")
    else:
        explanations.append("🟢 Low expense ratio (<50%) – strong financial discipline.")

    # 3. Spending Volatility (0-20 pts)
    vol = metrics['expense_volatility']
    avg = metrics['avg_monthly_expense']
    vol_pct = (vol / avg * 100) if avg > 0 else 0
    if vol_pct > 50:
        score += 20
        explanations.append("🔴 Highly irregular spending – suggests impulsive behaviour or emergencies.")
    elif vol_pct > 25:
        score += 12
        explanations.append("🟡 Moderately variable spending – try to stabilise monthly budgets.")
    else:
        explanations.append("🟢 Consistent monthly spending – good budgeting behaviour.")

    # 4. Large / Irregular Transactions (0-15 pts)
    lt = metrics['large_transactions']
    if lt > 5:
        score += 15
        explanations.append(f"🔴 {lt} unusually large transactions detected – potential financial shocks.")
    elif lt > 2:
        score += 8
        explanations.append(f"🟡 {lt} large transactions detected – monitor these closely.")
    else:
        explanations.append("🟢 No significant large or irregular transactions found.")

    # Clamp score
    score = min(score, 100)

    # Risk classification
    if score >= 60:
        risk_level = 'High Risk'
        risk_color = '#ef4444'
        risk_badge = 'danger'
    elif score >= 35:
        risk_level = 'Medium Risk'
        risk_color = '#f59e0b'
        risk_badge = 'warning'
    else:
        risk_level = 'Low Risk'
        risk_color = '#10b981'
        risk_badge = 'success'

    return {
        'risk_level':    risk_level,
        'risk_score':    score,
        'risk_color':    risk_color,
        'risk_badge':    risk_badge,
        'explanations':  explanations,
    }

# ── Financial Suggestions ──────────────────────────────────────────────────────
def generate_suggestions(metrics, risk_result):
    """Generate personalised financial improvement suggestions."""
    suggestions = []
    sr    = metrics['savings_rate']
    er    = metrics['expense_ratio']
    level = risk_result['risk_level']

    if sr < 20:
        suggestions.append({
            'icon': '💰', 'title': 'Boost Your Savings Rate',
            'desc': f'Your current savings rate is {sr:.1f}%. Target at least 20% by automating transfers to a savings account on payday.'
        })
    if er > 70:
        suggestions.append({
            'icon': '✂️', 'title': 'Reduce Discretionary Expenses',
            'desc': 'Review subscriptions, dining-out frequency, and impulse purchases. The 50/30/20 rule: 50% needs, 30% wants, 20% savings.'
        })

    top_cat = metrics['top_category']
    top_amt = metrics['cat_expenses'].get(top_cat, 0)
    if top_cat not in ('Income', 'Rent', 'N/A'):
        suggestions.append({
            'icon': '📊', 'title': f'Review {top_cat} Spending',
            'desc': f'Your top expense category is {top_cat} at ₹{top_amt:,.0f}. Consider setting a monthly cap and tracking it weekly.'
        })

    if metrics['large_transactions'] > 2:
        suggestions.append({
            'icon': '🚨', 'title': 'Emergency Fund Priority',
            'desc': 'Multiple large transactions suggest vulnerability to financial shocks. Build an emergency fund covering 3-6 months of expenses.'
        })

    suggestions.append({
        'icon': '📈', 'title': 'Invest for Long-Term Growth',
        'desc': 'Once savings rate exceeds 20%, consider SIP in mutual funds, PPF, or NPS to beat inflation and build wealth.'
    })

    if level == 'High Risk':
        suggestions.append({
            'icon': '🏦', 'title': 'Seek Financial Counselling',
            'desc': 'Your risk profile is high. Consider consulting a certified financial planner (CFP) to restructure your finances.'
        })

    return suggestions

# ── Flask Routes ───────────────────────────────────────────────────────────────
@app.route('/')
def index():
    """Landing / upload page."""
    return render_template('index.html')

@app.route('/demo')
def demo():
    """Load demo analysis using sample data."""
    df      = generate_sample_dataframe()
    df      = preprocess_data(df)
    metrics = extract_financial_metrics(df)
    risk    = predict_risk(metrics)
    suggestions = generate_suggestions(metrics, risk)

    # Prepare chart data
    chart_data = prepare_chart_data(df, metrics)

    return render_template('dashboard.html',
                           metrics=metrics,
                           risk=risk,
                           suggestions=suggestions,
                           chart_data=json.dumps(chart_data),
                           filename='Sample Dataset (Demo)')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and run the full analysis pipeline."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file selected'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Unsupported file type. Please upload CSV, Excel, or PDF.'}), 400

    filename  = secure_filename(file.filename)
    unique_fn = f"{uuid.uuid4().hex}_{filename}"
    filepath  = os.path.join(app.config['UPLOAD_FOLDER'], unique_fn)
    file.save(filepath)

    try:
        raw_df   = parse_uploaded_file(filepath)
        df       = preprocess_data(raw_df)
        metrics  = extract_financial_metrics(df)
        risk     = predict_risk(metrics)
        suggestions = generate_suggestions(metrics, risk)
        chart_data  = prepare_chart_data(df, metrics)

        return render_template('dashboard.html',
                               metrics=metrics,
                               risk=risk,
                               suggestions=suggestions,
                               chart_data=json.dumps(chart_data),
                               filename=filename)
    except Exception as e:
        return render_template('error.html', error=str(e))

def prepare_chart_data(df, metrics):
    """Serialise all chart datasets for Chart.js consumption in the frontend."""
    # Category pie chart
    cat_exp   = metrics['cat_expenses']
    pie_labels  = list(cat_exp.keys())
    pie_values  = list(cat_exp.values())

    # Monthly income vs expense bar chart
    df['Month']  = df['Date'].dt.to_period('M').astype(str)
    monthly_inc  = df[df['Amount'] > 0].groupby('Month')['Amount'].sum().sort_index()
    monthly_exp  = df[df['Amount'] < 0].groupby('Month')['Amount'].sum().abs().sort_index()
    all_months   = sorted(set(monthly_inc.index) | set(monthly_exp.index))

    bar_labels  = all_months
    bar_income  = [round(monthly_inc.get(m, 0), 2) for m in all_months]
    bar_expense = [round(monthly_exp.get(m, 0), 2) for m in all_months]

    # Savings trend line
    savings_trend = [round(i - e, 2) for i, e in zip(bar_income, bar_expense)]

    return {
        'pie':   {'labels': pie_labels, 'values': pie_values},
        'bar':   {'labels': bar_labels, 'income': bar_income, 'expense': bar_expense},
        'trend': {'labels': bar_labels, 'savings': savings_trend},
    }

@app.route('/api/metrics', methods=['GET'])
def api_metrics():
    """Simple health-check / API endpoint."""
    return jsonify({'status': 'ok', 'version': '1.0.0'})

# ── Entry Point ────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
